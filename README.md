# iPerf3 GUI

Tkinter graphical interface to run `iperf3.exe` (server or client mode), without going through the console `.bat` script.

## Requirements

- **Python 3** installed on the machine (Tkinter is included natively, nothing extra to install)
- **`iperf3.exe`** — either in the same folder as `iperf_gui.py`, or anywhere else (you can select it via the "Browse..." button in the app)

Check that Python is installed:
```bash
python --version
```

## Launch

From the folder containing `iperf_gui.py`:

```bash
python iperf_gui.py
```

On some systems (if `python` points to Python 2):

```bash
python3 iperf_gui.py
```

## Usage

1. **Choose the mode**: Server or Client (radio buttons at the top)
2. **Check the path to `iperf3.exe`**: by default it looks for `iperf3.exe` in the PATH or current folder. Otherwise click "Browse..." to select it manually.
3. **Client mode only**:
   - Server IP address
   - Number of streams (`-P`)
   - "Reverse mode" checkbox (`-R`)
4. Click **▶ Run** — the executed command is shown at the top of the console, followed by the live output.
5. Click **■ Stop** to kill the process (useful in server mode, which runs indefinitely).
6. **Clear console** empties the output area.

## Building a standalone executable (optional)

To avoid needing Python installed on the target machine, you can generate a `.exe` with PyInstaller:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --name "iPerf3-GUI" iperf_gui.py
```

The executable will be generated in the `dist/` folder. Copy it next to `iperf3.exe` afterward (or adjust the path in the app).

## Project structure

```
iperf_gui.py     # Main script (GUI)
README.md        # This file
iperf3.exe       # To be provided by you (not included)
```

## Notes

- The `iperf3.exe` process is launched without an extra console window (Windows only, via `CREATE_NO_WINDOW`).
- All standard output and error from iPerf3 is redirected to the GUI's built-in console.
