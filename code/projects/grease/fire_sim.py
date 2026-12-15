"""Oil-droplet eruption + fireball (world units cm, s). Precomputes droplet/puff trajectories after the steam blast."""
import numpy as np
rng = np.random.default_rng(42)
N = 3200; DT = 0.002; T_END = 3.2
steps = int(T_END / DT)
# launch: steam bubble breaches the oil surface at ~0.05 s and keeps venting until ~0.22 s
tl = 0.05 + rng.gamma(1.6, 0.04, N); tl = np.clip(tl, 0.05, 0.32)
x0 = np.clip(rng.normal(-1.5, 4.5, N), -13, 13)
y0 = np.full(N, 5.6) + rng.uniform(0, 0.8, N)
spd = rng.uniform(450, 1300, N) * np.exp(-(tl - 0.05) / 0.12) + 150
ang = np.deg2rad(rng.normal(0, 20, N)) + np.deg2rad(x0 * 1.5)
vx0 = spd * np.sin(ang); vy0 = spd * np.cos(ang)
life = rng.uniform(1.5, 2.6, N); ign = rng.uniform(0.008, 0.03, N)
rmax = rng.uniform(9, 22, N)
x = x0.copy(); y = y0.copy(); vx = vx0.copy(); vy = vy0.copy()
REC = 0.004; rec_every = int(REC / DT)
nrec = steps // rec_every + 1
P = np.zeros((nrec, N, 4), np.float32)   # x, y, radius, intensity (0 before launch)
SM = np.zeros((nrec, N), np.float32)      # smoke weight
CEIL = 160.0
for k in range(steps + 1):
    tau = k * DT
    age = tau - tl; alive = age >= 0
    burning = age > ign
    # forces: gravity on liquid droplets, buoyancy + strong drag on burning puffs
    ax = np.where(burning, rng.normal(0, 900, N), 0.0); ay = np.where(burning, 380.0, -981.0)
    drag = np.where(burning, 1 / 0.12, 1 / 0.6)
    vx = np.where(alive, vx + (ax - vx * drag) * DT, vx)
    vy = np.where(alive, vy + (ay - vy * drag * np.where(burning, 1, 0.3)) * DT, vy)
    x = np.where(alive, x + vx * DT, x); y = np.where(alive, y + vy * DT, y)
    hit = y > CEIL - 4
    y = np.where(hit, CEIL - 4, y)
    vx = np.where(hit & alive, vx + np.sign(x + 1e-3) * 900 * DT * 6, vx); vy = np.where(hit, np.minimum(vy, 0), vy)
    if k % rec_every == 0:
        a = np.clip(age, 0, None)
        r = np.where(burning, 1.2 + (rmax) * (1 - np.exp(-np.clip(age - ign, 0, None) / 0.25)), 0.35)
        I = np.where(alive, np.where(burning, np.clip((age - ign) / 0.03, 0, 1) * np.exp(-np.clip(age - ign, 0, None) / life * 2.2), 0.3), 0)
        P[k // rec_every] = np.stack([x, y, r, I], 1)
        SM[k // rec_every] = np.where(alive & burning, np.clip((age - 0.5) / 0.6, 0, 1) * np.exp(-np.clip(age - 1.1, 0, None) / 1.5), 0)
np.savez_compressed('fire.npz', P=P, SM=SM, REC=REC)
print(P.shape, 'max height', P[:, :, 1].max())
