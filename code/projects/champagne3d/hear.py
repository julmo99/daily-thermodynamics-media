from faster_whisper import WhisperModel
import json, pickle
m=WhisperModel('small.en',device='cpu',compute_type='int8'); segs,_=m.transcribe(__import__('soundfile').read('v16.wav',dtype='float32')[0],word_timestamps=True,beam_size=5)
W=[(w.word.strip(),round(w.start,2),round(w.end,2)) for s in segs for w in s.words]; json.dump(W,open('heard.json','w')); print(' '.join(f'{w}[{a}]' for w,a,b in W))
P=pickle.load(open('out/plan.pkl','rb')); off=0
for (d,s),ws in zip(P['TIM'],P['WORDS']):
    print(round(off,2),[(w[0],round(off+w[2],2)) for l in ws for w in l]); off+=d
