# -*- coding: utf-8 -*-
"""
Translate Vietnamese - chay ngam tren khay he thong (Windows).
Quen bat bo go, go ra "bor vofng owr casi refn ddi nhes"?  Ctrl+A  ->  nhan phim tat
-> app tu doi thanh "bỏ vòng ở cái rèn đi nhé" ngay tai cho.
Created by Hari  |  https://github.com/3DSixStudio/Translate-Vietnamese
"""

import os
import sys
import json
import time
import threading
import subprocess

from PySide6.QtCore import Qt, QObject, QThread, Signal, QTimer, QUrl
from PySide6.QtGui import QIcon, QKeySequence, QDesktopServices, QAction, QPixmap
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QLineEdit,
    QPushButton, QCheckBox, QRadioButton, QButtonGroup, QPlainTextEdit, QFrame, QScrollArea,
    QSystemTrayIcon, QMenu, QMessageBox, QGraphicsDropShadowEffect,
)
from PySide6.QtGui import QColor

import vn_engine
import winsys
import updater

FROZEN = getattr(sys, "frozen", False)
APP_DIR = os.path.dirname(sys.executable) if FROZEN else os.path.dirname(os.path.abspath(__file__))
RES_DIR = getattr(sys, "_MEIPASS", APP_DIR)
APP_NAME = "Translate Vietnamese"
APP_AUTHOR = "Hari"
SERVER_NAME = "3DSix.TranslateVietnamese"

SETTINGS_DIR = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "TranslateVietnamese")
SETTINGS_FILE = os.path.join(SETTINGS_DIR, "settings.json")


def read_version():
    try:
        with open(os.path.join(RES_DIR, "version.txt"), "r", encoding="utf-8") as f:
            return f.read().strip()
    except Exception:
        return "?"


APP_VERSION = read_version()

DEFAULTS = {
    "enabled": True,
    "hk_mods": winsys.MOD_CONTROL | winsys.MOD_SHIFT,
    "hk_vk": 0x20,                       # Space
    "hk_text": "Ctrl+Shift+Space",
    "auto_select": True,
    "restore_clipboard": True,
    "notify": True,
    "new_style": False,
    "exceptions": "Hari",
    "auto_update_check": True,
}


def load_settings():
    data = dict(DEFAULTS)
    first = True
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            data.update(json.load(f))
            first = False
    except Exception:
        pass
    return data, first


def save_settings(data):
    try:
        os.makedirs(SETTINGS_DIR, exist_ok=True)
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=1, ensure_ascii=False)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Style (cung tong mau voi Render Batch)
# ---------------------------------------------------------------------------
PURPLE = "#7c5cff"
ORANGE = "#ff9f43"
GREEN = "#22c08a"
RED = "#ff5b6e"
SUB = "#8b90a5"

STYLE = """
* { font-family:'Segoe UI', 'Inter', sans-serif; font-size:10pt; color:#1f2333; }
QMainWindow, QWidget#root { background:#f4f5fa; }
QScrollArea { background:transparent; border:none; }
QToolTip { background:#1f2333; color:#ffffff; border:none; padding:4px 8px; }
QFrame#card { background:#ffffff; border-radius:16px; }
QLabel#h1 { font-size:15pt; font-weight:800; }
QLabel#h2 { font-size:11pt; font-weight:800; }
QLabel#sub { color:#8b90a5; }
QLabel#step { background:#f1edff; color:#7c5cff; font-weight:800; border-radius:13px; }
QLabel#chip { background:#f6f7fb; border:1px solid #eceef5; border-radius:9px; padding:4px 10px; color:#6b7086; }
QLabel#chipOn { background:#e8f8f1; border:1px solid #c9eedd; border-radius:9px; padding:4px 10px;
    color:#169a6d; font-weight:700; }
QLabel#chipOff { background:#fff0f2; border:1px solid #ffd3da; border-radius:9px; padding:4px 10px;
    color:#e04358; font-weight:700; }
QLabel#kbd { background:#ffffff; border:1px solid #dfe2ec; border-bottom:3px solid #dfe2ec;
    border-radius:6px; padding:2px 8px; font-weight:700; color:#1f2333; }
QPlainTextEdit, QLineEdit { background:#f7f8fc; border:1px solid #eceef5; border-radius:10px; padding:8px; }
QPlainTextEdit:focus, QLineEdit:focus { border-color:#7c5cff; background:#ffffff; }
QPlainTextEdit#out { background:#f6f4ff; border-color:#e4ddff; }
QLineEdit#hotkey { font-weight:700; padding:8px 12px; }
QPushButton { background:#ffffff; border:1px solid #e3e5ee; border-radius:10px; padding:8px 14px; font-weight:600; }
QPushButton:hover { border-color:#7c5cff; color:#7c5cff; }
QPushButton:disabled { color:#b4b8c8; }
QPushButton#primary { background:qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #7c5cff, stop:1 #9d7bff);
    color:#ffffff; border:none; }
QPushButton#primary:hover { background:#6a48f5; color:#ffffff; }
QCheckBox, QRadioButton { spacing:8px; padding:3px 0; }
QCheckBox::indicator, QRadioButton::indicator { width:18px; height:18px; }
QCheckBox::indicator { border:1.5px solid #cfd3e1; border-radius:5px; background:#ffffff; }
QCheckBox::indicator:checked { background:#7c5cff; border-color:#7c5cff; image:url(CHECK_SVG); }
QRadioButton::indicator { border:1.5px solid #cfd3e1; border-radius:9px; background:#ffffff; }
QRadioButton::indicator:checked { background:qradialgradient(cx:0.5,cy:0.5,radius:0.5,fx:0.5,fy:0.5,
    stop:0 #7c5cff, stop:0.45 #7c5cff, stop:0.55 #ffffff, stop:1 #ffffff); border-color:#7c5cff; }
QCheckBox#bigToggle { font-weight:700; }
QFrame#sep { background:#eceef5; max-height:1px; min-height:1px; }
QMenu { background:#ffffff; border:1px solid #eceef5; border-radius:8px; padding:4px; }
QMenu::item { padding:6px 18px; border-radius:6px; }
QMenu::item:selected { background:#f1edff; color:#7c5cff; }
"""


def build_style():
    chk = os.path.join(RES_DIR, "ui", "check.svg").replace("\\", "/")
    return STYLE.replace("CHECK_SVG", chk)


def card(title=None, sub=None):
    f = QFrame()
    f.setObjectName("card")
    sh = QGraphicsDropShadowEffect(f)
    sh.setBlurRadius(24)
    sh.setOffset(0, 4)
    sh.setColor(QColor(31, 35, 51, 18))
    f.setGraphicsEffect(sh)
    lay = QVBoxLayout(f)
    lay.setContentsMargins(20, 16, 20, 18)
    lay.setSpacing(10)
    if title:
        t = QLabel(title)
        t.setObjectName("h2")
        lay.addWidget(t)
    if sub:
        s = QLabel(sub)
        s.setObjectName("sub")
        s.setWordWrap(True)
        lay.addWidget(s)
    return f, lay


def kbd(text):
    lb = QLabel(text)
    lb.setObjectName("kbd")
    return lb


# ---------------------------------------------------------------------------
# Hotkey capture
# ---------------------------------------------------------------------------
_MOD_KEYS = {Qt.Key_Control, Qt.Key_Shift, Qt.Key_Alt, Qt.Key_Meta, Qt.Key_AltGr, Qt.Key_CapsLock}


class HotkeyEdit(QLineEdit):
    captured = Signal(int, int, str)
    focus_changed = Signal(bool)

    def __init__(self):
        super().__init__()
        self.setObjectName("hotkey")
        self.setReadOnly(True)
        self.setPlaceholderText("Bấm vào đây rồi nhấn phím / tổ hợp phím…")
        self.setToolTip("Bấm vào ô rồi nhấn phím tắt mới (vd: F8, Pause, Ctrl+Shift+Space)")

    def focusInEvent(self, e):
        super().focusInEvent(e)
        self._old = self.text()
        self.setText("")
        self.focus_changed.emit(True)

    def focusOutEvent(self, e):
        super().focusOutEvent(e)
        if not self.text():
            self.setText(getattr(self, "_old", ""))
        self.focus_changed.emit(False)

    def keyPressEvent(self, e):
        key = e.key()
        if key in _MOD_KEYS:
            return
        if key == Qt.Key_Escape and not e.modifiers():
            self.clearFocus()
            return
        vk = e.nativeVirtualKey()
        if not vk:
            return
        qm = e.modifiers()
        mods = 0
        if qm & Qt.ControlModifier:
            mods |= winsys.MOD_CONTROL
        if qm & Qt.ShiftModifier:
            mods |= winsys.MOD_SHIFT
        if qm & Qt.AltModifier:
            mods |= winsys.MOD_ALT
        if qm & Qt.MetaModifier:
            mods |= winsys.MOD_WIN
        text = QKeySequence(e.keyCombination()).toString(QKeySequence.NativeText) or f"VK {vk}"
        self.setText(text)
        self.captured.emit(mods, vk, text)
        self.clearFocus()


# ---------------------------------------------------------------------------
# Threads
# ---------------------------------------------------------------------------
class Bridge(QObject):
    result = Signal(str, bool)          # message, ok
    hotkey_status = Signal(bool, str)


class UpdateCheckThread(QThread):
    result = Signal(object, str)

    def run(self):
        try:
            self.result.emit(updater.check_remote(), "")
        except Exception as e:
            self.result.emit({}, str(e))


class UpdateInstallThread(QThread):
    done = Signal(bool, str)

    def __init__(self, remote):
        super().__init__()
        self.remote = remote

    def run(self):
        try:
            updater.download_and_install(self.remote, log=print)
            self.done.emit(True, "")
        except Exception as e:
            self.done.emit(False, str(e))


# ---------------------------------------------------------------------------
# Main window
# ---------------------------------------------------------------------------
class MainWindow(QMainWindow):
    def __init__(self, settings, tray_icon):
        super().__init__()
        self.s = settings
        self.threads = []
        self._job_lock = threading.Lock()
        self._quitting = False
        self._hint_shown = False
        self.setWindowTitle(f"{APP_NAME}  v{APP_VERSION}")
        self.setWindowIcon(tray_icon)
        self.resize(620, 820)

        self.bridge = Bridge()
        self.bridge.result.connect(self._on_result)
        self.bridge.hotkey_status.connect(self._on_hotkey_status)

        self._build_ui()
        self._build_tray(tray_icon)

        self.listener = winsys.HotkeyListener(self._on_hotkey,
                                              lambda ok, m: self.bridge.hotkey_status.emit(ok, m))
        self.listener.start()
        self._apply_hotkey()

        if self.s.get("auto_update_check", True):
            QTimer.singleShot(4000, lambda: self.check_update(silent=True))

    # ---------------- UI ----------------
    def _build_ui(self):
        root = QWidget()
        root.setObjectName("root")
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setWidget(root)
        self.setCentralWidget(scroll)
        v = QVBoxLayout(root)
        v.setContentsMargins(22, 20, 22, 22)
        v.setSpacing(16)

        # header
        hc, hl = card()
        row = QHBoxLayout()
        row.setSpacing(14)
        logo = QLabel()
        pm = QPixmap(os.path.join(RES_DIR, "ui", "icon.png"))
        if not pm.isNull():
            logo.setPixmap(pm.scaled(52, 52, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        row.addWidget(logo)
        tcol = QVBoxLayout()
        tcol.setSpacing(2)
        t = QLabel(APP_NAME)
        t.setObjectName("h1")
        st = QLabel(f"Sửa chữ gõ Telex khi quên bật bộ gõ  ·  v{APP_VERSION}  ·  by {APP_AUTHOR}")
        st.setObjectName("sub")
        tcol.addWidget(t)
        tcol.addWidget(st)
        row.addLayout(tcol, 1)
        self.chk_enabled = QCheckBox("Đang bật")
        self.chk_enabled.setObjectName("bigToggle")
        self.chk_enabled.setChecked(self.s["enabled"])
        self.chk_enabled.toggled.connect(self._toggle_enabled)
        row.addWidget(self.chk_enabled)
        hl.addLayout(row)
        srow = QHBoxLayout()
        self.lbl_state = QLabel()
        self.lbl_hk_chip = QLabel()
        self.lbl_hk_chip.setObjectName("chip")
        srow.addWidget(self.lbl_state)
        srow.addWidget(self.lbl_hk_chip)
        srow.addStretch(1)
        hl.addLayout(srow)
        v.addWidget(hc)

        # how to use
        uc, ul = card("Cách dùng")
        steps = [
            ("1", "Gõ bình thường ở bất kỳ đâu (Zalo, Messenger, Word, trình duyệt…), kể cả khi quên bật bộ gõ."),
            ("2", None),
            ("3", None),
        ]
        g = QGridLayout()
        g.setHorizontalSpacing(12)
        g.setVerticalSpacing(10)
        for i, (n, txt) in enumerate(steps):
            num = QLabel(n)
            num.setObjectName("step")
            num.setFixedSize(26, 26)
            num.setAlignment(Qt.AlignCenter)
            g.addWidget(num, i, 0, Qt.AlignTop)
            if i == 0:
                lb = QLabel(txt)
                lb.setWordWrap(True)
                g.addWidget(lb, i, 1)
            elif i == 1:
                h = QHBoxLayout()
                h.addWidget(QLabel("Bôi đen chữ gõ sai, hoặc nhấn"))
                h.addWidget(kbd("Ctrl"))
                h.addWidget(QLabel("+"))
                h.addWidget(kbd("A"))
                h.addWidget(QLabel("để chọn hết"))
                h.addStretch(1)
                g.addLayout(h, i, 1)
            else:
                h = QHBoxLayout()
                h.addWidget(QLabel("Nhấn"))
                self.lbl_hk_kbd = kbd("")
                h.addWidget(self.lbl_hk_kbd)
                h.addWidget(QLabel("→ chữ tự chuyển sang tiếng Việt có dấu"))
                h.addStretch(1)
                g.addLayout(h, i, 1)
        ul.addLayout(g)
        ex = QLabel("<span style='color:#8b90a5'>Ví dụ:</span>  <b>bor vofng owr casi refn ddi nhes</b>"
                    "  →  <b style='color:#7c5cff'>bỏ vòng ở cái rèn đi nhé</b>")
        ex.setWordWrap(True)
        ul.addWidget(ex)
        v.addWidget(uc)

        # try it
        tc, tl = card("Thử ngay", "Dán hoặc gõ đoạn chữ Telex vào ô trên, kết quả hiện ngay ở ô dưới.")
        self.txt_in = QPlainTextEdit()
        self.txt_in.setPlaceholderText("vd: hoom nay tooi ddi hojc, truwowngf mowis ddepj quas")
        self.txt_in.setFixedHeight(80)
        self.txt_in.textChanged.connect(self._preview)
        self.txt_out = QPlainTextEdit()
        self.txt_out.setObjectName("out")
        self.txt_out.setReadOnly(True)
        self.txt_out.setFixedHeight(80)
        tl.addWidget(self.txt_in)
        tl.addWidget(self.txt_out)
        br = QHBoxLayout()
        b_paste = QPushButton("Dán từ clipboard")
        b_paste.clicked.connect(lambda: self.txt_in.setPlainText(QApplication.clipboard().text()))
        b_copy = QPushButton("Sao chép kết quả")
        b_copy.setObjectName("primary")
        b_copy.clicked.connect(self._copy_out)
        br.addWidget(b_paste)
        br.addStretch(1)
        br.addWidget(b_copy)
        tl.addLayout(br)
        v.addWidget(tc)

        # settings
        sc, sl = card("Cài đặt")
        hr = QHBoxLayout()
        hr.addWidget(QLabel("Phím tắt:"))
        self.ed_hotkey = HotkeyEdit()
        self.ed_hotkey.setText(self.s["hk_text"])
        self.ed_hotkey.captured.connect(self._hotkey_captured)
        self.ed_hotkey.focus_changed.connect(self._hotkey_focus)
        hr.addWidget(self.ed_hotkey, 1)
        b_def = QPushButton("Mặc định")
        b_def.clicked.connect(lambda: self._hotkey_captured(DEFAULTS["hk_mods"], DEFAULTS["hk_vk"],
                                                             DEFAULTS["hk_text"]))
        hr.addWidget(b_def)
        sl.addLayout(hr)
        self.lbl_hk_err = QLabel()
        self.lbl_hk_err.setStyleSheet(f"color:{RED};")
        self.lbl_hk_err.setWordWrap(True)
        self.lbl_hk_err.hide()
        sl.addWidget(self.lbl_hk_err)
        tip = QLabel("Mẹo: có thể đặt 1 phím đơn như F8, Pause, Insert… (bấm vào ô rồi nhấn phím).")
        tip.setObjectName("sub")
        tip.setWordWrap(True)
        sl.addWidget(tip)

        sep = QFrame()
        sep.setObjectName("sep")
        sl.addWidget(sep)

        self.chk_auto_select = QCheckBox("Nếu chưa bôi đen gì thì tự chọn tất cả (Ctrl+A) rồi chuyển")
        self.chk_restore = QCheckBox("Giữ lại nội dung clipboard cũ sau khi chuyển")
        self.chk_notify = QCheckBox("Hiện thông báo nhỏ sau mỗi lần chuyển")
        self.chk_autostart = QCheckBox("Tự chạy ngầm khi bật máy (khởi động cùng Windows)")
        self.chk_auto_select.setChecked(self.s["auto_select"])
        self.chk_restore.setChecked(self.s["restore_clipboard"])
        self.chk_notify.setChecked(self.s["notify"])
        self.chk_autostart.setChecked(winsys.get_autostart())
        for c in (self.chk_auto_select, self.chk_restore, self.chk_notify):
            c.toggled.connect(self._save)
            sl.addWidget(c)
        self.chk_autostart.toggled.connect(self._toggle_autostart)
        sl.addWidget(self.chk_autostart)

        sep2 = QFrame()
        sep2.setObjectName("sep")
        sl.addWidget(sep2)
        sr = QHBoxLayout()
        sr.addWidget(QLabel("Đặt dấu:"))
        self.rb_old = QRadioButton("Kiểu cũ  (hòa, khỏe, thủy)")
        self.rb_new = QRadioButton("Kiểu mới  (hoà, khoẻ, thuỷ)")
        grp = QButtonGroup(self)
        grp.addButton(self.rb_old)
        grp.addButton(self.rb_new)
        (self.rb_new if self.s["new_style"] else self.rb_old).setChecked(True)
        self.rb_new.toggled.connect(self._save)
        self.rb_new.toggled.connect(self._preview)
        sr.addWidget(self.rb_old)
        sr.addWidget(self.rb_new)
        sr.addStretch(1)
        sl.addLayout(sr)

        sl.addWidget(QLabel("Từ luôn giữ nguyên (cách nhau bằng dấu phẩy):"))
        self.ed_exc = QLineEdit(self.s["exceptions"])
        self.ed_exc.setPlaceholderText("vd: Hari, this, is, as")
        self.ed_exc.editingFinished.connect(self._save)
        self.ed_exc.textChanged.connect(self._preview)
        sl.addWidget(self.ed_exc)
        v.addWidget(sc)

        # info & update
        ic, il = card("Thông tin & cập nhật")
        il.addWidget(QLabel(f"Người làm app: <b>{APP_AUTHOR}</b>"))
        link = QLabel(f'<a style="color:{PURPLE}; text-decoration:none" href="{updater.REPO_URL}">'
                      f'{updater.REPO_URL.replace("https://", "")}</a>')
        link.setOpenExternalLinks(True)
        il.addWidget(link)
        self.lbl_update = QLabel(f"Phiên bản hiện tại: v{APP_VERSION}")
        self.lbl_update.setObjectName("sub")
        self.lbl_update.setWordWrap(True)
        il.addWidget(self.lbl_update)
        ur = QHBoxLayout()
        self.btn_update = QPushButton("Kiểm tra cập nhật")
        self.btn_update.setObjectName("primary")
        self.btn_update.clicked.connect(lambda: self.check_update(silent=False))
        self.chk_auto_upd = QCheckBox("Tự kiểm tra khi mở app")
        self.chk_auto_upd.setChecked(self.s.get("auto_update_check", True))
        self.chk_auto_upd.toggled.connect(self._save)
        ur.addWidget(self.btn_update)
        ur.addSpacing(10)
        ur.addWidget(self.chk_auto_upd)
        ur.addStretch(1)
        il.addLayout(ur)
        v.addWidget(ic)
        v.addStretch(1)

        self._refresh_state()

    def _build_tray(self, icon):
        self.tray = QSystemTrayIcon(icon, self)
        menu = QMenu()
        a_open = QAction("Mở cửa sổ", self)
        a_open.triggered.connect(self.show_window)
        self.a_toggle = QAction("Đang bật", self, checkable=True)
        self.a_toggle.setChecked(self.s["enabled"])
        self.a_toggle.toggled.connect(self.chk_enabled.setChecked)
        a_clip = QAction("Chuyển nội dung trong clipboard", self)
        a_clip.triggered.connect(self._convert_clipboard)
        a_upd = QAction("Kiểm tra cập nhật", self)
        a_upd.triggered.connect(lambda: (self.show_window(), self.check_update(silent=False)))
        a_quit = QAction("Thoát", self)
        a_quit.triggered.connect(self.quit_app)
        for a in (a_open, self.a_toggle, a_clip, a_upd):
            menu.addAction(a)
        menu.addSeparator()
        menu.addAction(a_quit)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(lambda r: self.show_window()
                                    if r in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick) else None)
        self._update_tray_tip()
        self.tray.show()

    # ---------------- state ----------------
    def _refresh_state(self):
        on = self.chk_enabled.isChecked()
        self.lbl_state.setText("● Đang chạy ngầm" if on else "● Đang tắt")
        self.lbl_state.setObjectName("chipOn" if on else "chipOff")
        self.lbl_state.style().unpolish(self.lbl_state)
        self.lbl_state.style().polish(self.lbl_state)
        self.lbl_hk_chip.setText(f"Phím tắt: {self.s['hk_text']}")
        self.lbl_hk_kbd.setText(self.s["hk_text"])
        if hasattr(self, "tray"):
            self._update_tray_tip()

    def _update_tray_tip(self):
        on = self.s["enabled"]
        self.tray.setToolTip(f"{APP_NAME} v{APP_VERSION}\n"
                             + (f"Ctrl+A rồi nhấn {self.s['hk_text']} để chuyển" if on else "Đang tắt"))

    def _save(self, *_):
        self.s["auto_select"] = self.chk_auto_select.isChecked()
        self.s["restore_clipboard"] = self.chk_restore.isChecked()
        self.s["notify"] = self.chk_notify.isChecked()
        self.s["new_style"] = self.rb_new.isChecked()
        self.s["exceptions"] = self.ed_exc.text()
        self.s["auto_update_check"] = self.chk_auto_upd.isChecked()
        self.s["enabled"] = self.chk_enabled.isChecked()
        save_settings(self.s)

    def _toggle_enabled(self, on):
        self.s["enabled"] = on
        if hasattr(self, "a_toggle") and self.a_toggle.isChecked() != on:
            self.a_toggle.setChecked(on)
        self._apply_hotkey()
        self._save()
        self._refresh_state()

    def _toggle_autostart(self, on):
        if not winsys.set_autostart(on):
            QMessageBox.warning(self, APP_NAME, "Không đổi được cài đặt khởi động cùng Windows.")

    def _apply_hotkey(self, paused=False):
        if self.s["enabled"] and not paused:
            self.listener.set_hotkey(self.s["hk_mods"], self.s["hk_vk"])
        else:
            self.listener.set_hotkey(0, 0)

    def _hotkey_focus(self, focused):
        self._apply_hotkey(paused=focused)

    def _hotkey_captured(self, mods, vk, text):
        self.s.update({"hk_mods": mods, "hk_vk": vk, "hk_text": text})
        self.ed_hotkey.setText(text)
        self._save()
        self._apply_hotkey()
        self._refresh_state()

    def _on_hotkey_status(self, ok, msg):
        self.lbl_hk_err.setVisible(not ok)
        self.lbl_hk_err.setText(msg)
        if not ok and self.s["notify"]:
            self.tray.showMessage(APP_NAME, msg, QSystemTrayIcon.Warning, 4000)

    # ---------------- conversion ----------------
    def _exceptions(self):
        return [x for x in self.s.get("exceptions", "").split(",") if x.strip()]

    def convert(self, text):
        return vn_engine.convert_text(text, new_style=self.s["new_style"], exceptions=self._exceptions())

    def _preview(self, *_):
        self.s["new_style"] = self.rb_new.isChecked() if hasattr(self, "rb_new") else self.s["new_style"]
        self.s["exceptions"] = self.ed_exc.text() if hasattr(self, "ed_exc") else self.s["exceptions"]
        if hasattr(self, "txt_out"):
            self.txt_out.setPlainText(self.convert(self.txt_in.toPlainText()))

    def _copy_out(self):
        QApplication.clipboard().setText(self.txt_out.toPlainText())

    def _convert_clipboard(self):
        cb = QApplication.clipboard()
        old = cb.text()
        new = self.convert(old)
        cb.setText(new)
        self._on_result("Đã chuyển nội dung clipboard, nhấn Ctrl+V để dán." if new != old
                        else "Clipboard không có gì cần sửa.", new != old)

    def _on_hotkey(self):
        # goi tu thread phim tat -> chay viec trong thread rieng de khong chan phim tat
        threading.Thread(target=self._job, daemon=True).start()

    def _job(self):
        if not self._job_lock.acquire(blocking=False):
            return
        try:
            s = dict(self.s)
            winsys.wait_keys_released([s["hk_vk"], winsys.VK_SHIFT, winsys.VK_MENU,
                                       winsys.VK_LWIN, winsys.VK_RWIN], 1.0)
            winsys.release_modifiers()
            time.sleep(0.03)
            old = winsys.get_clipboard_text() if s["restore_clipboard"] else None
            text = winsys.copy_selection()
            if not text and s["auto_select"]:
                winsys.send_ctrl("A")
                time.sleep(0.06)
                text = winsys.copy_selection()
            if not text:
                self.bridge.result.emit("Chưa có chữ nào được chọn. Hãy Ctrl+A hoặc bôi đen trước.", False)
                return
            new = vn_engine.convert_text(text, new_style=s["new_style"], exceptions=self._exceptions())
            if new == text:
                if old is not None:
                    winsys.set_clipboard_text(old)
                self.bridge.result.emit("Không có chữ nào cần sửa.", False)
                return
            winsys.set_clipboard_text(new)
            time.sleep(0.04)
            winsys.send_ctrl("V")
            time.sleep(0.4)
            if old is not None:
                winsys.set_clipboard_text(old)
            short = new if len(new) <= 80 else new[:77] + "…"
            self.bridge.result.emit(short, True)
        except Exception as e:
            self.bridge.result.emit(f"Lỗi: {e}", False)
        finally:
            self._job_lock.release()

    def _on_result(self, msg, ok):
        if self.s["notify"]:
            self.tray.showMessage("Đã chuyển sang tiếng Việt" if ok else APP_NAME, msg,
                                  QSystemTrayIcon.Information, 1800)

    # ---------------- update ----------------
    def check_update(self, silent=False):
        self.btn_update.setEnabled(False)
        self.btn_update.setText("Đang kiểm tra…")
        th = UpdateCheckThread()
        th.result.connect(lambda info, err: self._on_update_checked(info, err, silent))
        th.finished.connect(lambda: self.threads.remove(th) if th in self.threads else None)
        self.threads.append(th)
        th.start()

    def _on_update_checked(self, info, err, silent):
        self.btn_update.setEnabled(True)
        self.btn_update.setText("Kiểm tra cập nhật")
        if err:
            self.lbl_update.setText(f"Phiên bản hiện tại: v{APP_VERSION}. Không kiểm tra được: {err}")
            if not silent:
                QMessageBox.warning(self, "Cập nhật", f"Không kiểm tra được bản mới:\n{err}")
            return
        lver = updater.local_version()
        self.lbl_update.setText(f"Phiên bản hiện tại: v{lver}. Bản mới nhất: {info.get('tag')} "
                                f"({info.get('date', '')}).")
        if not updater.is_newer(info, lver):
            if not silent:
                QMessageBox.information(self, "Cập nhật", f"Bạn đang dùng bản mới nhất (v{lver}).")
            return
        self.lbl_update.setText(f"<b style='color:{GREEN}'>Có bản mới {info.get('tag')}</b> "
                                f"({info.get('date', '')}). Bạn đang dùng v{lver}.")
        if silent:
            self.tray.showMessage(APP_NAME, f"Có bản mới {info.get('tag')}. Mở app → Kiểm tra cập nhật.",
                                  QSystemTrayIcon.Information, 5000)
            self._pending_update = info
            return
        notes = info.get("notes", "")
        if len(notes) > 900:
            notes = notes[:900] + "…"
        msg = (f"Có bản mới: {info.get('name')}  ({info.get('date', '')})\n"
               f"Hiện tại: v{lver}  →  Mới: v{info.get('version')}\n\n{notes}\n\n"
               f"Cập nhật ngay? (App sẽ tự đóng và mở lại)")
        if QMessageBox.question(self, "Cập nhật", msg) != QMessageBox.Yes:
            return
        self.btn_update.setEnabled(False)
        self.btn_update.setText("Đang tải…")
        th = UpdateInstallThread(info)
        th.done.connect(self._on_update_installed)
        th.finished.connect(lambda: self.threads.remove(th) if th in self.threads else None)
        self.threads.append(th)
        th.start()

    def _on_update_installed(self, ok, err):
        self.btn_update.setEnabled(True)
        self.btn_update.setText("Kiểm tra cập nhật")
        if not ok:
            QMessageBox.critical(self, "Cập nhật", f"Cập nhật lỗi:\n{err}")
            return
        self._save()
        if FROZEN:
            # Setup dang chay ngam: no dong app, cai de len va tu mo lai.
            self.quit_app()
            return
        QMessageBox.information(self, "Cập nhật", "Đã cập nhật xong. App sẽ khởi động lại.")
        subprocess.Popen([sys.executable, os.path.abspath(__file__)], cwd=APP_DIR)
        self.quit_app()

    # ---------------- window ----------------
    def show_window(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def closeEvent(self, e):
        if self._quitting:
            e.accept()
            return
        e.ignore()
        self.hide()
        if not self._hint_shown:
            self._hint_shown = True
            self.tray.showMessage(APP_NAME, "App vẫn chạy ngầm ở khay hệ thống (góc phải thanh taskbar).",
                                  QSystemTrayIcon.Information, 3000)

    def quit_app(self):
        self._quitting = True
        self._save()
        self.listener.stop()
        self.tray.hide()
        QApplication.quit()


def main():
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("3DSix.TranslateVietnamese")
        except Exception:
            pass
    args = sys.argv[1:]
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    app.setQuitOnLastWindowClosed(False)
    app.setStyleSheet(build_style())

    selftest = os.environ.get("TV_SELFTEST")

    # chi chay 1 ban: neu da co ban dang chay thi bao no hien cua so roi thoat
    if not selftest:
        sock = QLocalSocket()
        sock.connectToServer(SERVER_NAME)
        if sock.waitForConnected(300):
            sock.write(b"tray" if "--tray" in args else b"show")
            sock.flush()
            sock.waitForBytesWritten(300)
            sock.disconnectFromServer()
            return 0

    icon = QIcon()
    for ico in ("icon.ico", os.path.join("ui", "icon.png")):
        p = os.path.join(RES_DIR, ico)
        if os.path.isfile(p):
            icon = QIcon(p)
            break
    app.setWindowIcon(icon)

    settings, first_run = load_settings()
    w = MainWindow(settings, icon)

    server = QLocalServer()
    QLocalServer.removeServer(SERVER_NAME)
    server.listen(SERVER_NAME)

    def _on_conn():
        c = server.nextPendingConnection()
        if not c:
            return

        def _read():
            if bytes(c.readAll()) != b"tray":
                w.show_window()
        c.readyRead.connect(_read)
    server.newConnection.connect(_on_conn)

    if "--updated" in args:
        w.tray.showMessage(APP_NAME, f"Đã cập nhật lên v{APP_VERSION}.", QSystemTrayIcon.Information, 3000)
    if "--tray" not in args or first_run:
        w.show_window()
    save_settings(settings)

    def _wait_threads():
        for th in list(w.threads):
            th.wait(3000)
    app.aboutToQuit.connect(_wait_threads)

    if selftest:
        def _selftest():
            data = {"frozen": bool(FROZEN), "version": APP_VERSION, "res_dir": RES_DIR,
                    "icon": os.path.isfile(os.path.join(RES_DIR, "ui", "icon.png")),
                    "check_svg": os.path.isfile(os.path.join(RES_DIR, "ui", "check.svg")),
                    "engine": vn_engine.convert_text("bor vofng owr casi refn ddi nhes") == "bỏ vòng ở cái rèn đi nhé",
                    "listener": w.listener.is_alive()}
            with open(selftest, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=1)
            w.quit_app()
        QTimer.singleShot(1500, _selftest)
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
