# Production code @daily.thermodynamics

Build a video: `cat fw/part_a.py <project>/scenes.py fw/part_b.py <project>/sfx.py fw/part_c.py > X.py`
- `python3 X.py plan` – TTS (Chatterbox, voice ref = Kokoro am_michael clip), word timing, voice.wav, bed.wav
- `python3 X.py test i:t ...` – stills, `python3 X.py mix` – rebuild sfx/music bed, `python3 X.py <i>` – render scene i
- mix: concat scenes, loudnorm voice -15 LUFS + bed, see project notes.

Setup: `pip install torch==2.6.0 torchaudio==2.6.0 --index-url https://download.pytorch.org/whl/cpu; pip install chatterbox-tts kokoro-onnx soundfile`,
Kokoro model files from github.com/thewh1teagle/kokoro-onnx releases (model-files-v1.0), then make `voicemale/ref_am_michael.wav` with voice am_michael.
No API keys in this repo.
