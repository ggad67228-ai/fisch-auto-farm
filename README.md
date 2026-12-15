# FISCH SCREEN HELPER

A Windows screen-visualization helper with a dark Tkinter interface.

## Features
- Live monitor preview.
- Optional highlighting of bright, low-saturation shapes using OpenCV.
- Screenshot saving to Pictures/FischScreenHelper.
- Manual fish counter.
- Monitor selection and pause/resume.

## Important limits
This is a visual aid only. It does not automate gameplay, move the Roblox character, cast a rod, control the fishing minigame, or bypass anti-cheat. Highlighting is generic and may mark unrelated bright objects.

## Run on Windows
1. Install Python 3.11 or newer.
2. In this folder run: `py -m pip install -r requirements.txt`
3. Run: `py main.py`

## Build an EXE
`py -m pip install pyinstaller`

`py -m PyInstaller --onefile --windowed --name FischScreenHelper main.py`

The EXE will be created in `dist/FischScreenHelper.exe`.
