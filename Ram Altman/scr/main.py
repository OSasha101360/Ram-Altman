# -*- coding: utf-8 -*-
from __future__ import division

import os
import sys

from kivy.config import Config

IS_MOBILE = sys.platform in ("android", "ios") or ("ANDROID_ARGUMENT" in os.environ)

if not IS_MOBILE:
    Config.set("graphics", "resizable", "1")
    Config.set("graphics", "width", "540")
    Config.set("graphics", "height", "960")

from kivy.app import App
from kivy.core.window import Window

from game import RamAltmanRunner


class RamAltmanApp(App):
    def build(self):
        Window.clearcolor = (0.05, 0.05, 0.08, 1)
        self.runner = RamAltmanRunner()
        return self.runner

    def on_stop(self):
        runner = getattr(self, "runner", None)
        if runner is not None:
            runner.cleanup()


if __name__ == "__main__":
    RamAltmanApp().run()
