# CloudPulse v2.0.2

> **v2.0.2 hotfix:** background-crash hardening, a full built-in server-radar fallback and graceful handling of Windows-protected settings (plus the v2.0.1 `WindowsPath` fix).

A compact Windows desktop utility (Python + PyQt6): **real profile-based system tweaks**, a **Task Manager-style live monitor**, a **Network Suite** (1-click gaming boost, smart DNS, stack repair, region-grouped server radar) and an official **driver search hub** in a frameless, seven-language UI.

## What's new in v2.0.0 (major release, 06.12.2026)

- **Drivers tab:** a dark-glass official driver search hub with GPU / motherboard / CPU / Audio & LAN category pills, a model box, **Auto-fill My Hardware** (read-only WMI detection) and a **Find Driver in Browser** button that opens the matching official NVIDIA, AMD, Intel, ASUS, MSI, Gigabyte, ASRock or Realtek page. Quick official portal buttons for NVIDIA, AMD, Intel and Realtek are one click away.
- **Games (coming soon):** the half-working scanner was removed; per-game auto profiles are now an honest, clean *Coming Soon* teaser card.
- **Seven languages:** Русский (default), English, Deutsch, Français, Español, 中文（简体） and 한국어 - switchable live in Settings.
- **Boost:** network/ping tweaks moved to the Network tab, two new Max FPS tweaks (Shader Cache Size & GPU Power Management Mode, Background Apps & Game Bar Presence Writer) and a **Windows Telemetry & Bloat Cleanup** bundle in Max FPS and Chill (DiagTrack, Copilot & Widgets, Game Bar DVR, Start suggestions).
- **Network:** a crisp expand prompt without a hardcoded tweak count, fully translated boost copy, compact 10 | 20 | 30 | 50 | 100 packet pills, nine distinct IP:Port presets, NextDNS instead of the retired Level3 resolvers, and a cleaner, better-spaced server radar.
- **Toolbox & Settings:** Toolbox cards span the full width like Boost, and the accent swatches sit in a tight centred 2x4 grid. All themes are kept, including Pure White & Black and Crimson Obsidian.
- **Resource footprint:** telemetry, ping, process scans and chart repaints pause when their tab is hidden or the window is in the tray; garbage collection and a working-set trim run after startup, tab switches and heavy scans; the stylesheet and icons are cached.
- **Polish everywhere:** every `?` button is small, aligned and explains only practical effects in all seven languages, with no hover tooltips.

## Safety model

Two modes, switched by `--preview`:

- **PREVIEW (read-only):** every mutation (tweaks, profiles, DNS apply/flush, power plans, End Task, priority, cache cleanup, startup autostart, Explorer restart, update-cache clear) raises `SafetyBlock`. Only telemetry, radar, DNS benchmark, scans and health checks run.
- **LIVE:** each entry point calls `core.safety.require_live()`; admin-only steps report `Requires Admin` honestly instead of failing silently.

`tests/smoke_test.py` exercises both: it forces preview mode to assert every mutation is blocked, then stubs registry/powercfg/sc/PowerShell/memory/state persistence to dry-run **all 39 tweak handlers** plus `apply_gaming_boost`, `apply_profile` and `restore_defaults` in live mode with zero system changes.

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
