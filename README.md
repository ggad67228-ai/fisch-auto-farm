# FISCH AUTO FARM — Screen Helper

A small Windows desktop screen-helper prototype for Fisch.

## What it does
- Shows a live preview of your selected monitor.
- Lets you pause/resume the preview and take screenshots.
- Provides a manual fishing-session counter.
- Uses a dark interface.

## What it does not do
- It does not automate gameplay, move the Roblox character, cast a rod, control the fishing minigame, or bypass anti-cheat.
- You remain in control of all in-game actions.

## Run on Windows
1. Install Python 3.11 or newer.
2. Open a terminal in this folder.
3. Run: `py -m pip install -r requirements.txt`
4. Run: `py main.py`

## Build an EXE (optional)
`py -m pip install pyinstaller`

`py -m PyInstaller --onefile --windowed --name FischScreenHelper main.py`

The EXE will be in the `dist` folder.
