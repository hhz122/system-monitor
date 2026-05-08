# System Monitor — 系统硬件检测工具

一个轻量级 Windows 系统硬件监控悬浮窗，支持 CPU / GPU / 内存占用实时显示、实时 FPS 检测、全屏游戏叠加层。

> 像 QQ 一样驻留在系统托盘，右键托盘图标即可操作，不影响游戏和日常使用。

---

## 功能特性

| 功能 | 说明 |
|------|------|
| **CPU 监控** | 型号（自动识别 i7-12700H 等友好名称）、占用率、频率、物理/逻辑核心数 |
| **GPU 监控** | NVIDIA 显卡名称、使用率、显存占用 |
| **内存监控** | 已用 / 总计、百分比 |
| **实时 FPS** | 屏幕画面帧率检测（非刷新率） |
| **透明悬浮窗** | 全透明背景 + 文字描边，支持 14 套字体、10 种颜色、描边自定义 |
| **全屏游戏叠加** | Win32 API 强制置顶，不影响全屏游戏 |
| **系统托盘** | 像 QQ 一样驻留托盘，右键托盘图标操作 |
| **鼠标穿透** | 开启后鼠标点击穿透到下层窗口，不误触 |
| **设置持久化** | 所有设置保存在 `config.json`，下次启动自动恢复 |

---

## 界面截图

```
（透明背景，仅文字悬浮在画面上）

CPU   12%  2.3GHz  14C20T  i7-12700H
GPU    3%  889/6141MB     RTX 4050
RAM   34%  8.0/23.8GB
FPS   60
```

---

## 系统要求

- **操作系统**: Windows 10 / Windows 11 (64-bit)
- **NVIDIA 显卡**: 需要安装 NVIDIA 驱动（GPU 占用率通过 nvidia-smi 获取）
- **Python**: 3.8+（如果从源码运行）

---

## 快速开始

### 方式一：直接运行 EXE（推荐）

下载 [Releases](../../releases) 中的 `SystemMonitor.exe`，双击运行即可。

### 方式二：从源码运行

```bash
# 1. 克隆仓库
git clone https://github.com/your-username/system-monitor.git
cd system-monitor

# 2. 安装依赖
pip install -r requirements.txt

# 3. 运行
python main.py
```

---

## 使用说明

### 基本操作

| 操作 | 方法 |
|------|------|
| **启动** | 双击 `SystemMonitor.exe`，托盘出现图标 |
| **打开设置** | 右键托盘图标 → 「显示设置」 |
| **切换穿透** | 右键托盘图标 → 「切换穿透」 |
| **移动位置** | 左键拖拽悬浮窗文字区域 |
| **退出程序** | 右键托盘图标 → 「退出」 |

### 设置面板

右键托盘图标 → 「显示设置」打开设置窗口：

| 设置项 | 可选值 |
|--------|--------|
| **字体** | Consolas / Cascadia Code / JetBrains Mono / Fira Code / Source Code Pro / 微软雅黑 / 黑体 / 等线 / 仿宋 / 楷体 / Segoe UI / Arial / Courier New |
| **字体大小** | 10 ~ 24 px |
| **粗体** | 开 / 关 |
| **文字颜色** | 亮绿 / 青绿 / 天蓝 / 纯白 / 亮黄 / 橙色 / 品红 / 亮红 / 浅灰 / 自定义取色 |
| **描边** | 无描边 / 黑色 1~4px / 深灰 1~2px / 自定义取色 |

设置窗口底部有实时预览区域，点击「应用」立即生效，点击「保存」写入配置文件。

### 穿透模式

开启穿透模式后，鼠标点击悬浮窗会穿透到下层窗口。适合在游戏中避免误触监控窗口。

### 文件说明

| 文件 | 说明 |
|------|------|
| `config.json` | 用户配置文件（自动生成，可删除恢复默认） |
| `icon.ico` | 托盘图标文件 |

---

## 打包

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --icon=icon.ico --name=SystemMonitor --add-data="icon.ico;." main.py
```

打包后的 `SystemMonitor.exe` 位于 `dist/` 目录下，约 32MB。

---

## 依赖

| 库 | 用途 |
|----|------|
| [psutil](https://github.com/giampaolo/psutil) | CPU / 内存监控 |
| [wmi](https://github.com/tjguk/wmi) | 硬件信息查询 |
| [mss](https://github.com/BoboTiG/python-mss) | 屏幕截取（FPS 检测） |
| [pystray](https://github.com/moses-palmer/pystray) | 系统托盘图标 |
| [Pillow](https://python-pillow.org/) | 图标生成与处理 |

---

## 技术架构

```
main.py              — GUI 主程序（tkinter 悬浮窗 + pystray 托盘 + 设置面板）
hardware_monitor.py  — 硬件检测核心模块
create_icon.py       — 托盘图标生成器
config.json          — 用户配置文件（运行时生成）
icon.ico             — 托盘图标（首次运行自动生成）
```

- **背景透明**: tkinter `-transparentcolor` + Win32 `WS_EX_LAYERED`
- **全屏叠加**: Win32 `WS_EX_TOPMOST | WS_EX_NOACTIVATE | WS_EX_TOOLWINDOW`
- **鼠标穿透**: Win32 `WS_EX_TRANSPARENT` 动态开关
- **FPS 检测**: `mss` 截取屏幕中心 80×80 像素，MD5 哈希对比检测帧变化
- **GPU 占用**: 调用 `nvidia-smi` 命令行获取精确数据
- **CPU 名称**: Windows 注册表读取友好名称

---

## License

MIT
