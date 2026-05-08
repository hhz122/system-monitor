import psutil
import subprocess
import winreg
import threading
import time
import hashlib

_cache = {}
_fps_lock = threading.Lock()
_fps_current = 0
_fps_running = False
_fps_thread = None


def _read_registry_cpu_name():
    try:
        key = winreg.OpenKey(
            winreg.HKEY_LOCAL_MACHINE,
            r"HARDWARE\DESCRIPTION\System\CentralProcessor\0"
        )
        name, _ = winreg.QueryValueEx(key, "ProcessorNameString")
        winreg.CloseKey(key)
        return name.strip()
    except Exception:
        return None


def _wmi_cpu_name():
    try:
        import wmi
        w = wmi.WMI()
        for cpu in w.Win32_Processor():
            return cpu.Name.strip()
    except Exception:
        return None


def get_cpu_name():
    if "cpu_name" in _cache:
        return _cache["cpu_name"]

    name = _read_registry_cpu_name()
    if not name:
        name = _wmi_cpu_name()
    if not name:
        import platform
        name = platform.processor()

    _cache["cpu_name"] = name
    return name


def get_cpu_cores():
    if "cpu_cores" in _cache:
        return _cache["cpu_cores"]
    p = psutil.cpu_count(logical=False)
    l = psutil.cpu_count(logical=True)
    _cache["cpu_cores"] = (p, l)
    return (p, l)


def _init_cpu_percent():
    psutil.cpu_percent(interval=None)


def get_cpu_percent():
    return psutil.cpu_percent(interval=None)


def get_cpu_freq():
    freq = psutil.cpu_freq()
    if freq:
        return round(freq.current), round(freq.max) if freq.max else 0
    return 0, 0


def get_memory_info():
    mem = psutil.virtual_memory()
    return {
        "total_gb": round(mem.total / (1024 ** 3), 1),
        "used_gb": round(mem.used / (1024 ** 3), 1),
        "available_gb": round(mem.available / (1024 ** 3), 1),
        "percent": mem.percent,
    }


def _query_gpu_static():
    gpus = []
    try:
        import wmi
        w = wmi.WMI()
        for gpu in w.Win32_VideoController():
            name = gpu.Name.strip() if gpu.Name else ""
            driver = gpu.DriverVersion if gpu.DriverVersion else ""
            ram_mb = 0
            if gpu.AdapterRAM:
                ram_mb = round(int(gpu.AdapterRAM) / (1024 ** 2))
            gpus.append({
                "name": name,
                "driver": driver,
                "vram_total_mb": ram_mb,
            })
    except Exception:
        pass

    if not gpus:
        gpus.append({"name": "", "driver": "", "vram_total_mb": 0})

    _cache["gpu_static"] = gpus
    return gpus


def get_gpu_static():
    if "gpu_static" in _cache:
        return _cache["gpu_static"]
    return _query_gpu_static()


def get_gpu_usage():
    try:
        result = subprocess.run(
            ["nvidia-smi",
             "--query-gpu=utilization.gpu,memory.used",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=3,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        if result.returncode == 0 and result.stdout.strip():
            parts = result.stdout.strip().split(",")
            usage = int(parts[0].strip()) if len(parts) >= 1 else 0
            vram_used = int(parts[1].strip()) if len(parts) >= 2 else 0
            return usage, vram_used
    except Exception:
        pass
    return 0, 0


def _fps_capture_loop():
    global _fps_current
    try:
        import mss
    except ImportError:
        return

    region_size = 80
    screen_w = 1920
    screen_h = 1080

    with mss.mss() as sct:
        monitors = sct.monitors
        if len(monitors) > 1:
            screen_w = monitors[1]["width"]
            screen_h = monitors[1]["height"]

        left = max(0, (screen_w - region_size) // 2)
        top = max(0, (screen_h - region_size) // 2)
        region = {"left": left, "top": top,
                  "width": region_size, "height": region_size}

        last_hash = b""
        frame_count = 0
        last_reset = time.perf_counter()

        while _fps_running:
            try:
                img = sct.grab(region)
                raw = img.bgra if hasattr(img, 'bgra') else img.raw
                h = hashlib.md5(raw).digest()

                if h != last_hash:
                    last_hash = h
                    frame_count += 1

                now = time.perf_counter()
                elapsed = now - last_reset
                if elapsed >= 1.0:
                    with _fps_lock:
                        _fps_current = round(frame_count / elapsed)
                    frame_count = 0
                    last_reset = now

                time.sleep(0.008)
            except Exception:
                time.sleep(0.1)
                continue

        with _fps_lock:
            _fps_current = 0


def start_fps_monitor():
    global _fps_running, _fps_thread
    if _fps_running:
        return
    _fps_running = True
    _fps_thread = threading.Thread(target=_fps_capture_loop, daemon=True)
    _fps_thread.start()


def stop_fps_monitor():
    global _fps_running, _fps_thread
    _fps_running = False
    if _fps_thread:
        _fps_thread.join(timeout=2)
        _fps_thread = None


def get_fps():
    with _fps_lock:
        return _fps_current


_init_cpu_percent()
