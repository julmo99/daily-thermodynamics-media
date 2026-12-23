import sys as _s; _s.path.insert(0, '/home/claude'); import tts_cb as _T; from tts_cb import tts
_T.REF, _T.EXAG, _T.CFG, _T.SPEED = '/home/claude/voicemale/ref_am_michael.wav', 0.6, 0.5, 1.2
SCENE_EXTRA = {'f_hook': 0.15, 'f_press': 0.1, 'f_pop': 0.35, 'f_jet': 0.3, 'f_ice': 0.35, 'f_eye': 0.6, 'f_chill': 0.35, 'f_safe': 1.2}
def _stub(t, dur): return None
f_hook = f_press = f_pop = f_jet = f_ice = f_eye = f_chill = f_safe = None
