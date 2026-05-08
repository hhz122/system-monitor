# System Monitor — 系统硬件检测工具

轻量级 Windows 系统硬件监控悬浮窗，支持 CPU / GPU / 内存 / 实时 FPS，全透明背景叠加，系统托盘驻留。

> 像 QQ 一样藏在任务栏右下角，右键托盘图标操作，不占用快捷键。

---

## 功能特性

| 功能 | 说明 |
|------|------|
| **CPU 监控** | 型号（i7-12700H 等）、占用率、频率、核心数 |
| **GPU 监控** | NVIDIA 显卡名称、使用率、显存占用 |
| **内存监控** | 已用/总计、百分比 |
| **实时 FPS** | 屏幕画面帧率检测 |
| **每词条独立调色** | 「CPU」标签红色，「12%」黄色 —— 每个词条颜色独立设置 |
| **RGB 取色盘** | 点击色块弹出系统取色盘，无限颜色 |
| **显示开关** | 可隐藏 CPU/GPU 型号名称 |
| **14 套字体** | Consolas、Cascadia Code、微软雅黑、黑体、楷体…… |
| **透明悬浮窗** | 全透明背景 + 文字描边 |
| **全屏游戏叠加** | 强制置顶，不影响游戏 |
| **系统托盘** | 右下角托盘图标，右键操作 |
| **鼠标穿透** | 游戏中点击穿透，不误触 |

---

## 界面

```
（透明背景，文字悬浮）

CPU  12%  2.3GHz  14C20T  i7-12700H
GPU   3%  889/6141MB     RTX 4050
RAM  34%  8.0/23.8GB
FPS  60
```

每个词条（`CPU`、`12%`、`2.3GHz`……）颜色均可独立设置。

---

## 系统要求

- Windows 10 / 11 (64-bit)
- NVIDIA 显卡 + 驱动（GPU 占用率需要 nvidia-smi）
- Python 3.8+（源码运行）

---

## 快速开始

### 直接运行 EXE

下载 [Releases](../../releases) 中的 `SystemMonitor.exe`，双击运行。

### 从源码运行

```bash
git clone https://github.com/your-username/system-monitor.git
cd system-monitor
pip install -r requirements.txt
python main.py
```

---

## 使用说明

| 操作 | 方法 |
|------|------|
| **启动** | 双击 EXE，托盘出现绿色图标 |
| **打开设置** | 右键托盘图标 →「显示设置」 |
| **切换穿透** | 右键托盘图标 →「切换穿透」 |
| **移动位置** | 左键拖拽悬浮窗 |
| **退出** | 右键托盘图标 →「退出」 |

### 设置面板

右键托盘图标 →「显示设置」：

**字体** — 14 套预设字体 + 大小滑块 (10~24px) + 粗体开关

**显示选项** — 勾选/取消「显示 CPU 型号」「显示 GPU 型号」

**文字描边** — 无描边 / 黑色 1~4px / 深灰 1~2px / 自定义色

**词条颜色** — 14 个独立词条，每个有独立色块按钮：

| 词条 | 默认色 |
|------|--------|
| CPU 标签 | 灰色 |
| CPU 占用% | 亮绿 |
| CPU 频率 | 浅灰 |
| CPU 核心数 | 浅灰 |
| CPU 型号 | 浅灰 |
| GPU 标签 | 灰色 |
| GPU 占用% | 亮绿 |
| GPU 显存 | 浅灰 |
| GPU 型号 | 浅灰 |
| RAM 标签 | 灰色 |
| RAM 占用% | 亮绿 |
| RAM 用量 | 浅灰 |
| FPS 标签 | 灰色 |
| FPS 数值 | 亮绿 |

点击任意色块 → 弹出 Windows RGB 取色盘，选色后点「应用」或「保存」即可。

---

## 打包

```bash
pip install pyinstaller
pyinstaller --onefile --windowed --icon=icon.ico --name=SystemMonitor --add-data="icon.ico;." main.py
```

打包后 `dist\SystemMonitor.exe` 约 32MB。

---

## 依赖

| 库 | 用途 |
|----|------|
| psutil | CPU / 内存监控 |
| wmi | 硬件信息查询 |
| mss | 屏幕截取（FPS） |
| pystray | 系统托盘 |
| Pillow | 图标处理 |
| PyInstaller | 打包 |

---

## 技术架构

```
main.py              — GUI（tkinter 悬浮窗 + pystray 托盘 + 设置面板）
hardware_monitor.py  — 硬件检测核心
create_icon.py       — 托盘图标生成
config.json          — 用户配置（自动生成）
icon.ico             — 图标文件
```

---

## License

MIT
