import soundfile
from faster_whisper import WhisperModel
m=WhisperModel('small.en',device='cpu',compute_type='int8'); s,_=m.transcribe(soundfile.read('out/chk.wav',dtype='float32')[0],beam_size=5)
for x in s: print(round(x.start,1),x.text)
