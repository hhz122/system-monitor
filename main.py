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
    ("Consolas", "Consolas"), ("Cascadia Code", "Cascadia Code"),
    ("JetBrains Mono", "JetBrains Mono"), ("Fira Code", "Fira Code"),
    ("Source Code Pro", "Source Code Pro"),
    ("Microsoft YaHei", "Microsoft YaHei"),
    ("Microsoft YaHei UI", "Microsoft YaHei UI"),
    ("SimHei (黑体)", "SimHei"), ("DengXian (等线)", "DengXian"),
    ("FangSong (仿宋)", "FangSong"), ("KaiTi (楷体)", "KaiTi"),
    ("Segoe UI", "Segoe UI"), ("Arial", "Arial"),
    ("Courier New", "Courier New"),
]

OUTLINE_PRESETS = [
    ("无描边", 0, "#000000"),
    ("黑色 1px", 1, "#000000"), ("黑色 2px", 2, "#000000"),
    ("黑色 3px", 3, "#000000"), ("黑色 4px", 4, "#000000"),
    ("深灰 1px", 1, "#111111"), ("深灰 2px", 2, "#111111"),
    ("描边颜色...", 0, "__custom__"),
]

ROW_KEYS = ["cpu", "gpu", "ram", "fps"]

COLOR_KEYS = {
    "cpu":    ["color_cpu_label", "color_cpu_pct", "color_cpu_freq",
               "color_cpu_cores", "color_cpu_name"],
    "gpu":    ["color_gpu_label", "color_gpu_pct", "color_gpu_vram",
               "color_gpu_name"],
    "ram":    ["color_ram_label", "color_ram_pct", "color_ram_used"],
    "fps":    ["color_fps_label", "color_fps_value"],
}

COLOR_LABELS_CN = {
    "color_cpu_label": "CPU ─ 标签",
    "color_cpu_pct":   "CPU ─ 占用%",
    "color_cpu_freq":  "CPU ─ 频率",
    "color_cpu_cores": "CPU ─ 核心数",
    "color_cpu_name":  "CPU ─ 型号",
    "color_gpu_label": "GPU ─ 标签",
    "color_gpu_pct":   "GPU ─ 占用%",
    "color_gpu_vram":  "GPU ─ 显存",
    "color_gpu_name":  "GPU ─ 型号",
    "color_ram_label": "RAM ─ 标签",
    "color_ram_pct":   "RAM ─ 占用%",
    "color_ram_used":  "RAM ─ 用量",
    "color_fps_label": "FPS ─ 标签",
    "color_fps_value": "FPS ─ 数值",
}

DEFAULT_CONFIG = {
    "font_family": "Consolas", "font_size": 12, "font_bold": True,
    "outline_enabled": True, "outline_size": 1, "outline_color": "#000000",
    "show_cpu_name": True, "show_gpu_name": True,
    "color_cpu_label": "#888888", "color_cpu_pct": "#44ff44",
    "color_cpu_freq": "#aaaaaa", "color_cpu_cores": "#aaaaaa",
    "color_cpu_name": "#cccccc",
    "color_gpu_label": "#888888", "color_gpu_pct": "#44ff44",
    "color_gpu_vram": "#aaaaaa", "color_gpu_name": "#cccccc",
    "color_ram_label": "#888888", "color_ram_pct": "#44ff44",
    "color_ram_used": "#aaaaaa",
    "color_fps_label": "#888888", "color_fps_value": "#44ff44",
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
        self._color_vars = {}

        self.win = tk.Toplevel(parent)
        self.win.title("显示设置 — System Monitor")

        self.win.geometry("480x640")
        self.win.resizable(False, False)
        self.win.configure(bg="#1e1e2e")
        self.win.attributes("-topmost", True)
        self.win.protocol("WM_DELETE_WINDOW", self._on_close)
        try:
            self.win.iconbitmap(ICON_PATH)
        except Exception:
            pass

        self._build()
        self._center_on_screen()

    def _center_on_screen(self):
        self.win.update_idletasks()
        pw = self.win.winfo_screenwidth()
        ph = self.win.winfo_screenheight()
        ww, wh = self.win.winfo_width(), self.win.winfo_height()
        self.win.geometry(f"+{(pw-ww)//2}+{(ph-wh)//2}")

    def _build(self):
        B = "#1e1e2e"
        F = "#e0e0e0"

        tk.Label(self.win, text="显示设置", bg=B, fg=F,
                 font=("Microsoft YaHei UI", 14, "bold")).pack(pady=(12, 4))

        canvas = tk.Canvas(self.win, bg=B, highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(self.win, orient=tk.VERTICAL, command=canvas.yview)
        self._scroll_frame = tk.Frame(canvas, bg=B)
        self._scroll_frame.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self._scroll_frame, anchor=tk.NW)
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(12, 0), pady=(0, 12))
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 12), pady=(0, 12))

        inner = self._scroll_frame

        self._build_font_section(inner, B, F)
        self._build_toggle_section(inner, B, F)
        self._build_outline_section(inner, B, F)
        self._build_color_section(inner, B, F)
        self._build_buttons(inner, B)

        self.win.bind("<MouseWheel>",
            lambda e: canvas.yview_scroll(int(-1 * (e.delta / 120)), "units"))

    def _sl(self, text, parent, B):
        tk.Label(parent, text=text, bg=B, fg="#8888cc",
                 font=("Microsoft YaHei UI", 9, "bold")).pack(
            anchor=tk.W, pady=(12, 2))

    def _build_font_section(self, parent, B, F):
        self._sl("字体", parent, B)
        fm = ttk.Combobox(parent,
                          values=[f[0] for f in FONT_PRESETS],
                          state="readonly",
                          font=("Microsoft YaHei UI", 9))
        key = next((n for n, c in FONT_PRESETS
                     if c == self.config.get("font_family", "Consolas")),
                   FONT_PRESETS[0][0])
        fm.set(key)
        fm.pack(fill=tk.X, padx=0, pady=2)
        fm.bind("<<ComboboxSelected>>",
                lambda e: setattr(self, '_font_val',
                                  next(c for n, c in FONT_PRESETS
                                       if n == fm.get())))
        self._font_val = next(c for n, c in FONT_PRESETS if n == key)

        sf = tk.Frame(parent, bg=B)
        sf.pack(fill=tk.X, pady=2)
        tk.Label(sf, text="大小:", bg=B, fg=F,
                 font=("Microsoft YaHei UI", 9)).pack(side=tk.LEFT)
        self._size_var = tk.IntVar(value=self.config.get("font_size", 12))
        tk.Scale(sf, from_=10, to=24, orient=tk.HORIZONTAL,
                 variable=self._size_var, bg=B, fg=F,
                 highlightbackground=B, troughcolor="#333355",
                 length=280).pack(side=tk.LEFT, padx=8)
        self._bold_var = tk.BooleanVar(value=self.config.get("font_bold", True))
        tk.Checkbutton(sf, text="粗体", variable=self._bold_var,
                       bg=B, fg=F, selectcolor=B,
                       activebackground=B, activeforeground=F,
                       font=("Microsoft YaHei UI", 9)).pack(side=tk.LEFT)

    def _build_toggle_section(self, parent, B, F):
        self._sl("显示选项", parent, B)
        tf = tk.Frame(parent, bg=B)
        tf.pack(fill=tk.X, pady=2)
        self._show_cpu_name = tk.BooleanVar(
            value=self.config.get("show_cpu_name", True))
        tk.Checkbutton(tf, text="显示 CPU 型号/核心", variable=self._show_cpu_name,
                       bg=B, fg=F, selectcolor=B,
                       activebackground=B, activeforeground=F,
                       font=("Microsoft YaHei UI", 9)).pack(side=tk.LEFT, padx=(0, 16))
        self._show_gpu_name = tk.BooleanVar(
            value=self.config.get("show_gpu_name", True))
        tk.Checkbutton(tf, text="显示 GPU 型号/显存", variable=self._show_gpu_name,
                       bg=B, fg=F, selectcolor=B,
                       activebackground=B, activeforeground=F,
                       font=("Microsoft YaHei UI", 9)).pack(side=tk.LEFT)

    def _build_outline_section(self, parent, B, F):
        self._sl("文字描边", parent, B)
        sv = self._find_outline_name()
        self._outline_var = tk.StringVar(value=sv)
        ttk.Combobox(parent, textvariable=self._outline_var,
                     values=[o[0] for o in OUTLINE_PRESETS],
                     state="readonly",
                     font=("Microsoft YaHei UI", 9)).pack(fill=tk.X, pady=2)
        self._outline_var.trace_add("write", self._on_outline_change)
        self._outline_enabled = self.config.get("outline_enabled", True)
        self._outline_size = self.config.get("outline_size", 1)
        self._outline_color_val = self.config.get("outline_color", "#000000")

    def _find_outline_name(self):
        if not self.config.get("outline_enabled", True):
            return "无描边"
        for name, s, c in OUTLINE_PRESETS:
            if s == self.config.get("outline_size", 1) and \
               c.upper() == self.config.get("outline_color", "#000000").upper():
                return name
        return "描边颜色..."

    def _on_outline_change(self, *args):
        for n, sz, cl in OUTLINE_PRESETS:
            if n == self._outline_var.get():
                if cl == "__custom__":
                    c = colorchooser.askcolor(color=self._outline_color_val,
                                              title="选择描边颜色")
                    if c and c[1]:
                        self._outline_color_val = c[1]
                        self._outline_enabled = True
                        self._outline_size = max(1, sz)
                elif sz == 0:
                    self._outline_enabled = False
                    self._outline_size = 0
                else:
                    self._outline_enabled = True
                    self._outline_size = sz
                    self._outline_color_val = cl
                break

    def _build_color_section(self, parent, B, F):
        self._sl("词条颜色", parent, B)
        hint = tk.Label(parent,
            text="点击色块 → RGB 取色盘，修改立即生效",
            bg=B, fg="#666688",
            font=("Microsoft YaHei UI", 8))
        hint.pack(anchor=tk.W, pady=(0, 4))

        all_keys = []
        for row in ROW_KEYS:
            all_keys.extend(COLOR_KEYS[row])

        for ck in all_keys:
            self._add_color_picker(parent, B, F, ck)

    def _add_color_picker(self, parent, B, F, ck):
        row = tk.Frame(parent, bg=B, height=28)
        row.pack(fill=tk.X, pady=1)
        row.pack_propagate(False)

        curr = self.config.get(ck, "#888888")
        self._color_vars[ck] = curr

        swatch = tk.Canvas(row, width=22, height=22, bg=curr,
                           highlightthickness=1, highlightbackground="#555577",
                           cursor="hand2")
        swatch.pack(side=tk.LEFT, padx=(0, 8))
        swatch.bind("<Button-1>", lambda e, k=ck: self._pick_color(k))
        self._color_vars[f"__btn_{ck}"] = swatch

        label_text = COLOR_LABELS_CN.get(ck, ck)
        tk.Label(row, text=label_text, bg=B, fg=F,
                 font=("Microsoft YaHei UI", 9),
                 anchor=tk.W).pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Label(row, text=curr, bg=B, fg="#666688",
                 font=("Consolas", 8)).pack(side=tk.RIGHT)

    def _pick_color(self, ck):
        old = self._color_vars.get(ck, "#888888")
        result = colorchooser.askcolor(color=old, title=f"选择颜色 ─ {COLOR_LABELS_CN.get(ck, ck)}")
        if result and result[1]:
            new_color = result[1]
            self._color_vars[ck] = new_color
            swatch = self._color_vars.get(f"__btn_{ck}")
            if swatch:
                swatch.configure(bg=new_color)

    def _gather_config(self):
        cfg = {
            "font_family": self._font_val,
            "font_size": self._size_var.get(),
            "font_bold": self._bold_var.get(),
            "outline_enabled": self._outline_enabled,
            "outline_size": self._outline_size,
            "outline_color": self._outline_color_val,
            "show_cpu_name": self._show_cpu_name.get(),
            "show_gpu_name": self._show_gpu_name.get(),
        }
        for ck in COLOR_KEYS["cpu"] + COLOR_KEYS["gpu"] + \
                   COLOR_KEYS["ram"] + COLOR_KEYS["fps"]:
            cfg[ck] = self._color_vars.get(ck, DEFAULT_CONFIG.get(ck, "#888888"))
        return cfg

    def _build_buttons(self, parent, B):
        bf = tk.Frame(parent, bg=B)
        bf.pack(fill=tk.X, pady=(14, 4))
        tk.Button(bf, text="取消", width=8, bg="#333355", fg="#e0e0e0",
                  activebackground="#444466",
                  font=("Microsoft YaHei UI", 9),
                  command=self._on_close).pack(side=tk.RIGHT, padx=(6, 0))
        tk.Button(bf, text="保存", width=8, bg="#4444ff", fg="#ffffff",
                  activebackground="#6666ff",
                  font=("Microsoft YaHei UI", 9),
                  command=self._on_save).pack(side=tk.RIGHT)
        tk.Button(bf, text="应用", width=8, bg="#4444cc", fg="#ffffff",
                  activebackground="#6666ee",
                  font=("Microsoft YaHei UI", 9),
                  command=self._on_apply).pack(side=tk.RIGHT, padx=6)

    def _config_changed(self):
        return self._gather_config() != self.config

    def _on_close(self):
        if self._config_changed():
            from tkinter import messagebox
            ans = messagebox.askyesnocancel("保存设置", "设置已修改，是否保存？")
            if ans is None:
                return
            if ans:
                self._on_save()
                return
        self.win.destroy()

    def _on_apply(self):
        self.config = self._gather_config()
        self.on_save(self.config)

    def _on_save(self):
        cfg = self._gather_config()
        _save_config(cfg)
        self.config = cfg
        self.on_save(cfg)
        self.win.destroy()


class SystemMonitorApp:
    def __init__(self, root):
        self.root = root
        self.config = _load_config()

        self.root.title("System Monitor")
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
        self._pieces = {}
        self._settings_win = None
        self._tray = None
        self._tray_stop = threading.Event()

        self._build_ui()
        self._load_static_info()
        self._update()
        self._bind_events()
        self._start_tray()
        start_fps_monitor()

    def _font(self):
        b = "bold" if self.config.get("font_bold", True) else "normal"
        return (self.config.get("font_family", "Consolas"),
                self.config.get("font_size", 12), b)

    def _cfg_color(self, key, fallback="#888888"):
        return self.config.get(key, fallback)

    def _get_piece_color(self, ck):
        return self._cfg_color(ck, "#888888")

    def _build_ui(self):
        if hasattr(self, "canvas"):
            self.canvas.destroy()

        self.canvas = tk.Canvas(self.root, bg=TK_KEY,
                                highlightthickness=0, bd=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        font = self._font()
        out_enabled = self.config.get("outline_enabled", True)
        out_size = self.config.get("outline_size", 1)
        out_color = self.config.get("outline_color", "#000000")

        y_start = 6
        row_h = font[1] + 10
        self._pieces = {}
        self._piece_order = {row: [] for row in ROW_KEYS}
        self._row_y = {row: y_start + i * row_h
                       for i, row in enumerate(ROW_KEYS)}

        self._root_w = 0

        for row in ROW_KEYS:
            y = self._row_y[row]
            self._pieces[row] = {}

        self.root.geometry("560x100")

    def _add_piece(self, row, slot, text, color, font, out_enabled, out_size, out_color, x_pos):
        y = self._row_y[row]
        ids = []
        if out_enabled and out_size > 0:
            s = out_size
            for dx in range(-s, s + 1):
                for dy in range(-s, s + 1):
                    if dx == 0 and dy == 0:
                        continue
                    tid = self.canvas.create_text(
                        x_pos + dx, y + dy, text=text,
                        fill=out_color, anchor=tk.W, font=font)
                    ids.append(tid)
        mid = self.canvas.create_text(
            x_pos, y, text=text, fill=color, anchor=tk.W, font=font)
        self._pieces[row][slot] = (ids, mid)
        self._piece_order[row].append(slot)

    def _c(self, key):
        return self._get_piece_color(key)

    def _render_all(self):
        for row in ROW_KEYS:
            for slot in list(self._pieces.get(row, {}).keys()):
                oids, mid = self._pieces[row][slot]
                for oid in oids:
                    self.canvas.delete(oid)
                self.canvas.delete(mid)

        font = self._font()
        out_enabled = self.config.get("outline_enabled", True)
        out_size = self.config.get("outline_size", 1)
        out_color = self.config.get("outline_color", "#000000")

        self._pieces = {row: {} for row in ROW_KEYS}
        self._piece_order = {row: [] for row in ROW_KEYS}

        cpu_pct = get_cpu_percent()
        cpu_freq, _ = get_cpu_freq()
        freq_str = f"{cpu_freq/1000:.1f}GHz" if cpu_freq > 0 else "--"

        mem = get_memory_info()

        if self.tick % 3 == 0:
            self._gpu_usage, self._gpu_vram_used = get_gpu_usage()

        fps_val = get_fps()

        show_cpu_name = self.config.get("show_cpu_name", True)
        show_gpu_name = self.config.get("show_gpu_name", True)

        x_positions = [3]

        def emit(row, slot, text, color):
            x = x_positions[0]
            self._add_piece(row, slot, text, color, font,
                            out_enabled, out_size, out_color, x)
            x_positions[0] = x + self._measure_text(text, font)

        def _fmt_pct(v):
            return f"{v:>4.0f}%"

        def _fmt_freq(s):
            return f"  {s:>5s}  "

        def _fmt_cores():
            return f"  {self._cpu_cores:>7s}  "

        def _fmt_name(name):
            return f"  {name}"

        def _fmt_vram():
            if self._gpu_vram_total > 0:
                return f"  {self._gpu_vram_used}/{self._gpu_vram_total}MB  "
            return "  --  "

        def _fmt_ram():
            return f"  {mem['used_gb']:.1f}/{mem['total_gb']:.1f}GB"

        emit("cpu", "label", "CPU", self._c("color_cpu_label"))
        emit("cpu", "pct", _fmt_pct(cpu_pct), self._c("color_cpu_pct"))
        emit("cpu", "freq", _fmt_freq(freq_str), self._c("color_cpu_freq"))
        if show_cpu_name:
            emit("cpu", "cores", _fmt_cores(), self._c("color_cpu_cores"))
            emit("cpu", "name", _fmt_name(self._cpu_name), self._c("color_cpu_name"))

        x_positions[0] = 3
        emit("gpu", "label", "GPU", self._c("color_gpu_label"))
        emit("gpu", "pct", _fmt_pct(self._gpu_usage), self._c("color_gpu_pct"))
        if show_gpu_name:
            emit("gpu", "vram", _fmt_vram(), self._c("color_gpu_vram"))
            emit("gpu", "name", _fmt_name(self._gpu_name), self._c("color_gpu_name"))

        x_positions[0] = 3
        emit("ram", "label", "RAM", self._c("color_ram_label"))
        emit("ram", "pct", _fmt_pct(mem["percent"]), self._c("color_ram_pct"))
        emit("ram", "used", _fmt_ram(), self._c("color_ram_used"))

        x_positions[0] = 3
        emit("fps", "label", "FPS", self._c("color_fps_label"))
        if fps_val > 0:
            emit("fps", "value", f"  {fps_val:>4d}", self._c("color_fps_value"))
        else:
            emit("fps", "value", "   --", self._c("color_fps_value"))

        w = max(x_positions[0] + 10, 260)
        h = len(ROW_KEYS) * (font[1] + 10) + 6
        self.root.geometry(f"{w}x{h}")

    def _measure_text(self, text, font):
        try:
            tid = self.canvas.create_text(0, 0, text=text, font=font, anchor=tk.W)
            bbox = self.canvas.bbox(tid)
            self.canvas.delete(tid)
            return (bbox[2] - bbox[0]) if bbox else len(text) * font[1]
        except Exception:
            return len(text) * font[1] * 0.7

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

    def _update(self):
        self._render_all()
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
        t = threading.Thread(target=self._tray.run, daemon=True)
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

    def _do_quit(self):
        stop_fps_monitor()
        self.root.destroy()


def main():
    root = tk.Tk()
    app = SystemMonitorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
