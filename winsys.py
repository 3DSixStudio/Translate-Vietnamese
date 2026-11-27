# -*- coding: utf-8 -*-
"""Windows helpers: global hotkey (RegisterHotKey), clipboard, phim gia lap, chay cung Windows."""

import os
import sys
import time
import ctypes
import threading

IS_WIN = sys.platform == "win32"

MOD_ALT, MOD_CONTROL, MOD_SHIFT, MOD_WIN, MOD_NOREPEAT = 0x1, 0x2, 0x4, 0x8, 0x4000
WM_HOTKEY, WM_QUIT, WM_APP = 0x0312, 0x0012, 0x8000
VK_SHIFT, VK_CONTROL, VK_MENU, VK_LWIN, VK_RWIN = 0x10, 0x11, 0x12, 0x5B, 0x5C
VK_LSHIFT, VK_RSHIFT, VK_LMENU, VK_RMENU = 0xA0, 0xA1, 0xA4, 0xA5
KEYEVENTF_KEYUP = 0x2
CF_UNICODETEXT = 13
GMEM_MOVEABLE = 0x2

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_NAME = "TranslateVietnamese"

if IS_WIN:
    from ctypes import wintypes
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

    user32.RegisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int, wintypes.UINT, wintypes.UINT]
    user32.UnregisterHotKey.argtypes = [wintypes.HWND, ctypes.c_int]
    user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
    user32.PostThreadMessageW.argtypes = [wintypes.DWORD, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    user32.OpenClipboard.argtypes = [wintypes.HWND]
    user32.GetClipboardData.argtypes = [wintypes.UINT]
    user32.GetClipboardData.restype = wintypes.HANDLE
    user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
    user32.SetClipboardData.restype = wintypes.HANDLE
    user32.IsClipboardFormatAvailable.argtypes = [wintypes.UINT]
    user32.GetClipboardSequenceNumber.restype = wintypes.DWORD
    user32.GetAsyncKeyState.argtypes = [ctypes.c_int]
    user32.GetAsyncKeyState.restype = ctypes.c_short
    user32.keybd_event.argtypes = [wintypes.BYTE, wintypes.BYTE, wintypes.DWORD, ctypes.c_size_t]
    kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
    kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
    kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalLock.restype = ctypes.c_void_p
    kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
    kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL]
    kernel32.GetCurrentThreadId.restype = wintypes.DWORD


# ---------------------------------------------------------------------------
# Global hotkey
# ---------------------------------------------------------------------------
class HotkeyListener(threading.Thread):
    """Nghe 1 phim tat toan he thong. callback() duoc goi tu thread nay."""

    def __init__(self, callback, on_status=None):
        super().__init__(daemon=True)
        self.callback = callback
        self.on_status = on_status or (lambda ok, msg: None)
        self._tid = None
        self._ready = threading.Event()
        self._pending = None
        self._lock = threading.Lock()

    def set_hotkey(self, mods, vk):
        with self._lock:
            self._pending = (int(mods), int(vk))
        if not IS_WIN:
            return
        self._ready.wait(3)
        if self._tid:
            user32.PostThreadMessageW(self._tid, WM_APP + 1, 0, 0)

    def stop(self):
        if IS_WIN and self._tid:
            user32.PostThreadMessageW(self._tid, WM_QUIT, 0, 0)

    def _apply(self, registered):
        with self._lock:
            pend, self._pending = self._pending, None
        if pend is None:
            return registered
        if registered:
            user32.UnregisterHotKey(None, 1)
            registered = False
        mods, vk = pend
        if vk:
            if user32.RegisterHotKey(None, 1, mods | MOD_NOREPEAT, vk):
                registered = True
                self.on_status(True, "")
            else:
                self.on_status(False, "Phím tắt này đang bị chương trình khác dùng. Hãy chọn phím khác.")
        return registered

    def run(self):
        if not IS_WIN:
            self._ready.set()
            return
        self._tid = kernel32.GetCurrentThreadId()
        msg = wintypes.MSG()
        # tao hang doi message cho thread
        user32.PeekMessageW(ctypes.byref(msg), None, 0, 0, 0)
        self._ready.set()
        registered = self._apply(False)
        while True:
            r = user32.GetMessageW(ctypes.byref(msg), None, 0, 0)
            if r == 0 or r == -1:
                break
            if msg.message == WM_HOTKEY:
                try:
                    self.callback()
                except Exception as e:      # khong de thread chet
                    print("hotkey callback error:", e)
            elif msg.message == WM_APP + 1:
                registered = self._apply(registered)
        if registered:
            user32.UnregisterHotKey(None, 1)


# ---------------------------------------------------------------------------
# Clipboard
# ---------------------------------------------------------------------------
def _open_clipboard():
    for _ in range(40):
        if user32.OpenClipboard(None):
            return True
        time.sleep(0.025)
    return False


def get_clipboard_text():
    if not IS_WIN or not _open_clipboard():
        return None
    try:
        if not user32.IsClipboardFormatAvailable(CF_UNICODETEXT):
            return None
        h = user32.GetClipboardData(CF_UNICODETEXT)
        if not h:
            return None
        p = kernel32.GlobalLock(h)
        if not p:
            return None
        try:
            return ctypes.wstring_at(p)
        finally:
            kernel32.GlobalUnlock(h)
    finally:
        user32.CloseClipboard()


def set_clipboard_text(text):
    if not IS_WIN or not _open_clipboard():
        return False
    try:
        user32.EmptyClipboard()
        if text is None:
            return True
        data = ctypes.create_unicode_buffer(text)
        size = ctypes.sizeof(data)
        h = kernel32.GlobalAlloc(GMEM_MOVEABLE, size)
        if not h:
            return False
        p = kernel32.GlobalLock(h)
        ctypes.memmove(p, data, size)
        kernel32.GlobalUnlock(h)
        if not user32.SetClipboardData(CF_UNICODETEXT, h):
            kernel32.GlobalFree(h)
            return False
        return True
    finally:
        user32.CloseClipboard()


def clipboard_seq():
    return user32.GetClipboardSequenceNumber() if IS_WIN else 0


# ---------------------------------------------------------------------------
# Keyboard
# ---------------------------------------------------------------------------
def key_down(vk):
    return bool(user32.GetAsyncKeyState(vk) & 0x8000)


def wait_keys_released(vks, timeout=1.5):
    end = time.time() + timeout
    while time.time() < end:
        if not any(key_down(v) for v in vks):
            return True
        time.sleep(0.015)
    return False


def release_modifiers(keep_ctrl=True):
    """Nha cac phim Shift/Alt/Win dang giu (de Ctrl+C khong thanh Ctrl+Shift+C)."""
    for vk in (VK_SHIFT, VK_LSHIFT, VK_RSHIFT, VK_MENU, VK_LMENU, VK_RMENU, VK_LWIN, VK_RWIN):
        if key_down(vk):
            user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
    if not keep_ctrl and key_down(VK_CONTROL):
        user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)


def send_ctrl(letter):
    """Gui Ctrl+<letter> (vd 'C', 'V', 'A')."""
    vk = ord(letter.upper())
    ctrl_held = key_down(VK_CONTROL)
    if not ctrl_held:
        user32.keybd_event(VK_CONTROL, 0, 0, 0)
    user32.keybd_event(vk, 0, 0, 0)
    user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)
    if not ctrl_held:
        user32.keybd_event(VK_CONTROL, 0, KEYEVENTF_KEYUP, 0)


def copy_selection(timeout=0.6):
    """Ctrl+C va cho clipboard doi. Tra ve text hoac None neu khong co gi duoc chon."""
    before = clipboard_seq()
    send_ctrl("C")
    end = time.time() + timeout
    while time.time() < end:
        time.sleep(0.02)
        if clipboard_seq() != before:
            time.sleep(0.03)
            return get_clipboard_text()
    return None


# ---------------------------------------------------------------------------
# Start with Windows
# ---------------------------------------------------------------------------
def autostart_command():
    if getattr(sys, "frozen", False):
        return f'"{sys.executable}" --tray'
    exe = sys.executable
    pyw = os.path.join(os.path.dirname(exe), "pythonw.exe")
    if os.path.isfile(pyw):
        exe = pyw
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "translate_vietnamese_app.py")
    return f'"{exe}" "{script}" --tray'


def get_autostart():
    if not IS_WIN:
        return False
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as k:
            winreg.QueryValueEx(k, RUN_NAME)
            return True
    except OSError:
        return False


def set_autostart(on):
    if not IS_WIN:
        return False
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
            if on:
                winreg.SetValueEx(k, RUN_NAME, 0, winreg.REG_SZ, autostart_command())
            else:
                try:
                    winreg.DeleteValue(k, RUN_NAME)
                except OSError:
                    pass
        return True
    except OSError:
        return False
