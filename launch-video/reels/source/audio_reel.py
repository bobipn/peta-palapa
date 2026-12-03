"""Synthesized music + sound design for the C-Ring reels (no samples).  python3 audio_reel.py 1|2"""
import sys, wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

REEL = sys.argv[1] if len(sys.argv) > 1 else '1'
SR = 48000
DUR = 35.0 if REEL == '1' else 32.0
N = int(SR * DUR)
rng = np.random.default_rng(7 + int(REEL))
BUS = {k: np.zeros((N, 2)) for k in ('music', 'fx', 'dry')}
def tt(d): return np.arange(int(d * SR)) / SR
def lp(x, f, o=2): return sosfilt(butter(o, f, btype='low', fs=SR, output='sos'), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, btype='high', fs=SR, output='sos'), x, axis=0)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], btype='band', fs=SR, output='sos'), x, axis=0)
def noise(d): return rng.standard_normal(int(d * SR))
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def add(bus, t, sig, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    if i < 0: sig = sig[-i:]; i = 0
    n = min(len(sig), N - i); l = np.cos((pan + 1) * np.pi / 4) * 1.414; r = np.sin((pan + 1) * np.pi / 4) * 1.414
    if sig.ndim == 1: BUS[bus][i:i+n, 0] += sig[:n] * g * l; BUS[bus][i:i+n, 1] += sig[:n] * g * r
    else: BUS[bus][i:i+n] += sig[:n] * g
def env(d, a, r): t = tt(d); return np.minimum(1, t / max(a, 1e-3)) * np.clip((d - t) / max(r, 1e-3), 0, 1)
def pad(notes, d, a=1.2, r=1.6, bright=2200):
    t = tt(d); out = np.zeros((len(t), 2))
    for m in notes:
        f = mtof(m)
        for k, det in enumerate((-0.005, 0.0, 0.004, 0.008)):
            ph = rng.random() * 6.28; s = np.zeros_like(t)
            for h in range(1, 6): s += np.sin(2 * np.pi * f * h * (1 + det) * t + ph * h) / h ** 1.25
            out[:, k % 2] += s
    return lp(out, bright) * env(d, a, r)[:, None] / (len(notes) * 3.2)
def pluck(f, d=.6, g=1.0):
    t = tt(d); s = np.sin(2*np.pi*f*t) + .35*np.sin(2*np.pi*2*f*t)*np.exp(-t*9) + .12*np.sin(2*np.pi*3*f*t)*np.exp(-t*14)
    return s * np.exp(-t * 6) * np.minimum(1, t * 900) * .32 * g
def bell(f, d=1.6, g=1.0):
    t = tt(d); s = np.sin(2*np.pi*f*t) + .45*np.sin(2*np.pi*f*2.01*t)*np.exp(-t*3) + .2*np.sin(2*np.pi*f*3.98*t)*np.exp(-t*6)
    return s * np.exp(-t * 2.6) * np.minimum(1, t * 600) * g * .33
def kick(g=1.0):
    t = tt(.5); f = 44 + 90 * np.exp(-t * 26); s = np.sin(2*np.pi*np.cumsum(f)/SR) * np.exp(-t * 7); s[:160] += np.linspace(1, 0, 160) * .4 * rng.standard_normal(160); return np.tanh(s * 1.5) * g
def snap(g=1.0):
    d = .16; return bp(noise(d), 1500, 6000) * np.exp(-tt(d) * 30) * .45 * g
def hat(g=1.0):
    d = .05; return hp(noise(d), 8000) * np.exp(-tt(d) * 80) * .3 * g
def bass(f, d):
    t = tt(d); s = np.sin(2*np.pi*f*t) + .3*np.sin(2*np.pi*2*f*t); return s * np.exp(-t * 3.5) * np.minimum(1, t * 300) * .5
def air(d=.6, lo=600, hi=7000):
    t = tt(d); return bp(noise(d), lo, hi) * np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2 * .35
def zipline(d, f0=420, f1=980, g=1.0):
    """route drawing: a soft rising tone with a shimmer, follows the ease of the draw"""
    t = tt(d); u = t / d; e = np.where(u < .5, 2 * u * u, 1 - (-2 * u + 2) ** 2 / 2)
    f = f0 * (f1 / f0) ** e; ph = 2 * np.pi * np.cumsum(f) / SR
    s = (np.sin(ph) * .5 + np.sin(2 * ph) * .15) * (.35 + .65 * np.sin(np.pi * u) ** .6)
    s += bp(noise(d), 2500, 9000) * .08 * np.sin(np.pi * u)
    return s * env(d, .08, .25) * .5 * g
def drop(g=1.0):
    """pin drop: short falling whistle, a thud and a small bounce"""
    d1 = .28; t = tt(d1); f = 1600 * (1 - .75 * (t / d1)); w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2) * .16
    out = np.zeros(int(.9 * SR)); out[:len(w)] += w
    th = (np.sin(2 * np.pi * np.cumsum(90 + 120 * np.exp(-tt(.3) * 30)) / SR) * np.exp(-tt(.3) * 14)) * .9
    i = int(.28 * SR); out[i:i+len(th)] += th[:len(out)-i]
    b = th * .3; j = int(.5 * SR); out[j:j+len(b)] += b[:len(out)-j]
    return out * g
def pop(f0=600, f1=1300, g=1.0):
    t = tt(.09); f = f0 + (f1 - f0) * (t / .09) ** .5; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 40) * g
def check(i, t0):
    add('fx', t0, bell(mtof(76 + i * 3), 1.2), .4, -.2 + i * .15); add('dry', t0, pop(900, 1600, .6), .25)
def success(t0, g=1.0):
    for i, m in enumerate((79, 83, 86, 91)): add('fx', t0 + i * .06, bell(mtof(m), 1.8, g), .3, -.3 + i * .2)

# ---------- music: bright, calm groove (A major-ish: F#m - D - A - E), 100 bpm ----------
BPM = 100; BEAT = 60 / BPM
CH = [[54, 61, 66, 69, 73], [50, 57, 62, 66, 69], [57, 61, 64, 69, 73], [52, 59, 64, 68, 71]]
ROOT = [42, 38, 45, 40]
END_MUSIC = DUR - 3.6          # the APJII slate gets a sustained chord
bar = 4 * BEAT
t = 0.0; i = 0
while t < END_MUSIC:
    c = i % 4
    add('music', t, pad(CH[c], bar + .6, a=.8 if t else 1.6, r=1.0), .75)
    t += bar; i += 1
step = BEAT / 2; t = 0.0; k = 0
while t < END_MUSIC - .2:
    c = int(t // bar) % 4; notes = [n + 12 for n in CH[c][1:]]
    if t > 1.0: add('music', t, pluck(mtof(notes[k % 4]), .5), .3, .4 if k % 2 else -.4)
    t += step; k += 1
t = 4 * BEAT; b = 0
while t < END_MUSIC - .4:
    add('dry', t, kick(), .55 if b % 2 == 0 else .35)
    if b % 2 == 1: add('dry', t, snap(), .3, .05)
    add('dry', t + BEAT / 2, hat(), .35, .3)
    c = int(t // bar) % 4; add('music', t, bass(mtof(ROOT[c]), BEAT * .9), .45)
    t += BEAT; b += 1
# closing chord under the APJII slate
add('music', END_MUSIC - .2, pad([57, 61, 64, 69, 73, 76], 4.0, a=.6, r=2.4, bright=3000), .9)
add('music', END_MUSIC - .2, bass(mtof(45), 3.5), .35)
add('fx', END_MUSIC - .4, air(1.2, 500, 6000), .35)
for j, m in enumerate((81, 85, 88)): add('fx', END_MUSIC + .5 + j * .12, bell(mtof(m), 2.6), .28, -.3 + j * .3)

# ---------- sound design ----------
add('fx', .25, pop(500, 1100), .35); add('fx', .3, bell(mtof(88), 1.4, .7), .2)
if REEL == '1':
    add('fx', .9, pop(700, 1300, .7), .25)
    add('fx', 4.2, zipline(5.4, 380, 900), .55, -.1); add('dry', 9.55, drop(), .55); add('fx', 10.0, pop(800, 1500), .3); add('fx', 10.05, bell(mtof(83), 1.2), .25)
    add('fx', 11.6, air(.8, 500, 6000), .3); add('fx', 12.4, zipline(6.0, 330, 1050), .55, .1); add('dry', 18.35, drop(), .55); add('fx', 18.8, pop(800, 1500), .3); add('fx', 18.85, bell(mtof(86), 1.2), .25)
    add('fx', 20.6, air(1.4, 300, 4000), .35); add('fx', 21.0, pop(500, 1000), .3)
    for j, tc in enumerate((21.8, 23.2, 24.6, 26.0)): check(j, tc)
    success(26.05, 1.0); add('fx', 28.3, air(.7, 600, 7000), .3); add('fx', 28.5, bell(mtof(81), 1.4), .3)
else:
    add('fx', .9, pop(700, 1300, .7), .25)
    add('fx', 4.0, zipline(3.2, 400, 820), .55, .3); add('fx', 7.4, zipline(2.6, 300, 600), .5, -.1); add('fx', 7.4, air(2.6, 300, 2500), .2)
    add('dry', 9.9, drop(), .5); add('fx', 10.35, pop(800, 1500), .3); add('fx', 10.4, bell(mtof(83), 1.2), .25)
    add('fx', 11.8, air(.8, 500, 6000), .3); add('fx', 12.4, zipline(3.6, 360, 900), .55, -.2)
    add('fx', 13.3, pop(900, 1600), .3, .3); add('fx', 14.1, pop(700, 1300), .3, -.3); add('dry', 15.85, drop(), .5); add('fx', 16.3, pop(800, 1500), .3); add('fx', 16.35, bell(mtof(86), 1.2), .25)
    add('fx', 19.4, air(1.2, 300, 4000), .35); add('fx', 19.6, pop(500, 1000), .3)
    for j, tc in enumerate((20.4, 21.6, 22.8, 24.0)): check(j, tc)
    success(24.05, 1.0); add('fx', 25.7, air(.7, 600, 7000), .3); add('fx', 25.9, bell(mtof(81), 1.4), .3)

# ---------- mix ----------
def ir(d, decay, seed):
    r = np.random.default_rng(seed); t = tt(d); L = r.standard_normal(len(t)) * np.exp(-t * decay); R = r.standard_normal(len(t)) * np.exp(-t * decay); return lp(np.stack([L, R], 1), 7000)
def verb(x, d, decay, mix, seed):
    h = ir(d, decay, seed); h /= np.sqrt(np.sum(h ** 2, 0, keepdims=True)); w = np.stack([fftconvolve(x[:, c], h[:, c])[:N] for c in range(2)], 1); return x * (1 - mix) + w * mix
mix = verb(BUS['music'], 2.2, 2.2, .28, 1) + verb(BUS['fx'], 1.6, 3.0, .3, 2) + BUS['dry']
mix = hp(mix, 30)
fade = np.ones(N); nf = int(1.2 * SR); fade[-nf:] = np.linspace(1, 0, nf) ** 2; fin = np.ones(N); ni = int(.05 * SR); fin[:ni] = np.linspace(0, 1, ni)
mix *= (fade * fin)[:, None]; mix = np.tanh(mix * 1.1) / np.tanh(1.1); mix /= np.max(np.abs(mix)) / 0.9
pcm = (mix * 32767).astype(np.int16)
with wave.open(f'audio_reel{REEL}.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok', REEL, pcm.shape, float(np.sqrt(np.mean(mix ** 2))))
