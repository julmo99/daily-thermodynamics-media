import sys as _s; _s.path.insert(0, '/home/claude'); import tts_cb as _T; from tts_cb import tts
_T.REF, _T.EXAG, _T.CFG, _T.SPEED = '/home/claude/voicemale/ref_am_michael.wav', 0.6, 0.5, 1.2
SCENE_EXTRA = {'f_hook': 0.35, 'f_kra': 0.45, 'f_db': 0.3, 'f_far': 0.35, 'f_globe': 0.35, 'f_limit': 0.3, 'f_shock': 0.5, 'f_end': 1.2}
def _stub(t, dur): return None
f_hook = f_kra = f_db = f_far = f_globe = f_limit = f_shock = f_end = None
