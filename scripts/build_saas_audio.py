#!/usr/bin/env python3
"""Synthesize a studio-grade 22s SaaS electronic background score + frame-accurate SFX and mux into both 16:9 and 9:16 promos."""

from __future__ import annotations

import math
import struct
import subprocess
import tempfile
import wave
from pathlib import Path

SR = 48000
DURATION = 22.0
N = int(SR * DURATION)

SITE_ASSETS = Path("/home/antigravity/notjustdave/site/assets")
VIDEOS = [
    SITE_ASSETS / "notjustdave-saas-promo.mp4",
    SITE_ASSETS / "notjustdave-saas-reels-9x16.mp4",
]


def soft_clip(x: float) -> float:
    return math.tanh(x)


def add_stereo(buf_l: list[float], buf_r: list[float], start_s: float, gen_l, gen_r=None):
    if gen_r is None:
        gen_r = gen_l
    i0 = int(start_s * SR)
    for idx, (vl, vr) in enumerate(zip(gen_l, gen_r)):
        pos = i0 + idx
        if 0 <= pos < N:
            buf_l[pos] += vl
            buf_r[pos] += vr


def make_kick(dur: float = 0.24, amp: float = 0.55) -> list[float]:
    n = int(SR * dur)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / SR
        freq = 48.0 + 115.0 * math.exp(-t * 36.0)
        phase += 2.0 * math.pi * freq / SR
        env = math.exp(-t * 14.0) * min(1.0, t / 0.003)
        click = math.sin(2.0 * math.pi * 1600.0 * t) * math.exp(-t * 180.0) * 0.22
        out.append((math.sin(phase) * env + click) * amp)
    return out


def make_hat(dur: float = 0.055, amp: float = 0.085, seed: int = 1) -> list[float]:
    n = int(SR * dur)
    out = []
    s = seed * 1103515245 + 12345
    prev = 0.0
    for i in range(n):
        s = (s * 1103515245 + 12345) & 0x7FFFFFFF
        white = (s / 0x7FFFFFFF) * 2.0 - 1.0
        hp = white - prev * 0.88
        prev = white
        t = i / SR
        env = math.exp(-t * 68.0)
        out.append(hp * env * amp)
    return out


def make_snap(dur: float = 0.11, amp: float = 0.16, seed: int = 7) -> list[float]:
    n = int(SR * dur)
    out = []
    s = seed * 1664525 + 1013904223
    bp1 = bp2 = 0.0
    for i in range(n):
        s = (s * 1664525 + 1013904223) & 0x7FFFFFFF
        white = (s / 0x7FFFFFFF) * 2.0 - 1.0
        # Simple resonant bandpass feel around ~1.8kHz
        bp1 = 0.82 * bp1 + 0.18 * white
        bp2 = 0.55 * bp2 + 0.45 * (white - bp1)
        t = i / SR
        env = math.exp(-t * 38.0) * (1.0 + 0.4 * math.exp(-((t - 0.012) * 220.0) ** 2))
        out.append(bp2 * env * amp)
    return out


def make_whoosh(dur: float = 0.65, amp: float = 0.24, rising: bool = True, seed: int = 19) -> tuple[list[float], list[float]]:
    n = int(SR * dur)
    l_out, r_out = [], []
    s = seed * 1664525 + 1013904223
    lp_l = lp_r = 0.0
    for i in range(n):
        p = i / n
        env = math.sin(math.pi * p) ** 1.4
        cutoff = (0.02 + 0.26 * (p ** 1.6)) if rising else (0.28 - 0.25 * (p ** 1.2))
        s = (s * 1664525 + 1013904223) & 0x7FFFFFFF
        w1 = (s / 0x7FFFFFFF) * 2.0 - 1.0
        s = (s * 1664525 + 1013904223) & 0x7FFFFFFF
        w2 = (s / 0x7FFFFFFF) * 2.0 - 1.0
        lp_l += cutoff * (w1 - lp_l)
        lp_r += cutoff * (w2 - lp_r)
        pan_l = math.cos(p * math.pi * 0.5) * 0.7 + 0.3
        pan_r = math.sin(p * math.pi * 0.5) * 0.7 + 0.3
        l_out.append(lp_l * env * amp * pan_l)
        r_out.append(lp_r * env * amp * pan_r)
    return l_out, r_out


def make_sub_impact(dur: float = 0.95, amp: float = 0.42, base_hz: float = 55.0) -> list[float]:
    n = int(SR * dur)
    out = []
    phase = 0.0
    for i in range(n):
        t = i / SR
        freq = base_hz + 75.0 * math.exp(-t * 14.0)
        phase += 2.0 * math.pi * freq / SR
        env = math.exp(-t * 4.2) * min(1.0, t / 0.008)
        out.append(math.sin(phase) * env * amp)
    return out


def make_ui_tick(freq: float = 880.0, dur: float = 0.09, amp: float = 0.22) -> list[float]:
    n = int(SR * dur)
    out = []
    for i in range(n):
        t = i / SR
        env = math.exp(-t * 52.0) * min(1.0, t / 0.002)
        sig = (
            math.sin(2.0 * math.pi * freq * t) * 0.7
            + math.sin(2.0 * math.pi * freq * 2.0 * t) * 0.3
        )
        out.append(sig * env * amp)
    return out


def make_shimmer_chord(freqs: list[float], dur: float = 2.4, amp: float = 0.14) -> tuple[list[float], list[float]]:
    n = int(SR * dur)
    l_out, r_out = [0.0] * n, [0.0] * n
    for idx, f in enumerate(freqs):
        detune = 1.0 + (idx - len(freqs) / 2.0) * 0.0022
        pan = 0.35 + 0.3 * (idx / max(1, len(freqs) - 1))
        for i in range(n):
            t = i / SR
            env = min(1.0, t / 0.12) * math.exp(-t * (1.2 / max(0.8, dur * 0.45)))
            v = (
                math.sin(2.0 * math.pi * f * t) * 0.65
                + math.sin(2.0 * math.pi * f * detune * 2.0 * t) * 0.22
                + math.sin(2.0 * math.pi * f * 3.0 * t) * 0.08
            ) * env * amp / len(freqs)
            l_out[i] += v * (1.0 - pan * 0.35)
            r_out[i] += v * (0.65 + pan * 0.35)
    return l_out, r_out


def build_soundtrack(wav_path: Path) -> None:
    buf_l = [0.0] * N
    buf_r = [0.0] * N

    # 1. Warm minimalist SaaS electronic chord bed (Dm9 -> Bbmaj7 -> Fmaj7 -> C6/9, 120 BPM)
    chords = [
        (0.0, 4.0, [146.83, 220.00, 261.63, 329.63, 440.00], 73.42),   # Dm9
        (4.0, 4.0, [116.54, 174.61, 220.00, 293.66, 349.23], 58.27),   # Bbmaj7
        (8.0, 4.0, [174.61, 220.00, 261.63, 329.63, 523.25], 87.31),   # Fmaj7
        (12.0, 4.0, [130.81, 196.00, 220.00, 293.66, 329.63], 65.41),  # C6/9
        (16.0, 3.2, [146.83, 220.00, 261.63, 329.63, 587.33], 73.42),  # Dm9 lift
        (19.2, 2.8, [174.61, 261.63, 329.63, 392.00, 523.25], 87.31),  # Fmaj9 warm resolve
    ]

    for start_s, dur_s, notes, bass_hz in chords:
        n_seg = int(SR * dur_s)
        i0 = int(start_s * SR)
        for i in range(n_seg):
            pos = i0 + i
            if pos >= N:
                break
            t = i / SR
            gt = pos / SR
            # Gentle sidechain ducking on every quarter-note beat (0.5s) from 3.0s to 19.0s
            beat_phase = (gt % 0.5) / 0.5
            duck = (0.45 + 0.55 * min(1.0, beat_phase / 0.35)) if (3.0 <= gt <= 19.0) else 1.0
            pad_env = min(1.0, t / 0.45) * min(1.0, (dur_s - t) / 0.45)

            vl = vr = 0.0
            for idx, f in enumerate(notes):
                f_r = f * (1.003 if idx % 2 == 0 else 0.997)
                vl += math.sin(2.0 * math.pi * f * gt) + 0.25 * math.sin(2.0 * math.pi * f * 2.0 * gt)
                vr += math.sin(2.0 * math.pi * f_r * gt) + 0.25 * math.sin(2.0 * math.pi * f_r * 2.0 * gt)
            norm = 0.048 * pad_env * duck
            bass = (math.sin(2.0 * math.pi * bass_hz * gt) * 0.16 + math.sin(4.0 * math.pi * bass_hz * gt) * 0.04) * pad_env * duck
            buf_l[pos] += vl * norm + bass
            buf_r[pos] += vr * norm + bass

    # 2. Subtle high-tech arpeggio sparkle during active UI sections (3.2s - 18.8s)
    arp_notes = [587.33, 659.25, 880.00, 1046.50, 880.00, 659.25, 523.25, 659.25]
    step_s = 0.25  # 8th notes at 120 BPM
    t_arp = 3.25
    k_idx = 0
    while t_arp < 18.8:
        freq = arp_notes[k_idx % len(arp_notes)]
        tick = make_ui_tick(freq=freq, dur=0.14, amp=0.055)
        pan_l = 0.65 if k_idx % 2 == 0 else 0.35
        pan_r = 1.0 - pan_l
        add_stereo(buf_l, buf_r, t_arp, [v * pan_l for v in tick], [v * pan_r for v in tick])
        t_arp += step_s
        k_idx += 1

    # 3. Clean minimalist electronic percussion (120 BPM, 3.2s to 19.0s)
    kick = make_kick(amp=0.38)
    for beat in range(6, 38):  # 3.0s to 19.0s
        bt = beat * 0.5
        if beat % 2 == 0:
            add_stereo(buf_l, buf_r, bt, kick)
        else:
            snap = make_snap(amp=0.11, seed=beat)
            add_stereo(buf_l, buf_r, bt, snap)
        hat1 = make_hat(amp=0.055, seed=beat * 3 + 1)
        hat2 = make_hat(amp=0.035, seed=beat * 3 + 2)
        add_stereo(buf_l, buf_r, bt + 0.125, hat2)
        add_stereo(buf_l, buf_r, bt + 0.25, hat1)
        add_stereo(buf_l, buf_r, bt + 0.375, hat2)

    # 4. Frame-accurate synchronized SFX cues matching both 16:9 and 9:16 timelines
    # Scene 1: Kinetic Hook ("One creative partner" / "Seven disciplines")
    add_stereo(buf_l, buf_r, 0.15, make_sub_impact(dur=0.85, amp=0.36, base_hz=52.0))
    wl, wr = make_whoosh(dur=0.55, amp=0.18, rising=True, seed=11)
    add_stereo(buf_l, buf_r, 0.45, wl, wr)

    # Scene 2 transition (3.05s): Rising glass sweep into 3D Browser / Phone
    wl, wr = make_whoosh(dur=0.75, amp=0.26, rising=True, seed=21)
    add_stereo(buf_l, buf_r, 2.75, wl, wr)
    add_stereo(buf_l, buf_r, 3.15, make_sub_impact(dur=0.9, amp=0.40, base_hz=58.0))
    add_stereo(buf_l, buf_r, 3.70, make_ui_tick(freq=1174.66, dur=0.12, amp=0.14))
    add_stereo(buf_l, buf_r, 4.20, make_ui_tick(freq=1318.51, dur=0.12, amp=0.14))

    # Scene 3 (7.50s - 12.0s): Rapid 7-discipline blitz ticks + AI-Enhanced Production bloom
    blitz_pitches = [523.25, 587.33, 659.25, 783.99, 880.00, 1046.50]
    for i, hz in enumerate(blitz_pitches):
        ts = 7.50 + i * 0.52
        add_stereo(buf_l, buf_r, ts, make_ui_tick(freq=hz, dur=0.10, amp=0.24))
        add_stereo(buf_l, buf_r, ts, make_kick(dur=0.14, amp=0.22))
    # 7th beat (10.62s): AI-Enhanced Production hero burst
    add_stereo(buf_l, buf_r, 10.62, make_sub_impact(dur=1.1, amp=0.44, base_hz=55.0))
    cl, cr = make_shimmer_chord([523.25, 659.25, 783.99, 1046.50, 1318.51], dur=1.6, amp=0.22)
    add_stereo(buf_l, buf_r, 10.62, cl, cr)

    # Scene 4 (12.1s - 16.8s): 3-Layer 3D Parallax UI Cards swooshing in
    for idx, ts in enumerate([12.10, 12.85, 13.65]):
        wl, wr = make_whoosh(dur=0.52, amp=0.20, rising=(idx % 2 == 0), seed=31 + idx)
        add_stereo(buf_l, buf_r, ts, wl, wr)
        add_stereo(buf_l, buf_r, ts + 0.12, make_ui_tick(freq=783.99 + idx * 140.0, dur=0.09, amp=0.14))

    # Scene 5 (16.65s): Global Trust transition whoosh
    wl, wr = make_whoosh(dur=0.58, amp=0.22, rising=True, seed=55)
    add_stereo(buf_l, buf_r, 16.55, wl, wr)
    add_stereo(buf_l, buf_r, 16.75, make_sub_impact(dur=0.8, amp=0.34, base_hz=58.0))

    # Scene 6 (19.25s): Studio Logo Outro warm harmonic chime + sub bloom
    add_stereo(buf_l, buf_r, 19.25, make_sub_impact(dur=1.4, amp=0.38, base_hz=55.0))
    cl, cr = make_shimmer_chord([349.23, 523.25, 659.25, 783.99, 1046.50], dur=2.6, amp=0.26)
    add_stereo(buf_l, buf_r, 19.25, cl, cr)
    add_stereo(buf_l, buf_r, 19.85, make_ui_tick(freq=1046.50, dur=0.18, amp=0.15))

    # Master fade-in (0.25s), fade-out (1.0s), soft limiting, and 16-bit stereo WAV export
    fade_in = int(0.25 * SR)
    fade_out = int(1.0 * SR)
    pcm = bytearray()
    for i in range(N):
        env = 1.0
        if i < fade_in:
            env = i / fade_in
        elif i >= N - fade_out:
            env = (N - i) / fade_out
        sl = int(max(-32767, min(32767, soft_clip(buf_l[i] * 1.15) * env * 30000.0)))
        sr = int(max(-32767, min(32767, soft_clip(buf_r[i] * 1.15) * env * 30000.0)))
        pcm.extend(struct.pack("<hh", sl, sr))

    with wave.open(str(wav_path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(bytes(pcm))


def mux_into_video(video_path: Path, wav_path: Path) -> None:
    tmp_out = video_path.with_suffix(".muxed.mp4")
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(video_path),
            "-i",
            str(wav_path),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-af",
            "loudnorm=I=-14:TP=-1.5:LRA=11",
            "-shortest",
            "-movflags",
            "+faststart",
            str(tmp_out),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    tmp_out.replace(video_path)
    print(f"MUXED AUDIO: {video_path.name} ({video_path.stat().st_size // 1024} KB)")


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="njd-audio-") as td:
        wav_path = Path(td) / "saas-master.wav"
        print("Synthesizing 48kHz stereo SaaS score + synchronized SFX...", flush=True)
        build_soundtrack(wav_path)
        for vid in VIDEOS:
            if not vid.exists():
                raise FileNotFoundError(f"Missing video: {vid}")
            mux_into_video(vid, wav_path)


if __name__ == "__main__":
    main()
