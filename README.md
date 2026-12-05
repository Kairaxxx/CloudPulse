# CloudPulse v1.5.0

A compact Windows desktop utility (Python + PyQt6): **real profile-based system tweaks**, a **Task Manager-style live monitor**, and a **Network Suite** (1-click gaming boost, smart DNS, stack repair, region-grouped server radar) in a frameless, six-language UI.

## What's new in v1.5.0 (public release, 05.12.2026)

- **Cloud app icon everywhere:** a high-contrast white-cloud-on-violet mark shipped as `assets/cloudpulse.ico` (16/32/48/64/128/256 px) + 256 px PNG, used by the window, taskbar, tray, titlebar emblem and the `CloudPulse.exe` build (`tools/gen_icon.py` regenerates it).
- **Six languages:** Русский (default), English, Deutsch, Français, Español, 中文（简体）- switchable live, 430+ strings per language, no English leftovers in the Russian UI.
- **Profile-specific Boost:** only the selected profile's sections are rendered - Max FPS (CPU & Scheduler, GPU & Frame Pacing, Bloat & Service Cleanup, Memory & Shader Cache), Low Latency (Input & USB/HID, Timer & MMCSS, DWM/Fullscreen) and Chill (Quiet Power, Update & Telemetry Pause, Standby Trim). The redundant *Custom* profile was removed - every profile is already fully customizable by expanding its sections.
- **Crisp toggles + zero-lag accordion:** a 42×22 switch with uniform padding and one animation, and a 150 ms accordion that measures its rows once (per language) instead of on every click.
- **Task Manager parity, for real:** CPU % reads the exact PDH `\Processor Information(_Total)\% Processor Utility` counter and GPU % sums every `\GPU Engine(*)` instance of the busiest adapter like the Performance tab. Two PDH decoding bugs were fixed (multi-string wildcard expansion and the formatted-value structure), so the numbers are real instead of 0.
- **Monitor overhaul:** large centred readouts inside every gauge (CPU %, GPU %, RAM GB, PING ms), four gauges spread across the full width, localized chart titles with plain-language subtitles and a labelled process inspector (PID / CPU % / Memory / Disk / Network) with System Idle filtered out.
- **Network overhaul:** 30 region-grouped servers with filter pills (Russia & CIS, Europe, Asia, Americas), eight DNS providers (Cloudflare, Google, Yandex, Quad9, AdGuard, OpenDNS, Level3, Comodo Secure), and a professional expandable **Network Optimizer & Anti-Lag** card with six real toggleable optimizations (TCP NoDelay, fast ACKs, throttling off, NIC power saving off, QoS DSCP priority, socket buffer tuning).
- **Toolbox rebuilt:** Startup Manager and the Power Timer are gone; the cache cleaner gained Browser/WebView2 and Windows Update/temp-log targets with aligned columns; the Power Plan Switcher (Balanced / High / Ultimate) and a Hardware & OS Specs card with Copy Specs were added; three new repair actions (Flush DNS & Winsock, Clear Shader Cache, Reset Audio Service).
- **Settings tightened:** the Monitoring & Network section was removed, two new themes (Pure White & Black, Amethyst Night) and three accents (Neon Emerald, Ice Cyan, Crimson Sunset) were added, the opacity slider ignores the mouse wheel (drag only), and a Configuration Backup & Safety card handles export/import/reset plus a "confirm before applying" switch.
- **Polish everywhere:** every `?` button is small, aligned and explains only practical effects in all six languages.

## Safety model

Two modes, switched by `--preview`:

- **PREVIEW (read-only):** every mutation (tweaks, profiles, DNS apply/flush, power plans, End Task, priority, cache cleanup, startup autostart, Explorer restart, update-cache clear) raises `SafetyBlock`. Only telemetry, radar, DNS benchmark, scans and health checks run.
- **LIVE:** each entry point calls `core.safety.require_live()`; admin-only steps report `Requires Admin` honestly instead of failing silently.

`tests/smoke_test.py` exercises both: it forces preview mode to assert every mutation is blocked, then stubs registry/powercfg/sc/PowerShell/memory/state persistence to dry-run **all 19 tweak handlers** plus `apply_gaming_boost`, `apply_profile` and `restore_defaults` in live mode with zero system changes.

## Layout

```
main.py            entry point: --preview / --screenshot / --auto-exit / --page
config.json        defaults (versioned)
assets/            cloudpulse.ico + cloudpulse.png (app icon)
tools/gen_icon.py  regenerates the icon assets
core/              safety lock, config, profiles, telemetry, radar, culprits,
                   dnsbench, power plans, processes, startup, repair, shutdown
                   timer, tweaks (system/privacy/network/memory/cleanup/updates)
ui/                frameless main window, 5 pages (Boost, Monitor, Network,
                   Toolbox, Updates) + Settings, theme system, widgets
utils/             i18n (ru/en/de/fr/es/zh), elevation, win32 helpers, net utils
tests/smoke_test.py offscreen smoke test + live-mode dry-run of every tweak
```

## Run

```
python main.py              # live mode
python main.py --preview    # read-only preview (no system changes)
python tests/smoke_test.py  # offscreen checks, exits 0 on success
```

## Build

```
venv\Scripts\pyinstaller.exe --noconfirm --onefile --windowed ^
    --icon assets\cloudpulse.ico --name CloudPulse main.py
```
