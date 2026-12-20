# -*- coding: utf-8 -*-
from __future__ import division

import math
import os
import struct
import wave

from kivy.app import App
from kivy.core.audio import SoundLoader


def generate_cities_loop_wav(out_path):
    sample_rate = 22050
    bpm = 122.0
    beat_sec = 60.0 / bpm
    bars = 4
    total_sec = bars * 4 * beat_sec
    n_samples = int(sample_rate * total_sec)

    chords = (
        (57, 60, 64),
        (53, 57, 60),
        (48, 52, 55),
        (55, 59, 62),
    )
    bass_notes = (45, 41, 36, 43)
    lead_scale = (69, 72, 74, 76, 79, 76, 74, 72)

    def midi_to_hz(m):
        return 440.0 * (2.0 ** ((m - 69) / 12.0))

    chord_freqs = [[midi_to_hz(n) for n in ch] for ch in chords]
    bass_freqs = [midi_to_hz(n) for n in bass_notes]
    lead_freqs = [midi_to_hz(n) for n in lead_scale]

    pcm = bytearray()
    two_pi = 2.0 * math.pi
    bar_len = 4.0 * beat_sec
    half_beat = beat_sec * 0.5

    for i in range(n_samples):
        t = i / float(sample_rate)
        bar = int(t / bar_len)
        if bar >= bars:
            bar = bars - 1
        local_t = t - bar * bar_len
        beat_in_bar = local_t / beat_sec

        pad = 0.0
        for freq in chord_freqs[bar]:
            pad += 0.06 * math.sin(two_pi * freq * t)

        bass_env = math.exp(-3.4 * (beat_in_bar % 1.0))
        bass = 0.20 * bass_env * math.sin(two_pi * bass_freqs[bar] * t)

        hat_phase = (t * (bpm / 60.0) * 2.0) % 1.0
        hat = 0.03 * math.exp(-26.0 * hat_phase) * math.sin(two_pi * 6400.0 * t)

        lead_step = int(local_t / half_beat) % len(lead_freqs)
        lead_freq = lead_freqs[(lead_step + bar) % len(lead_freqs)]
        lead_env = math.exp(-5.2 * ((t / half_beat) % 1.0))
        lead = 0.065 * lead_env * math.sin(two_pi * lead_freq * t)

        sample = pad + bass + hat + lead
        if sample > 0.92:
            sample = 0.92
        elif sample < -0.92:
            sample = -0.92
        pcm.extend(struct.pack("<h", int(sample * 32767)))

    parent = os.path.dirname(out_path)
    if parent and not os.path.exists(parent):
        os.makedirs(parent)
    wf = wave.open(out_path, "wb")
    try:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(str(pcm))
    finally:
        wf.close()
    return out_path


class AudioManager(object):
    def __init__(self, audio_dir, cache_dir):
        self.audio_dir = audio_dir
        self.cache_dir = cache_dir
        self.bgm = None
        self.sfx = {}
        self._siren_active = False

        self._load_bgm()
        self._load_sfx()

    def _resolve_music_path(self):
        for candidate in ("music.mp3", "music.wav", "music.ogg"):
            path = os.path.join(self.audio_dir, candidate)
            if os.path.exists(path):
                return path

        app = App.get_running_app()
        base_cache = (app.user_data_dir if (app and app.user_data_dir) else None) or self.cache_dir
        loop_path = os.path.join(base_cache, "bolshie_goroda_loop.wav")
        if not os.path.exists(loop_path):
            try:
                generate_cities_loop_wav(loop_path)
            except Exception:
                return None
        return loop_path

    def _load_bgm(self):
        music_path = self._resolve_music_path()
        if not music_path:
            return
        sound = SoundLoader.load(music_path)
        if sound:
            sound.loop = True
            sound.volume = 0.45
            sound.play()
            self.bgm = sound

    def _load_sfx(self):
        for name in ("pickup", "hit", "siren"):
            path = os.path.join(self.audio_dir, "%s.wav" % name)
            if os.path.exists(path):
                snd = SoundLoader.load(path)
                if snd:
                    snd.volume = 0.35 if name == "siren" else 0.72
                    if name == "siren":
                        snd.loop = True
                    self.sfx[name] = snd
                else:
                    self.sfx[name] = None
            else:
                self.sfx[name] = None

    def play_sfx(self, name):
        snd = self.sfx.get(name)
        if snd:
            snd.stop()
            snd.play()

    def set_siren(self, active):
        snd = self.sfx.get("siren")
        if not snd:
            return
        if active and not self._siren_active:
            snd.stop()
            snd.play()
            self._siren_active = True
        elif not active and self._siren_active:
            snd.stop()
            self._siren_active = False

    def cleanup(self):
        self.set_siren(False)
        for snd in list(self.sfx.values()):
            if snd:
                try:
                    snd.stop()
                    snd.unload()
                except Exception:
                    pass
        self.sfx.clear()
        if self.bgm:
            try:
                self.bgm.stop()
                self.bgm.unload()
            except Exception:
                pass
            self.bgm = None
