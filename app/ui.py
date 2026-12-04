"""FitIndex UI — Kivy screens and widgets.

Screens: Splash → Input → Result → History
Light theme with soft mint-green gradient background.
Animations: screen slides, button press, result fade-in.
Loading indicators via Clock. Export to CSV in user_data_dir.
"""
from __future__ import annotations

import os
import time

from kivy.animation import Animation
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Rectangle
from kivy.graphics.texture import Texture
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen, ScreenManager, SlideTransition
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.utils import platform

from app import core
from app import theme as T

# --- Paths ---
_BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICON_PATH = os.path.join(_BASE, 'assets', 'icon.png')

# --- Category color map ---
CAT_CLR = {
    'under': T.c_under,
    'normal': T.c_normal,
    'over': T.c_over,
    'obese': T.c_obese,
}

# --- Secondary button bg ---
SEC_BG = (0.88, 0.94, 0.91, 1)


# --- Helpers ---

def _grad_tex(top: tuple, bot: tuple) -> Texture:
    """Create a 1x256 vertical gradient texture."""
    tex = Texture.create(size=(1, 256), colorfmt='rgba')
    buf = bytearray()
    for i in range(256):
        t = i / 255.0
        r = int((bot[0] * (1 - t) + top[0] * t) * 255)
        g = int((bot[1] * (1 - t) + top[1] * t) * 255)
        b = int((bot[2] * (1 - t) + top[2] * t) * 255)
        buf.extend([r, g, b, 255])
    tex.blit_buffer(bytes(buf), colorfmt='rgba')
    return tex


def _lbl(text: str, fs: float = T.f_body,
         color: tuple = T.txt_main, h: float = 40, **kw) -> Label:
    """Factory: label with fixed height."""
    return Label(
        text=text, font_size=sp(fs), color=color,
        size_hint_y=None, height=dp(h), **kw
    )


def _btn(text: str, bg: tuple = T.acc, fg: tuple = T.txt_w,
         fs: float = T.f_body, h: float = T.btn_h, **kw) -> Button:
    """Factory: flat button with press animation."""
    b = Button(
        text=text, font_size=sp(fs), color=fg,
        size_hint_y=None, height=dp(h),
        background_normal='', background_down='',
        background_color=bg, **kw
    )
    b.bind(on_press=lambda w: Animation(opacity=0.7, duration=0.08).start(w))
    b.bind(on_release=lambda w: Animation(opacity=1.0, duration=0.12).start(w))
    return b


def _inp(hint: str, **kw) -> TextInput:
    """Factory: text input for numeric entry."""
    return TextInput(
        hint_text=hint, font_size=sp(T.f_body),
        size_hint_y=None, height=dp(T.inp_h),
        multiline=False, input_filter='float',
        foreground_color=T.txt_main,
        background_color=(0.96, 0.99, 0.97, 1),
        padding=[dp(14), dp(12)],
        **kw
    )


def _spacer(h: float = T.sp_m) -> Widget:
    """Factory: fixed-height spacer widget."""
    return Widget(size_hint_y=None, height=dp(h))


def _navigate(screen: str, direction: str = 'left'):
    """Switch screen with slide transition."""
    sm = App.get_running_app().root
    sm.transition.direction = direction
    sm.current = screen


# --- Gradient background ---

class GradientBg(BoxLayout):
    """BoxLayout with a vertical gradient background."""

    def __init__(self, top: tuple = T.bg_top, bot: tuple = T.bg_bot, **kw):
        super().__init__(**kw)
        tex = _grad_tex(top, bot)
        with self.canvas.before:
            self._rect = Rectangle(
                pos=self.pos, size=self.size, texture=tex
            )
        self.bind(pos=self._upd, size=self._upd)

    def _upd(self, *_):
        self._rect.pos = self.pos
        self._rect.size = self.size


# --- Splash screen ---

class SplashScreen(Screen):
    """App splash screen with icon and loading text."""

    def __init__(self, **kw):
        super().__init__(**kw)
        root = GradientBg(orientation='vertical')

        root.add_widget(_spacer(T.sp_xl * 2))

        if os.path.exists(ICON_PATH):
            root.add_widget(Image(
                source=ICON_PATH,
                size_hint=(None, None),
                size=(dp(120), dp(120)),
                pos_hint={'center_x': 0.5},
            ))
            root.add_widget(_spacer(T.sp_m))

        root.add_widget(_lbl('FitIndex', fs=T.f_title + 6, h=56))
        root.add_widget(_lbl('BMI Tracker', fs=T.f_body,
                             color=T.txt_sub, h=30))
        root.add_widget(_spacer(T.sp_m))

        self.loadLbl = _lbl('Loading...', fs=T.f_small,
                            color=T.txt_sub, h=24)
        root.add_widget(self.loadLbl)

        root.add_widget(_spacer(T.sp_xl * 2))
        self.add_widget(root)

    def on_enter(self):
        """Pulse loading text, then go to input."""
        anim = (Animation(opacity=0.3, duration=0.4)
                + Animation(opacity=1.0, duration=0.4))
        anim.repeat = True
        anim.start(self.loadLbl)
        Clock.schedule_once(self._go_input, 1.5)

    def _go_input(self, _):
        _navigate('input', 'up')


# --- Input screen ---

class InputScreen(Screen):
    """Weight + height entry screen."""

    def __init__(self, **kw):
        super().__init__(**kw)
        root = GradientBg(
            orientation='vertical',
            padding=dp(T.sp_l), spacing=dp(T.sp_s)
        )

        # --- Header ---
        root.add_widget(_spacer(T.sp_xl))
        root.add_widget(_lbl('FitIndex', fs=T.f_title, h=48))
        root.add_widget(_lbl('BMI Calculator', fs=T.f_small,
                             color=T.txt_sub, h=24))
        root.add_widget(_spacer(T.sp_l))

        # --- Weight ---
        root.add_widget(_lbl('Weight (kg)', fs=T.f_small,
                             color=T.txt_sub, h=28))
        self.wIn = _inp('e.g. 70')
        root.add_widget(self.wIn)

        root.add_widget(_spacer(T.sp_m))

        # --- Height ---
        root.add_widget(_lbl('Height (cm)', fs=T.f_small,
                             color=T.txt_sub, h=28))
        self.hIn = _inp('e.g. 175')
        root.add_widget(self.hIn)

        # --- Error label ---
        self.errLbl = _lbl('', fs=T.f_small, color=T.c_obese, h=0)
        root.add_widget(self.errLbl)

        root.add_widget(_spacer(T.sp_l))

        # --- Buttons ---
        self.calcBtn = _btn('Calculate')
        self.calcBtn.bind(on_release=self._on_calc)
        root.add_widget(self.calcBtn)

        root.add_widget(_spacer(T.sp_s))

        self.histBtn = _btn('History', bg=SEC_BG, fg=T.acc_d)
        self.histBtn.bind(on_release=lambda _: _navigate('history', 'left'))
        root.add_widget(self.histBtn)

        root.add_widget(_spacer(T.sp_xl))
        self.add_widget(root)

    def _on_calc(self, _):
        """Handle Calculate — validate, compute, navigate."""
        try:
            weight = core.parse_input(self.wIn.text, 'Weight')
            h_cm = core.parse_input(self.hIn.text, 'Height')
            h_m = core.cm_to_m(h_cm)
            result = core.evaluate(weight, h_m)
        except (ValueError, TypeError) as e:
            self.errLbl.text = str(e)
            self.errLbl.height = dp(24)
            return
        self.errLbl.text = ''
        self.errLbl.height = 0
        app = App.get_running_app()
        app.last_result = result
        app.last_weight = weight
        app.last_height = h_m
        _navigate('result', 'left')

    def on_enter(self):
        """Clear error when returning to this screen."""
        self.errLbl.text = ''
        self.errLbl.height = 0


# --- Result screen ---

class ResultScreen(Screen):
    """BMI result display screen."""

    def __init__(self, **kw):
        super().__init__(**kw)
        root = GradientBg(
            orientation='vertical',
            padding=dp(T.sp_l), spacing=dp(T.sp_s)
        )

        root.add_widget(_spacer(T.sp_xl))
        root.add_widget(_lbl('Your BMI', fs=T.f_h, color=T.txt_sub, h=32))
        root.add_widget(_spacer(T.sp_m))

        # --- BMI value ---
        self.bmiVal = _lbl('', fs=56, color=T.txt_main, h=72)
        root.add_widget(self.bmiVal)

        # --- Category ---
        self.catLbl = _lbl('', fs=T.f_h, h=36)
        root.add_widget(self.catLbl)

        root.add_widget(_spacer(T.sp_l))

        # --- Details ---
        self.rangeLbl = _lbl('', fs=T.f_body, color=T.txt_sub, h=28)
        root.add_widget(self.rangeLbl)

        self.idealLbl = _lbl('', fs=T.f_body, color=T.txt_sub, h=28)
        root.add_widget(self.idealLbl)

        self.diffLbl = _lbl('', fs=T.f_small, color=T.txt_sub, h=24)
        root.add_widget(self.diffLbl)

        root.add_widget(_spacer(T.sp_l))

        # --- Save ---
        self.saveBtn = _btn('Save')
        self.saveBtn.bind(on_release=self._on_save)
        root.add_widget(self.saveBtn)

        root.add_widget(_spacer(T.sp_s))

        # --- Export ---
        self.exportBtn = _btn('Export', bg=SEC_BG, fg=T.acc_d)
        self.exportBtn.bind(on_release=self._on_export)
        root.add_widget(self.exportBtn)

        root.add_widget(_spacer(T.sp_s))

        # --- Back ---
        self.backBtn = _btn('Back', bg=SEC_BG, fg=T.acc_d)
        self.backBtn.bind(on_release=lambda _: _navigate('input', 'right'))
        root.add_widget(self.backBtn)

        root.add_widget(_spacer(T.sp_s))

        # --- History ---
        self.histBtn = _btn('History', bg=SEC_BG, fg=T.acc_d)
        self.histBtn.bind(on_release=lambda _: _navigate('history', 'left'))
        root.add_widget(self.histBtn)

        root.add_widget(_spacer(T.sp_xl))
        self.add_widget(root)

        self._saved = False

    def on_enter(self):
        """Populate result labels with fade-in animation."""
        app = App.get_running_app()
        r = app.last_result
        if r is None:
            _navigate('input', 'right')
            return

        self.bmiVal.text = core.format_bmi(r.bmi)
        self.catLbl.text = r.category
        self.catLbl.color = CAT_CLR.get(r.key, T.txt_main)

        lo, hi = core.healthy_range(app.last_height)
        self.rangeLbl.text = f'Healthy range: {lo:.1f} - {hi:.1f} kg'

        iw = core.ideal_weight(app.last_height)
        self.idealLbl.text = f'Ideal weight: {iw:.1f} kg'

        diff = core.bmi_difference(r.bmi)
        if abs(diff) < 0.05:
            self.diffLbl.text = 'Within healthy range'
            self.diffLbl.color = T.c_normal
        elif diff < 0:
            self.diffLbl.text = f'{abs(diff):.1f} below normal'
            self.diffLbl.color = T.c_under
        else:
            self.diffLbl.text = f'{diff:.1f} above normal'
            self.diffLbl.color = T.c_over

        self._saved = False
        self.saveBtn.text = 'Save'
        self.saveBtn.disabled = False
        self.exportBtn.text = 'Export'
        self.exportBtn.disabled = False

        # --- Fade-in animations ---
        for w in [self.bmiVal, self.catLbl,
                  self.rangeLbl, self.idealLbl, self.diffLbl]:
            w.opacity = 0
        Animation(opacity=1, duration=0.5, t='out_quad').start(self.bmiVal)
        (Animation(opacity=0, duration=0.15)
         + Animation(opacity=1, duration=0.5, t='out_quad')).start(self.catLbl)
        for w in [self.rangeLbl, self.idealLbl, self.diffLbl]:
            (Animation(opacity=0, duration=0.3)
             + Animation(opacity=1, duration=0.4)).start(w)

    def _on_save(self, _):
        """Save with loading indicator via Clock."""
        if self._saved:
            return
        self.saveBtn.text = 'Saving...'
        self.saveBtn.disabled = True
        Clock.schedule_once(self._do_save)

    def _do_save(self, _):
        """Perform save (scheduled by Clock to avoid UI freeze)."""
        app = App.get_running_app()
        try:
            core.save_entry(app.last_weight, app.last_height)
            self._saved = True
            self.saveBtn.text = 'Saved!'
        except Exception:
            self.saveBtn.text = 'Error saving'
            self.saveBtn.disabled = False

    def _on_export(self, _):
        """Export result to CSV with loading indicator."""
        self.exportBtn.text = 'Exporting...'
        self.exportBtn.disabled = True
        Clock.schedule_once(self._do_export)

    def _do_export(self, _):
        """Perform export (scheduled by Clock)."""
        app = App.get_running_app()
        try:
            core.export_result(
                app.last_weight, app.last_height,
                app.last_result, app.user_data_dir
            )
            self.exportBtn.text = 'Exported!'
        except Exception:
            self.exportBtn.text = 'Export failed'
        Clock.schedule_once(self._reset_export, 2)

    def _reset_export(self, _):
        self.exportBtn.text = 'Export'
        self.exportBtn.disabled = False


# --- History screen ---

class HistoryScreen(Screen):
    """Measurement history list screen."""

    def __init__(self, **kw):
        super().__init__(**kw)
        root = GradientBg(
            orientation='vertical',
            padding=dp(T.sp_l), spacing=dp(T.sp_s)
        )

        root.add_widget(_spacer(T.sp_m))
        root.add_widget(_lbl('History', fs=T.f_title, h=44))
        root.add_widget(_spacer(T.sp_m))

        # --- Scrollable list ---
        self.sv = ScrollView(size_hint=(1, 1))
        self.lst = BoxLayout(
            orientation='vertical', size_hint_y=None,
            spacing=dp(8), padding=[0, dp(4), 0, dp(4)]
        )
        self.lst.bind(minimum_height=self.lst.setter('height'))
        self.sv.add_widget(self.lst)
        root.add_widget(self.sv)

        root.add_widget(_spacer(T.sp_m))

        # --- Export CSV ---
        self.expBtn = _btn('Export CSV', bg=SEC_BG, fg=T.acc_d)
        self.expBtn.bind(on_release=self._on_export)
        root.add_widget(self.expBtn)

        root.add_widget(_spacer(T.sp_s))

        # --- Clear ---
        self.clrBtn = _btn('Clear History', bg=T.c_obese)
        self.clrBtn.bind(on_release=self._on_clear)
        root.add_widget(self.clrBtn)

        root.add_widget(_spacer(T.sp_s))

        # --- Back ---
        self.backBtn = _btn('Back', bg=SEC_BG, fg=T.acc_d)
        self.backBtn.bind(on_release=lambda _: _navigate('input', 'right'))
        root.add_widget(self.backBtn)

        root.add_widget(_spacer(T.sp_m))
        self.add_widget(root)

    def on_enter(self):
        """Show loading, then build history list via Clock."""
        self.lst.clear_widgets()
        self.lst.add_widget(_lbl(
            'Loading...', fs=T.f_body, color=T.txt_sub, h=48
        ))
        Clock.schedule_once(self._load)

    def _load(self, _):
        """Load history entries (scheduled by Clock)."""
        self.lst.clear_widgets()
        entries = core.load_history()
        if not entries:
            self.lst.add_widget(_lbl(
                'No measurements yet',
                fs=T.f_body, color=T.txt_sub, h=48
            ))
            return
        for e in reversed(entries):
            self.lst.add_widget(self._mk_entry(e))

    def _mk_entry(self, e: core.HistoryEntry) -> BoxLayout:
        """Build a single history entry row."""
        box = BoxLayout(
            orientation='vertical', size_hint_y=None,
            height=dp(58), spacing=dp(2)
        )

        ts = core.format_timestamp(e.timestamp)
        clr = CAT_CLR.get(e.key, T.txt_main)

        row1 = BoxLayout(size_hint_y=None, height=dp(24))
        row1.add_widget(_lbl(ts, fs=T.f_small, color=T.txt_sub, h=24))
        row1.add_widget(_lbl(
            f'BMI {core.format_bmi(e.bmi)}',
            fs=T.f_small, color=T.txt_main, h=24
        ))
        box.add_widget(row1)

        row2 = BoxLayout(size_hint_y=None, height=dp(24))
        row2.add_widget(_lbl(e.category, fs=T.f_small, color=clr, h=24))
        row2.add_widget(_lbl(
            f'{e.weight_kg:.1f} kg / {e.height_m:.2f} m',
            fs=T.f_small, color=T.txt_sub, h=24
        ))
        box.add_widget(row2)

        return box

    def _on_clear(self, _):
        """Clear all history with loading indicator."""
        self.clrBtn.text = 'Clearing...'
        self.clrBtn.disabled = True
        Clock.schedule_once(self._do_clear)

    def _do_clear(self, _):
        """Perform clear (scheduled by Clock)."""
        core.clear_history()
        self.clrBtn.text = 'Clear History'
        self.clrBtn.disabled = False
        self._load(None)

    def _on_export(self, _):
        """Export history to CSV with loading indicator."""
        self.expBtn.text = 'Exporting...'
        self.expBtn.disabled = True
        Clock.schedule_once(self._do_export)

    def _do_export(self, _):
        """Perform export (scheduled by Clock)."""
        app = App.get_running_app()
        try:
            core.export_history(app.user_data_dir)
            self.expBtn.text = 'Exported!'
        except Exception:
            self.expBtn.text = 'Export failed'
        Clock.schedule_once(self._reset_export, 2)

    def _reset_export(self, _):
        self.expBtn.text = 'Export CSV'
        self.expBtn.disabled = False


# --- App ---

class FitIndexApp(App):
    """Main FitIndex application."""

    def __init__(self, **kw):
        super().__init__(**kw)
        self.last_result = None
        self.last_weight = 0.0
        self.last_height = 0.0

    def build(self):
        self.title = 'FitIndex'
        if platform == 'android':
            Window.softinput_mode = 'below_target'
        else:
            Window.size = (360, 640)
        Window.clearcolor = T.bg_bot[:3]

        sm = ScreenManager(transition=SlideTransition(duration=0.3))
        sm.add_widget(SplashScreen(name='splash'))
        sm.add_widget(InputScreen(name='input'))
        sm.add_widget(ResultScreen(name='result'))
        sm.add_widget(HistoryScreen(name='history'))
        sm.current = 'splash'
        return sm
