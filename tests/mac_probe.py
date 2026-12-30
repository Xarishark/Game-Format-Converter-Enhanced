"""Temporary: finds what keeps Tk busy for ever in the window's first update() on macOS. Removed again once that is known."""
import collections
import faulthandler
import importlib.machinery
import importlib.util
import os
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RELEASED = "https://raw.githubusercontent.com/Xarishark/Game-Format-Converter-Enhanced/v2.1.2.1/CHD_Manager.pyw"
VARIANTS = ("bare", "bare-transient", "app", "app-shown", "app-late-withdraw", "released", "released-shown", "no-tree-configure", "no-when-needed", "no-page-configure",
            "no-icon", "no-transient", "no-minsize", "no-fit-toolbar", "no-pump", "kinds", "kinds-shown", "sample")
LIMIT = 10


def one(name, program):
    faulthandler.dump_traceback_later(LIMIT + 4, exit=True)
    import tkinter as tk
    from tkinter import ttk
    calls, sizes, plain = collections.Counter(), collections.deque(maxlen=14), tk.CallWrapper.__call__

    def counted(self, *args):
        code = getattr(self.func, "__code__", None)
        calls[f"{getattr(self.func, '__qualname__', self.func)}:{code.co_firstlineno if code else ''}"] += 1
        return plain(self, *args)
    tk.CallWrapper.__call__ = counted
    sub = tk.Misc._substitute

    def seen(self, *args):
        e = sub(self, *args)
        ev = e[0] if isinstance(e, tuple) and e else None
        if getattr(ev, "type", None) == tk.EventType.Configure:
            calls[f"Configure {ev.widget}"] += 1
            sizes.append(f"{ev.widget} {ev.width}x{ev.height}+{ev.x}+{ev.y}")
        return e
    tk.Misc._substitute = seen
    state = {"at": "start"}

    def report(end):
        print(f"[{name}] {end} | at: {state['at']} | calls: {calls.most_common(12)} | last sizes: {list(sizes)}", flush=True)

    def watch():
        time.sleep(LIMIT)
        report("STUCK")
        os._exit(1)
    threading.Thread(target=watch, daemon=True).start()
    root = tk.Tk()
    if name.startswith("bare"):
        print(f"[bare] Tk {root.tk.call('info', 'patchlevel')}, {root.tk.call('tk', 'windowingsystem')}, "
              f"{root.winfo_screenwidth()}x{root.winfo_screenheight()}, {root.winfo_fpixels('1i')} per inch", flush=True)
        root.withdraw()
        if name == "bare-transient":
            w = tk.Toplevel(root)
            w.withdraw()
            w.transient(root)
    else:
        spec = importlib.util.spec_from_loader("gfce", importlib.machinery.SourceFileLoader("gfce", program))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        if name == "no-when-needed":
            m.when_needed = lambda sb, **where: (sb.grid(**where), sb.set)[1]
        if name == "no-icon":
            m.App.make_icon = lambda self: None
        if name == "no-transient":
            tk.Wm.transient = tk.Wm.wm_transient = lambda self, master=None: None
        if name == "no-minsize":
            tk.Wm.minsize = tk.Wm.wm_minsize = lambda self, *a: None
        if name == "no-fit-toolbar":
            m.App.fit_toolbar = lambda self: None
        if name == "no-pump":
            m.App.pump = lambda self: None
        if not name.endswith(("shown", "late-withdraw")):
            root.withdraw()
        state["at"] = "App()"
        app = m.App(root, silent=True)
        if name == "no-tree-configure":
            app.tree.unbind("<Configure>")
        if name == "no-page-configure":
            for cv in app._scroll_canvases:
                cv.unbind("<Configure>")
                for f in cv.winfo_children():
                    f.unbind("<Configure>")
        if name == "app-late-withdraw":
            root.withdraw()
    if name.startswith("kinds"):
        n = collections.Counter()
        for kind, flag in (("idle", 32), ("timer", 16), ("window", 4), ("file", 8), ("all", 0)) * 2:
            state["at"] = kind
            end = time.time() + 0.8
            while time.time() < end and root.tk.dooneevent(flag | 2):
                n[kind] += 1
            n[kind + " ran out"] += time.time() < end
        state["at"] = str(dict(n))
        report("counted")
        os._exit(0)
    if name == "sample":
        def look():
            time.sleep(4)
            out = subprocess.run(["sample", str(os.getpid()), "2", "-mayDie"], capture_output=True, text=True).stdout
            text = out.split("Total number in stack")[0].splitlines()
            print("[sample] " + "\n[sample] ".join(x[:210] for x in text if "Py" not in x)[:14000], flush=True)
        threading.Thread(target=look, daemon=True).start()
    for step in range(1, 4):
        state["at"] = f"update {step}"
        t = time.time()
        root.update()
        state["at"] = f"update {step} returned after {time.time() - t:.2f} s"
        time.sleep(0.15)
    report("fine")
    os._exit(0)


def main():
    with tempfile.TemporaryDirectory(prefix="gfce-probe-") as t:
        old = Path(t) / "old.pyw"
        urllib.request.urlretrieve(RELEASED, old)

        def run(name):
            p = subprocess.run([sys.executable, __file__, name, str(old if name.startswith("released") else ROOT / "CHD_Manager.pyw")],
                               stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace", timeout=60)
            return p.stdout
        with ThreadPoolExecutor(3) as pool:
            for out in pool.map(run, VARIANTS):
                print(out, flush=True)
    raise SystemExit("the probe is done")


if __name__ == "__main__":
    one(*sys.argv[1:]) if len(sys.argv) > 1 else main()
