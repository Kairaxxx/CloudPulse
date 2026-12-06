r"""Offscreen smoke test (v1.5.0): imports, tabs, profile sections, monitor,
network, toolbox, updates, settings, 6-language i18n, themes, layout
clipping, the shipped cloud icon, safety and a live-mode dry-run of every
tweak handler.

Run: venv\Scripts\python.exe tests\smoke_test.py
Zero system changes - the safety guard is forced into preview mode, and
the live dry-run stubs every mutation (registry / powercfg / sc /
PowerShell / memory) before touching the handlers.
"""

from __future__ import annotations

import os
import sys
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

FAILED: list[str] = []


def check(label: str, fn) -> None:
    try:
        fn()
        print(f"  ok   {label}")
    except Exception:  # noqa: BLE001
        FAILED.append(label)
        print(f"  FAIL {label}")
        traceback.print_exc()


def _expect_block(label: str, fn) -> None:
    from core import safety

    def inner() -> None:
        try:
            fn()
        except safety.SafetyBlock:
            return
        raise AssertionError(f"{label} was NOT blocked in preview")

    check(f"{label} blocked in preview", inner)


def main() -> int:
    print("== imports ==")
    for module in (
        "core.profiles", "core.telemetry", "core.radar", "core.culprits",
        "core.dnsbench", "core.power_plans", "core.processes", "core.startup",
        "core.repair", "core.tweaks.cleanup", "core.tweaks.privacy",
        "core.tweaks.updates", "core.tweaks.system", "core.tweaks.memory",
        "core.tweaks.network", "utils.i18n", "utils.elevation",
        "ui.theme", "ui.main_window", "ui.pages.toolbox_page",
        "ui.pages.updates_page", "ui.pages.radar_page",
        "ui.pages.telemetry_page", "ui.pages.dashboard",
        "ui.pages.settings_page", "ui.pages.games_page",
        "ui.pages.drivers_page", "ui.widgets.info",
    ):
        check(module, lambda m=module: __import__(m))

    from core import config, safety

    safety.set_preview(True)
    cfg = config.store
    # keep smoke isolated from desktop integration side effects
    cfg.update_local({"ui": {"tray_enabled": False, "hotkey_enabled": False}})

    print("== preview guard (v1.4.0 mutations) ==")

    def apply_tweak_blocked() -> None:
        from core import profiles
        profiles.apply_tweak("net_stack", cfg)
    _expect_block("apply_tweak", apply_tweak_blocked)

    def apply_new_tweak_blocked() -> None:
        from core import profiles
        profiles.apply_tweak("gpu_sched", cfg)
    _expect_block("apply_tweak (v1.4.0 gpu_sched)", apply_new_tweak_blocked)

    def apply_profile_blocked() -> None:
        from core import profiles
        profiles.apply_profile("max_fps", cfg)
    _expect_block("apply_profile", apply_profile_blocked)

    def gaming_boost_blocked() -> None:
        from core import profiles
        profiles.apply_gaming_boost(cfg)
    _expect_block("apply_gaming_boost", gaming_boost_blocked)

    def restore_blocked() -> None:
        from core import profiles
        profiles.restore_defaults(cfg)
    _expect_block("restore_defaults", restore_blocked)

    def dns_apply_blocked() -> None:
        from core import dnsbench
        dnsbench.apply_fastest(["1.1.1.1"], cfg)
    _expect_block("apply_fastest DNS", dns_apply_blocked)

    def dns_flush_blocked() -> None:
        from core import dnsbench
        dnsbench.flush()
    _expect_block("flush DNS/ARP", dns_flush_blocked)

    def full_flush_blocked() -> None:
        from core import dnsbench
        dnsbench.flush_full()
    _expect_block("full network flush", full_flush_blocked)

    def plan_blocked() -> None:
        from core import power_plans
        power_plans.set_plan("8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c", {})
    _expect_block("power plan switch", plan_blocked)

    def end_task_blocked() -> None:
        from core import processes
        processes.end_task(4242)
    _expect_block("End Task", end_task_blocked)

    def priority_blocked() -> None:
        from core import processes
        processes.set_priority(4242)
    _expect_block("Set High Priority", priority_blocked)

    def cleanup_blocked() -> None:
        from core.tweaks import cleanup
        cleanup.clean(["temp"], {})
    _expect_block("cache clean", cleanup_blocked)

    def startup_blocked() -> None:
        from core import startup
        startup.set_enabled("run:Smoke", True, {})
    _expect_block("startup toggle", startup_blocked)

    def autostart_blocked() -> None:
        from core import startup
        startup.set_autostart(True)
    _expect_block("Start with Windows", autostart_blocked)

    def timer_blocked() -> None:
        from core import shutdown_timer
        shutdown_timer.arm("shutdown", 15)
    _expect_block("power countdown arm", timer_blocked)

    def explorer_blocked() -> None:
        from core import repair
        repair.restart_explorer()
    _expect_block("Restart Explorer", explorer_blocked)

    def update_cache_blocked() -> None:
        from core import repair
        repair.clear_update_cache()
    _expect_block("Clear Windows Update cache", update_cache_blocked)

    def read_only_ok() -> None:
        from core import profiles, shutdown_timer, startup
        from core.tweaks import cleanup
        assert isinstance(profiles.profile_enabled("max_fps", cfg), list)
        assert isinstance(profiles.enabled_tweaks(cfg), list)
        assert shutdown_timer.status()["armed"] is False
        assert isinstance(startup.list_items(), list)
        assert isinstance(cleanup.scan(), list)
    check("read-only probes work in preview", read_only_ok)

    print("== i18n ==")

    def i18n_roundtrip() -> None:
        from utils import i18n
        assert i18n.DEFAULT_LANGUAGE == "ru"
        assert set(i18n.LANGUAGES) == {"ru", "en", "de", "fr", "es", "zh",
                                       "ko"}
        assert i18n.tr("Boost") == "Буст"
        # v1.4.0 pill + bundle strings are localised
        assert i18n.tr("Applied ✓") == "Применено ✓"
        assert i18n.tr("Requires Admin") == "Нужен администратор"
        assert i18n.tr("OPTIMIZATION BUNDLES") == "ПАКЕТЫ ОПТИМИЗАЦИИ"
        # v1.5.0: Russian audit fixes
        assert i18n.tr("Top Disk") == "По диску"
        assert i18n.tr("Profile selected") == "Профиль выбран"
        assert i18n.tr("NETWORK & PING TWEAKS") == "СЕТЕВЫЕ ТВИКИ И ПИНГ"
        assert i18n.tr("CPU & Scheduler Max Performance") == \
            "Максимум CPU и планировщика"
        # v2.0: every language covers every Russian key (no English left)
        ru_keys = set(i18n.TRANSLATIONS["ru"])
        for code in ("de", "fr", "es", "zh"):
            missing = ru_keys - set(i18n.TRANSLATIONS[code])
            assert not missing, (code, sorted(missing)[:5])
        for code in ("de", "fr", "es", "zh", "ko"):
            assert all(str(v).strip()
                       for v in i18n.TRANSLATIONS[code].values()), code
        # Korean covers every string the app can actually show
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "i18n_audit_smoke", ROOT / "tests" / "i18n_audit.py")
        audit = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(audit)
        missing = audit.all_source_keys() - set(i18n.TRANSLATIONS["ko"])
        assert not missing, sorted(missing)[:5]
        assert i18n.set_language("de") and i18n.tr("Monitor") == "Monitor"
        assert i18n.tr("Applied ✓") == "Angewendet ✓"
        assert i18n.set_language("fr") and i18n.tr("Boost") == "Boost"
        assert i18n.tr("Apply Profile") == "Appliquer le profil"
        assert i18n.set_language("es") and i18n.tr("Monitor") == "Monitor"
        assert i18n.tr("Apply Profile") == "Aplicar perfil"
        assert i18n.set_language("zh") and i18n.tr("Monitor") == "监控"
        assert i18n.tr("Apply Profile") == "应用配置"
        assert i18n.set_language("ko") and i18n.tr("Monitor") == "모니터"
        assert i18n.tr("Apply Profile") == "프로필 적용"
        assert i18n.set_language("en") and i18n.tr("Boost") == "Boost"
        assert i18n.set_language("ru") and i18n.tr("Settings") == "Настройки"
        assert not i18n.set_language("xx")
    check("7 languages (ru/en/de/fr/es/zh/ko) complete + live engine",
          i18n_roundtrip)

    print("== widgets ==")
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication(sys.argv[:1])

    from ui import theme
    from ui.main_window import MainWindow
    from ui.widgets.cards import StatCard, ValueBar
    from ui.widgets.info import InfoButton
    from ui.widgets.spline_graph import SplineGraph
    from ui.widgets.tabbar import TabBar
    from ui.widgets.titlebar import TitleBar
    from ui.widgets.toggle import AnimatedToggle

    app.setStyleSheet(theme.build_stylesheet())

    check("AnimatedToggle", lambda: AnimatedToggle(True))
    check("ValueBar", lambda: ValueBar(6))
    check("StatCard", lambda: StatCard("CPU"))
    check("InfoButton", lambda: InfoButton("Test", "Plain-language help", "safe"))

    def cloud_icon() -> None:
        from ui import icons
        ico = ROOT / "assets" / "cloudpulse.ico"
        png = ROOT / "assets" / "cloudpulse.png"
        assert ico.is_file(), "assets/cloudpulse.ico missing"
        assert png.is_file(), "assets/cloudpulse.png missing"
        icon = icons.app_icon()
        assert not icon.isNull()
        sizes = {(s.width(), s.height()) for s in icon.availableSizes()}
        for px in (16, 32, 48, 64, 128, 256):
            assert (px, px) in sizes, (px, sizes)
        pm = icons.app_pixmap(20)
        assert not pm.isNull() and pm.width() > 0
        # every tab glyph has a real drawer (no fallback dot)
        for kind in ("dashboard", "telemetry", "globe", "gamepad", "drivers",
                     "wrench", "sparkle"):
            assert kind in icons._DRAWERS, kind
            assert not icons.icon(kind, 15, "#8B5CF6").isNull(), kind
    check("cloud icon assets (16-256) + tab glyphs", cloud_icon)

    def elevation_helpers() -> None:
        from utils import elevation
        assert elevation.needs_banner(True) is False  # preview never banners
        orig = elevation.is_admin
        try:
            elevation.is_admin = lambda: False
            assert elevation.needs_banner(False) is True
            assert elevation.needs_banner(True) is False
            elevation.is_admin = lambda: True
            assert elevation.needs_banner(False) is False
        finally:
            elevation.is_admin = orig
        banner = elevation.AdminBanner()
        assert banner.msg.text()
        assert banner.btn.text().strip()
        banner.refresh_theme()
        banner.deleteLater()
        # never call restart_as_admin() here - it would show a UAC prompt
    check("elevation: is_admin + needs_banner + AdminBanner", elevation_helpers)
    check("SplineGraph multi-metric", lambda: SplineGraph(
        history=30, suffix=" %",
        series=[("cpu", "CPU"), ("gpu", "GPU"), ("ram", "RAM")],
        fixed_max=100.0))
    check("SplineGraph throughput", lambda: SplineGraph(
        history=30, suffix=" Mbps", series=[("down", "Down"), ("up", "Up")]))

    def spline_idles() -> None:
        graph = SplineGraph(
            history=30, suffix=" %", series=[("cpu", "CPU")], fixed_max=100.0)
        graph.set_series("cpu", [20.0] * 30)
        for _ in range(300):
            graph._step()
        assert not graph._timer.isActive(), "60 FPS loop must stop when idle"
    check("spline graph stops its 60 FPS loop when settled", spline_idles)
    check("TitleBar with tabs", lambda: TitleBar(
        "CloudPulse", "2.0.2", True,
        tabs=[("Boost", "dashboard"), ("Monitor", "telemetry")]))

    print("== theme system ==")

    def theme_roundtrip() -> None:
        names = theme.theme_names()
        assert len(names) == 10, names
        for required in ("obsidian", "monochrome", "midnight", "crimson",
                         "emerald", "amethyst", "solar", "amber_graphite",
                         "paper", "crimson_obsidian"):
            assert required in names, required
        for name in names:
            assert theme.set_theme(name)
            qss = theme.build_stylesheet()
            assert theme.BG in qss and theme.accent() in qss
        assert theme.set_theme("obsidian")
        app.setStyleSheet(theme.build_stylesheet())
    check("10 palettes incl. Solar Black & Gold, Amber Graphite, "
          "Pure White & Black, Crimson Obsidian", theme_roundtrip)

    print("== main window ==")
    window = None

    def build_window() -> None:
        nonlocal window
        window = MainWindow(cfg, preview=True, version="2.0.2")
    check("MainWindow build", build_window)
    if window is None:
        return 1
    check("window.show (offscreen)", window.show)
    app.processEvents()

    def shell_layout() -> None:
        assert window.size().width() == 980, window.size()
        assert window.size().height() == 660, window.size()
        assert window.titlebar.tabbar is not None
        assert len(window.titlebar.tabbar._buttons) == 7
        assert window.stack.count() == 8
        labels = [b.label for b in window.titlebar.tabbar._buttons]
        assert labels == ["Буст", "Монитор", "Сеть", "Игры", "Драйверы",
                          "Инструменты", "Обновления"], labels
        assert window.titlebar.gear_btn is not None
        assert not hasattr(window.titlebar, "mini_btn")
        assert not hasattr(window, "set_mini")
        assert str(cfg.get("app.version", "")) == "2.0.2"
        # v2.0: seven tabs, each with its own glyph
        from ui.main_window import SETTINGS_INDEX, TABS
        assert [kind for _label, kind in TABS] == [
            "dashboard", "telemetry", "globe", "gamepad", "drivers",
            "wrench", "sparkle"]
        assert SETTINGS_INDEX == len(TABS)
    check("980x660 shell, 7 pill tabs + tab glyphs, gear, no Mini, v2.0",
          shell_layout)

    sample = {
        "ts": 0.0, "cpu_pct": 37.0, "cpu_freq_mhz": 4600.0, "cpu_temp_c": 52.0,
        "cpu_per_core": [31.0, 44.0, 28.0, 55.0],
        "ram_pct": 61.0, "ram_used_gb": 9.8, "ram_total_gb": 16.0,
        "gpu_pct": 12.0, "gpu_temp_c": 44.0, "gpu_name": "Test GPU",
        "gpu_backend": "nvidia-smi",
        "gpu_vram_used_mb": 2048.0, "gpu_vram_total_mb": 8192.0,
        "ping_ms": 24.0, "ping_target": "1.1.1.1", "jitter_ms": 3.0,
        "loss_pct": 0.0,
        "up_mbps": 1.5, "down_mbps": 18.0, "up_mbs": 0.18, "down_mbs": 2.2,
        "net_up_kbs": 12.5, "net_down_kbs": 140.0,
        "culprits": {
            "rows": [
                {"pid": 101, "name": "chrome.exe", "cpu_pct": 42.0,
                 "ram_mb": 812.0, "disk_kbs": 1536.0, "conns": 9},
                {"pid": 102, "name": "steam.exe", "cpu_pct": 8.0,
                 "ram_mb": 300.0, "disk_kbs": 0.0, "conns": 4},
            ],
            "disk": [], "net": [], "net_up_kbs": 12.5, "net_down_kbs": 140.0,
        },
        "games_running": [],
    }
    check("render sample (all tabs)", lambda: window._on_sample(sample))
    check("render None ping/gpu", lambda: window._on_sample(
        dict(sample, ping_ms=None, gpu_pct=None, gpu_temp_c=None)))

    def boost_page() -> None:
        from core import profiles
        page = window.dashboard
        assert len(profiles.TWEAKS) == 39, len(profiles.TWEAKS)
        assert set(page._profile_chips) == set(profiles.PROFILES)
        # v1.5.0 Part 2: the redundant Custom profile is gone - 3 remain
        assert profiles.PROFILE_ORDER == ["max_fps", "low_latency", "chill"]
        assert "custom" not in profiles.PROFILES
        # v2.0: every network / ping tweak lives on the Network tab
        for key in profiles.PROFILE_SECTIONS:
            reachable = profiles.profile_section_keys(key)
            for net in ("net_stack", "game_qos", "socket_tuning",
                        "nic_offload", "tcp_global", "udp_priority",
                        "tcp_retry", "port_pool"):
                assert net not in reachable, (key, net)
        # profile-specific sections: ONLY the active profile's are rendered
        expected = {
            "max_fps": ("cpu_sched", "gpu_frame", "bloat_clean", "mem_cache",
                        "stream_headroom", "storage_streaming",
                        "telemetry_bloat"),
            "low_latency": ("input_usb", "timer_mmcss", "dwm_full",
                            "kernel_latency", "display_latency"),
            "chill": ("quiet_power", "update_telemetry", "standby_trim",
                      "quiet_comfort", "thermal_quiet", "focus_quiet",
                      "telemetry_bloat"),
        }
        assert dict(profiles.PROFILE_SECTIONS) == expected
        for key, sections in expected.items():
            page._on_profile_selected(key)
            assert tuple(page._bundle_cards) == sections, (
                key, tuple(page._bundle_cards))
            assert set(page._all_rows()) == set(
                profiles.profile_section_keys(key)), key
        page._on_profile_selected("max_fps")
        rows = page._all_rows()
        # v1.5.0 polish: every section starts collapsed on startup
        assert all(not card._expanded for card in page._bundle_cards.values())
        assert all(card.body_host.isHidden()
                   for card in page._bundle_cards.values())
        expected_rows = set(profiles.profile_section_keys("max_fps"))
        assert set(rows) == expected_rows, set(rows)
        # every default-enabled tweak is reachable from its section
        assert set(profiles.PROFILES["max_fps"].default_enabled) <= \
            expected_rows
        # profile chip selection syncs every toggle
        enabled = set(profiles.profile_enabled("max_fps", cfg))
        for key, row in rows.items():
            assert row.toggle.isChecked() == (key in enabled), key
        # section cards: "?" popover + on/total chip + expand button
        for card in page._bundle_cards.values():
            assert hasattr(card.info, "_toggle")
            assert "/" in card.count_chip.text(), card.count_chip.text()
            assert card.btn_expand.text()
        # toggling persists and round-trips (guard prevents loops)
        row = rows["scheduler"]
        before = row.toggle.isChecked()
        row.toggle.setChecked(not before)
        row.toggle.setChecked(before)
        assert row.toggle.isChecked() == before
        # every v1.4.0 pill state renders
        for state in ("off", "selected", "applying", "applied",
                      "needs_admin", "skipped", "failed", "locked"):
            rows["scheduler"].set_state(state)
        rows["scheduler"].set_state("selected" if before else "off")
        page._apply_pill_states(None, locked=True)
        # elevation banner exists but stays hidden in preview
        assert page.admin_banner is not None
        assert not page.admin_banner.isVisible()
        # Apply/Restore stay gated in preview
        assert not page.btn_apply.isEnabled()
        assert not page.btn_restore.isEnabled()
    check("boost: profile-specific sections + 39 tweaks + gated Apply",
          boost_page)

    def monitor_page() -> None:
        page = window.telemetry_page
        # v2.0: samples are only rendered on the visible page
        window.switch_page(1)
        app.processEvents()
        window._on_sample(sample)
        app.processEvents()
        assert not hasattr(page, "table"), "QTableWidget should be removed"
        assert not hasattr(page, "card_cpu")
        assert not hasattr(page, "card_gpu")
        # v1.4.0: header pill and empty net chart are gone
        assert not hasattr(page, "target_chip"), "header pill removed"
        assert not hasattr(page, "graph_net"), "empty net chart removed"
        assert hasattr(page, "proc_list_host")
        assert hasattr(page, "filter_buttons")
        assert set(page.filter_buttons.keys()) == {"all", "cpu", "ram",
                                                   "disk", "net"}
        # v1.5.0: Russian audit fix on the filter pills
        assert page.filter_buttons["cpu"].text() == "По CPU", \
            page.filter_buttons["cpu"].text()
        assert page.filter_buttons["ram"].text() == "По памяти", \
            page.filter_buttons["ram"].text()
        assert page.filter_buttons["disk"].text() == "По диску", \
            page.filter_buttons["disk"].text()
        assert page.filter_buttons["net"].text() == "По сети", \
            page.filter_buttons["net"].text()
        # exactly four gauges, each with a centred readout
        for name in ("gauge_cpu", "gauge_gpu", "gauge_ram", "gauge_ping"):
            assert hasattr(page, name), name
        # RAM ring shows the occupied percentage, the subtitle the GB figure
        assert page.gauge_ram._center_text is None
        assert page.gauge_ram._sub == "9.8 / 16.0 GB", page.gauge_ram._sub
        # v1.5.0: gauges stretch evenly (no trailing dead space)
        gauge_row = page.gauge_cpu.parentWidget().layout()
        assert [gauge_row.stretch(i) for i in range(4)] == [1, 1, 1, 1]
        # process cards are pooled (created once, reused in place)
        page._last_rows = list(sample["culprits"]["rows"])
        page._apply_filter("")
        visible = [c for c in page._proc_cards if not c.isHidden()]
        assert len(visible) == 2, len(visible)
        assert visible[0].name_lbl.full_text() == "Google Chrome"
        # labelled columns instead of cryptic C/R/D/N shorthand
        assert visible[0].cpu_lbl.text() == "42%", visible[0].cpu_lbl.text()
        assert visible[0].ram_lbl.text() == "812 MB", visible[0].ram_lbl.text()
        assert visible[0].disk_lbl.text() == "1.5 MB/s", \
            visible[0].disk_lbl.text()
        assert visible[0].net_lbl.text() == "9", visible[0].net_lbl.text()
        pooled = len(page._proc_cards)
        page.search_input.setText("steam")
        page._apply_filter()
        visible = [c for c in page._proc_cards if not c.isHidden()]
        assert len(visible) == 1, len(visible)
        assert len(page._proc_cards) == pooled, "cards must be pooled"
        page.search_input.setText("")
        page._apply_filter()
        page._select_card(page._proc_cards[0])
        assert page._selected_pid is not None
        assert page.task_status.text().startswith("Выбрано:"), \
            page.task_status.text()
        assert not page.btn_end.isEnabled()
        assert not page.btn_prio.isEnabled()
        page.set_net_unit("mbs")   # compat no-op (chart removed)
        page.set_net_unit("mbps")

        # System Idle is filtered out of the culprit sampler
        from core import culprits
        assert culprits._is_idle_noise("System Idle Process", 0)
        assert culprits._is_idle_noise("System Idle Process", 4)
        assert not culprits._is_idle_noise("chrome.exe", 101)
    check("monitor: centred gauge readouts + labelled columns + pooled cards",
          monitor_page)

    def network_page() -> None:
        page = window.radar_page
        # v1.4.0: passive connection table removed
        assert not hasattr(page, "conn_card"), "connection card removed"
        assert not hasattr(page, "_conn_timer"), "connection timer removed"
        # new action cards
        assert not hasattr(page, "boost_card"), \
            "duplicate boost card must be merged into the optimizer"
        assert hasattr(page, "btn_gaming_boost")
        assert hasattr(page, "boost_status")
        assert hasattr(page, "repair_card")
        assert hasattr(page, "btn_flush")
        assert hasattr(page, "btn_flush_full")
        assert hasattr(page, "repair_status")
        assert hasattr(page, "stress_combo")
        assert page.stress_combo.count() >= 3, page.stress_combo.count()
        assert page._stress_target(), "stress target must resolve"
        # v2.0: compact packet-count pills (10 | 20 | 30 | 50 | 100)
        from ui.pages.radar_page import _STRESS_COUNTS
        assert _STRESS_COUNTS == (10, 20, 30, 50, 100)
        assert set(page._stress_pills) == set(_STRESS_COUNTS)
        page._set_stress_count(50)
        assert page._stress_count == 50
        page._set_stress_count(20)
        assert page._stress_count == 20
        assert page.admin_banner is not None
        # v1.5.0: network/ping tweaks moved here from Boost
        assert hasattr(page, "net_card")
        assert hasattr(page, "btn_net_apply")
        assert set(page.net_toggles) == {"net_stack", "game_qos",
                                         "socket_tuning", "nic_offload",
                                         "tcp_global", "udp_priority",
                                         "dns_refresh", "tcp_retry",
                                         "port_pool"}
        # the unified card starts collapsed - the arrow opens the tweaks
        assert page._net_expanded is False
        assert page.net_body.isHidden()
        page._toggle_net_body()
        assert page._net_expanded is True and not page.net_body.isHidden()
        page._toggle_net_body()
        assert page.net_body.isHidden()
        toggle = page.net_toggles["net_stack"]
        before = toggle.isChecked()
        toggle.setChecked(not before)
        saved = set(cfg.get("network.tweaks.enabled") or [])
        assert ("net_stack" in saved) == (not before), saved
        toggle.setChecked(before)
        saved = set(cfg.get("network.tweaks.enabled") or [])
        assert ("net_stack" in saved) == before, saved
        # region pills filter the compact server list
        assert set(page.region_buttons) == {"all", "russia_cis", "europe",
                                            "asia", "americas"}
        page._set_region("europe")
        visible = {sid for sid, (w, _r) in page._server_widgets.items()
                   if not w.isHidden()}
        assert visible and all(
            page._server_widgets[sid][1] == "europe" for sid in visible)
        page._set_region("all")
        # smart DNS optimizer: eight providers, NextDNS replaced Level3
        assert hasattr(page, "dns_rows")
        assert set(page.dns_rows) == {"Cloudflare", "Google", "Yandex",
                                      "Quad9", "AdGuard", "OpenDNS",
                                      "NextDNS", "Comodo Secure"}, \
            set(page.dns_rows)
        assert hasattr(page, "btn_dns_apply")
        assert hasattr(page, "host_input")
        assert hasattr(page, "btn_stress")
        assert hasattr(page, "btn_ping_all")
        assert hasattr(page, "btn_best")
        assert hasattr(page, "stab_card")
        assert len(page.server_rows) >= 33, len(page.server_rows)
        for sid in ("moscow", "vvo", "ala", "rov", "krd", "kzn",
                    "nng", "min", "hel", "lon", "par", "mad", "vie", "ist",
                    "dxb", "tpe", "syd", "nyc", "ash", "dal", "lax", "chi"):
            assert sid in page.server_rows, sid
        # v2.0: Khabarovsk and Samara were dropped from the radar
        assert "khv" not in page.server_rows
        assert "sam" not in page.server_rows
        # 9 one-click IP:Port game/DNS presets ride in the same combo
        datas = [page.preset_combo.itemData(i)
                 for i in range(page.preset_combo.count())]
        for target in ("162.254.193.47:27015", "146.66.152.12:27015",
                       "78.46.245.2:27015", "1.1.1.1:443", "8.8.8.8:443",
                       "9.9.9.9:53", "45.90.28.0:53", "208.67.222.222:443",
                       "94.140.14.14:443"):
            assert target in datas, target
        assert len(datas) == len(set(datas)), "duplicate IP:Port presets"
        page._on_dns_done([
            {"provider": "Cloudflare", "server": "1.1.1.1", "avg": 11.0,
             "min": 10.0, "loss": 0.0},
            {"provider": "Google", "server": "8.8.8.8", "avg": 24.0,
             "min": 22.0, "loss": 0.0},
            {"provider": "Yandex", "server": "77.88.8.1", "avg": 15.0,
             "min": 14.0, "loss": 0.0},
            {"provider": "Quad9", "server": "9.9.9.9", "avg": 30.0,
             "min": 28.0, "loss": 0.0},
            {"provider": "AdGuard", "server": "94.140.14.14", "avg": 18.0,
             "min": 17.0, "loss": 0.0},
        ])
        assert page.btn_dns_apply.isEnabled()
        page._on_servers_done([
            {"id": "moscow", "avg": 12.0, "loss": 0.0},
            {"id": "fra", "avg": 40.0, "loss": 0.0},
        ], find_best=True)
        page._reload_stress_targets()
        assert page.stress_combo.count() >= 3
    check("network: boost + smart DNS + stack repair + stress targets",
          network_page)

    def games_drivers_pages() -> None:
        from PyQt6.QtWidgets import QLabel

        # Games is an honest Coming Soon teaser - no scanner, no timers
        games = window.games_page
        assert hasattr(games, "sub_label")
        assert not hasattr(games, "_poll"), "the game scanner must be gone"
        texts = [lab.text() for lab in games.findChildren(QLabel)]
        assert any("COMING SOON" in t or "СКОРО" in t for t in texts), texts
        # Drivers hub: category pills, model box, auto-fill + find buttons
        drivers = window.drivers_page
        for attr in ("model_input", "btn_autofill", "btn_find", "status",
                     "_category_buttons"):
            assert hasattr(drivers, attr), attr
        assert set(drivers._category_buttons) == {"gpu", "mb", "cpu",
                                                 "audio_lan"}
        assert drivers._category == "gpu"
        drivers._set_category("mb")
        assert drivers._category == "mb"
        assert drivers._category_buttons["mb"].isChecked()
        drivers._set_category("gpu")
        # official URLs are chosen from the category + typed model
        from ui.pages.drivers_page import PORTALS, PRESETS, driver_url
        assert "nvidia.com" in driver_url("gpu", "RTX 5060")
        assert "amd.com" in driver_url("gpu", "Radeon RX 7800")
        assert "amd.com" in driver_url("cpu", "Ryzen 5 5600X")
        assert "intel.com" in driver_url("cpu", "Core i5-13600K")
        assert "msi.com" in driver_url("mb", "B550 Tomahawk")
        assert "asus.com" in driver_url("mb", "ROG STRIX B650")
        assert "gigabyte.com" in driver_url("mb", "AORUS Elite")
        assert "asrock.com" in driver_url("mb", "ASRock B450")
        assert "realtek.com" in driver_url("audio_lan", "Realtek ALC897")
        assert "logitechg.com" in driver_url("gpu", "Logitech G502")
        assert "razer.com" in driver_url("audio_lan", "Razer Kraken")
        assert "hyperx.com" in driver_url("audio_lan", "HyperX Cloud II")
        # unknown models fall back to the category's official hub
        assert driver_url("gpu", "mystery card") == driver_url("gpu", "")
        # v2.0: every official vendor portal is present
        urls = dict(PORTALS)
        assert len(PORTALS) == 11, len(PORTALS)
        for label in ("NVIDIA Drivers", "AMD Adrenalin",
                      "Intel Driver & Support", "Realtek", "ASUS", "MSI",
                      "Gigabyte", "ASRock", "Logitech G HUB",
                      "Razer Synapse", "HyperX"):
            assert label in urls, label
            assert urls[label].startswith("https://"), urls[label]
        # v2.0: one-click model presets fill the box and pick a category
        assert len(PRESETS) == 5, len(PRESETS)
        assert set(drivers._preset_buttons) == {p[0] for p in PRESETS}
        for _label, cat, model in PRESETS:
            assert cat in {"gpu", "mb", "cpu", "audio_lan"}
            assert driver_url(cat, model).startswith("https://")
    check("games Coming Soon + drivers hub (categories, auto-fill, URLs)",
          games_drivers_pages)

    def toolbox_page() -> None:
        page = window.toolbox_page
        # v1.5.0 Part 2: startup manager + power countdown are gone
        assert not hasattr(page, "start_card")
        assert not hasattr(page, "power_card")
        assert not hasattr(page, "countdown_label")
        assert hasattr(page, "btn_health")
        assert hasattr(page, "btn_restart_explorer")
        assert hasattr(page, "btn_clear_updates")
        assert hasattr(page, "btn_flush_winsock")
        assert hasattr(page, "btn_shader_clear")
        assert hasattr(page, "btn_audio_reset")
        assert hasattr(page, "repair_card")
        assert hasattr(page, "health_output")
        assert hasattr(page, "clean_parts")
        # 7 cache targets incl. browser + update logs + crash dumps
        assert set(page.clean_rows) == {"temp", "dx_cache", "gpucache",
                                        "webcache", "update_logs", "recycle",
                                        "crash_logs"}
        assert hasattr(page, "btn_time_sync")
        # power plan switcher card
        assert hasattr(page, "plan_card")
        assert set(page._plan_buttons) == {"balanced", "high", "ultimate"}
        # v1.5.0 polish: the specs card is replaced by the RAM optimizer
        assert not hasattr(page, "specs_card")
        assert not hasattr(page, "btn_copy_specs")
        assert hasattr(page, "ram_card")
        assert hasattr(page, "btn_ram_free")
        assert hasattr(page, "ram_headline")
        assert "%" in page.ram_headline.text(), page.ram_headline.text()
        assert hasattr(page, "ram_detail")
        assert ("GB" in page.ram_detail.text()
                or "ГБ" in page.ram_detail.text()), page.ram_detail.text()
        # the audio translation is no longer corrupted
        from utils import i18n
        assert "\ufffd" not in i18n.TRANSLATIONS["ru"][
            "Reset Windows Audio Service"]
        assert page.admin_banner is not None
        assert not page.admin_banner.isVisible()
    check("toolbox: no startup/timer/specs, 7 caches, plans + RAM + repairs",
          toolbox_page)

    def updates_page() -> None:
        window.switch_page(6)
        txt = window.updates_page.status_label.text()
        assert "2.0.2" in txt, txt
        blocks = window.updates_page.release_blocks
        assert len(blocks) == 12, len(blocks)
        versions = ["v2.0.2", "v2.0.1", "v2.0.0", "v1.5.2", "v1.5.1",
                    "v1.5.0", "v1.4.0", "v1.3.0", "v1.2.1", "v1.2.0",
                    "v1.1.2", "v1.0.0"]
        from ui.pages.updates_page import RELEASE_NOTES
        assert [r["version"] for r in RELEASE_NOTES] == versions
        assert all(r["date"] for r in RELEASE_NOTES)
        # badges + categorised tags on every entry
        assert RELEASE_NOTES[0]["badges"] == ["GLOBAL FIX"]
        assert RELEASE_NOTES[1]["badges"] == ["FIX"]
        assert RELEASE_NOTES[2]["badges"] == ["LATEST"]
        assert RELEASE_NOTES[4]["badges"] == ["FIX"]
        assert RELEASE_NOTES[5]["badges"] == ["PUBLIC"]
        assert RELEASE_NOTES[0]["date"] == "06.12.2026"
        assert RELEASE_NOTES[1]["date"] == "06.12.2026"
        assert RELEASE_NOTES[8]["badges"] == ["FIX"]
        for rel in RELEASE_NOTES:
            assert rel["title"]
            for item in rel["items"]:
                assert isinstance(item, dict), item
                assert item["tag"] in ("NEW", "IMPROVED", "FIXED",
                                       "REMOVED"), item
                assert item["text"], item
        # the v2.0.2 hotfix covers the crash, the radar and access denied
        joined = " ".join(i["text"] for i in RELEASE_NOTES[0]["items"])
        for needle in ("5 minutes", "Server Radar", "Отказано в доступе",
                       "Защищено системой Windows", "faulthandler"):
            assert needle in joined, needle
        # the v2.0.1 hotfix names the WindowsPath crash
        joined = " ".join(i["text"] for i in RELEASE_NOTES[1]["items"])
        assert "WindowsPath" in joined, joined
        # the v2.0.0 entry is long-form: every v2 area is listed separately
        assert len(RELEASE_NOTES[2]["items"]) >= 30, \
            len(RELEASE_NOTES[2]["items"])
        joined = " ".join(i["text"] for i in RELEASE_NOTES[2]["items"])
        for needle in ("Drivers tab", "Coming Soon", "Korean", "DiagTrack",
                       "Solar Black & Gold", "Amber Graphite",
                       "Vibrant Pink", "Window & Closing",
                       "Fast TCP Recovery", "Wide Ephemeral Port Pool",
                       "OpenDNS", "AdGuard", "Nizhny Novgorod", "Minsk",
                       "Forest Slate", "hover tooltip", "Deep CPU & RAM",
                       "Toolbox cards", "Khabarovsk", "Samara",
                       "accent swatches"):
            assert needle in joined, needle
        # v1.5.2 covers the new theme, libraries, tools and fixes
        joined = " ".join(i["text"] for i in RELEASE_NOTES[3]["items"])
        for needle in ("Crimson Obsidian", "MSI interrupts",
                       "Quiet Background", "Multi-Plane Overlay",
                       "Icon & Thumbnail", "PerfOS_Processor", "nvml.dll",
                       "mouse wheel", "scroll-to-top", "Sound and Display"):
            assert needle in joined, needle
        # the v1.5.0 public release still lists its highlights
        joined = " ".join(i["text"] for i in RELEASE_NOTES[5]["items"])
        for needle in ("six languages", "sections of the selected profile",
                       "Network Optimizer", "RAM optimizer"):
            assert needle in joined, needle
        # every changelog string is translated in all seven languages
        from utils import i18n
        keys = set()
        for rel in RELEASE_NOTES:
            keys.add(rel["title"])
            keys |= {item["text"] for item in rel["items"]}
            keys |= set(rel["badges"])
        for code in ("ru", "de", "fr", "es", "zh", "ko"):
            missing = {k for k in keys if k not in i18n.TRANSLATIONS[code]}
            assert not missing, (code, sorted(missing)[:3])
        # items render grouped: NEW before IMPROVED before FIXED before REMOVED
        rank = {"NEW": 0, "IMPROVED": 1, "FIXED": 2, "REMOVED": 3}
        for rel in RELEASE_NOTES:
            tags = [rank[i["tag"]] for i in rel["items"]]
            assert tags == sorted(tags), rel["version"]
        # newest release expanded, the rest collapsed
        assert blocks[0]._expanded
        assert blocks[0].body.isVisible()
        assert not blocks[1]._expanded
        assert not blocks[1].body.isVisible()
        from ui.widgets.cards import Chip
        chip_texts = [c.text() for c in blocks[0].findChildren(Chip)]
        assert i18n.tr("GLOBAL FIX") in chip_texts, chip_texts
        chip_texts = [c.text() for c in blocks[2].findChildren(Chip)]
        assert i18n.tr("LATEST") in chip_texts, chip_texts
        window.updates_page._check_updates()
        window.switch_page(0)
    check("updates: v2.0.2 hotfix latest + sorted tags + 7-language history",
          updates_page)

    def live_dry_run() -> None:
        """Run every tweak handler in LIVE mode with mutations stubbed.

        Proves the handlers really execute (no no-op switches) while the
        safety preview flag stays True and nothing touches the machine:
        registry writes, powercfg/sc/ipconfig, PowerShell, memory trims,
        priority changes and state.json persistence are all replaced.
        """
        import winreg

        from core import dnsbench, power_plans, profiles, safety
        from core.tweaks import TweakResult, memory, priority
        from core.tweaks import network as tweaks_network
        from core.tweaks import privacy as tweaks_privacy
        from core.tweaks import system as tweaks_system
        from core.tweaks import updates as tweaks_updates
        from utils import win_utils

        class _FakeCP:
            def __init__(self, stdout: bytes = b"", returncode: int = 0):
                self.stdout = stdout
                self.stderr = b""
                self.returncode = returncode

        calls: list[list[str]] = []
        scheme = {"guid": power_plans.BALANCED_GUID}

        def fake_run_hidden(args, **kwargs):  # noqa: ANN001
            calls.append([str(a) for a in args])
            head = str(args[0]) if args else ""
            if head == "powercfg":
                if "/getactivescheme" in args:
                    return _FakeCP(b"GUID: " + scheme["guid"].encode()
                                   + b" (Balanced)")
                if "/setactive" in args:
                    i = args.index("/setactive") + 1
                    if i < len(args) and str(args[i]).upper() != "SCHEME_CURRENT":
                        scheme["guid"] = str(args[i]).lower()
                    return _FakeCP()
                if "/list" in args:
                    return _FakeCP(
                        b"GUID: 381b4222-f694-41f0-9685-ff5bb260df2e (Balanced)\n"
                        b"GUID: 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c (High Performance)\n"
                        b"GUID: e9a42b02-d5df-448d-aa00-03f14749eb61 (Ultimate Performance)\n")
                if "/query" in args:
                    return _FakeCP(
                        b"Current AC Power Setting Index: 0x0\n"
                        b"Current DC Power Setting Index: 0x0\n")
            return _FakeCP()

        def fake_run_powershell(script, **kwargs):  # noqa: ANN001
            return True, ('{"nic":[{"name":"Ethernet","original":"0"}],'
                          '"qos":["CloudPulse_cs2.exe"],"errors":[]}')

        class _FakeKey:
            def __enter__(self):
                return self

            def __exit__(self, *exc):
                return False

        def fake_create_key(*args, **kwargs):  # noqa: ANN001
            calls.append(["winreg.CreateKeyEx"])
            return _FakeKey()

        def fake_set_value(*args, **kwargs):  # noqa: ANN001
            calls.append(["winreg.SetValueEx"])
            return None

        def fake_delete_value(*args, **kwargs):  # noqa: ANN001
            calls.append(["winreg.DeleteValue"])
            return None

        def fake_memory_apply(state, min_mb=64, max_targets=24):  # noqa: ANN001
            return [TweakResult(
                key="ram_clean", label="Standby RAM & Working Set Cleaner",
                ok=True, message="dry-run: working-set trim stubbed.")]

        def fake_memory_purge(state):  # noqa: ANN001
            return [TweakResult(
                key="shader_cache",
                label="DirectX / NVIDIA shader cache purge",
                ok=True, message="dry-run: shader cache purge stubbed.")]

        def fake_memory_revert(state):  # noqa: ANN001
            return [TweakResult(
                key="ram_clean", label="Standby RAM & Working Set Cleaner",
                ok=True, message="dry-run: transient, nothing to restore.")]

        def fake_priority_revert(state):  # noqa: ANN001
            return [TweakResult(
                key="priority", label="Process priority",
                ok=True, message="dry-run: priorities restored.")]

        _SYNTHETIC: dict = {"value": {}}
        store_calls: list[str] = []

        def fake_load_state(self):  # noqa: ANN001
            return dict(_SYNTHETIC["value"])

        def fake_save_state(self, state):  # noqa: ANN001
            store_calls.append("save")
            return None

        def fake_clear_state(self):  # noqa: ANN001
            store_calls.append("clear")
            return None

        originals = [
            (winreg, "CreateKeyEx", winreg.CreateKeyEx),
            (winreg, "SetValueEx", winreg.SetValueEx),
            (winreg, "DeleteValue", winreg.DeleteValue),
            (safety, "require_live", safety.require_live),
            (win_utils, "is_admin", win_utils.is_admin),
            (profiles, "is_admin", profiles.is_admin),
            (tweaks_system, "is_admin", tweaks_system.is_admin),
            (tweaks_privacy, "is_admin", tweaks_privacy.is_admin),
            (tweaks_updates, "is_admin", tweaks_updates.is_admin),
            (win_utils, "run_hidden", win_utils.run_hidden),
            (win_utils, "run_powershell", win_utils.run_powershell),
            (tweaks_system, "run_hidden", tweaks_system.run_hidden),
            (tweaks_system, "run_powershell", tweaks_system.run_powershell),
            (tweaks_network, "run_powershell", tweaks_network.run_powershell),
            (power_plans, "run_hidden", power_plans.run_hidden),
            (memory, "apply", memory.apply),
            (memory, "purge_shader_caches", memory.purge_shader_caches),
            (memory, "revert", memory.revert),
            (priority, "revert", priority.revert),
            (dnsbench, "revert_dns", dnsbench.revert_dns),
            (config.ConfigStore, "load_state", config.ConfigStore.load_state),
            (config.ConfigStore, "save_state", config.ConfigStore.save_state),
            (config.ConfigStore, "clear_state", config.ConfigStore.clear_state),
        ]

        def install() -> None:
            winreg.CreateKeyEx = fake_create_key      # type: ignore[assignment]
            winreg.SetValueEx = fake_set_value        # type: ignore[assignment]
            winreg.DeleteValue = fake_delete_value    # type: ignore[assignment]
            safety.require_live = lambda *a, **k: None  # type: ignore[assignment]
            for mod in (win_utils, profiles, tweaks_system, tweaks_privacy,
                        tweaks_updates):
                mod.is_admin = lambda: False          # type: ignore[assignment]
            win_utils.run_hidden = fake_run_hidden    # type: ignore[assignment]
            win_utils.run_powershell = fake_run_powershell  # type: ignore[assignment]
            tweaks_system.run_hidden = fake_run_hidden  # type: ignore[assignment]
            tweaks_system.run_powershell = fake_run_powershell  # type: ignore[assignment]
            tweaks_network.run_powershell = fake_run_powershell  # type: ignore[assignment]
            power_plans.run_hidden = fake_run_hidden   # type: ignore[assignment]
            memory.apply = fake_memory_apply           # type: ignore[assignment]
            memory.purge_shader_caches = fake_memory_purge  # type: ignore[assignment]
            memory.revert = fake_memory_revert         # type: ignore[assignment]
            priority.revert = fake_priority_revert     # type: ignore[assignment]
            dnsbench.revert_dns = lambda c=None: "1.1.1.1"  # type: ignore[assignment]
            config.ConfigStore.load_state = fake_load_state  # type: ignore[assignment]
            config.ConfigStore.save_state = fake_save_state  # type: ignore[assignment]
            config.ConfigStore.clear_state = fake_clear_state  # type: ignore[assignment]

        def uninstall() -> None:
            for mod, name, fn in originals:
                setattr(mod, name, fn)

        assert safety.is_preview() is True
        install()
        try:
            # ---- every tweak handler really runs (as a normal user) ---- #
            for key, spec in profiles.TWEAKS.items():
                report = profiles.apply_tweak(key, cfg, profile_key="max_fps")
                assert len(report.results) >= 1, f"{key}: no results"
                if spec.requires_admin:
                    assert any(r.needs_admin for r in report.results), (
                        f"{key}: must honestly report 'Requires Admin'")
                else:
                    assert any(r.ok and not r.skipped
                               for r in report.results), (
                        f"{key}: no successful step as non-admin")

            # ---- 1-click gaming boost ---------------------------------- #
            boost = profiles.apply_gaming_boost(cfg)
            assert len(boost.results) >= 1, "boost produced no results"
            assert any(r.needs_admin for r in boost.results), (
                "boost must report 'Requires Admin' as non-admin")
            assert set(boost.per_key) == {"gaming_boost"}

            # ---- full profile apply ------------------------------------- #
            report = profiles.apply_profile("max_fps", cfg)
            enabled = profiles.profile_enabled("max_fps", cfg)
            assert len(report.per_key) == len(enabled), (
                len(report.per_key), len(enabled))
            assert set(report.per_key) == set(enabled)

            # ---- restore with a synthetic state ------------------------- #
            _SYNTHETIC["value"] = {
                "registry": [
                    {"hive": "HKCU",
                     "path": r"Software\CloudPulseSmoke",
                     "name": "TestValue", "existed": False,
                     "type": 4, "value": 1},
                    {"hive": "HKLM",
                     "path": r"SYSTEM\CurrentControlSet\Services\Spooler",
                     "name": "Start", "existed": True,
                     "type": 4, "value": 3},
                ],
                "applied_keys": ["ram_shader", "dns_refresh", "net_stack"],
                "power_scheme": power_plans.BALANCED_GUID,
                "priorities": [{"pid": 4242, "prio": "high"}],
                "nic_power": [{"name": "Ethernet", "original": "1"}],
                "qos_policies": ["CloudPulse_cs2.exe"],
                "usb_pcie_tuned": True,
                "core_parking_prev": {"ac": 0, "dc": 0},
                "dns": {"servers": ["1.1.1.1"]},
                "privacy": True,
                "update_pause": True,
            }
            restore = profiles.restore_defaults(cfg)
            assert restore.ok_count >= 1, restore.ok_count
            assert any(r.key == "registry" and r.ok
                       for r in restore.results), "registry revert missing"
            assert any(r.key == "services" for r in restore.results), (
                "service restart step missing")
            # proof the real command paths were exercised (faked, not run)
            assert any(c[:2] == ["sc", "start"] for c in calls), calls
            assert any(c and c[0] == "powercfg" for c in calls), calls
            assert ["winreg.CreateKeyEx"] in calls, "registry write path hit"
            # state store went through the stubs, never the real files
            assert "save" in store_calls, "state save path not exercised"
            assert "clear" in store_calls, "state clear path not exercised"

            # ---- preview flag never flipped ----------------------------- #
            assert safety.is_preview() is True
        finally:
            uninstall()
            _SYNTHETIC["value"] = {}
            store_calls.clear()
    check("live dry-run: all 39 tweaks + boost + profile + restore",
          live_dry_run)

    def path_types() -> None:
        """Path objects are joined, never concatenated with str."""
        import ast
        import tempfile
        from pathlib import Path

        from core import safety as safety_mod
        from core.tweaks import memory

        # every shader-cache root is a real Path, built with the / operator
        roots = memory.shader_cache_paths()
        assert isinstance(roots, list)
        assert all(isinstance(p, Path) for p in roots), roots

        # exercise the real rglob/unlink path code on an isolated temp tree
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "D3DSCache"
            (root / "sub").mkdir(parents=True)
            (root / "sub" / "a.bin").write_bytes(b"x" * 32)
            (root / "b.bin").write_bytes(b"y" * 16)
            saved_paths = memory.shader_cache_paths
            saved_live = safety_mod.require_live
            memory.shader_cache_paths = lambda: [root]
            safety_mod.require_live = lambda *a, **k: None
            try:
                results = memory.purge_shader_caches({})
            finally:
                memory.shader_cache_paths = saved_paths
                safety_mod.require_live = saved_live
            assert results and results[0].ok, results
            assert not list(root.rglob("*.*")), "temp cache files remain"

        # static guard: no `Path(...) + ...` anywhere under core/
        offenders: list[str] = []
        for file in (ROOT / "core").rglob("*.py"):
            tree = ast.parse(file.read_text(encoding="utf-8-sig"))
            for node in ast.walk(tree):
                if not (isinstance(node, ast.BinOp)
                        and isinstance(node.op, ast.Add)):
                    continue
                for side in (node.left, node.right):
                    if (isinstance(side, ast.Call)
                            and isinstance(side.func, ast.Name)
                            and side.func.id == "Path"):
                        offenders.append(f"{file.name}:{node.lineno}")
        assert not offenders, offenders
    check("path handling: real Path objects + no Path + str in core",
          path_types)

    def radar_fallback() -> None:
        """The radar never empties - even with no config.json at all."""
        import tempfile
        from pathlib import Path

        from core import config as config_mod
        from core import radar

        with tempfile.TemporaryDirectory() as tmp:
            empty = config_mod.ConfigStore(Path(tmp))
            assert empty.get("radar.servers") is None
            servers = radar.servers_from_config(empty)
            assert len(servers) >= 30, len(servers)
            assert {s.region for s in servers} == set(radar.REGIONS)
        assert len(radar.servers_from_config(cfg)) >= 30
    check("radar: complete built-in server fallback", radar_fallback)

    def registry_protected() -> None:
        """Denied registry values become protected skips, not errors."""
        from core import profiles
        from core.tweaks import TweakResult, regcommon

        # softening: access denied -> informational skip
        soft = profiles._soften_protected([
            TweakResult(key="k", label="L", ok=False,
                        message="[WinError 5] Access is denied"),
            TweakResult(key="k2", label="L2", ok=False,
                        message="real failure"),
        ])
        assert soft[0].ok and soft[0].skipped
        assert soft[0].message == "Защищено системой Windows (пропущено)"
        assert not soft[1].ok

        # direct write denied: PowerShell fallback decides protected vs ok
        snap = regcommon.RegSnapshot()
        orig_create = regcommon.winreg.CreateKeyEx
        orig_ps = regcommon._set_via_powershell
        try:
            def deny(*args, **kwargs):
                raise PermissionError(5, "Access is denied")

            regcommon.winreg.CreateKeyEx = deny
            regcommon._set_via_powershell = lambda *a, **k: False
            assert snap.set_dword("HKCU", r"Software\CloudPulseSmoke",
                                  "TestValue", 1) is False
            assert snap.protected, snap.protected
            regcommon._set_via_powershell = lambda *a, **k: True
            assert snap.set_dword("HKCU", r"Software\CloudPulseSmoke",
                                  "TestValue2", 2) is True
        finally:
            regcommon.winreg.CreateKeyEx = orig_create
            regcommon._set_via_powershell = orig_ps
    check("registry: access denied -> PowerShell retry -> protected skip",
          registry_protected)

    def crash_safety_nets() -> None:
        import main
        from ui.safe import guarded

        assert callable(main._install_crash_handlers)
        assert callable(guarded)
    check("crash safety nets (excepthooks + guarded UI slots)",
          crash_safety_nets)

    def settings_page() -> None:
        page = window.settings_page
        assert set(page._language_buttons) == {"ru", "en", "de", "fr",
                                               "es", "zh", "ko"}
        # v2.0: ten themes + eight accents (tight 2x4 picker)
        assert len(page._theme_buttons) == 10
        assert {"solar", "amber_graphite", "amethyst", "emerald",
                "paper", "crimson_obsidian"} <= set(page._theme_buttons)
        assert len(page._accent_buttons) == 8
        assert "#22d3ee" in page._accent_buttons, page._accent_buttons.keys()
        # Monitoring & Network section removed
        assert not hasattr(page, "ping_target_input")
        assert not hasattr(page, "_refresh_buttons")
        # v2.0: the configuration backup card is gone, safety stays
        assert not hasattr(page, "btn_export")
        assert not hasattr(page, "btn_import")
        assert hasattr(page, "confirm_toggle")
        # v2.0: Window & Closing section (tray close + density)
        assert hasattr(page, "close_to_tray_toggle")
        assert set(page.density_buttons) == {"comfortable", "compact"}
        # opacity slider ignores the wheel (drag only)
        assert type(page.opacity_slider).__name__ == "_OpacitySlider"
        page._set_language("de")
        app.processEvents()
        assert window.titlebar.tabbar._buttons[0].label == "Boost"
        page._set_language("fr")
        app.processEvents()
        assert window.titlebar.tabbar._buttons[0].label == "Boost"
        page._set_language("zh")
        app.processEvents()
        assert window.titlebar.tabbar._buttons[1].label == "监控"
        page._set_language("ru")
        app.processEvents()
        assert window.titlebar.tabbar._buttons[0].label == "Буст"
    check("settings: 7 languages switch chrome live + 10 themes + 8 accents",
          settings_page)

    def switch_all() -> None:
        from ui.main_window import TABS

        for i in range(len(TABS)):
            window.switch_page(i)
            assert window.stack.currentIndex() == i
        window.switch_page(0)
    check("switch all 7 tabs", switch_all)

    def click_pills() -> None:
        from PyQt6.QtCore import QPoint, Qt
        from PyQt6.QtTest import QTest
        from ui.main_window import TABS

        titlebar = window.titlebar
        tabbar = titlebar.tabbar
        for i in range(len(TABS)):
            pill = tabbar._buttons[i]
            titlebar._press_pos = None
            QTest.mousePress(pill, Qt.MouseButton.LeftButton)
            app.processEvents()
            assert titlebar._press_pos is None
            QTest.mouseRelease(pill, Qt.MouseButton.LeftButton)
            app.processEvents()
            assert window.stack.currentIndex() == i
        empty = tabbar.mapTo(titlebar, tabbar.rect().topRight() + QPoint(30, 0))
        if titlebar.childAt(empty) in (None, titlebar):
            QTest.mousePress(titlebar, Qt.MouseButton.LeftButton, pos=empty)
            app.processEvents()
            assert titlebar._press_pos is not None
            QTest.mouseRelease(titlebar, Qt.MouseButton.LeftButton, pos=empty)
            titlebar._press_pos = None
        window.switch_page(0)
    check("mouse click on all 7 tab pills", click_pills)

    def gear_settings() -> None:
        from PyQt6.QtCore import Qt
        from PyQt6.QtTest import QTest
        from ui.main_window import SETTINGS_INDEX

        gear = window.titlebar.gear_btn
        QTest.mouseClick(gear, Qt.MouseButton.LeftButton)
        app.processEvents()
        assert window.stack.currentIndex() == SETTINGS_INDEX
        QTest.mouseClick(gear, Qt.MouseButton.LeftButton)
        app.processEvents()
        assert window.stack.currentIndex() == 0
    check("gear icon opens Settings", gear_settings)

    def layout_no_clipping() -> None:
        """Every visible page must fit; no button/label is squeezed."""
        from PyQt6.QtWidgets import QLabel, QPushButton
        from ui.main_window import TABS

        problems: list[str] = []
        for index in range(len(TABS)):
            window.switch_page(index)
            # let the layout settle - wrapped labels reflow over a few passes
            for _ in range(4):
                app.processEvents()
            page = window.stack.widget(index)
            widgets = page.findChildren(QLabel) + page.findChildren(QPushButton)
            for widget in widgets:
                if not widget.isVisible() or widget.width() <= 0:
                    continue
                if isinstance(widget, QLabel) and widget.wordWrap():
                    # wrapped labels grow vertically - check the height fits
                    need = widget.heightForWidth(widget.width())
                    if need > 0 and need > widget.height() + 2:
                        problems.append(
                            f"QLabel {widget.objectName()!r} parent="
                            f"{widget.parentWidget().objectName()!r} "
                            f"{widget.text()!r} needs {need}px height has "
                            f"{widget.height()}px")
                    continue
                hint = widget.minimumSizeHint().width()
                if hint > widget.width() + 2:
                    problems.append(
                        f"{type(widget).__name__} {widget.objectName()!r} "
                        f"parent={widget.parentWidget().objectName()!r} "
                        f"{widget.text()!r} wants {hint}px has "
                        f"{widget.width()}px")
            geo = page.geometry()
            if geo.width() <= 0 or geo.height() <= 0:
                problems.append(f"page {index} has empty geometry {geo}")
            # v2.0: the scroll body must fill the viewport (no narrow box)
            from PyQt6.QtWidgets import QScrollArea
            scroll = page.findChild(QScrollArea)
            if scroll is not None and scroll.widget() is not None:
                body_w = scroll.widget().width()
                view_w = scroll.viewport().width()
                if body_w < view_w - 2:
                    problems.append(
                        f"page {index} scroll body is {body_w}px in a "
                        f"{view_w}px viewport")
        assert not problems, problems
        window.switch_page(0)
        app.processEvents()
    check("zero layout clipping on all 7 tabs at 980x660",
          layout_no_clipping)

    def theme_live() -> None:
        for name in theme.theme_names():
            assert theme.set_theme(name)
            app.setStyleSheet(theme.build_stylesheet())
            window._refresh_theme_tree()
            app.processEvents()
        assert theme.set_theme("obsidian")
        app.setStyleSheet(theme.build_stylesheet())
        window._refresh_theme_tree()
    check("live theme switch (all 10 palettes)", theme_live)

    print()
    if FAILED:
        print(f"FAILED: {len(FAILED)} -> {', '.join(FAILED)}")
        sys.stdout.flush()
        os._exit(1)

    print("ALL SMOKE CHECKS PASSED")
    sys.stdout.flush()

    try:
        window.close()
        app.processEvents()
    except Exception:  # noqa: BLE001
        pass
    os._exit(0)


if __name__ == "__main__":
    raise SystemExit(main())




