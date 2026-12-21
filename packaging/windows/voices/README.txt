One folder per voice, here or in %LOCALAPPDATA%\Ultron\voices. Reopen Voice Settings after adding one.
Piper/VITS (sherpa-onnx "vits-piper-..." download): model .onnx, tokens.txt, espeak-ng-data, plus voice.json:
  {"name": "Bahman", "type": "piper", "model": "model.onnx"}
A raw Piper .onnx without tokens.txt will not load; use the sherpa-onnx release of it.
Recorded WAVs (fixed phrases only, no voice cloning):
  {"name": "Farhad", "type": "clips", "clips": {"Hello. This is your selected voice.": "hello.wav"}}
Only share voices you have the right to share.
