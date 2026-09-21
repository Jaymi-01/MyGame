"""
Procedural sound generator for Hollow Knight & Silksong:
Nail/needle slashes, pogo chimes, bench resting harps, water splashes,
Mothwing dash, silk needle throw, and focus healing chords.
"""

import io
import math
import struct
import wave
import pygame

SAMPLE_RATE = 44100

def _create_wav_buffer(samples: list[float]) -> io.BytesIO:
    buf = io.BytesIO()
    with wave.open(buf, 'wb') as wav_file:
        wav_file.setnchannels(1)
        wav_file.setsampwidth(2)
        wav_file.setframerate(SAMPLE_RATE)
        raw_data = bytearray()
        for s in samples:
            val = max(-1.0, min(1.0, s))
            int_val = int(val * 32767)
            raw_data.extend(struct.pack('<h', int_val))
        wav_file.writeframes(raw_data)
    buf.seek(0)
    return buf

class SoundManager:
    def __init__(self):
        self.enabled = False
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=512)
            self.enabled = True
            self._generate_all_sounds()
        except Exception as e:
            print(f"[SoundManager] Audio disabled: {e}")

    def _generate_all_sounds(self):
        self.sounds['jump'] = self._synth_jump()
        self.sounds['slash'] = self._synth_slash()
        self.sounds['needle'] = self._synth_needle()
        self.sounds['nail_hit'] = self._synth_nail_hit()
        self.sounds['pogo'] = self._synth_pogo()
        self.sounds['dash'] = self._synth_dash()
        self.sounds['spell'] = self._synth_spell()
        self.sounds['needle_throw'] = self._synth_needle_throw()
        self.sounds['heal'] = self._synth_heal()
        self.sounds['hurt'] = self._synth_hurt()
        self.sounds['splash'] = self._synth_splash()
        self.sounds['bench_rest'] = self._synth_bench_rest()
        self.sounds['error'] = self._synth_error()
        self.sounds['boss_slam'] = self._synth_boss_slam()
        self.sounds['geo'] = self._synth_geo()
        self.sounds['win'] = self._synth_win()
        self.sounds['game_over'] = self._synth_game_over()

    def _synth_jump(self) -> pygame.mixer.Sound:
        duration = 0.12
        num = int(SAMPLE_RATE * duration)
        samples = []
        for i in range(num):
            t = i / SAMPLE_RATE
            p = i / num
            freq = 240 + 350 * p
            env = (1.0 - p) ** 1.1
            samples.append(math.sin(2 * math.pi * freq * t) * env * 0.35)
        return pygame.mixer.Sound(_create_wav_buffer(samples))

    def _synth_slash(self) -> pygame.mixer.Sound:
        duration = 0.12
        num = int(SAMPLE_RATE * duration)
        samples = []
        for i in range(num):
            t = i / SAMPLE_RATE
            p = i / num
            freq = 600 - 450 * p
            noise = ((i * 1103515245 + 12345) & 0x7FFFFFFF) / 0x7FFFFFFF * 2.0 - 1.0
            env = math.sin(p * math.pi) ** 0.8
            samples.append((0.7 * noise + 0.3 * math.sin(2 * math.pi * freq * t)) * env * 0.45)
        return pygame.mixer.Sound(_create_wav_buffer(samples))

    def _synth_needle(self) -> pygame.mixer.Sound:
        """Hornet's sharp silken needle thrust."""
        duration = 0.14
        num = int(SAMPLE_RATE * duration)
        samples = []
        for i in range(num):
            t = i / SAMPLE_RATE
            p = i / num
            freq = 800 - 550 * p
            noise = ((i * 214013 + 2531011) & 0x7FFFFFFF) / 0x7FFFFFFF * 2.0 - 1.0
            env = math.sin(p * math.pi) ** 0.7
            samples.append((0.5 * noise + 0.5 * math.sin(2 * math.pi * freq * t)) * env * 0.5)
        return pygame.mixer.Sound(_create_wav_buffer(samples))

    def _synth_nail_hit(self) -> pygame.mixer.Sound:
        duration = 0.16
        num = int(SAMPLE_RATE * duration)
        samples = []
        for i in range(num):
            t = i / SAMPLE_RATE
            p = i / num
            ring = math.sin(2 * math.pi * 1480 * t) * 0.6 + math.sin(2 * math.pi * 2240 * t) * 0.4
            crunch = ((i * 1664525 + 1013904223) & 0x7FFFFFFF) / 0x7FFFFFFF * 2.0 - 1.0
            samples.append((ring * 0.7 + crunch * 0.3) * ((1.0 - p) ** 2.5) * 0.6)
        return pygame.mixer.Sound(_create_wav_buffer(samples))

    def _synth_pogo(self) -> pygame.mixer.Sound:
        duration = 0.22
        num = int(SAMPLE_RATE * duration)
        samples = []
        for i in range(num):
            t = i / SAMPLE_RATE
            p = i / num
            freq = 1100 + 400 * (1.0 - p)
            val = math.sin(2 * math.pi * freq * t) + 0.4 * math.sin(4 * math.pi * freq * t)
            samples.append(val * ((1.0 - p) ** 1.8) * 0.55)
        return pygame.mixer.Sound(_create_wav_buffer(samples))

    def _synth_dash(self) -> pygame.mixer.Sound:
        duration = 0.16
        num = int(SAMPLE_RATE * duration)
        samples = []
        for i in range(num):
            p = i / num
            noise = ((i * 214013 + 2531011) & 0x7FFFFFFF) / 0x7FFFFFFF * 2.0 - 1.0
            samples.append(noise * (math.sin(p * math.pi) ** 1.2) * 0.4)
        return pygame.mixer.Sound(_create_wav_buffer(samples))

    def _synth_spell(self) -> pygame.mixer.Sound:
        duration = 0.28
        num = int(SAMPLE_RATE * duration)
        samples = []
        for i in range(num):
            t = i / SAMPLE_RATE
            p = i / num
            freq = 320 + 200 * math.sin(p * 18.0)
            noise = ((i * 134775813 + 1) & 0x7FFFFFFF) / 0x7FFFFFFF * 2.0 - 1.0
            val = (math.sin(2 * math.pi * freq * t) * 0.6 + noise * 0.4) * ((1.0 - p) ** 1.2)
            samples.append(val * 0.55)
        return pygame.mixer.Sound(_create_wav_buffer(samples))

    def _synth_needle_throw(self) -> pygame.mixer.Sound:
        duration = 0.32
        num = int(SAMPLE_RATE * duration)
        samples = []
        for i in range(num):
            t = i / SAMPLE_RATE
            p = i / num
            freq = 880 + 300 * math.sin(p * 24.0)
            val = math.sin(2 * math.pi * freq * t) * ((1.0 - p) ** 1.3)
            samples.append(val * 0.5)
        return pygame.mixer.Sound(_create_wav_buffer(samples))

    def _synth_heal(self) -> pygame.mixer.Sound:
        duration = 0.4
        num = int(SAMPLE_RATE * duration)
        samples = []
        for i in range(num):
            t = i / SAMPLE_RATE
            p = i / num
            freq = 523.25 + 600.0 * p
            val = math.sin(2 * math.pi * freq * t) + 0.3 * math.sin(4 * math.pi * freq * t)
            samples.append(val * math.sin(p * math.pi) * 0.55)
        return pygame.mixer.Sound(_create_wav_buffer(samples))

    def _synth_bench_rest(self) -> pygame.mixer.Sound:
        """Peaceful harp / bell chime when resting at a bench."""
        duration = 0.8
        num = int(SAMPLE_RATE * duration)
        samples = []
        notes = [329.63, 392.00, 493.88, 587.33, 659.25]  # E4, G4, B4, D5, E5
        for i in range(num):
            p = i / num
            idx = min(int(p * len(notes)), len(notes) - 1)
            freq = notes[idx]
            sub = (p * len(notes)) % 1.0
            t = i / SAMPLE_RATE
            val = math.sin(2 * math.pi * freq * t) + 0.25 * math.sin(3 * math.pi * freq * t)
            env = max(0.0, 1.0 - sub * 0.8) * (1.0 - p * 0.3)
            samples.append(val * env * 0.45)
        return pygame.mixer.Sound(_create_wav_buffer(samples))

    def _synth_splash(self) -> pygame.mixer.Sound:
        duration = 0.22
        num = int(SAMPLE_RATE * duration)
        samples = []
        for i in range(num):
            t = i / SAMPLE_RATE
            p = i / num
            noise = ((i * 1103515245 + 12345) & 0x7FFFFFFF) / 0x7FFFFFFF * 2.0 - 1.0
            bubble = math.sin(2 * math.pi * (350 - 180 * p) * t)
            samples.append((0.6 * noise + 0.4 * bubble) * ((1.0 - p) ** 1.5) * 0.45)
        return pygame.mixer.Sound(_create_wav_buffer(samples))

    def _synth_error(self) -> pygame.mixer.Sound:
        duration = 0.1
        num = int(SAMPLE_RATE * duration)
        samples = []
        for i in range(num):
            t = i / SAMPLE_RATE
            p = i / num
            val = math.sin(2 * math.pi * 180 * t) * ((1.0 - p) ** 2.0)
            samples.append(val * 0.3)
        return pygame.mixer.Sound(_create_wav_buffer(samples))

    def _synth_hurt(self) -> pygame.mixer.Sound:
        duration = 0.2
        num = int(SAMPLE_RATE * duration)
        samples = []
        for i in range(num):
            p = i / num
            noise = ((i * 1103515245 + 12345) & 0x7FFFFFFF) / 0x7FFFFFFF * 2.0 - 1.0
            samples.append(noise * ((1.0 - p) ** 1.4) * 0.5)
        return pygame.mixer.Sound(_create_wav_buffer(samples))

    def _synth_boss_slam(self) -> pygame.mixer.Sound:
        duration = 0.38
        num = int(SAMPLE_RATE * duration)
        samples = []
        for i in range(num):
            t = i / SAMPLE_RATE
            p = i / num
            freq = 90.0 * (1.0 - p * 0.7)
            val = math.sin(2 * math.pi * freq * t) * 0.7
            noise = ((i * 69069 + 1) & 0x7FFFFFFF) / 0x7FFFFFFF * 2.0 - 1.0
            samples.append((val + noise * 0.3) * ((1.0 - p) ** 1.5) * 0.7)
        return pygame.mixer.Sound(_create_wav_buffer(samples))

    def _synth_geo(self) -> pygame.mixer.Sound:
        duration = 0.15
        num = int(SAMPLE_RATE * duration)
        samples = []
        for i in range(num):
            t = i / SAMPLE_RATE
            p = i / num
            freq = 1200 + 400 * (1 if p > 0.4 else 0)
            samples.append(math.sin(2 * math.pi * freq * t) * ((1.0 - p) ** 1.2) * 0.35)
        return pygame.mixer.Sound(_create_wav_buffer(samples))

    def _synth_win(self) -> pygame.mixer.Sound:
        duration = 0.6
        num = int(SAMPLE_RATE * duration)
        samples = []
        notes = [440.0, 554.37, 659.25, 880.0]
        for i in range(num):
            p = i / num
            idx = min(int(p * 4), 3)
            freq = notes[idx]
            sub = (p * 4) % 1.0
            t = i / SAMPLE_RATE
            samples.append((math.sin(2 * math.pi * freq * t) + 0.2 * math.sin(4 * math.pi * freq * t)) * max(0.0, 1.0 - sub * 0.8) * 0.4)
        return pygame.mixer.Sound(_create_wav_buffer(samples))

    def _synth_game_over(self) -> pygame.mixer.Sound:
        duration = 0.7
        num = int(SAMPLE_RATE * duration)
        samples = []
        notes = [370.0, 311.13, 277.18, 220.0]
        for i in range(num):
            p = i / num
            idx = min(int(p * 4), 3)
            freq = notes[idx]
            sub = (p * 4) % 1.0
            t = i / SAMPLE_RATE
            val = 1.0 if math.sin(2 * math.pi * freq * t) > 0 else -1.0
            samples.append(val * max(0.0, 1.0 - sub * 0.7) * 0.3)
        return pygame.mixer.Sound(_create_wav_buffer(samples))

    def play(self, name: str):
        if not self.enabled:
            return
        snd = self.sounds.get(name)
        if snd:
            snd.play()
