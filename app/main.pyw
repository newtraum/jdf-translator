import os, ctypes, runpy, traceback
from pathlib import Path
base = Path(__file__).resolve().parent
user32 = ctypes.windll.user32
kernel = ctypes.windll.kernel32
kernel.CreateMutexW.restype = ctypes.c_void_p
mutex = kernel.CreateMutexW(None, False, "Local\\JDF.Translator.App.1")
if kernel.GetLastError() == 183:
    user32.MessageBoxW(None, "Пrиloжenиe ужe zaпущeno.", "JDF Translator", 64)
    raise SystemExit
try:
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("JDF.Translator.Desktop")
    for lib in ("tcl", "tk"):
        os.environ[lib.upper()+"_LIBRARY"] = str(base/"runtime"/"tcl"/(lib+"8.6"))
    runpy.run_path(str(base/"jdf_translator.py"),run_name="__main__")
except Exception:
    user32.MessageBoxW(None, traceback.format_exc(), "Oшибka zaпуska JDF Translator", 16)
