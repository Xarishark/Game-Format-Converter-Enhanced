"""Temporary: finds what makes macOS redraw the hidden settings window for ever. Removed again once that is known."""
import faulthandler
import importlib.machinery
import importlib.util
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VARIANTS = ("windows", "windows-root-shown", "app", "app-no-bg", "app-bg-at-creation", "app-withdraw-last", "app-no-idletasks", "app-shown", "app-shown-no-bg")


def drains(root, seconds=0.6):
    """Whether Tk runs out of work, twice in a row looked at: 'ok' or 'BUSY', and how many events it took."""
    for _ in range(2):
        end, n = time.time() + seconds, 0
        while time.time() < end:
            if not root.tk.dooneevent(2):
                return f"ok {n}"
            n += 1
    return f"BUSY {n}"


def one(name):
    faulthandler.dump_traceback_later(60, exit=True)
    import tkinter as tk
    from tkinter import ttk
    out = []
    if name.startswith("windows"):
        def top(steps, **kw):
            root = tk.Tk()
            if name == "windows":
                root.withdraw()
            w = tk.Toplevel(root, **kw)
            for step in steps:
                if step == "hide":
                    w.withdraw()
                elif step == "show":
                    w.deiconify()
                    drains(root)
                elif step == "bg":
                    w.configure(bg="#101218")
                elif step == "title":
                    w.title("Settings")
                elif step == "transient":
                    w.transient(root)
                elif step == "minsize":
                    w.minsize(700, 440)
                elif step == "idle":
                    root.update_idletasks()
                elif step == "body":
                    ttk.Frame(w).pack(fill="both", expand=True)
                elif step == "canvas":
                    tk.Canvas(w, bg="#101218").pack()
                elif step == "canvas-bg":
                    c = tk.Canvas(w)
                    c.pack()
                    c.configure(bg="#222222")
                elif step == "theme":
                    ttk.Style().theme_use("clam")
                elif step == "events":
                    drains(root)
            out.append(f"{'+'.join(steps)}{' ' + str(kw) if kw else ''}: {drains(root)}")
            root.destroy()
        for steps in ("hide", "hide bg", "bg hide", "hide title", "hide transient", "hide minsize", "hide idle", "hide idle bg", "hide bg idle", "hide events bg", "hide body", "hide body bg",
                      "hide body bg idle", "hide canvas", "hide canvas idle", "hide canvas-bg", "hide canvas-bg idle", "hide theme body", "hide theme body idle", "hide transient minsize body bg idle",
                      "show", "show hide", "show hide bg", "show bg hide", "body show hide", "canvas show hide"):
            top(steps.split())
        top(["hide"], bg="#101218")
        top(["hide", "body", "idle"], bg="#101218")
        return print(f"[{name}] " + " | ".join(out), flush=True)
    spec = importlib.util.spec_from_loader("gfce", importlib.machinery.SourceFileLoader("gfce", str(ROOT / "CHD_Manager.pyw")))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    root = tk.Tk()
    if "shown" not in name:
        root.withdraw()
    configure = tk.Toplevel.configure
    if "no-bg" in name or name == "app-bg-at-creation":
        tk.Toplevel.configure = lambda self, *a, **k: None if set(k) == {"bg"} else configure(self, *a, **k)
    if name == "app-bg-at-creation":
        init = tk.Toplevel.__init__
        tk.Toplevel.__init__ = lambda self, master=None, cnf={}, **k: init(self, master, cnf, **{"bg": "#101218", **k})
    if name == "app-no-idletasks":
        tk.Misc.update_idletasks = lambda self: None
    if name == "app-withdraw-last":
        withdraw = tk.Wm.withdraw
        tk.Toplevel.withdraw = lambda self: None
    app = m.App(root, silent=True)
    if name == "app-withdraw-last":
        del tk.Toplevel.withdraw
        withdraw(app.settings_win)
    out.append(f"start: {drains(root)}")
    app.open_settings()
    out.append(f"settings open: {drains(root)}")
    app.settings_win.withdraw()
    out.append(f"settings closed: {drains(root)}")
    app.toggle_theme()
    out.append(f"theme changed: {drains(root)}")
    app.open_settings()
    app.toggle_theme()
    out.append(f"theme changed while open: {drains(root)}")
    app.settings_win.withdraw()
    out.append(f"closed again: {drains(root)}")
    app.show_console_setup()
    out.append(f"setup open: {drains(root)}")
    app.setup_win.destroy()
    out.append(f"setup closed: {drains(root)}")
    app.settings_win.destroy()
    out.append(f"without the settings window: {drains(root)}")
    print(f"[{name}] " + " | ".join(out), flush=True)


def main():
    def run(name):
        return subprocess.run([sys.executable, __file__, name], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=90).stdout
    with ThreadPoolExecutor(3) as pool:
        for out in pool.map(run, VARIANTS):
            print(out, flush=True)


if __name__ == "__main__":
    one(sys.argv[1]) if len(sys.argv) > 1 else main()
