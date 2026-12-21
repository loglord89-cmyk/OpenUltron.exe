import os, runpy, sys
from pathlib import Path

def resource_path(rel):
    return Path(getattr(sys, "_MEIPASS", Path(__file__).parent)) / rel

def main():
    log_dir = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Ultron"
    log_dir.mkdir(parents=True, exist_ok=True)
    if sys.stdout is None or sys.stderr is None:  # windowed exe has no console
        sys.stdout = sys.stderr = open(log_dir / "launcher.log", "a", encoding="utf-8", buffering=1)
    if resource_path("hf").is_dir():
        os.environ.setdefault("HF_HOME", str(resource_path("hf")))
    args = sys.argv[1:]
    if args[:1] == ["--settings"]:
        import settings_gui
        return settings_gui.main()
    if args[:1] == ["--selftest"]:
        import ctranslate2, onnxruntime, sherpa_onnx, sounddevice, ultron.ultron_desktop, ultron.server.app  # noqa
        assert resource_path("ultron/server/static/index.html").is_file(), "frontend missing"
        return
    # The app restarts itself as "<exe> -m module ...", so emulate python -m.
    module = "ultron.ultron_desktop"
    if args[:1] == ["-m"]:
        module, args = args[1], args[2:]
    elif "--open" not in args:
        args.append("--open")
    sys.argv = [module, *args]
    runpy.run_module(module, run_name="__main__", alter_sys=False)

if __name__ == "__main__":
    main()
