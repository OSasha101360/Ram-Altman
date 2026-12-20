# -*- coding: utf-8 -*-
from __future__ import division

import math
import os

from kivy.core.image import Image as CoreImage
from kivy.core.text import Label as CoreLabel
from kivy.graphics import Color, Ellipse, Line, Quad, Rectangle

try:
    from PIL import Image as PilImage

    HAS_PIL = True
except Exception:
    PilImage = None
    HAS_PIL = False


def prepare_sprite_path(src_path, cache_dir):
    if not HAS_PIL or not os.path.exists(src_path):
        return src_path

    if not os.path.exists(cache_dir):
        os.makedirs(cache_dir)
    out_path = os.path.join(cache_dir, "clean_" + os.path.basename(src_path))
    if os.path.exists(out_path) and os.path.getmtime(out_path) >= os.path.getmtime(src_path):
        return out_path

    try:
        im = PilImage.open(src_path).convert("RGBA")
        w, h = im.size
        px = im.load()

        corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
        has_alpha_edge = any(c[3] < 245 for c in corners)

        if not has_alpha_edge:
            visited = bytearray(w * h)
            stack = []
            for x in range(w):
                for y in (0, h - 1):
                    r, g, b, _ = px[x, y]
                    if r > 242 and g > 242 and b > 242:
                        stack.append((x, y))
                        visited[y * w + x] = 1
            for y in range(h):
                for x in (0, w - 1):
                    idx = y * w + x
                    if not visited[idx]:
                        r, g, b, _ = px[x, y]
                        if r > 242 and g > 242 and b > 242:
                            stack.append((x, y))
                            visited[idx] = 1

            while stack:
                x, y = stack.pop()
                px[x, y] = (0, 0, 0, 0)
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < w and 0 <= ny < h:
                        nidx = ny * w + nx
                        if not visited[nidx]:
                            r, g, b, _ = px[nx, ny]
                            if r > 242 and g > 242 and b > 242:
                                visited[nidx] = 1
                                stack.append((nx, ny))

        bbox = im.getbbox()
        if bbox:
            im = im.crop(bbox)
        im.save(out_path)
        return out_path
    except Exception:
        return src_path


class GameRenderer(object):
    SPRITE_BASE = {
        "runner": (86, 130),
        "chaser": (94, 136),
        "ram": (118, 76),
        "barrier": (138, 92),
    }

    def __init__(self, images_dir, cache_dir):
        self.images_dir = images_dir
        self.cache_dir = cache_dir
        self.textures = self._load_textures()

    def _load_textures(self):
        names = {
            "runner": "runner.png",
            "chaser": "chaser.png",
            "ram": "ram_stick.png",
            "barrier": "barrier.png",
        }
        loaded = {}
        sprite_cache = os.path.join(self.cache_dir, "sprites")
        for key, filename in names.items():
            raw_path = os.path.join(self.images_dir, filename)
            if os.path.exists(raw_path):
                path = prepare_sprite_path(raw_path, sprite_cache)
                try:
                    img = CoreImage(path, mipmap=True)
                    tex = img.texture
                    tex.mag_filter = "linear"
                    tex.min_filter = "linear_mipmap_linear"
                    loaded[key] = tex
                except Exception:
                    try:
                        tex = CoreImage(path).texture
                        tex.mag_filter = "linear"
                        tex.min_filter = "linear"
                        loaded[key] = tex
                    except Exception:
                        loaded[key] = None
            else:
                loaded[key] = None
        return loaded

    def fit_sprite_size(self, key, scale, ui_scale):
        s = scale * ui_scale
        base_w, base_h = self.SPRITE_BASE[key]
        tex = self.textures.get(key)
        if tex and tex.height > 0:
            aspect = tex.width / float(tex.height)
            if key in ("ram", "barrier"):
                w = base_w * s
                h = w / max(0.25, aspect)
                if h > base_h * 1.35 * s:
                    h = base_h * 1.35 * s
                    w = h * aspect
                return w, h
            h = base_h * s
            w = h * aspect
            if w > base_w * 1.35 * s:
                w = base_w * 1.35 * s
                h = w / max(0.25, aspect)
            return w, h
        return base_w * s, base_h * s

    def draw_text_texture(self, text, font_size, color_rgba, x, y, pad_x=14, pad_y=8, bg_rgba=(0, 0, 0, 0.58)):
        lbl = CoreLabel(text=text, font_size=font_size, bold=True)
        lbl.refresh()
        tex = lbl.texture
        if not tex:
            return 0, 0
        w, h = tex.size
        if bg_rgba and bg_rgba[3] > 0:
            Color(*bg_rgba)
            Rectangle(pos=(x - pad_x, y - pad_y), size=(w + pad_x * 2, h + pad_y * 2))
        Color(*color_rgba)
        Rectangle(texture=tex, pos=(x, y), size=(w, h))
        return w, h

    def draw_runner(self, x, y, scale, ui_scale, run_anim, is_chaser=False):
        s = scale * ui_scale
        key = "chaser" if is_chaser else "runner"
        tex = self.textures[key]
        w, h = self.fit_sprite_size(key, scale, ui_scale)
        bob = abs(math.sin(run_anim)) * 9.0 * s

        Color(0, 0, 0, 0.38)
        Ellipse(pos=(x - w * 0.45, y - 8 * s), size=(w * 0.9, 18 * s))
        if is_chaser:
            Color(1.0, 0.22, 0.55, 0.32)
            Ellipse(pos=(x - w * 0.55, y - 12 * s), size=(w * 1.1, 24 * s))

        if tex:
            Color(1, 1, 1, 1)
            Rectangle(texture=tex, pos=(x - w * 0.5, y + bob), size=(w, h))
            return

        swing = math.sin(run_anim) * 14.0 * s
        Color(0.14, 0.16, 0.22, 1)
        Line(points=[x - 10 * s, y + 26 * s, x - 10 * s + swing, y + 2 * s], width=max(2, 6 * s))
        Line(points=[x + 10 * s, y + 26 * s, x + 10 * s - swing, y + 2 * s], width=max(2, 6 * s))

    def draw_ram_stick(self, x, y, scale, ui_scale, run_anim):
        s = scale * ui_scale
        tex = self.textures["ram"]
        w, h = self.fit_sprite_size("ram", scale, ui_scale)
        hover = math.sin(run_anim * 0.65 + x * 0.02) * 7.0 * s

        Color(0.18, 0.95, 0.72, 0.28)
        Ellipse(pos=(x - w * 0.52, y - 6 * s), size=(w * 1.04, 20 * s))

        if tex:
            Color(1, 1, 1, 1)
            Rectangle(texture=tex, pos=(x - w * 0.5, y + 6 * s + hover), size=(w, h))
            return

        Color(0.10, 0.85, 0.50, 1)
        Rectangle(pos=(x - w * 0.5, y + hover), size=(w, h * 0.7))

    def draw_barrier(self, x, y, scale, ui_scale):
        s = scale * ui_scale
        tex = self.textures["barrier"]
        w, h = self.fit_sprite_size("barrier", scale, ui_scale)

        Color(0.95, 0.35, 0.10, 0.26)
        Ellipse(pos=(x - w * 0.54, y - 8 * s), size=(w * 1.08, 22 * s))

        if tex:
            Color(1, 1, 1, 1)
            Rectangle(texture=tex, pos=(x - w * 0.5, y), size=(w, h))
            return

        Color(0.88, 0.22, 0.20, 1)
        Rectangle(pos=(x - w * 0.5, y), size=(w, h))

    def draw_start_overlay(self, widget, neon):
        s = widget.ui_scale()
        w_box, h_box = widget.width, widget.height

        Color(0.03, 0.04, 0.08, 0.62)
        Rectangle(pos=(0, 0), size=(w_box, h_box))

        card_w = min(w_box - 40 * s, 460 * s)
        card_h = min(h_box * 0.56, 360 * s)
        card_x = (w_box - card_w) * 0.5
        card_y = (h_box - card_h) * 0.52

        Color(0.09, 0.11, 0.18, 0.94)
        Rectangle(pos=(card_x, card_y), size=(card_w, card_h))
        Color(*neon)
        Line(rectangle=(card_x, card_y, card_w, card_h), width=max(1.5, 2.5 * s))

        title = u"RAM ALTMAN"
        title_fs = max(20, int(42 * s))
        lbl_title = CoreLabel(text=title, font_size=title_fs, bold=True)
        lbl_title.refresh()
        tw, th = lbl_title.texture.size if lbl_title.texture else (0, 0)
        self.draw_text_texture(
            title,
            title_fs,
            (0.35, 1.0, 0.72, 1),
            (w_box - tw) * 0.5,
            card_y + card_h - th - 28 * s,
            pad_x=0,
            pad_y=0,
            bg_rgba=(0, 0, 0, 0),
        )

        rules = (
            u"Собирай RAM (+16 GB)",
            u"Обходи красные барьеры",
            u"←/→, свайп или тап по краям",
        )
        rule_fs = max(13, int(20 * s))
        ry = card_y + card_h - th - 76 * s
        for line in rules:
            lbl = CoreLabel(text=line, font_size=rule_fs, bold=True)
            lbl.refresh()
            lw, lh = lbl.texture.size if lbl.texture else (0, 16)
            self.draw_text_texture(
                line,
                rule_fs,
                (0.92, 0.95, 1.0, 0.95),
                (w_box - lw) * 0.5,
                ry,
                pad_x=0,
                pad_y=0,
                bg_rgba=(0, 0, 0, 0),
            )
            ry -= lh + 14 * s

        btn_w = card_w - 72 * s
        btn_h = max(44, 60 * s)
        btn_x = (w_box - btn_w) * 0.5
        btn_y = card_y + 24 * s
        widget.start_btn_rect = (btn_x, btn_y, btn_w, btn_h)

        if widget.best_ram_gb > 0:
            best_fs = max(13, int(19 * s))
            best_txt = u"РЕКОРД: %d GB" % widget.best_ram_gb
            lbl_best = CoreLabel(text=best_txt, font_size=best_fs, bold=True)
            lbl_best.refresh()
            bw, _ = lbl_best.texture.size if lbl_best.texture else (0, 0)
            self.draw_text_texture(
                best_txt,
                best_fs,
                (1.0, 0.84, 0.45, 1),
                (w_box - bw) * 0.5,
                btn_y + btn_h + 14 * s,
                pad_x=0,
                pad_y=0,
                bg_rgba=(0, 0, 0, 0),
            )

        Color(0.12, 0.78, 0.52, 1)
        Rectangle(pos=(btn_x, btn_y), size=(btn_w, btn_h))
        Color(1, 1, 1, 0.9)
        Line(rectangle=(btn_x, btn_y, btn_w, btn_h), width=max(1.5, 2 * s))

        btn_fs = max(16, int(26 * s))
        btn_txt = u"ИГРАТЬ"
        lbl_btn = CoreLabel(text=btn_txt, font_size=btn_fs, bold=True)
        lbl_btn.refresh()
        bw, bh = lbl_btn.texture.size if lbl_btn.texture else (0, 0)
        self.draw_text_texture(
            btn_txt,
            btn_fs,
            (0.05, 0.08, 0.10, 1),
            btn_x + (btn_w - bw) * 0.5,
            btn_y + (btn_h - bh) * 0.5,
            pad_x=0,
            pad_y=0,
            bg_rgba=(0, 0, 0, 0),
        )

    def draw_gameover_overlay(self, widget, neon):
        s = widget.ui_scale()
        w_box, h_box = widget.width, widget.height

        Color(0.04, 0.02, 0.05, 0.65)
        Rectangle(pos=(0, 0), size=(w_box, h_box))

        card_w = min(w_box - 44 * s, 440 * s)
        card_h = min(h_box * 0.36, 250 * s)
        card_x = (w_box - card_w) * 0.5
        card_y = (h_box - card_h) * 0.5

        Color(0.11, 0.09, 0.16, 0.95)
        Rectangle(pos=(card_x, card_y), size=(card_w, card_h))
        Color(1.0, 0.28, 0.48, 1)
        Line(rectangle=(card_x, card_y, card_w, card_h), width=max(1.5, 2.5 * s))

        title = u"ДОГНАЛИ!"
        title_fs = max(20, int(36 * s))
        lbl_t = CoreLabel(text=title, font_size=title_fs, bold=True)
        lbl_t.refresh()
        tw, th = lbl_t.texture.size if lbl_t.texture else (0, 0)
        self.draw_text_texture(
            title,
            title_fs,
            (1.0, 0.38, 0.55, 1),
            (w_box - tw) * 0.5,
            card_y + card_h - th - 26 * s,
            pad_x=0,
            pad_y=0,
            bg_rgba=(0, 0, 0, 0),
        )

        score_txt = u"RAM: %d GB  |  РЕКОРД: %d GB" % (widget.ram_gb, widget.best_ram_gb)
        score_fs = max(14, int(20 * s))
        lbl_s = CoreLabel(text=score_txt, font_size=score_fs, bold=True)
        lbl_s.refresh()
        sw, sh = lbl_s.texture.size if lbl_s.texture else (0, 0)
        self.draw_text_texture(
            score_txt,
            score_fs,
            (0.35, 1.0, 0.72, 1),
            (w_box - sw) * 0.5,
            card_y + card_h - th - sh - 46 * s,
            pad_x=0,
            pad_y=0,
            bg_rgba=(0, 0, 0, 0),
        )

        hint_txt = u"Тап, ←/→ или Enter для рестарта"
        hint_fs = max(12, int(17 * s))
        lbl_h = CoreLabel(text=hint_txt, font_size=hint_fs, bold=True)
        lbl_h.refresh()
        hw, _ = lbl_h.texture.size if lbl_h.texture else (0, 0)
        self.draw_text_texture(
            hint_txt,
            hint_fs,
            (0.92, 0.95, 1.0, 0.9),
            (w_box - hw) * 0.5,
            card_y + 24 * s,
            pad_x=0,
            pad_y=0,
            bg_rgba=(0, 0, 0, 0),
        )

    def render_scene(self, widget, city_tuple):
        s = widget.ui_scale()
        w_box, h_box = widget.width, widget.height
        city_name, sky_top, sky_hor, win_col, neon = city_tuple
        hy = widget.horizon_y()

        widget.canvas.clear()
        with widget.canvas:
            steps = 8
            for i in range(steps):
                t = i / float(steps - 1)
                r = sky_top[0] + (sky_hor[0] - sky_top[0]) * t
                g = sky_top[1] + (sky_hor[1] - sky_top[1]) * t
                b = sky_top[2] + (sky_hor[2] - sky_top[2]) * t
                Color(r, g, b, 1)
                y0 = hy + (h_box - hy) * (i / float(steps))
                Rectangle(pos=(0, y0), size=(w_box, (h_box - hy) / float(steps) + 2))

            for b in widget.buildings:
                z = b["z"]
                bx = w_box * 0.5 + b["side"] * (w_box * (0.14 + 0.36 * z))
                bw = w_box * b["w"] * (0.45 + 0.75 * z)
                bh = h_box * b["h"] * (0.55 + 0.55 * z)
                Color(0.08, 0.09, 0.14, 1)
                Rectangle(pos=(bx - bw * 0.5, hy - 6 * s), size=(bw, bh))
                Color(*win_col)
                for r_i in range(4):
                    wy = hy + bh * (0.18 + 0.18 * r_i)
                    Rectangle(pos=(bx - bw * 0.28, wy), size=(bw * 0.56, max(2, bh * 0.06)))

            tl, tr = widget.road_edges_at_z(0.0)
            bl, br = widget.road_edges_at_z(1.0)
            Color(0.14, 0.16, 0.22, 1)
            Quad(points=[bl, 0, br, 0, tr, hy, tl, hy])

            Color(*neon)
            Line(points=[bl, 0, tl, hy], width=max(1.5, 3 * s))
            Line(points=[br, 0, tr, hy], width=max(1.5, 3 * s))

            for i in range(9):
                z = ((i + widget.road_phase) / 9.0) ** 1.4
                lx, rx = widget.road_edges_at_z(z)
                y = widget.z_to_y(z)
                Color(1, 1, 1, 0.12 + 0.25 * z)
                Line(points=[lx, y, rx, y], width=max(1, 2.5 * z * s))

            for div in (1.0 / 3.0, 2.0 / 3.0):
                x0 = tl + (tr - tl) * div
                x1 = bl + (br - bl) * div
                Color(0.95, 0.95, 1.0, 0.45)
                Line(points=[x0, hy, x1, 0], width=max(1.2, 2 * s))

            draw_list = [(e["z"], "ent", e) for e in widget.entities]
            player_z = 0.82
            draw_list.append((player_z, "player", None))

            if widget.chaser_visible_t > 0.03:
                chaser_z = 0.85 + 0.14 * (1.0 - widget.chase_gap)
                draw_list.append((chaser_z, "chaser", None))

            draw_list.sort(key=lambda item: item[0])

            for z, kind, data in draw_list:
                scale = 0.36 + 0.96 * (z ** 1.18)
                y = widget.z_to_y(z)
                if kind == "ent":
                    x = widget.lane_x_at_z(data["lane"], z)
                    if data["type"] == "ram":
                        self.draw_ram_stick(x, y, scale, s, widget.run_anim)
                    else:
                        self.draw_barrier(x, y, scale, s)
                elif kind == "chaser":
                    x = widget.lane_x_at_z(widget.lane, z)
                    offscreen_y = y - (1.0 - widget.chaser_visible_t) * 240.0 * s
                    self.draw_runner(x, offscreen_y, scale * 0.94, s, widget.run_anim, is_chaser=True)
                elif kind == "player":
                    x = widget.lane_x_at_z(widget.lane, z)
                    self.draw_runner(x, y, scale, s, widget.run_anim, is_chaser=False)

            if widget.flash > 0:
                Color(1.0, 0.3, 0.3, widget.flash * 0.25)
                Rectangle(pos=(0, 0), size=(w_box, h_box))

            if not widget.started:
                self.draw_start_overlay(widget, neon)
                return

            margin = max(12, 20 * s)
            ram_fs = max(16, int(26 * s))
            ram_text = u"RAM: %d GB" % widget.ram_gb
            lbl_ram = CoreLabel(text=ram_text, font_size=ram_fs, bold=True)
            lbl_ram.refresh()
            rw, rh = lbl_ram.texture.size if lbl_ram.texture else (0, 0)
            self.draw_text_texture(
                ram_text,
                ram_fs,
                (0.35, 1.0, 0.72, 1),
                w_box - rw - margin,
                h_box - rh - margin,
                pad_x=max(8, 12 * s),
                pad_y=max(5, 8 * s),
            )

            status_fs = max(13, int(19 * s))
            status_text = (
                u"ДОГНАЛИ! (←/→ или тап)"
                if widget.game_over
                else u"%s  |  ОТРЫВ: %d%%" % (city_name, int(widget.chase_gap * 100))
            )
            lbl_st = CoreLabel(text=status_text, font_size=status_fs, bold=True)
            lbl_st.refresh()
            _, sh = lbl_st.texture.size if lbl_st.texture else (0, 0)
            self.draw_text_texture(
                status_text,
                status_fs,
                (1, 1, 1, 0.95),
                margin,
                h_box - sh - margin,
                pad_x=max(8, 12 * s),
                pad_y=max(5, 8 * s),
            )

            if widget.game_over:
                self.draw_gameover_overlay(widget, neon)
