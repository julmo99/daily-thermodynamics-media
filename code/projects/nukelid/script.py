import sys as _s; _s.path.insert(0, '/home/claude'); import tts_cb as _T; from tts_cb import tts
_T.REF, _T.EXAG, _T.CFG, _T.SPEED = '/home/claude/voicemale/ref_am_michael.wav', 0.6, 0.5, 1.2
SCENE_EXTRA = {'f_hook': 0.2, 'f_dive': 0.35, 'f_cam': 0.5, 'f_blast': 0.15, 'f_gone': 0.35, 'f_speed': 0.3, 'f_heat': 0.3, 'f_star': 0.5, 'f_end': 1.3}
def _stub(t, dur): return None
f_hook = f_dive = f_cam = f_blast = f_gone = f_speed = f_heat = f_star = f_end = None
