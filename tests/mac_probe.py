"""Temporary: finds which part of the window keeps Tk busy for ever on macOS. Removed again once that is known."""
import faulthandler
import importlib.machinery
import importlib.util
import os
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS = ("clam", "background", "size", "minsize", "icon", "font", "menu", "menu-coloured", "menu-cascade", "button", "button-arrow", "label", "progress", "progress-thin", "paned",
         "tree", "tree-tall", "text", "canvas", "notebook", "notebook-notabs", "combobox", "check", "scrollbar", "toplevel", "frame-placed", "ctrl-o", "option")
VARIANTS = ("destroy-forward", "destroy-backward", "destroy-forward-shown", "parts", "parts-shown", "parts-clam", "check_window", "check_settings", "check_setup_window", "sample")
LIMIT = {"sample": 45}


def drains(root, seconds=0.35):
    """Whether Tk runs out of work: -> (True or False, how many events it took)."""
    end, n = time.time() + seconds, 0
    while time.time() < end:
        if not root.tk.dooneevent(2):
            return True, n
        n += 1
    return False, n


def load(name, path):
    spec = importlib.util.spec_from_loader(name, importlib.machinery.SourceFileLoader(name, str(path)))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def part(tk, ttk, root, kind):
    w = None
    if kind == "clam":
        ttk.Style().theme_use("clam")
    elif kind == "background":
        root.configure(bg="#101218")
    elif kind == "size":
        root.geometry("1024x648")
    elif kind == "minsize":
        root.minsize(940, 580)
    elif kind == "icon":
        root._img = tk.PhotoImage(width=32, height=32)
        root.iconphoto(True, root._img)
    elif kind == "font":
        w = ttk.Label(root, text="Some text", font=("Segoe UI Semibold", 13))
    elif kind.startswith("menu"):
        m = tk.Menu(root, tearoff=0)
        m.add_command(label="Files…", accelerator="Ctrl+O")
        if kind == "menu-coloured":
            m.configure(bg="#222222", fg="#eeeeee", activebackground="#7c5cff", activeforeground="#ffffff", bd=0, relief="flat", selectcolor="#eeeeee")
        if kind == "menu-cascade":
            m.add_cascade(label="More", menu=tk.Menu(m, tearoff=0))
    elif kind.startswith("button"):
        w = ttk.Button(root, text="Add  ▾" if kind == "button-arrow" else "Add")
    elif kind == "label":
        w = ttk.Label(root, text="Some text")
    elif kind.startswith("progress"):
        if kind == "progress-thin":
            ttk.Style().configure("A.Horizontal.TProgressbar", thickness=6, arrowsize=6, borderwidth=0)
        w = ttk.Progressbar(root, maximum=100, style="A.Horizontal.TProgressbar" if kind == "progress-thin" else "Horizontal.TProgressbar")
    elif kind == "paned":
        w = ttk.PanedWindow(root, orient="vertical")
        w.add(ttk.Frame(w), weight=1)
    elif kind.startswith("tree"):
        if kind == "tree-tall":
            ttk.Style().configure("Treeview", rowheight=46)
        w = ttk.Treeview(root, columns=("a", "b"), show="headings")
    elif kind == "text":
        w = tk.Text(root, height=9)
    elif kind == "canvas":
        w = tk.Canvas(root, highlightthickness=0, bd=0)
    elif kind.startswith("notebook"):
        if kind == "notebook-notabs":
            ttk.Style().layout("P.TNotebook.Tab", [])
        w = ttk.Notebook(root, style="P.TNotebook" if kind == "notebook-notabs" else "TNotebook")
        w.add(ttk.Frame(w), text="One")
        w.add(ttk.Frame(w), text="Two")
    elif kind == "combobox":
        w = ttk.Combobox(root, values=("a", "b"), state="readonly")
    elif kind == "check":
        w = ttk.Checkbutton(root, text="x")
    elif kind == "scrollbar":
        w = ttk.Scrollbar(root)
    elif kind == "toplevel":
        t = tk.Toplevel(root)
        t.withdraw()
        t.transient(root)
        ttk.Label(t, text="x").pack()
    elif kind == "frame-placed":
        w = ttk.Frame(root)
        w.place(relx=0, rely=0, relwidth=1, relheight=1)
        return
    elif kind == "ctrl-o":
        root.bind("<Control-o>", lambda e: None)
    elif kind == "option":
        root.option_add("*TCombobox*Listbox.background", "#111111")
    if w is not None:
        w.pack()


def one(name):
    limit = LIMIT.get(name, 50)
    faulthandler.dump_traceback_later(limit, exit=True)
    import tkinter as tk
    from tkinter import ttk

    def say(text):
        print(f"[{name}] {text}", flush=True)
    if name.startswith("parts"):
        out = []
        for kind in PARTS:
            root = tk.Tk()
            if name != "parts-shown":
                root.withdraw()
            if name == "parts-clam":
                ttk.Style().theme_use("clam")
            part(tk, ttk, root, kind)
            ok, n = drains(root, 0.6)
            if not ok:
                ok, n = drains(root, 0.8)
            out.append(f"{kind}: {'ok' if ok else 'BUSY'} {n}")
            root.destroy()
        return say(" | ".join(out))
    m = load("gfce", ROOT / "CHD_Manager.pyw")
    if name.startswith("check_"):
        def update(self):
            end = time.time() + 0.1
            while time.time() < end and self.tk.dooneevent(2):
                pass
        tk.Misc.update = update
        t0 = time.time()
        with tempfile.TemporaryDirectory(prefix="gfce-probe-") as t:
            getattr(load("smoke", ROOT / "tests" / "ci_smoke.py"), name)(m, Path(t))
        return say(f"passes with a limited update(), {time.time() - t0:.1f} s")
    root = tk.Tk()
    if not name.endswith("shown"):
        root.withdraw()
    app = m.App(root, silent=True)
    if name == "sample":
        def spin():
            out = subprocess.run(["sample", str(os.getpid()), "1", "-file", "/dev/stdout"], capture_output=True, text=True)
            lines = (out.stdout or out.stderr).split("Total number in stack")[0].splitlines()
            say("\n[sample] ".join(x[:170] for x in lines if "python" not in x.lower())[:24000])
            os._exit(0)
        threading.Thread(target=spin, daemon=True).start()
        while True:
            root.tk.dooneevent(2)
    say(f"whole window: {drains(root, 1)}")
    app.pump = app.fit_toolbar = app.autofit_columns = app.layout_main = lambda *a: None

    def walk(w):                                        # the innermost first
        for c in w.winfo_children():
            yield from walk(c)
        yield w
    todo = [w for w in walk(root) if w is not root]
    if name == "destroy-backward":
        todo.reverse()
    was, total = False, len(todo)
    for i, w in enumerate(todo):
        if not w.winfo_exists():
            continue
        what = f"{w} ({w.winfo_class()})"
        try:
            w.destroy()
        except tk.TclError:
            continue
        now, n = drains(root, 0.25)
        if now != was:
            now, n = drains(root, 0.6)                 # (a slow moment is not a loop)
        if now != was:
            say(f"after {i + 1} of {total}, {what}: {'runs out of work' if now else 'busy again'} ({n})")
            was = now
    say(f"at the end: {drains(root, 0.5)}; menus and children left: {root.winfo_children()}")


def main():
    def run(name):
        p = subprocess.run([sys.executable, __file__, name], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=90)
        return p.stdout
    with ThreadPoolExecutor(3) as pool:
        for out in pool.map(run, VARIANTS):
            print(out, flush=True)
    raise SystemExit("the probe is done")


if __name__ == "__main__":
    one(sys.argv[1]) if len(sys.argv) > 1 else main()
