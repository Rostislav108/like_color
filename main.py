# -*- coding: utf-8 -*-
"""Like Color — карта дня.

Раз в сутки (по дате на устройстве) приложение случайно выбирает одну из шести
карт. На старте видна рубашка: касание переворачивает карту и показывает
выбранного зверя и текст с цветом удачи. Следующее касание прячет текст,
ещё одно — снова показывает.
"""

import json
import os
import random
from datetime import date

from kivy.animation import Animation
from kivy.app import App
from kivy.clock import Clock
from kivy.graphics import PopMatrix, PushMatrix, Scale, Translate
from kivy.properties import NumericProperty
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.image import Image
from kivy.uix.label import Label

# файл, текст
CARDS = [
    ("1_swan.png",
     "Карта — белый лебедь. Ваш цвет удачи на сегодня — белый. Желаем успехов и ждём вас завтра."),
    ("2_canary.png",
     "Карта — жёлтая канарейка. Ваш цвет удачи на сегодня — жёлтый. Желаем успехов и ждём вас завтра."),
    ("3_frog.png",
     "Карта — зелёная лягушка. Ваш цвет удачи на сегодня — зелёный. Желаем успехов и ждём вас завтра."),
    ("4_rooster.png",
     "Карта — красный петух. Ваш цвет удачи на сегодня — красный. Желаем успехов и ждём вас завтра."),
    ("5_raven.png",
     "Карта — чёрный ворон. Ваш цвет удачи на сегодня — чёрный. Желаем успехов и ждём вас завтра."),
    ("6_crab.png",
     "Карта — голубой краб. Ваш цвет удачи на сегодня — голубой. Желаем успехов и ждём вас завтра."),
]
BACK = "7_back.png"
CLOTH = "cloth.png"

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")


def asset(name):
    """Возвращает полный путь к файлу из папки assets."""
    return os.path.join(ASSETS, name)


def today():
    """Сегодняшняя дата в локальном времени устройства."""
    return date.today().isoformat()


def load_state(path):
    """Читает сохранённое состояние (дата, номер карты, перевёрнута ли)."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            return data
    except (OSError, ValueError):
        pass
    return {}


def save_state(path, state):
    """Сохраняет состояние на диск."""
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False)
    except OSError:
        pass


def ensure_today(state_path):
    """Если день сменился — выбирает новую случайную карту."""
    state = load_state(state_path)
    if state.get("date") != today() or "index" not in state:
        state = {
            "date": today(),
            "index": random.randrange(len(CARDS)),
            "flipped": False,
        }
        save_state(state_path, state)
    return state


class FlipCard(Image):
    """Карта, которая переворачивается вокруг вертикальной оси."""

    scale_x = NumericProperty(1.0)
    lift = NumericProperty(1.0)

    def __init__(self, back_path, **kwargs):
        super().__init__(source=back_path, allow_stretch=True, keep_ratio=True, **kwargs)
        with self.canvas.before:
            self._push = PushMatrix()
            self._t1 = Translate(0, 0, 0)
            self._sc = Scale(1, 1, 1)
            self._t2 = Translate(0, 0, 0)
        with self.canvas.after:
            self._pop = PopMatrix()
        self.bind(pos=self._sync, size=self._sync, scale_x=self._apply_scale,
                  lift=self._apply_scale)
        self._sync()

    def _sync(self, *args):
        cx = self.x + self.width / 2.0
        cy = self.y + self.height / 2.0
        self._t1.xy = (cx, cy)
        self._t2.xy = (-cx, -cy)

    def _apply_scale(self, *args):
        self._sc.x = max(self.scale_x, 0.01)
        self._sc.y = self.lift

    def flip(self, face_src, duration=1.2):
        """Переворачивает карту: рубашка -> лицо (полный оборот за 1,2 с)."""
        half = duration / 2.0
        anim_out = Animation(scale_x=0.02, lift=1.06, d=half, t="in_out_sine")
        anim_in = Animation(scale_x=1.0, lift=1.0, d=half, t="in_out_sine")

        def on_out(*args):
            self.source = face_src
            anim_in.start(self)

        anim_out.bind(on_complete=on_out)
        anim_out.start(self)


class Root(FloatLayout):
    """Экран приложения."""

    def __init__(self, state_path, **kwargs):
        super().__init__(**kwargs)
        self.state_path = state_path
        self.state = ensure_today(state_path)
        self.flipped = False

        self.bg = Image(source=asset(CLOTH), allow_stretch=True, keep_ratio=False,
                        size_hint=(1, 1))
        self.add_widget(self.bg)

        self.card = FlipCard(asset(BACK), size_hint=(None, None))
        self.add_widget(self.card)

        self.label = Label(text="", font_size=30, bold=True, color=(1, 1, 1, 1),
                           outline_color=(0, 0, 0, 1), outline_width=2,
                           halign="center", valign="middle", opacity=0,
                           size_hint=(None, None))
        self.add_widget(self.label)

        self.bind(size=self._layout)
        self._layout()
        self._apply_state()

    # ------------- вёрстка -------------
    def _layout(self, *args):
        w, h = self.size
        ch = h * 0.60
        cw = ch * 960.0 / 1728.0
        self.card.size = (cw, ch)
        self.card.pos = ((w - cw) / 2.0, h - ch - h * 0.04)

        lw, lh = w * 0.92, h * 0.33
        self.label.size = (lw, lh)
        self.label.pos = (w * 0.04, h * 0.015)
        self.label.text_size = (lw, lh)
        self._fit_font()

    def _fit_font(self):
        """Подбирает максимальный шрифт, при котором текст занимает всё место под картой."""
        lw, lh = self.label.size
        if not self.label.text:
            return
        self.label.text_size = (lw, None)
        size = lh
        while size > 8:
            self.label.font_size = size
            self.label.texture_update()
            tw, th = self.label.texture_size
            if th <= lh and tw <= lw:
                break
            size -= 2
        self.label.font_size = size
        self.label.text_size = (lw, lh)
        self.label.texture_update()

    # ------------- состояние -------------
    def _apply_state(self):
        idx = self.state.get("index", 0)
        face, text = CARDS[idx]
        self.label.text = text
        self._fit_font()
        if self.state.get("flipped"):
            self.flipped = True
            self.card.source = asset(face)
            self.label.opacity = 0
        else:
            self.flipped = False
            self.card.source = asset(BACK)
            self.label.opacity = 0

    def refresh_day(self):
        """Вызывается при возврате в приложение: проверяет, не наступил ли новый день."""
        state = ensure_today(self.state_path)
        if state != self.state:
            self.state = state
            self._apply_state()

    # ------------- касания -------------
    def _start_flip(self):
        idx = self.state.get("index", 0)
        face, text = CARDS[idx]
        self.flipped = True
        self.label.text = text
        self._fit_font()
        self.card.flip(asset(face))
        self.state["flipped"] = True
        save_state(self.state_path, self.state)
        Clock.schedule_once(self._show_text, 1.2)

    def _show_text(self, *args):
        Animation(opacity=1, d=0.25).start(self.label)

    def _toggle_text(self):
        target = 0 if self.label.opacity > 0.5 else 1
        Animation(opacity=target, d=0.2).start(self.label)

    def on_touch_down(self, touch):
        if not self.flipped:
            if self.card.collide_point(*touch.pos):
                self._start_flip()
            return True
        self._toggle_text()
        return True


class LikeColorApp(App):
    """Приложение Like Color."""

    def build(self):
        self.title = "Like Color"
        state_path = os.path.join(self.user_data_dir, "state.json")
        self.screen = Root(state_path)
        return self.screen

    def on_resume(self):
        if hasattr(self, "screen"):
            self.screen.refresh_day()


if __name__ == "__main__":
    LikeColorApp().run()
