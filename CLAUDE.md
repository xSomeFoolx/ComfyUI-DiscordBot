# CLAUDE.md

This file provides guidance for AI assistants working on the ComfyUI-DiscordBot codebase.

## Project Overview

ComfyUI-DiscordBot is a Discord bot that generates images via:
- **Local ComfyUI** (self-hosted, using a WebSocket + HTTP API)
- **Stability AI API** (cloud-hosted, via REST API)

The image source backend is selected at runtime via `config.properties`.

## Repository Structure

```
ComfyUI-DiscordBot/
├── bot.py                        # Main Discord bot: commands, UI components, collage creation
├── imageGen.py                   # Local ComfyUI backend (WebSocket + HTTP)
├── apiImageGen.py                # Stability AI API backend (aiohttp REST)
├── comfyUI-workflows/
│   ├── text2img_config.json      # SDXL base+refiner text-to-image workflow
│   ├── img2img_config.json       # SDXL refiner image-to-image workflow
│   └── upscale_config.json       # RealESRGAN x2 upscale workflow
├── requirements.txt              # Python dependencies
├── README.md                     # User-facing documentation
└── .gitignore                    # Ignores: build/, dist/, out/, config.properties, *.spec
```

**Generated at runtime (gitignored):**
- `config.properties` — user configuration (auto-created with defaults on first run)
- `out/` — saved output images (collages, upscaled images)

## Key Files

### `bot.py`
The entry point. Responsibilities:
- Reads `config.properties` and sets up the Discord client and slash command tree
- Conditionally imports `generate_images`, `upscale_image`, `generate_alternatives` from either `imageGen` (LOCAL) or `apiImageGen` (API) based on `config['BOT']['SDXL_SOURCE']`
- Defines the `/imagine` slash command (prompt + optional negative_prompt)
- Defines `Buttons` (a `discord.ui.View`) with a Re-roll button; alternative (V1–Vn) and upscale (U1–Un) buttons exist in code but are **commented out**
- Defines `create_collage()` which tiles PIL Images into a grid and saves to `./out/images_TIMESTAMP.png`
- All generated images are sent as Discord **spoiler** attachments (`SPOILER_*.png`)

### `imageGen.py`
Local ComfyUI backend. Responsibilities:
- Reads `SERVER_ADDRESS` and workflow config paths from `config.properties`
- `ImageGenerator` class: manages a persistent WebSocket connection to ComfyUI (`ws://<server>/ws?clientId=<uuid>`)
- `queue_prompt()`: POSTs workflow JSON to ComfyUI's `/prompt` endpoint
- `get_image()`: GETs image bytes from `/view`
- `get_history()`: GETs generation output metadata from `/history/<prompt_id>`
- `upload_image()`: POSTs an image file to `/upload/image` (used for img2img/upscale)
- `get_images()`: Drives the WebSocket event loop until execution completes, then fetches only images whose `filename` contains `'final_output'`
- Three public async functions: `generate_images()`, `generate_alternatives()`, `upscale_image()`

### `apiImageGen.py`
Stability AI cloud backend. Responsibilities:
- Reads `API_KEY` and `API_HOST` from `config.properties`
- Three public async functions matching the same interface as `imageGen.py`:
  - `generate_images(prompt, negative_prompt, interaction)` — **Note:** takes `interaction` as a 3rd arg but `bot.py` calls it with only 2. This is a known signature mismatch.
  - `generate_alternatives(image, prompt, negative_prompt)`
  - `upscale_image(image, prompt, negative_prompt)`
- Images are returned as base64-decoded PIL Image objects

### `comfyUI-workflows/*.json`
ComfyUI API-format workflow files. Node IDs are **strings** (e.g., `"6"`, `"17"`). Each node has `class_type` and `inputs`.

- **`text2img_config.json`**: SDXL base (node 4) + refiner (node 11) pipeline; 1024×1024, batch_size=4; outputs saved with prefix `final_output`
- **`img2img_config.json`**: SDXL refiner img2img; `RepeatLatentBatch` produces 4 variations; outputs `final_output`
- **`upscale_config.json`**: `RealESRGAN_x2plus.pth` upscale model; single image in/out; outputs `final_output`

The bot filters ComfyUI output images by checking `'final_output' in image['filename']` — so any intermediate `SaveImage` nodes (e.g., `base_output` in text2img) are excluded automatically.

## Configuration (`config.properties`)

This file is **gitignored** and auto-generated with placeholder defaults on first run. Users must populate it manually. Sections used by the code:

| Section | Key | Used by |
|---|---|---|
| `[BOT]` | `TOKEN` | Discord bot token |
| `[BOT]` | `SDXL_SOURCE` | `LOCAL` or `API` |
| `[LOCAL]` | `SERVER_ADDRESS` | ComfyUI host:port (e.g., `127.0.0.1:8188`) |
| `[LOCAL_TEXT2IMG]` | `CONFIG` | Path to text2img workflow JSON |
| `[LOCAL_TEXT2IMG]` | `PROMPT_NODES` | Comma-separated node IDs for positive prompt |
| `[LOCAL_TEXT2IMG]` | `NEG_PROMPT_NODES` | Comma-separated node IDs for negative prompt |
| `[LOCAL_TEXT2IMG]` | `RAND_SEED_NODES` | Comma-separated node IDs for seed randomization |
| `[LOCAL_IMG2IMG]` | `CONFIG`, `PROMPT_NODES`, `NEG_PROMPT_NODES`, `RAND_SEED_NODES`, `FILE_INPUT_NODES` | img2img workflow |
| `[LOCAL_UPSCALE]` | `CONFIG`, `PROMPT_NODES`, `NEG_PROMPT_NODES`, `RAND_SEED_NODES`, `FILE_INPUT_NODES` | Upscale workflow |
| `[API]` | `API_KEY`, `API_HOST` | Stability AI credentials |
| `[API_TEXT2IMG]` | `ENGINE`, `CFG`, `HEIGHT`, `WIDTH`, `SAMPLES`, `SAMPLER`, `STEPS` | Text2img API params |
| `[API_IMG2IMG]` | `ENGINE`, `IMAGE_STRENGTH`, `INIT_IMAGE_MODE`, `CFG`, `SAMPLES`, `SAMPLER`, `STEPS` | Img2img API params |
| `[API_UPSCALE]` | `ENGINE`, `WIDTH`, `SEED`, `STEPS`, `CFG` | Upscale API params |

Comma-separated node lists (e.g., `PROMPT_NODES`) can be set to an empty string to skip that substitution.

## Running the Bot

```bash
pip install -r requirements.txt
python bot.py
```

On first run, `config.properties` is auto-created with placeholder values. Edit it before re-running.

ComfyUI must be running and reachable at the configured `SERVER_ADDRESS` when using `SDXL_SOURCE=LOCAL`.

## Architecture Patterns

### Backend Switching
The `bot.py` module dynamically imports `generate_images`, `upscale_image`, and `generate_alternatives` based on `SDXL_SOURCE` at startup. Both backends must expose the same function signatures (with the notable exception described below).

### Image Output Convention
- All images processed through ComfyUI workflows must have `final_output` in their `SaveImage` filename prefix to be picked up by `get_images()` in `imageGen.py`
- Intermediate outputs (e.g., `base_output` from the SDXL base pass) are deliberately excluded

### Discord UI
- `Buttons` extends `discord.ui.View` with a 180-second timeout
- The Re-roll button regenerates images with the same prompt
- Alternative (V1–Vn) and upscale (U1–Un) buttons are defined but **commented out** — the underlying `generate_alternatives_and_send` and `upscale_and_send` methods are still implemented
- Images are always sent as spoiler files to comply with Discord content policies

### Collage Layout
`create_collage()` arranges N images in a square-ish grid: `ceil(sqrt(N))` columns × `ceil(N / cols)` rows. All images are assumed to be the same dimensions.

## Known Issues / Technical Debt

1. **API signature mismatch**: `apiImageGen.generate_images()` accepts `(prompt, negative_prompt, interaction)` but `bot.py` calls it with `(prompt, negative_prompt)` only. This will raise a `TypeError` if `SDXL_SOURCE=API` and a generation is triggered.

2. **Disabled buttons**: Alternative and upscale buttons in `Buttons.__init__` are commented out (`bot.py:99-108`). The callback methods (`generate_alternatives_and_send`, `upscale_and_send`) are still present and functional.

3. **Windows-specific dependencies**: `requirements.txt` includes `pyinstaller`, `pywin32-ctypes`, and `pefile` — these are Windows build artifacts and not required to run the bot on Linux/macOS.

4. **Incomplete README**: The README's "Run the Bot" section has no content.

5. **Temp file leak**: `generate_alternatives()` and `upscale_image()` in `imageGen.py` create temp files with `delete=False` but never clean them up after upload.

## Dependencies

Key runtime dependencies:
- `discord.py` — Discord API client with slash commands (`app_commands`)
- `Pillow` — Image creation, manipulation, and collage assembly
- `websockets` — WebSocket client for ComfyUI real-time event stream
- `aiohttp` — Async HTTP client for Stability AI API calls
- `requests` — Sync HTTP for ComfyUI image upload
- `configparser` — INI-style config file parsing (stdlib)

## Development Conventions

- Python async/await is used throughout for Discord and image generation operations
- Config values are always read from `config.properties` at module import time (not lazily)
- ComfyUI workflow node IDs in JSON are strings, not integers — always use string keys when accessing workflow dicts
- Seed randomization uses `random.randint(0, 999999999999999)` for each generation
- New workflow configs should follow the ComfyUI API export format (not the UI format)
- When adding a new workflow operation, add corresponding config keys for `PROMPT_NODES`, `NEG_PROMPT_NODES`, `RAND_SEED_NODES`, and `FILE_INPUT_NODES` to avoid hardcoding node IDs
