"""Audio 3 detik untuk animasi logo C-Ring, disintesis dari nol (tanpa sampel berlisensi).

- 0,35 dtk  : roket menyala (dentum rendah + derak)
- 0,4-1,7   : roket melesat; desis naik nadanya dan bergeser kiri -> kanan mengikuti orbit
- 1,42 dtk  : bel "cring" (dua ketukan rapat) saat orbit tuntas, gemanya habis di 3,0 dtk

Pemakaian: python3 tools/brand/anim_audio.py out.wav
"""
import sys
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt
from scipy.io import wavfile

SR, DUR = 48000, 3.0
N = int(SR * DUR)
t = np.arange(N) / SR
rng = np.random.default_rng(7)


def env(t0, t_peak, t1, shape=2.0):
    """Amplop naik-turun halus antara t0 dan t1 dengan puncak di t_peak."""
    e = np.zeros(N)
    up = (t >= t0) & (t < t_peak)
    dn = (t >= t_peak) & (t < t1)
    e[up] = ((t[up] - t0) / (t_peak - t0)) ** shape
    e[dn] = (1 - (t[dn] - t_peak) / (t1 - t_peak)) ** shape
    return e


def sweep_bandpass(x, f_start, f_end, t0, t1, q=1.6, block=256):
    """Band-pass yang frekuensi tengahnya bergeser (diproses per blok pendek)."""
    y = np.zeros_like(x)
    zi = None
    for s in range(0, N, block):
        tc = min(max((s / SR - t0) / (t1 - t0), 0), 1)
        fc = f_start * (f_end / f_start) ** (tc ** 1.4)
        lo, hi = fc / (1 + 1 / q), min(fc * (1 + 1 / q), SR / 2 - 200)
        sos = butter(2, [lo, hi], btype='band', fs=SR, output='sos')
        if zi is None or zi.shape[0] != sos.shape[0]:
            zi = np.zeros((sos.shape[0], 2))
        y[s:s + block], zi = sosfilt(sos, x[s:s + block], zi=zi)
    return y


# ---------- roket
white = rng.standard_normal(N)
brown = np.cumsum(rng.standard_normal(N)); brown -= np.convolve(brown, np.ones(4001) / 4001, 'same')
rumble = sosfiltfilt(butter(4, 140, 'low', fs=SR, output='sos'), brown)
rumble /= np.abs(rumble).max()
whoosh = sweep_bandpass(white, 260, 3600, 0.4, 1.55)
whoosh /= np.abs(whoosh).max()
hiss = sosfiltfilt(butter(2, 5000, 'high', fs=SR, output='sos'), white); hiss /= np.abs(hiss).max()
crackle = (rng.random(N) < 0.004) * rng.standard_normal(N)
crackle = sosfiltfilt(butter(2, [900, 6000], 'band', fs=SR, output='sos'), crackle); crackle /= np.abs(crackle).max() + 1e-9

ign = env(0.33, 0.37, 0.75, 1.5)
thump = np.sin(2 * np.pi * (55 * (t - 0.33) - 40 * (t - 0.33) ** 2)) * env(0.33, 0.35, 0.7, 2.5)
rocket = (0.75 * rumble * env(0.35, 0.9, 1.75, 1.6)
          + 1.30 * whoosh * env(0.40, 1.05, 1.70, 1.8)
          + 0.05 * hiss * env(0.55, 1.1, 1.55, 2.0)
          + 0.22 * crackle * (ign + 0.5 * env(0.4, 0.9, 1.4))
          + 0.35 * thump)
rocket = sosfiltfilt(butter(2, 9000, 'low', fs=SR, output='sos'), rocket)   # hangat, tidak menusuk
# geser kiri -> kanan (panning daya konstan) mengikuti orbit
pan = np.clip((t - 0.45) / 1.1, 0, 1)
gl, gr = np.cos(pan * np.pi / 2), np.sin(pan * np.pi / 2)
rocket_l, rocket_r = rocket * (0.35 + 0.65 * gl), rocket * (0.35 + 0.65 * gr)


# ---------- bel "cring"
def bell(t_hit, f0, amp):
    """Bel logam: parsial inharmonis, tiap parsial meluruh dengan laju berbeda."""
    partials = [(1.00, 1.0, 1.6), (2.00, 0.55, 1.1), (2.76, 0.40, 0.75), (3.02, 0.22, 0.6),
                (4.07, 0.25, 0.45), (5.40, 0.12, 0.3), (6.80, 0.08, 0.22)]
    tt = t - t_hit
    on = tt >= 0
    out = np.zeros(N)
    for ratio, a, tau in partials:
        f = f0 * ratio
        if f > SR / 2 - 500:
            continue
        dec = np.exp(-tt[on] / tau)
        # dua salinan berselisih 1,3 Hz -> denyut lembut khas bel logam, nada tetap stabil
        out[on] += a * dec * (np.sin(2 * np.pi * f * tt[on]) + 0.6 * np.sin(2 * np.pi * (f + 1.3) * tt[on] + 0.7))
    strike = sosfiltfilt(butter(2, 6000, 'high', fs=SR, output='sos'), rng.standard_normal(N))
    out[on] += 0.25 * strike[on] * np.exp(-tt[on] / 0.006)
    out[on] *= np.minimum(tt[on] / 0.0015, 1)                 # serangan 1,5 ms, tanpa klik
    return amp * out / np.abs(out).max()

b = bell(1.42, 1568.0, 0.80) + bell(1.355, 1568.0 * 1.26, 0.28)   # "c-" lalu "ring" (G6 + B6)
def delay(x, sec):
    d = int(sec * SR)
    return np.concatenate([np.zeros(d), x[:-d]])                    # geser tanpa membungkus ekor ke awal
bl = b * 0.92 + delay(b, 0.011) * 0.18                              # pantulan tipis kiri/kanan
br = b * 0.92 + delay(b, 0.017) * 0.18

L, R = rocket_l + bl, rocket_r + br
fade = np.clip((DUR - t) / 0.15, 0, 1)                              # ekor halus di detik terakhir
L, R = L * fade, R * fade
peak = max(np.abs(L).max(), np.abs(R).max())
L, R = L / peak * 0.89, R / peak * 0.89                             # puncak -1 dBFS
wavfile.write(sys.argv[1], SR, (np.stack([L, R], 1) * 32767).astype(np.int16))
print('ok', sys.argv[1])
