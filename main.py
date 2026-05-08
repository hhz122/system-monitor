import tkinter as tk
from tkinter import ttk, colorchooser
import ctypes
import json
import os
import threading

from hardware_monitor import (
    get_cpu_name, get_cpu_cores, get_cpu_percent,
    get_cpu_freq, get_memory_info, get_gpu_static,
    get_gpu_usage, start_fps_monitor, stop_fps_monitor, get_fps,
)

TK_KEY = "#010101"

GWL_EXSTYLE = -20
WS_EX_TOPMOST = 0x00000008
WS_EX_TRANSPARENT = 0x00000020
WS_EX_LAYERED = 0x00080000
WS_EX_NOACTIVATE = 0x08000000
WS_EX_TOOLWINDOW = 0x00000080

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_PATH = os.path.join(BASE_DIR, "config.json")
ICON_PATH = os.path.join(BASE_DIR, "icon.ico")

FONT_PRESETS = [
    ("Consolas", "Consolas"),
    ("Cascadia Code", "Cascadia Code"),
    ("JetBrains Mono", "JetBrains Mono"),
    ("Fira Code", "Fira Code"),
    ("Source Code Pro", "Source Code Pro"),
    ("Microsoft YaHei", "Microsoft YaHei"),
    ("Microsoft YaHei UI", "Microsoft YaHei UI"),
    ("SimHei (黑体)", "SimHei"),
    ("DengXian (等线)", "DengXian"),
    ("FangSong (仿宋)", "FangSong"),
    ("KaiTi (楷体)", "KaiTi"),
    ("Segoe UI", "Segoe UI"),
    ("Arial", "Arial"),
    ("Courier New", "Courier New"),
]

COLOR_PRESETS = [
    ("亮绿", "#44ff44"),
    ("青绿", "#00ffcc"),
    ("天蓝", "#44aaff"),
    ("纯白", "#ffffff"),
    ("亮黄", "#ffcc00"),
    ("橙色", "#ff8822"),
    ("品红", "#ff44ff"),
    ("亮红", "#ff4444"),
    ("浅灰", "#cccccc"),
    ("自定义...", "__custom__"),
]

OUTLINE_PRESETS = [
    ("无描边", 0, "#000000"),
    ("黑色 1px", 1, "#000000"),
    ("黑色 2px", 2, "#000000"),
    ("黑色 3px", 3, "#000000"),
    ("黑色 4px", 4, "#000000"),
    ("深灰 1px", 1, "#111111"),
    ("深灰 2px", 2, "#111111"),
    ("自定义颜色...", 0, "__custom__"),
]

DEFAULT_CONFIG = {
    "font_family": "Consolas",
    "font_size": 12,
    "font_bold": True,
    "color": "#44ff44",
    "outline_enabled": True,
    "outline_size": 1,
    "outline_color": "#000000",
}


def _load_config():
    try:
        if os.path.exists(CONFIG_PATH):
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                cfg = json.load(f)
        else:
            cfg = {}
        for k, v in DEFAULT_CONFIG.items():
            if k not in cfg:
                cfg[k] = v
        return cfg
    except Exception:
        return dict(DEFAULT_CONFIG)


def _save_config(cfg):
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


def _set_game_overlay(hwnd):
    user32 = ctypes.windll.user32
    ex = user32.GetWindowLongPtrW(hwnd, GWL_EXSTYLE)
    ex = ex | WS_EX_TOPMOST | WS_EX_LAYERED | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW
    user32.SetWindowLongPtrW(hwnd, GWL_EXSTYLE, ex)


def _set_click_through(hwnd, enable):
    user32 = ctypes.windll.user32
    ex = user32.GetWindowLongPtrW(hwnd, GWL_EXSTYLE)
    if enable:
        ex = ex | WS_EX_TRANSPARENT
    else:
        ex = ex & ~WS_EX_TRANSPARENT
    user32.SetWindowLongPtrW(hwnd, GWL_EXSTYLE, ex)


class SettingsWindow:
    def __init__(self, parent, config, on_save):
        self.config = dict(config)
        self.on_save = on_save

        self.win = tk.Toplevel(parent)
        self.win.title("显示设置 — System Monitor")
        self.win.geometry("360x480")
        self.win.resizable(False, False)
        self.win.configure(bg="#1e1e2e")
        self.win.attributes("-topmost", True)
        self.win.grab_set()
        self.win.protocol("WM_DELETE_WINDOW", self.win.destroy)

        try:
            self.win.iconbitmap(ICON_PATH)
        except Exception:
            pass

        self._build()
        self._center_on_parent(parent)

    def _center_on_parent(self, parent):
        self.win.update_idletasks()
        pw = parent.winfo_screenwidth()
        ph = parent.winfo_screenheight()
        ww, wh = self.win.winfo_width(), self.win.winfo_height()
        x = (pw - ww) // 2
        y = (ph - wh) // 2
        self.win.geometry(f"+{max(0,x)}+{max(0,y)}")

    def _build(self):
        pad = {"padx": 12, "pady": 4}
        bg_c = "#1e1e2e"
        fg_c = "#e0e0e0"

        header = tk.Label(self.win, text="显示设置",
                          bg=bg_c, fg=fg_c,
                          font=("Microsoft YaHei UI", 13, "bold"))
        header.pack(pady=(12, 8))

        self._build_font_section(pad, bg_c, fg_c)
        self._build_color_section(pad, bg_c, fg_c)
        self._build_outline_section(pad, bg_c, fg_c)
        self._build_preview(pad, bg_c)
        self._build_buttons(pad, bg_c)

    def _section_label(self, text, bg_c, fg_c):
        tk.Label(self.win, text=text, bg=bg_c, fg="#8888cc",
                 font=("Microsoft YaHei UI", 9, "bold")).pack(
            anchor=tk.W, padx=12, pady=(10, 2))

    def _build_font_section(self, pad, bg_c, fg_c):
        self._section_label("字体", bg_c, fg_c)

        font_names = [f[0] for f in FONT_PRESETS]
        self._font_var = tk.StringVar(value=self._find_font_name())
        fm = ttk.Combobox(self.win, textvariable=self._font_var,
                          values=font_names, state="readonly",
                          font=("Microsoft YaHei UI", 9))
        fm.pack(fill=tk.X, **pad)
        fm.bind("<<ComboboxSelected>>", lambda e: self._refresh_preview())

        sf = tk.Frame(self.win, bg=bg_c)
        sf.pack(fill=tk.X, **pad)
        tk.Label(sf, text="大小:", bg=bg_c, fg=fg_c,
                 font=("Microsoft YaHei UI", 9)).pack(side=tk.LEFT)
        self._size_var = tk.IntVar(value=self.config.get("font_size", 12))
        tk.Scale(sf, from_=10, to=24, orient=tk.HORIZONTAL,
                 variable=self._size_var, bg=bg_c, fg=fg_c,
                 highlightbackground=bg_c, troughcolor="#333355",
                 length=180, command=lambda v: self._refresh_preview()
                 ).pack(side=tk.LEFT, padx=8)
        self._bold_var = tk.BooleanVar(value=self.config.get("font_bold", True))
        tk.Checkbutton(sf, text="粗体", variable=self._bold_var,
                       bg=bg_c, fg=fg_c, selectcolor=bg_c,
                       activebackground=bg_c, activeforeground=fg_c,
                       font=("Microsoft YaHei UI", 9),
                       command=self._refresh_preview).pack(side=tk.LEFT, padx=4)

    def _find_font_name(self):
        target = self.config.get("font_family", "Consolas")
        for name, code in FONT_PRESETS:
            if code == target:
                return name
        return FONT_PRESETS[0][0]

    def _build_color_section(self, pad, bg_c, fg_c):
        self._section_label("文字颜色", bg_c, fg_c)
        self._color_var = tk.StringVar(value=self._find_color_name())
        self._color_menu = ttk.Combobox(
            self.win, textvariable=self._color_var,
            values=[c[0] for c in COLOR_PRESETS], state="readonly",
            font=("Microsoft YaHei UI", 9))
        self._color_menu.pack(fill=tk.X, **pad)
        self._color_menu.bind("<<ComboboxSelected>>", self._on_color_select)
        self._custom_color = self.config.get("color", "#44ff44")

    def _find_color_name(self):
        target = self.config.get("color", "#44ff44")
        for name, code in COLOR_PRESETS:
            if code == target:
                return name
        return "自定义..."

    def _on_color_select(self, event):
        for n, code in COLOR_PRESETS:
            if n == self._color_var.get():
                if code == "__custom__":
                    c = colorchooser.askcolor(color=self._custom_color, title="选择文字颜色")
                    if c and c[1]:
                        self._custom_color = c[1]
                else:
                    self._custom_color = code
                break
        self._refresh_preview()

    def _build_outline_section(self, pad, bg_c, fg_c):
        self._section_label("文字描边", bg_c, fg_c)
        self._outline_var = tk.StringVar(value=self._find_outline_name())
        self._outline_menu = ttk.Combobox(
            self.win, textvariable=self._outline_var,
            values=[o[0] for o in OUTLINE_PRESETS], state="readonly",
            font=("Microsoft YaHei UI", 9))
        self._outline_menu.pack(fill=tk.X, **pad)
        self._outline_menu.bind("<<ComboboxSelected>>", self._on_outline_select)
        self._outline_enabled = self.config.get("outline_enabled", True)
        self._outline_size = self.config.get("outline_size", 1)
        self._outline_color_val = self.config.get("outline_color", "#000000")

    def _find_outline_name(self):
        if not self.config.get("outline_enabled", True):
            return "无描边"
        sz = self.config.get("outline_size", 1)
        cl = self.config.get("outline_color", "#000000")
        for name, s, c in OUTLINE_PRESETS:
            if s == sz and c.upper() == cl.upper():
                return name
        return "自定义颜色..."

    def _on_outline_select(self, event):
        for n, sz, cl in OUTLINE_PRESETS:
            if n == self._outline_var.get():
                if cl == "__custom__":
                    c = colorchooser.askcolor(color=self._outline_color_val, title="选择描边颜色")
                    if c and c[1]:
                        self._outline_color_val = c[1]
                        self._outline_enabled = True
                        self._outline_size = max(1, sz)
                elif sz == 0:
                    self._outline_enabled = False
                    self._outline_size = 0
                    self._outline_color_val = cl
                else:
                    self._outline_enabled = True
                    self._outline_size = sz
                    self._outline_color_val = cl
                break
        self._refresh_preview()

    def _build_preview(self, pad, bg_c):
        self._section_label("预览", bg_c, "#8888cc")
        self._preview_canvas = tk.Canvas(
            self.win, bg="#111122", height=50,
            highlightthickness=1, highlightbackground="#333355")
        self._preview_canvas.pack(fill=tk.X, padx=12, pady=4)
        self._refresh_preview()

    def _refresh_preview(self):
        self._preview_canvas.delete("all")
        key = self._font_var.get()
        font_code = next((c for n, c in FONT_PRESETS if n == key), "Consolas")
        bold = "bold" if self._bold_var.get() else "normal"
        font = (font_code, self._size_var.get(), bold)
        text = "CPU  45%  2.3GHz  14C20T  i7-12700H"

        if self._outline_enabled and self._outline_size > 0:
            s = self._outline_size
            for dx in range(-s, s + 1):
                for dy in range(-s, s + 1):
                    if dx == 0 and dy == 0:
                        continue
                    self._preview_canvas.create_text(
                        6 + dx, 25 + dy, text=text,
                        fill=self._outline_color_val, anchor=tk.W, font=font)

        self._preview_canvas.create_text(
            6, 25, text=text, fill=self._custom_color, anchor=tk.W, font=font)

    def _gather_config(self):
        key = self._font_var.get()
        font_code = next((c for n, c in FONT_PRESETS if n == key), "Consolas")
        return {
            "font_family": font_code,
            "font_size": self._size_var.get(),
            "font_bold": self._bold_var.get(),
            "color": self._custom_color,
            "outline_enabled": self._outline_enabled,
            "outline_size": self._outline_size,
            "outline_color": self._outline_color_val,
        }

    def _build_buttons(self, pad, bg_c):
        bf = tk.Frame(self.win, bg=bg_c)
        bf.pack(fill=tk.X, padx=12, pady=(12, 12))
        tk.Button(bf, text="取消", width=8, bg="#333355", fg="#e0e0e0",
                  activebackground="#444466", font=("Microsoft YaHei UI", 9),
                  command=self.win.destroy).pack(side=tk.RIGHT, padx=(6, 0))
        tk.Button(bf, text="保存", width=8, bg="#4444ff", fg="#ffffff",
                  activebackground="#6666ff", font=("Microsoft YaHei UI", 9),
                  command=self._on_save).pack(side=tk.RIGHT)
        tk.Button(bf, text="应用", width=8, bg="#4444cc", fg="#ffffff",
                  activebackground="#6666ee", font=("Microsoft YaHei UI", 9),
                  command=self._on_apply).pack(side=tk.RIGHT, padx=6)

    def _on_apply(self):
        self.on_save(self._gather_config())

    def _on_save(self):
        cfg = self._gather_config()
        _save_config(cfg)
        self.on_save(cfg)
        self.win.destroy()


class SystemMonitorApp:
    def __init__(self, root):
        self.root = root
        self.config = _load_config()

        self.root.title("System Monitor")
        self.root.geometry("560x100")
        self.root.resizable(False, False)
        self.root.attributes("-transparentcolor", TK_KEY)
        self.root.attributes("-topmost", True)
        self.root.overrideredirect(True)
        self.root.configure(bg=TK_KEY)
        try:
            self.root.iconbitmap(ICON_PATH)
        except Exception:
            pass
        self.root.wait_visibility()

        hwnd = int(self.root.frame(), 16)
        _set_game_overlay(hwnd)

        self._hwnd = hwnd
        self._click_through = False
        self.tick = 0
        self._gpu_usage = 0
        self._gpu_vram_used = 0
        self._text_ids = {}
        self._settings_win = None
        self._tray = None
        self._tray_stop = threading.Event()

        self._build_ui()
        self._load_static_info()
        self._update()
        self._bind_events()
        self._start_tray()

        start_fps_monitor()

    def _make_font(self):
        bold = "bold" if self.config.get("font_bold", True) else "normal"
        return (self.config.get("font_family", "Consolas"),
                self.config.get("font_size", 12), bold)

    def _build_ui(self):
        if hasattr(self, "canvas"):
            self.canvas.destroy()

        self.canvas = tk.Canvas(self.root, bg=TK_KEY,
                                highlightthickness=0, bd=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        font = self._make_font()
        out_enabled = self.config.get("outline_enabled", True)
        out_size = self.config.get("outline_size", 1)
        out_color = self.config.get("outline_color", "#000000")

        y_start = 6
        row_h = font[1] + 10
        rows = ["cpu", "gpu", "ram", "fps"]
        self._outline_ids = {}
        self._text_ids = {}

        for i, key in enumerate(rows):
            y = y_start + i * row_h
            oids = []
            if out_enabled and out_size > 0:
                s = out_size
                for dx in range(-s, s + 1):
                    for dy in range(-s, s + 1):
                        if dx == 0 and dy == 0:
                            continue
                        tid = self.canvas.create_text(
                            4 + dx, y + dy, text="",
                            fill=out_color, anchor=tk.W, font=font)
                        oids.append(tid)
            self._outline_ids[key] = oids
            mid = self.canvas.create_text(3, y, text="",
                                          fill="#c9d1d9", anchor=tk.W, font=font)
            self._text_ids[key] = mid

    def _load_static_info(self):
        self._cpu_name = self._shorten_cpu(get_cpu_name())
        p, l = get_cpu_cores()
        self._cpu_cores = f"{p}C{l}T"
        gpus = get_gpu_static()
        if gpus and gpus[0].get("name"):
            self._gpu_name = self._shorten_gpu(gpus[0]["name"])
            self._gpu_vram_total = gpus[0].get("vram_total_mb", 0)
        else:
            self._gpu_name = ""
            self._gpu_vram_total = 0

    @staticmethod
    def _shorten_cpu(name):
        for kw in ["i3-", "i5-", "i7-", "i9-", "Ryzen", "Ultra"]:
            idx = name.lower().find(kw.lower())
            if idx != -1:
                return name[idx:]
        return name if len(name) <= 30 else name[:27] + "..."

    @staticmethod
    def _shorten_gpu(name):
        for kw in ["RTX", "GTX", "RX", "Arc", "Quadro", "Radeon"]:
            idx = name.upper().find(kw.upper())
            if idx != -1:
                short = name[idx:]
                if len(short) > 25:
                    parts = short.split()
                    result = []
                    for p in parts:
                        result.append(p)
                        if len(" ".join(result)) > 20:
                            break
                    short = " ".join(result)
                return short
        return name if len(name) <= 22 else name[:19] + "..."

    def _color_pct(self, pct):
        if pct > 80:
            return "#ff4444"
        elif pct > 50:
            return "#ffaa00"
        return self.config.get("color", "#44ff44")

    def _set_text(self, key, text, color):
        for oid in self._outline_ids.get(key, []):
            self.canvas.itemconfig(oid, text=text)
        self.canvas.itemconfig(self._text_ids[key], text=text, fill=color)

    def _update(self):
        cpu_pct = get_cpu_percent()
        cpu_freq, _ = get_cpu_freq()
        freq_str = f"{cpu_freq/1000:.1f}GHz" if cpu_freq > 0 else "--"

        self._set_text("cpu",
                       f"CPU {cpu_pct:>4.0f}%  {freq_str:>5s}  {self._cpu_cores:>7s}  {self._cpu_name}",
                       self._color_pct(cpu_pct))

        mem = get_memory_info()
        self._set_text("ram",
                       f"RAM {mem['percent']:>4.0f}%  {mem['used_gb']:.1f}/{mem['total_gb']:.1f}GB",
                       self._color_pct(mem["percent"]))

        if self.tick % 3 == 0:
            self._gpu_usage, self._gpu_vram_used = get_gpu_usage()

        vram_str = f"{self._gpu_vram_used}/{self._gpu_vram_total}MB" if self._gpu_vram_total > 0 else "--"
        self._set_text("gpu",
                       f"GPU {self._gpu_usage:>4.0f}%  {vram_str:>14s}  {self._gpu_name}",
                       self._color_pct(self._gpu_usage))

        fps_val = get_fps()
        if fps_val > 0:
            self._set_text("fps", f"FPS {fps_val:>4d}",
                           self._color_pct(min(fps_val / 1.44, 100)))
        else:
            self._set_text("fps", "FPS   --", "#888888")

        self.tick += 1
        self.root.after(1000, self._update)

    def _bind_events(self):
        self._drag_x = 0
        self._drag_y = 0

        def start_drag(event):
            self._drag_x = event.x
            self._drag_y = event.y

        def do_drag(event):
            self.root.geometry(f"+{self.root.winfo_x() + event.x - self._drag_x}"
                               f"+{self.root.winfo_y() + event.y - self._drag_y}")

        self.canvas.bind("<ButtonPress-1>", start_drag)
        self.canvas.bind("<B1-Motion>", do_drag)

    def _start_tray(self):
        try:
            from PIL import Image
            if not os.path.exists(ICON_PATH):
                from create_icon import create_icon
                create_icon()
            image = Image.open(ICON_PATH)
        except Exception:
            image = Image.new("RGB", (64, 64), (0, 200, 100))

        import pystray

        def on_show(icon, item):
            self.root.after(0, self.root.deiconify)

        def on_settings(icon, item):
            self.root.after(0, self._open_settings)

        def on_through(icon, item):
            self.root.after(0, self._toggle_click_through)

        def on_quit(icon, item):
            self._tray_stop.set()
            icon.stop()
            self.root.after(0, self._do_quit)

        menu = pystray.Menu(
            pystray.MenuItem("显示设置", on_settings, default=True),
            pystray.MenuItem("切换穿透", on_through),
            pystray.Menu.SEPARATOR,
            pystray.MenuItem("退出", on_quit),
        )

        self._tray = pystray.Icon("sysmon", image, "System Monitor", menu)

        def run_tray():
            self._tray.run()

        t = threading.Thread(target=run_tray, daemon=True)
        t.start()

    def _toggle_click_through(self):
        self._click_through = not self._click_through
        _set_click_through(self._hwnd, self._click_through)

    def _open_settings(self):
        if self._settings_win is not None and self._settings_win.win.winfo_exists():
            self._settings_win.win.lift()
            self._settings_win.win.focus_force()
            return
        self._settings_win = SettingsWindow(self.root, self.config,
                                            self._on_settings_changed)
        self._settings_win.win.protocol("WM_DELETE_WINDOW",
                                        self._on_settings_closed)

    def _on_settings_closed(self):
        self._settings_win = None

    def _on_settings_changed(self, new_config):
        self.config = new_config
        self._rebuild_text()

    def _rebuild_text(self):
        for oids in self._outline_ids.values():
            for oid in oids:
                self.canvas.delete(oid)
        for mid in self._text_ids.values():
            self.canvas.delete(mid)

        font = self._make_font()
        out_enabled = self.config.get("outline_enabled", True)
        out_size = self.config.get("outline_size", 1)
        out_color = self.config.get("outline_color", "#000000")

        y_start = 6
        row_h = font[1] + 10
        self._outline_ids = {}
        self._text_ids = {}

        for i, key in enumerate(["cpu", "gpu", "ram", "fps"]):
            y = y_start + i * row_h
            oids = []
            if out_enabled and out_size > 0:
                s = out_size
                for dx in range(-s, s + 1):
                    for dy in range(-s, s + 1):
                        if dx == 0 and dy == 0:
                            continue
                        tid = self.canvas.create_text(
                            4 + dx, y + dy, text="",
                            fill=out_color, anchor=tk.W, font=font)
                        oids.append(tid)
            self._outline_ids[key] = oids
            mid = self.canvas.create_text(3, y, text="",
                                          fill="#c9d1d9", anchor=tk.W, font=font)
            self._text_ids[key] = mid

    def _do_quit(self):
        stop_fps_monitor()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = SystemMonitorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
