"""Offline-first voices: Piper/VITS ONNX (sherpa-onnx), recorded WAV clips, Windows SAPI, optional Edge."""
import json, os, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
import soundfile as sf

USER = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Ultron"
APP = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).parent
CONFIG = USER / "config.json"
DEFAULTS = {"voice": "sapi:", "speed": 1.0, "output_device": "", "allow_cloud": False}
_models = {}

def load_config():
    try:
        return {**DEFAULTS, **json.loads(CONFIG.read_text("utf-8"))}
    except (OSError, ValueError):
        return dict(DEFAULTS)

def save_config(cfg):
    USER.mkdir(parents=True, exist_ok=True)
    tmp = CONFIG.with_suffix(".tmp")
    tmp.write_text(json.dumps(cfg, indent=2), "utf-8")
    tmp.replace(CONFIG)

def list_voices():
    found = {"sapi:": "Windows built-in (offline)", "cloud:": "Edge neural (needs internet)"}
    for root in (APP / "voices", USER / "voices"):
        for meta in root.glob("*/voice.json"):
            try:
                found[str(meta.parent)] = json.loads(meta.read_text("utf-8-sig"))["name"]
            except (OSError, ValueError, KeyError):
                continue
    return found

def _sapi(text, speed):
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "a.wav"
        ps = ("[Console]::InputEncoding=[Text.Encoding]::UTF8;Add-Type -AssemblyName System.Speech;"
              "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer;"
              f"$s.Rate={max(-10, min(10, round((speed - 1) * 10)))};"
              f"$s.SetOutputToWaveFile('{str(out).replace(chr(39), chr(39) * 2)}');"
              "$s.Speak([Console]::In.ReadToEnd());$s.Dispose()")
        subprocess.run(["powershell", "-NoProfile", "-Command", ps], input=text.encode("utf-8"),
                       check=True, timeout=60, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        return sf.read(out, dtype="float32")

def _pack(folder, text, speed):
    meta = json.loads((folder / "voice.json").read_text("utf-8-sig"))
    if meta["type"] == "clips":  # recorded phrases only; anything else falls back
        clips = {k.strip().lower(): v for k, v in meta["clips"].items()}
        return sf.read(folder / clips[text.strip().lower()], dtype="float32")
    import sherpa_onnx as so
    if folder not in _models:
        vits = so.OfflineTtsVitsModelConfig(
            model=str(folder / meta["model"]), tokens=str(folder / "tokens.txt"),
            data_dir=str(folder / "espeak-ng-data") if (folder / "espeak-ng-data").is_dir() else "",
            lexicon=str(folder / "lexicon.txt") if (folder / "lexicon.txt").is_file() else "")
        cfg = so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=vits))
        if not cfg.validate():  # a bad model can otherwise kill the process
            raise ValueError("Invalid voice pack: " + folder.name)
        _models[folder] = so.OfflineTts(cfg)
    a = _models[folder].generate(text, speed=speed)
    return np.asarray(a.samples, dtype="float32"), a.sample_rate

def speak(text, cfg, cloud=None):
    """Return (mono float32, rate, note). Falls back to SAPI instead of failing."""
    voice, note = cfg["voice"], ""
    try:
        if voice == "cloud:" and cfg["allow_cloud"] and cloud:
            a, sr = cloud(text)
        elif voice not in ("sapi:", "cloud:"):
            a, sr = _pack(Path(voice), text, cfg["speed"])
        else:
            if voice == "cloud:":
                note = "Cloud voice is switched off; used Windows voice."
            a, sr = _sapi(text, cfg["speed"])
    except Exception as exc:
        note = f"Selected voice unavailable ({type(exc).__name__}); used Windows voice."
        a, sr = _sapi(text, cfg["speed"])
    return (a.mean(axis=1) if a.ndim > 1 else a), sr, note

def synth(text, voice, cloud):
    """Drop-in for ultron_voice.synth."""
    a, sr, _ = speak(text, load_config(), lambda t: cloud(t, voice))
    return a, sr
