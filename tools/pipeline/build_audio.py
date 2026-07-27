"""Procedural sound effects and ambience — synthesised, not sampled.

No sample library, no API, no recordings: every sound in the game is generated
from oscillators, noise and envelopes in NumPy and written as 16-bit PCM WAV.
Same reasoning as the art pipeline — deterministic output, tiny diffable
source, no licensing, and a palette change propagates by re-running a script.

The synthesis techniques are the standard ones, chosen per sound:

* **FM** for anything metallic or bell-like. Coins and gems are a carrier
  modulated at a non-integer ratio, which is what produces inharmonic partials
  and stops them sounding like a plain sine beep.
* **Formant filtering** for animals. A cat meow is a sawtooth swept through two
  resonant peaks — that is roughly what a vocal tract does, and it is why the
  result reads as a voice rather than as a siren.
* **Filtered noise** for ambience and impacts.
* **ADSR** on everything. An envelope with no attack clicks; one with no
  release sounds cut off. Both are the loudest tells of synthesised audio.

Godot imports .wav natively. Loop points for ambience are set in the generated
`.import` files by `build_godot`, not baked into the audio.
"""

from __future__ import annotations

import struct
import wave
from pathlib import Path

import numpy as np

SR = 44100  # sample rate


# ---------------------------------------------------------------------------
# Core synthesis
# ---------------------------------------------------------------------------

def t_axis(dur):
    return np.linspace(0.0, dur, int(SR * dur), endpoint=False, dtype=np.float32)


def sine(freq, dur, phase=0.0):
    t = t_axis(dur)
    f = np.asarray(freq, dtype=np.float32)
    if f.ndim == 0:
        return np.sin(2 * np.pi * f * t + phase).astype(np.float32)
    # Frequency given per sample: integrate to phase so a sweep stays
    # continuous. Multiplying f*t directly produces a phase discontinuity at
    # every sample and the result buzzes.
    ph = np.cumsum(2 * np.pi * f / SR) + phase
    return np.sin(ph).astype(np.float32)


def saw(freq, dur):
    t = t_axis(dur)
    f = np.asarray(freq, dtype=np.float32)
    ph = (np.cumsum(f / SR) if f.ndim else f * t) % 1.0
    return (2.0 * ph - 1.0).astype(np.float32)


def square(freq, dur, duty=0.5):
    t = t_axis(dur)
    f = np.asarray(freq, dtype=np.float32)
    ph = (np.cumsum(f / SR) if f.ndim else f * t) % 1.0
    return np.where(ph < duty, 1.0, -1.0).astype(np.float32)


def noise(dur, seed=0):
    rng = np.random.default_rng(seed)
    return rng.uniform(-1.0, 1.0, int(SR * dur)).astype(np.float32)


def fm(carrier, ratio, index, dur, seed=0):
    """Two-operator FM. `ratio` non-integer gives inharmonic, bell-like tone."""
    t = t_axis(dur)
    mod = np.sin(2 * np.pi * carrier * ratio * t)
    return np.sin(2 * np.pi * carrier * t + index * mod).astype(np.float32)


# ---------------------------------------------------------------------------
# Envelopes
# ---------------------------------------------------------------------------

def adsr(dur, a=0.005, d=0.05, s=0.6, r=0.15, curve=2.0):
    """Attack/decay/sustain/release. `curve` shapes decay and release."""
    n = int(SR * dur)
    env = np.zeros(n, dtype=np.float32)
    # Clamp each stage against what is left rather than trusting the four
    # durations to fit. Rounding each to samples independently lets their sum
    # exceed `n` for short envelopes, and the release write then runs past the
    # end of the buffer.
    na = min(int(SR * a), n)
    nd = min(int(SR * d), n - na)
    nr = min(int(SR * r), n - na - nd)
    ns = n - na - nd - nr

    i = 0
    if na:
        env[i:i + na] = np.linspace(0, 1, na)
        i += na
    if nd:
        env[i:i + nd] = s + (1 - s) * (1 - np.linspace(0, 1, nd)) ** curve
        i += nd
    if ns:
        env[i:i + ns] = s
        i += ns
    if nr:
        env[i:i + nr] = s * (1 - np.linspace(0, 1, nr)) ** curve
    return env


def perc_env(dur, attack=0.002, curve=3.5):
    """Percussive: near-instant attack, exponential fall. Taps and clicks."""
    n = int(SR * dur)
    na = min(max(1, int(SR * attack)), n)
    env = np.zeros(n, dtype=np.float32)
    env[:na] = np.linspace(0, 1, na)
    if n > na:
        env[na:] = (1 - np.linspace(0, 1, n - na)) ** curve
    return env


# ---------------------------------------------------------------------------
# Filters
# ---------------------------------------------------------------------------

def lowpass(x, cutoff, resonance=0.0):
    """One-pole lowpass with an optional resonant feedback term.

    Written as an explicit loop only where resonance is on: the recursive form
    cannot be vectorised, and at these durations (well under a second) the cost
    is irrelevant next to the clarity.
    """
    a = np.exp(-2.0 * np.pi * cutoff / SR)
    if resonance <= 0.0:
        # Non-resonant case is a plain IIR; lfilter-free implementation via
        # cumulative decay is close enough and vectorises.
        out = np.empty_like(x)
        acc = 0.0
        for i in range(len(x)):
            acc = a * acc + (1 - a) * x[i]
            out[i] = acc
        return out.astype(np.float32)

    out = np.empty_like(x)
    y1 = y2 = 0.0
    fb = resonance + resonance / max(1e-6, 1.0 - a)
    for i in range(len(x)):
        y1 += (1 - a) * (x[i] - y1 + fb * (y1 - y2))
        y2 += (1 - a) * (y1 - y2)
        out[i] = y2
    return out.astype(np.float32)


def highpass(x, cutoff):
    a = np.exp(-2.0 * np.pi * cutoff / SR)
    out = np.empty_like(x)
    prev_x = 0.0
    prev_y = 0.0
    for i in range(len(x)):
        prev_y = a * (prev_y + x[i] - prev_x)
        prev_x = x[i]
        out[i] = prev_y
    return out.astype(np.float32)


def formant(x, freqs, bws, gains):
    """Sum of resonant bandpass peaks — a crude vocal tract.

    Two or three peaks is all it takes for the ear to hear a voice instead of a
    tone, which is the whole trick behind the animal sounds here.
    """
    out = np.zeros_like(x)
    for f, bw, g in zip(freqs, bws, gains):
        r = np.exp(-np.pi * bw / SR)
        theta = 2 * np.pi * f / SR
        a1, a2 = -2 * r * np.cos(theta), r * r
        y = np.zeros_like(x)
        y1 = y2 = 0.0
        for i in range(len(x)):
            v = x[i] - a1 * y1 - a2 * y2
            y[i] = v
            y2, y1 = y1, v
        out += g * y * (1 - r)
    return out.astype(np.float32)


# ---------------------------------------------------------------------------
# Mixing
# ---------------------------------------------------------------------------

def add_at(out, v, offset_s, gain=1.0):
    """Mix `v` into `out` at a time offset, clipping to the buffer.

    Every layered sound here writes at an offset, and the length of the result
    is `offset + len(v)`, which is easy to get wrong when either is edited. The
    music stinger did: five notes of 1.5 s stacked at 0.11 s intervals need
    1.94 s and the buffer was 1.9. Clipping here rather than asserting because
    a tail truncated by 40 ms is inaudible, while a crash mid-build is not.
    """
    s = int(SR * offset_s)
    if s >= len(out):
        return out
    n = min(len(v), len(out) - s)
    out[s:s + n] += v[:n] * gain
    return out


def mix(*layers):
    n = max(len(x) for x in layers)
    out = np.zeros(n, dtype=np.float32)
    for x in layers:
        out[:len(x)] += x
    return out


def normalize(x, peak=0.89):
    """Leave headroom. Normalising to 1.0 clips the moment two SFX overlap."""
    m = float(np.max(np.abs(x))) or 1.0
    return (x / m * peak).astype(np.float32)


def fade(x, in_s=0.004, out_s=0.02):
    """Short fades on both ends. Without them every sound starts with a click."""
    n = len(x)
    ni, no = int(SR * in_s), int(SR * out_s)
    y = x.copy()
    if ni and ni < n:
        y[:ni] *= np.linspace(0, 1, ni)
    if no and no < n:
        y[-no:] *= np.linspace(1, 0, no)
    return y


def pitch_ramp(f0, f1, dur, curve=1.0):
    t = np.linspace(0, 1, int(SR * dur), endpoint=False, dtype=np.float32)
    return (f0 + (f1 - f0) * t ** curve).astype(np.float32)


def write_wav(path, x, loop=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    data = np.clip(x, -1.0, 1.0)
    pcm = (data * 32767.0).astype('<i2')
    with wave.open(str(path), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    return path


# ---------------------------------------------------------------------------
# UI sounds
# ---------------------------------------------------------------------------

def sfx_tap():
    d = 0.09
    body = sine(pitch_ramp(880, 620, d), d) * perc_env(d, 0.001, 4.0)
    click = noise(0.012, seed=11) * perc_env(0.012, 0.0005, 6.0) * 0.35
    return normalize(fade(mix(body * 0.8, highpass(click, 2500))), 0.72)


def sfx_confirm():
    """Rising two-note figure. Up means yes in nearly every UI ever shipped."""
    d = 0.10
    a = sine(660, d) * adsr(d, 0.004, 0.04, 0.5, 0.05)
    b = sine(990, d) * adsr(d, 0.004, 0.04, 0.5, 0.06)
    out = np.zeros(int(SR * 0.22), dtype=np.float32)
    out[:len(a)] += a * 0.7
    off = int(SR * 0.07)
    out[off:off + len(b)] += b * 0.8
    return normalize(fade(out), 0.80)


def sfx_cancel():
    d = 0.12
    a = sine(520, d) * adsr(d, 0.004, 0.05, 0.4, 0.06)
    b = sine(390, d) * adsr(d, 0.004, 0.05, 0.4, 0.07)
    out = np.zeros(int(SR * 0.24), dtype=np.float32)
    out[:len(a)] += a * 0.7
    off = int(SR * 0.08)
    out[off:off + len(b)] += b * 0.8
    return normalize(fade(out), 0.74)


def sfx_error():
    d = 0.22
    buzz = square(pitch_ramp(220, 165, d), d, 0.35) * adsr(d, 0.003, 0.08, 0.35, 0.10)
    return normalize(fade(lowpass(buzz, 1800)), 0.70)


def sfx_coin():
    """FM bell plus a bright partial — the classic coin pickup."""
    d = 0.32
    bell = fm(1180, 2.41, 4.2, d) * perc_env(d, 0.001, 3.0)
    shim = fm(2360, 1.73, 2.0, d * 0.6) * perc_env(d * 0.6, 0.001, 4.5) * 0.4
    return normalize(fade(mix(bell, shim)), 0.82)


def sfx_gem():
    d = 0.55
    a = fm(1560, 3.17, 3.4, d) * perc_env(d, 0.001, 2.4)
    b = fm(2340, 2.09, 2.2, d * 0.8) * perc_env(d * 0.8, 0.002, 3.0) * 0.5
    c = sine(pitch_ramp(3120, 4200, 0.18), 0.18) * perc_env(0.18, 0.001, 5.0) * 0.25
    return normalize(fade(mix(a, b, c)), 0.84)


def sfx_purchase():
    """Coin plus a rising three-note arpeggio: the money-well-spent sound."""
    total = 0.62
    out = np.zeros(int(SR * total), dtype=np.float32)
    for i, f in enumerate((523.25, 659.25, 783.99)):
        d = 0.26
        v = (fm(f, 2.01, 2.4, d) * perc_env(d, 0.002, 2.8)).astype(np.float32)
        off = int(SR * (0.045 * i))
        out[off:off + len(v)] += v * (0.9 - i * 0.12)
    coin = sfx_coin() * 0.5
    out[:len(coin)] += coin
    return normalize(fade(out), 0.86)


def sfx_level_up():
    total = 0.95
    out = np.zeros(int(SR * total), dtype=np.float32)
    for i, f in enumerate((523.25, 659.25, 783.99, 1046.5)):
        d = 0.42
        v = fm(f, 1.99, 2.8, d) * perc_env(d, 0.003, 2.2)
        off = int(SR * (0.075 * i))
        out[off:off + len(v)] += v * (0.85 - i * 0.08)
    return normalize(fade(out), 0.88)


def sfx_unlock():
    d = 0.40
    thunk = sine(pitch_ramp(180, 90, 0.16), 0.16) * perc_env(0.16, 0.001, 3.0)
    click = highpass(noise(0.03, seed=7), 3000) * perc_env(0.03, 0.0005, 5.0)
    chime = fm(1320, 2.33, 3.0, d) * perc_env(d, 0.004, 2.6) * 0.6
    out = np.zeros(int(SR * 0.5), dtype=np.float32)
    out[:len(thunk)] += thunk * 0.9
    out[:len(click)] += click * 0.5
    off = int(SR * 0.10)
    out[off:off + len(chime)] += chime
    return normalize(fade(out), 0.84)


# ---------------------------------------------------------------------------
# Animal sounds
# ---------------------------------------------------------------------------

def sfx_cat():
    """Meow: sawtooth through two formants, pitch arcing up then down."""
    d = 0.52
    t = np.linspace(0, 1, int(SR * d), endpoint=False, dtype=np.float32)
    f = 420 + 210 * np.sin(np.pi * t) - 90 * t
    vib = 1.0 + 0.035 * np.sin(2 * np.pi * 5.5 * t * d)
    src = saw(f * vib, d) * 0.6
    voiced = formant(src, [720, 1180, 2600], [110, 160, 320], [1.0, 0.72, 0.28])
    env = adsr(d, 0.03, 0.12, 0.62, 0.22, 1.6)
    return normalize(fade(voiced * env, 0.01, 0.05), 0.78)


def sfx_dog():
    """Bark: one short pulse, heavy low body, fast decay."""
    d = 0.20
    f = pitch_ramp(320, 150, d, 0.5)
    src = mix(saw(f, d) * 0.7, square(f * 0.5, d, 0.42) * 0.3)
    voiced = formant(src, [480, 1050, 2400], [160, 240, 400], [1.0, 0.55, 0.22])
    body = lowpass(voiced, 2600)
    env = perc_env(d, 0.006, 2.2)
    return normalize(fade(body * env, 0.005, 0.04), 0.82)


def sfx_bird():
    """Chirp: two fast sine sweeps. Birdsong is almost pure frequency motion."""
    out = np.zeros(int(SR * 0.30), dtype=np.float32)
    for i, (f0, f1, dur, off) in enumerate((
            (2400, 3900, 0.07, 0.0), (3100, 2200, 0.06, 0.085),
            (2700, 3600, 0.05, 0.165))):
        v = sine(pitch_ramp(f0, f1, dur, 0.7), dur) * perc_env(dur, 0.004, 2.0)
        s = int(SR * off)
        out[s:s + len(v)] += v * (0.9 - i * 0.15)
    return normalize(fade(out), 0.72)


def sfx_rabbit():
    """Thump: a rabbit's foot on the floor. Low, short, mostly transient."""
    d = 0.16
    body = sine(pitch_ramp(120, 58, d, 0.6), d) * perc_env(d, 0.001, 3.2)
    knock = lowpass(noise(0.04, seed=23), 900) * perc_env(0.04, 0.0005, 4.0)
    return normalize(fade(mix(body, knock * 0.6)), 0.80)


def sfx_fish():
    """Bubbles: short filtered blips rising in pitch."""
    out = np.zeros(int(SR * 0.45), dtype=np.float32)
    for i, off in enumerate((0.0, 0.09, 0.17, 0.27)):
        dur = 0.05
        f = pitch_ramp(400 + i * 130, 900 + i * 180, dur, 0.6)
        v = sine(f, dur) * perc_env(dur, 0.003, 3.0)
        v = lowpass(v, 2200)
        s = int(SR * off)
        out[s:s + len(v)] += v * (0.8 - i * 0.12)
    return normalize(fade(out), 0.62)


# ---------------------------------------------------------------------------
# Ambience
# ---------------------------------------------------------------------------

def ambience(tier_index, dur=8.0, seed=101):
    """Seamless room tone, one per tier.

    Loops cleanly because the last half-second is crossfaded over the first —
    a room tone that clicks once every eight seconds is worse than silence.
    Higher tiers get more air handling and a brighter, larger-sounding space.
    """
    rng = np.random.default_rng(seed + tier_index)
    n = int(SR * dur)

    base = rng.normal(0, 1, n).astype(np.float32)
    rumble = lowpass(base, 90 + tier_index * 18) * (0.55 + tier_index * 0.05)
    air = highpass(lowpass(base, 3000 + tier_index * 900), 400) * 0.06

    # Slow amplitude drift so it does not sit perfectly still.
    t = np.linspace(0, dur, n, endpoint=False, dtype=np.float32)
    drift = 1.0 + 0.10 * np.sin(2 * np.pi * t / dur) + \
        0.05 * np.sin(2 * np.pi * 3 * t / dur)

    bed = (rumble + air) * drift

    xf = int(SR * 0.5)
    out = bed.copy()
    ramp = np.linspace(0, 1, xf, dtype=np.float32)
    out[:xf] = bed[:xf] * ramp + bed[-xf:] * (1 - ramp)
    out = out[:-xf]
    return normalize(out, 0.38)


def music_stinger():
    """Short major-seventh arpeggio for the title card. Warm, not triumphant."""
    total = 2.1
    out = np.zeros(int(SR * total), dtype=np.float32)
    chord = (261.63, 329.63, 392.00, 493.88, 523.25)
    for i, f in enumerate(chord):
        d = 1.5
        v = mix(fm(f, 2.005, 1.6, d) * 0.7, sine(f * 2, d) * 0.16)
        v *= adsr(d, 0.012, 0.35, 0.30, 0.75, 2.2)
        add_at(out, v, 0.11 * i, 0.85 - i * 0.07)
    pad = lowpass(noise(total, seed=5), 700) * 0.05
    out += pad * np.linspace(1, 0, len(out), dtype=np.float32)
    return normalize(fade(out, 0.01, 0.35), 0.80)


# ---------------------------------------------------------------------------
# Registry + entry point
# ---------------------------------------------------------------------------

UI_SOUNDS = {
    'tap': sfx_tap, 'confirm': sfx_confirm, 'cancel': sfx_cancel,
    'error': sfx_error, 'coin': sfx_coin, 'gem': sfx_gem,
    'purchase': sfx_purchase, 'level_up': sfx_level_up, 'unlock': sfx_unlock,
}

PET_SOUNDS = {
    'cat': sfx_cat, 'dog': sfx_dog, 'bird': sfx_bird,
    'rabbit': sfx_rabbit, 'fish': sfx_fish,
}


def build(rep, root, ss=2, jobs=1):
    from . import catalog

    for name, fn in UI_SOUNDS.items():
        rep.add(write_wav(root / 'assets' / 'audio' / 'ui' / f'{name}.wav', fn()))

    for name, fn in PET_SOUNDS.items():
        rep.add(write_wav(root / 'assets' / 'audio' / 'pets' / f'{name}.wav', fn()))

    for tier in catalog.TIERS:
        rep.add(write_wav(
            root / 'assets' / 'audio' / 'ambience' / f'room_{tier.key}.wav',
            ambience(tier.index), loop=True))

    rep.add(write_wav(root / 'assets' / 'audio' / 'music' / 'stinger.wav',
                      music_stinger()))

    total = len(UI_SOUNDS) + len(PET_SOUNDS) + len(catalog.TIERS) + 1
    print(f'  {total} sounds @ {SR} Hz mono 16-bit')
