import queue, threading, tkinter as tk
from tkinter import messagebox, ttk
import numpy as np
import voices

def play(a, sr, device):
    import sounddevice as sd
    outs = {d["name"]: i for i, d in enumerate(sd.query_devices()) if d["max_output_channels"] > 0}
    if not outs:
        raise RuntimeError("No speaker or headphones found. Connect one and try again.")
    idx = outs.get(device)
    rate = int(sd.query_devices(idx, "output")["default_samplerate"])
    if rate != sr:
        n = int(len(a) * rate / sr)
        a = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype("float32")
    sd.play(a, rate, device=idx)
    sd.wait()

def main():
    cfg, names = voices.load_config(), voices.list_voices()
    root = tk.Tk()
    root.title("Ultron Voice Settings")
    root.resizable(False, False)
    f = ttk.Frame(root, padding=16)
    f.pack()
    try:
        import sounddevice as sd
        devices = sorted({d["name"] for d in sd.query_devices() if d["max_output_channels"] > 0})
    except Exception:
        devices = []
    voice = tk.StringVar(value=names.get(cfg["voice"], names["sapi:"]))
    device = tk.StringVar(value=cfg["output_device"] or "System default")
    speed = tk.DoubleVar(value=cfg["speed"])
    cloud = tk.BooleanVar(value=cfg["allow_cloud"])
    status = tk.StringVar()
    labels = {v: k for k, v in names.items()}
    for text, widget in (("Voice", ttk.Combobox(f, textvariable=voice, values=list(labels), state="readonly", width=44)),
                         ("Test output", ttk.Combobox(f, textvariable=device, values=["System default"] + devices, state="readonly", width=44)),
                         ("Speed", ttk.Scale(f, from_=0.6, to=1.6, variable=speed, length=300))):
        ttk.Label(f, text=text).pack(anchor="w")
        widget.pack(anchor="w", pady=(0, 8))
    ttk.Checkbutton(f, text="Allow cloud voice (sends spoken text to Microsoft)", variable=cloud).pack(anchor="w")
    ttk.Label(f, textvariable=status, wraplength=340).pack(anchor="w", pady=8)

    def current():
        return {"voice": labels.get(voice.get(), "sapi:"), "speed": round(speed.get(), 2), "allow_cloud": cloud.get(),
                "output_device": "" if device.get() == "System default" else device.get()}

    done = queue.Queue()
    def test():
        c = current()
        button.state(["disabled"])
        status.set("Speaking…")
        def work():
            try:
                def edge(t):
                    from ultron import ultron_voice
                    return ultron_voice._synth_cloud(t)
                a, sr, note = voices.speak("Hello. This is your selected voice.", c, edge)
                play(a, sr, c["output_device"])
                done.put((True, note or ("Cloud voice OK." if c["voice"] == "cloud:" else "Offline voice OK.")))
            except Exception as exc:
                done.put((False, str(exc)))
        threading.Thread(target=work, daemon=True).start()

    def poll():  # Tk may only be touched from the main thread
        if not done.empty():
            ok, msg = done.get()
            button.state(["!disabled"])
            status.set(msg if ok else "Test failed.")
            if not ok:
                messagebox.showerror("Audio problem", msg)
        root.after(100, poll)

    def save():
        try:
            voices.save_config(current())
            status.set("Saved. Used from the next reply.")
        except OSError as exc:
            messagebox.showerror("Could not save", str(exc))

    button = ttk.Button(f, text="Test voice", command=test)
    button.pack(side="left")
    ttk.Button(f, text="Save", command=save).pack(side="left", padx=8)
    poll()
    root.mainloop()
