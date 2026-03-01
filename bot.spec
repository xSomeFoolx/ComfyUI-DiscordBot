# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for ComfyUI-DiscordBot
# Build with: pyinstaller bot.spec

block_cipher = None

a = Analysis(
    ['bot.py'],
    pathex=[],
    binaries=[],
    datas=[
        ('comfyUI-workflows', 'comfyUI-workflows'),
        ('favicon.ico', '.'),
    ],
    hiddenimports=[
        # Both image backends must be included since the import is conditional at runtime
        'imageGen',
        'apiImageGen',
        # discord.py internals
        'discord',
        'discord.ext',
        'discord.ext.commands',
        'discord.app_commands',
        'discord.ui',
        'discord.http',
        'discord.gateway',
        'discord.webhook',
        'discord.webhook.async_',
        # async / networking
        'aiohttp',
        'aiohttp.connector',
        'aiohttp.client',
        'aiohttp.client_reqrep',
        'aiosignal',
        'yarl',
        'multidict',
        'frozenlist',
        'async_timeout',
        'websockets',
        'websockets.legacy',
        'websockets.legacy.client',
        # other deps
        'PIL',
        'PIL.Image',
        'requests',
        'certifi',
        'charset_normalizer',
        'idna',
        'urllib3',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,   # onedir mode keeps binaries separate for faster startup
    name='ComfyUI-DiscordBot',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,            # keep console window so bot output/errors are visible
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='favicon.ico',
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='ComfyUI-DiscordBot',
)
