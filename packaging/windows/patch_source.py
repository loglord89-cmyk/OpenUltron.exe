"""Patches the COPY of the source in build/src. Fails loudly if upstream changed."""
from pathlib import Path
root = Path("build/src/ultron")

def sub(file, old, new):
    p = root / file
    s = p.read_text("utf-8")
    assert old in s, f"patch target missing in {file}: {old}"
    p.write_text(s.replace(old, new), "utf-8")

D = "ultron_desktop.py"
sub(D, 'str(ROOT / ".venv" / "Scripts" / "python.exe")', "sys.executable")
sub(D, 'HUD = f"http://localhost:{HUD_PORT}/ultron"\n    if (port',
    'if getattr(sys, "frozen", False):\n        HUD_PORT = port  # server hosts the built HUD\n    HUD = f"http://localhost:{HUD_PORT}/ultron"\n    if (port')
sub(D, "if not _is_hud(HUD_PORT):", 'if not getattr(sys, "frozen", False) and not _is_hud(HUD_PORT):')
sub("ultron_voice.py", "def synth(", "def _synth_cloud(")
with open(root / "ultron_voice.py", "a", encoding="utf-8") as f:
    f.write("\n\ndef synth(text, voice=None):\n    import voices\n    return voices.synth(text, voice, _synth_cloud)\n")
