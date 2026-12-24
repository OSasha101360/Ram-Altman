# -*- coding: utf-8 -*-
from __future__ import division

import os
import random

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.widget import Widget

from audio import AudioManager
from ui import GameRenderer


def get_project_root():
    return os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


def get_asset_dir(name):
    module_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(module_dir)
    for root in (module_dir, project_root):
        path = os.path.join(root, name)
        if os.path.isdir(path):
            return path
    return os.path.join(project_root, name)


class RamAltmanRunner(Widget):
    CITIES = (
        (u"МОСКВА", (0.07, 0.10, 0.20, 1), (0.22, 0.34, 0.54, 1), (1.0, 0.84, 0.45, 0.7), (0.25, 0.78, 1.0, 1)),
        (u"ТОКИО", (0.12, 0.04, 0.20, 1), (0.45, 0.14, 0.46, 1), (1.0, 0.42, 0.78, 0.75), (1.0, 0.25, 0.70, 1)),
        (u"САН-ФРАНЦИСКО", (0.06, 0.16, 0.24, 1), (0.25, 0.52, 0.60, 1), (0.95, 0.95, 0.80, 0.65), (0.15, 0.95, 0.75, 1)),
        (u"НЬЮ-ЙОРК", (0.10, 0.09, 0.11, 1), (0.42, 0.28, 0.20, 1), (1.0, 0.76, 0.35, 0.7), (1.0, 0.60, 0.15, 1)),
    )

    def __init__(self, **kwargs):
        super(RamAltmanRunner, self).__init__(**kwargs)
        self.project_root = get_project_root()
        self.images_dir = get_asset_dir("images")
        self.audio_dir = get_asset_dir("audio")

        app = App.get_running_app()
        self.cache_dir = (app.user_data_dir if (app and app.user_data_dir) else None) or os.path.join(
            self.project_root, ".cache"
        )

        self.lane = 1.0
        self.target_lane = 1
        self.ram_gb = 0
        self.best_ram_gb = 0
        self.speed = 1.05
        self.chase_gap = 0.78
        self.chaser_visible_t = 1.0
        self.started = False
        self.game_over = False
        self.spawn_timer = 0.0
        self.city_idx = 0
        self.city_timer = 0.0
        self.road_phase = 0.0
        self.run_anim = 0.0
        self.flash = 0.0
        self.touch_start_x = None
        self.start_btn_rect = (0, 0, 0, 0)

        self.entities = []
        self.buildings = [
            {"side": -1, "z": i / 6.0, "h": random.uniform(0.18, 0.38), "w": random.uniform(0.08, 0.14)}
            for i in range(6)
        ] + [
            {"side": 1, "z": i / 6.0, "h": random.uniform(0.18, 0.38), "w": random.uniform(0.08, 0.14)}
            for i in range(6)
        ]

        self.renderer = GameRenderer(self.images_dir, self.cache_dir)
        self.audio = AudioManager(self.audio_dir, self.cache_dir)

        self._key_bound = False
        Window.bind(on_key_down=self.on_key_down)
        self._key_bound = True
        self._update_ev = Clock.schedule_interval(self.update, 1.0 / 30.0)

    def ui_scale(self):
        if self.width <= 0 or self.height <= 0:
            return 1.0
        raw = min(self.width / 540.0, self.height / 960.0)
        return max(0.65, min(2.2, raw))

    def cleanup(self):
        if getattr(self, "_update_ev", None) is not None:
            self._update_ev.cancel()
            self._update_ev = None
        if self._key_bound:
            Window.unbind(on_key_down=self.on_key_down)
            self._key_bound = False
        self.audio.cleanup()

    def start_game(self):
        self.started = True
        self.game_over = False
        self.spawn_timer = 0.0
        self.flash = 0.0

    def on_key_down(self, window, key, scancode, codepoint, modifiers):
        if not self.started:
            if key in (13, 32, 275, 276):
                self.start_game()
                return True
            return False

        if key == 276:
            if self.game_over:
                self.restart()
            else:
                self.target_lane = max(0, self.target_lane - 1)
            return True
        if key == 275:
            if self.game_over:
                self.restart()
            else:
                self.target_lane = min(2, self.target_lane + 1)
            return True
        if key in (13, 32) and self.game_over:
            self.restart()
            return True
        return False

    def horizon_y(self):
        aspect = self.width / max(1.0, self.height)
        ratio = 0.56 if aspect <= 0.85 else 0.48
        return self.height * ratio

    def road_edges_at_z(self, z):
        cx = self.width * 0.5
        aspect = self.width / max(1.0, self.height)
        bot_factor = 0.47 if aspect <= 0.85 else 0.34
        top_half = self.width * 0.11
        bot_half = self.width * bot_factor
        t = max(0.0, min(1.0, z)) ** 1.35
        half = top_half + (bot_half - top_half) * t
        return cx - half, cx + half

    def lane_x_at_z(self, lane_val, z):
        left, right = self.road_edges_at_z(z)
        frac = (lane_val + 0.5) / 3.0
        return left + (right - left) * frac

    def z_to_y(self, z):
        hy = self.horizon_y()
        return hy - (hy * (z ** 1.45))

    def on_touch_down(self, touch):
        if not self.started:
            self.start_game()
            return True
        if self.game_over:
            self.restart()
            return True
        self.touch_start_x = touch.x
        return True

    def on_touch_up(self, touch):
        if not self.started or self.game_over or self.touch_start_x is None:
            return True
        swipe_threshold = max(24.0, self.width * 0.055)
        dx = touch.x - self.touch_start_x
        if dx < -swipe_threshold:
            self.target_lane = max(0, self.target_lane - 1)
        elif dx > swipe_threshold:
            self.target_lane = min(2, self.target_lane + 1)
        else:
            if touch.x < self.width * 0.5:
                self.target_lane = max(0, self.target_lane - 1)
            else:
                self.target_lane = min(2, self.target_lane + 1)
        self.touch_start_x = None
        return True

    def restart(self):
        self.audio.set_siren(False)
        self.lane = 1.0
        self.target_lane = 1
        self.ram_gb = 0
        self.speed = 1.05
        self.chase_gap = 0.78
        self.chaser_visible_t = 1.0
        self.started = True
        self.game_over = False
        del self.entities[:]
        self.city_idx = 0
        self.city_timer = 0.0
        self.flash = 0.0

    def update(self, dt):
        if self.width <= 0 or self.height <= 0:
            return

        if not self.started:
            self.audio.set_siren(False)
            self.road_phase = (self.road_phase + dt * 0.55) % 1.0
            self.run_anim += dt * 7.5
            for b in self.buildings:
                b["z"] += dt * 0.14
                if b["z"] > 1.0:
                    b["z"] = 0.0
                    b["h"] = random.uniform(0.18, 0.40)
            self.renderer.render_scene(self, self.CITIES[self.city_idx])
            return

        if not self.game_over:
            self.speed = min(2.05, self.speed + dt * 0.025)
            self.road_phase = (self.road_phase + dt * self.speed * 1.4) % 1.0
            self.run_anim += dt * (8.5 + self.speed * 4.0)
            self.flash = max(0.0, self.flash - dt * 2.5)

            self.city_timer += dt
            if self.city_timer >= 9.0:
                self.city_timer = 0.0
                self.city_idx = (self.city_idx + 1) % len(self.CITIES)

            self.lane += (self.target_lane - self.lane) * min(1.0, dt * 15.0)

            for b in self.buildings:
                b["z"] += dt * self.speed * 0.35
                if b["z"] > 1.0:
                    b["z"] = 0.0
                    b["h"] = random.uniform(0.18, 0.40)

            self.spawn_timer += dt
            if self.spawn_timer >= max(0.45, 0.90 - self.speed * 0.22):
                self.spawn_timer = 0.0
                lane = random.randint(0, 2)
                kind = "ram" if random.random() < 0.62 else "barrier"
                self.entities.append({"type": kind, "lane": lane, "z": 0.06})

            player_z = 0.82
            kept = []
            for e in self.entities:
                e["z"] += dt * self.speed * 0.62
                if abs(e["z"] - player_z) < 0.08 and abs(e["lane"] - self.lane) < 0.42:
                    if e["type"] == "ram":
                        self.ram_gb += 16
                        if self.ram_gb > self.best_ram_gb:
                            self.best_ram_gb = self.ram_gb
                        self.chase_gap = min(1.0, self.chase_gap + 0.05)
                        self.flash = 0.22
                        self.audio.play_sfx("pickup")
                    else:
                        self.chase_gap = max(0.0, self.chase_gap - 0.36)
                        self.flash = 0.70
                        self.audio.play_sfx("hit")
                        if self.chase_gap <= 0.0:
                            self.game_over = True
                            self.audio.set_siren(False)
                elif e["z"] <= 1.08:
                    kept.append(e)
            self.entities = kept

            if not self.game_over:
                self.chase_gap = min(1.0, self.chase_gap + dt * 0.036)
                target_vis = 0.0 if self.chase_gap >= 0.88 else 1.0
                self.chaser_visible_t += (target_vis - self.chaser_visible_t) * min(1.0, dt * 4.5)
                self.audio.set_siren(self.chase_gap < 0.55)

        self.renderer.render_scene(self, self.CITIES[self.city_idx])
