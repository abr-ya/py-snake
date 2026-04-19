"""Procedural sound effects for Snake (in-memory WAV via stdlib + pygame.mixer)."""

from __future__ import annotations

import io
import math
import struct
import wave

import pygame

SAMPLE_RATE = 44100


def _wav_mono16_from_pcm(pcm: bytes) -> io.BytesIO:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(pcm)
    buf.seek(0)
    return buf


def _pcm_tone(
    frequency: float,
    duration_ms: int,
    volume: float,
) -> bytes:
    n = int(SAMPLE_RATE * duration_ms / 1000)
    fade = max(1, min(n // 4, int(0.01 * SAMPLE_RATE)))
    frames = bytearray()
    for i in range(n):
        t = i / SAMPLE_RATE
        env = min(1.0, (i + 1) / fade, (n - i) / max(1, fade))
        s = int(32767 * volume * env * math.sin(2 * math.pi * frequency * t))
        s = max(-32768, min(32767, s))
        frames.extend(struct.pack("<h", s))
    return bytes(frames)


def _pcm_pickup() -> bytes:
    """Short two-note 'pickup' for eating food."""
    return _pcm_tone(523.25, 55, 0.22) + _pcm_tone(784.0, 75, 0.2)


def _pcm_hurt() -> bytes:
    """Descending tone for losing a life."""
    duration_ms = 240
    n = int(SAMPLE_RATE * duration_ms / 1000)
    f0, f1 = 320.0, 85.0
    fade = max(1, min(n // 4, int(0.015 * SAMPLE_RATE)))
    frames = bytearray()
    phase = 0.0
    for i in range(n):
        frac = i / max(1, n - 1)
        freq = f0 + (f1 - f0) * frac
        phase += 2 * math.pi * freq / SAMPLE_RATE
        env = min(1.0, (i + 1) / fade, (n - i) / max(1, fade))
        s = int(32767 * 0.26 * env * math.sin(phase))
        s = max(-32768, min(32767, s))
        frames.extend(struct.pack("<h", s))
    return bytes(frames)


def load_sounds() -> tuple[
    pygame.mixer.Sound | None,
    pygame.mixer.Sound | None,
    pygame.mixer.Sound | None,
]:
    """Returns (move, eat, hurt) Sound objects, or None if mixer/audio fails."""
    try:
        pygame.mixer.init(
            frequency=SAMPLE_RATE, size=-16, channels=1, buffer=256
        )
    except pygame.error:
        return None, None, None
    try:
        move = pygame.mixer.Sound(_wav_mono16_from_pcm(_pcm_tone(480, 26, 0.07)))
        eat = pygame.mixer.Sound(_wav_mono16_from_pcm(_pcm_pickup()))
        hurt = pygame.mixer.Sound(_wav_mono16_from_pcm(_pcm_hurt()))
        return move, eat, hurt
    except pygame.error:
        return None, None, None
