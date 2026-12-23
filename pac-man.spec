# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec: builds the game into dist/pac-man/."""

a = Analysis(
    ["pac-man.py"],
    pathex=[SPECPATH],
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    exclude_binaries=True,
    name="pac-man",
    # Keep the console so configuration errors stay visible.
    console=True,
    upx=False,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    name="pac-man",
    upx=False,
)
