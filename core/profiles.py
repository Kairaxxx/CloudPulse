"""Profile presets, optimization sections and Apply / Restore orchestration (v1.5.0).

v1.5.0 renders **profile-specific sections**: Max FPS shows CPU &
Scheduler, GPU & Frame Pacing, Bloat & Service Cleanup and Memory &
Shader Cache; Low Latency shows Input & USB/HID, Timer & MMCSS and DWM /
Fullscreen; Chill shows Quiet Power, Update & Telemetry Pause and Gentle
Standby Trim; Custom is the full builder. Network/ping tweaks moved to
the Network tab. Every mutation stays gated by core.safety.require_live
(blocked in --preview) and every change is recorded so Restore Defaults
can put it back exactly.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from core import config, power_plans, safety
from core.tweaks import ApplyReport, TweakResult
from core.tweaks import memory, network, priority, privacy, updates
from core.tweaks import system
from core.tweaks.regcommon import RegSnapshot

_PROTECTED_MSG = "Защищено системой Windows (пропущено)"
_DENIED_MARKERS = (
    "access is denied",
    "отказано в доступе",
    "winerror 5",
    "permission denied",
    "protected by windows",
)


def _soften_protected(results: list[TweakResult]) -> list[TweakResult]:
    """Turn access-denied steps into informational skips.

    Windows protects a few values (TrustedInstaller, tamper protection,
    Secure Boot). Those must not paint a profile apply red - the rest of
    the profile still applied successfully.
    """
    out: list[TweakResult] = []
    for result in results:
        message = str(result.message or "").lower()
        if (not result.ok and not result.skipped and not result.needs_admin
                and any(m in message for m in _DENIED_MARKERS)):
            result = TweakResult(key=result.key, label=result.label,
                                 ok=True, skipped=True,
                                 message=_PROTECTED_MSG)
        out.append(result)
    return out
from utils.win_utils import is_admin

log = logging.getLogger(__name__)


@dataclass(frozen=True)
class TweakSpec:
    key: str
    label: str
    detail: str
    icon: str = "spark"
    requires_admin: bool = False


TWEAKS: dict[str, TweakSpec] = {
    "scheduler": TweakSpec(
        key="scheduler",
        label="Scheduler responsiveness",
        detail="Sets Win32PrioritySeparation=0x26 to favor foreground apps/games (less input stutter).",
        icon="cpu",
        requires_admin=True,
    ),
    "svc_telemetry": TweakSpec(
        key="svc_telemetry",
        label="Disable Telemetry & Diagnostics",
        detail="Disables DiagTrack and dmwappushservice (Connected User Experiences/telemetry).",
        icon="shield",
        requires_admin=True,
    ),
    "search_uwp": TweakSpec(
        key="search_uwp",
        label="Disable Search Indexing & Background UWP",
        detail="Disables WSearch indexing and background UWP apps (GlobalUserDisabled=1) to reduce background load.",
        icon="search",
        requires_admin=True,
    ),
    "game_dvr": TweakSpec(
        key="game_dvr",
        label="Disable Xbox Game Bar / DVR",
        detail="Turns off GameDVR/AppCapture hooks (GameDVR_Enabled=0, AppCaptureEnabled=0) to avoid capture overhead.",
        icon="game",
    ),
    "visual_fx": TweakSpec(
        key="visual_fx",
        label="Disable Transparency & Animations",
        detail="Reduces Windows visual effects/transparency (VisualFXSetting=2, EnableTransparency=0) for snappier UI.",
        icon="eye",
    ),
    "power_plan": TweakSpec(
        key="power_plan",
        label="Ultimate/High Power Plan + USB/PCIe",
        detail="Switches to Ultimate/High performance (or Balanced for Chill) and disables USB selective suspend / PCIe ASPM power saving.",
        icon="power",
        requires_admin=False,
    ),
    "ram_shader": TweakSpec(
        key="ram_shader",
        label="Standby RAM + Shader Cache Purge",
        detail="Trims idle working sets, purges standby memory list, and clears known DirectX/NVIDIA/AMD shader caches.",
        icon="ram",
    ),
    "net_stack": TweakSpec(
        key="net_stack",
        label="Network Stack Tuning",
        detail="TCPNoDelay=1, TcpAckFrequency=1, NetworkThrottlingIndex=0xFFFFFFFF, and NIC power-saving off for lower latency/jitter.",
        icon="network",
        requires_admin=True,
    ),
    "game_qos": TweakSpec(
        key="game_qos",
        label="Game QoS + Update Pause",
        detail="Marks game traffic DSCP 46 (EF) and pauses Windows auto-updates until Restore Defaults.",
        icon="shield",
        requires_admin=True,
    ),
    "dns_refresh": TweakSpec(
        key="dns_refresh",
        label="DNS Cache Refresh",
        detail="Flushes DNS resolver cache (ipconfig /flushdns). No persistent system setting.",
        icon="radar",
    ),
    "core_parking": TweakSpec(
        key="core_parking",
        label="Disable CPU Core Parking",
        detail="Keeps every CPU core unparked (minimum cores = 100%) so games never wait for a sleeping core to wake up.",
        icon="cpu",
        requires_admin=True,
    ),
    "fullscreen_opt": TweakSpec(
        key="fullscreen_opt",
        label="Disable Fullscreen Optimizations / MPO",
        detail="Turns off fullscreen optimizations and Multi-Plane Overlay (MPO) so exclusive-fullscreen games render without extra composition latency.",
        icon="game",
        requires_admin=True,
    ),
    "io_priority": TweakSpec(
        key="io_priority",
        label="High I/O Priority for Foreground Apps",
        detail="Raises the foreground app's disk I/O priority so game asset streaming is not queued behind background work.",
        icon="power",
        requires_admin=True,
    ),
    "mmcss": TweakSpec(
        key="mmcss",
        label="MMCSS Gaming Priority + Timer Resolution",
        detail="Gives games the MMCSS High scheduling category, GPU priority 8 and enables high-resolution timer requests for lower input latency.",
        icon="spark",
        requires_admin=True,
    ),
    "gpu_sched": TweakSpec(
        key="gpu_sched",
        label="Hardware GPU Scheduling",
        detail="Sets HwSchMode=2 so the GPU schedules its own work, cutting a small amount of driver overhead (reboot to activate).",
        icon="game",
        requires_admin=True,
    ),
    "bloat_tips": TweakSpec(
        key="bloat_tips",
        label="Disable Windows Tips & Suggestions",
        detail="Turns off Start tips, suggested apps and silent app installs (ContentDeliveryManager) so Windows stops spending resources promoting things.",
        icon="shield",
    ),
    "hibernation_off": TweakSpec(
        key="hibernation_off",
        label="Disable Hibernation",
        detail="Turns off hibernation so hiberfil.sys (often several GB of RAM/disk) is released after the next reboot. Sleep still works.",
        icon="power",
        requires_admin=True,
    ),
    "sysmain": TweakSpec(
        key="sysmain",
        label="SysMain / Superfetch Off",
        detail="Disables the Superfetch caching service so games do not compete with background disk pre-fetching (Start=4, restored on demand).",
        icon="ram",
        requires_admin=True,
    ),
    "socket_tuning": TweakSpec(
        key="socket_tuning",
        label="Socket Buffer Tuning",
        detail="Raises the AFD send/receive socket buffers so bursts of game traffic are not dropped under load.",
        icon="network",
        requires_admin=True,
    ),
    "dyn_tick": TweakSpec(
        key="dyn_tick",
        label="Dynamic Tick & Clock Jitter Off",
        detail="Turns off the variable timer tick (bcdedit disabledynamictick yes) so frame times stay steady and micro-stutters disappear.",
        icon="cpu",
        requires_admin=True,
    ),
    "io_page_lock": TweakSpec(
        key="io_page_lock",
        label="High Game Disk I/O Priority",
        detail="Raises IoPageLockLimit so open-world texture and asset streaming is not throttled by the memory manager.",
        icon="power",
        requires_admin=True,
    ),
    "sched_telemetry": TweakSpec(
        key="sched_telemetry",
        label="Scheduled Telemetry Tasks Off",
        detail="Disables the Windows diagnostics and Customer Experience Improvement scheduled tasks so they stop stealing CPU during heavy scenes.",
        icon="shield",
        requires_admin=True,
    ),
    "mouse_accel": TweakSpec(
        key="mouse_accel",
        label="Raw Mouse Input (Acceleration Off)",
        detail="Sets MouseSpeed=0 and clears both pointer thresholds so the cursor moves 1:1 with your hand.",
        icon="game",
    ),
    "usb_input_lock": TweakSpec(
        key="usb_input_lock",
        label="USB/HID Power Saving Lock Off",
        detail="Disables USB selective suspend for input devices so mice, keyboards and controllers never micro-sleep between polls.",
        icon="power",
        requires_admin=True,
    ),
    "frame_queue": TweakSpec(
        key="frame_queue",
        label="Flip-Model & Frame Queue Tuning",
        detail="Enables the DirectX swap-effect upgrade (flip model) and disables VRR optimizations for the lowest click-to-photon display latency.",
        icon="game",
    ),
    "delivery_bw": TweakSpec(
        key="delivery_bw",
        label="Limit Delivery Optimization Bandwidth",
        detail="Caps Windows background download bandwidth so updates and Store apps never saturate your connection while you browse.",
        icon="network",
        requires_admin=True,
    ),
    "thermal_cap": TweakSpec(
        key="thermal_cap",
        label="Quiet Thermal Cap (85%)",
        detail="Limits the processor to 85% maximum - cooler, quieter fans with no noticeable slowdown for browsing or video.",
        icon="power",
    ),
    "gentle_trim": TweakSpec(
        key="gentle_trim",
        label="Gentle Idle Working-Set Trim",
        detail="Trims only the largest idle processes and clears standby memory softly, keeping the desktop responsive without hard gaming locks.",
        icon="ram",
    ),
    "nic_offload": TweakSpec(
        key="nic_offload",
        label="LSO & Interrupt Moderation Off",
        detail="Disables Large Send Offload and interrupt moderation on your adapters so packets are not batched - less burst delay in fast online games.",
        icon="network",
        requires_admin=True,
    ),
    "tcp_global": TweakSpec(
        key="tcp_global",
        label="TCP Auto-Tuning & ECN Tuning",
        detail="Sets TCP auto-tuning back to normal and disables ECN, which stops some ISP routers from buffering packets and spiking your ping.",
        icon="network",
        requires_admin=True,
    ),
    "udp_priority": TweakSpec(
        key="udp_priority",
        label="UDP Game Port Priority + P2P Off",
        detail="Marks UDP game ports with high QoS priority and disables Delivery Optimization peer-to-peer uploads that spike in-game ping.",
        icon="network",
        requires_admin=True,
    ),
    "mpo_off": TweakSpec(
        key="mpo_off",
        label="Disable Multi-Plane Overlay (MPO)",
        detail="Turns off MPO so games bypass an extra desktop composition plane - fewer flicker and frame-pacing issues, especially on multi-monitor setups.",
        icon="game",
        requires_admin=True,
    ),
    "msi_mode": TweakSpec(
        key="msi_mode",
        label="MSI Mode for GPU & USB",
        detail="Enables message-signaled interrupts for the GPU and USB controllers - lower interrupt latency and fewer DPC spikes.",
        icon="cpu",
        requires_admin=True,
    ),
    "pcie_power_save": TweakSpec(
        key="pcie_power_save",
        label="Gentle PCIe/USB Power Saving",
        detail="Sets PCIe ASPM to moderate power savings so the link idles cooler and quieter while browsing.",
        icon="power",
    ),
    # ---- v2.0 Network tab additions ------------------------------------ #
    "tcp_retry": TweakSpec(
        key="tcp_retry",
        label="Fast TCP Recovery After Loss",
        detail="Retransmits a lost packet after 3 tries instead of 5 (TcpMaxDataRetransmissions=3), so one dropped packet costs well under a second instead of the full back-off.",
        icon="network",
        requires_admin=True,
    ),
    "port_pool": TweakSpec(
        key="port_pool",
        label="Wide Ephemeral Port Pool + Short TIME-WAIT",
        detail="Opens the full 65534-port user range and cuts TIME-WAIT to 30 s (MaxUserPort / TcpTimedWaitDelay), so a busy game, launcher and voice chat never run out of connections.",
        icon="network",
        requires_admin=True,
    ),
    # ---- v2.0 Boost additions ------------------------------------------ #
    "gpu_power_shader": TweakSpec(
        key="gpu_power_shader",
        label="Optimize Shader Cache Size & GPU Power Management Mode",
        detail="Pins the graphics driver to maximum performance (PowerMizer off) and clears stale shader caches so they rebuild at the right size instead of growing unbounded.",
        icon="game",
        requires_admin=True,
    ),
    "bg_apps_presence": TweakSpec(
        key="bg_apps_presence",
        label="Disable Background Apps & Game Bar Presence Writer",
        detail="Stops Store/UWP apps from running in the background and turns off the Xbox Game Bar presence writer so no hidden overlay keeps watching your game.",
        icon="game",
    ),
    "copilot_widgets": TweakSpec(
        key="copilot_widgets",
        label="Disable Copilot & Widgets",
        detail="Removes the Copilot button, the Widgets board and the taskbar chat icon, and turns Copilot off by policy - less background work and a cleaner taskbar.",
        icon="shield",
    ),
}


# --------------------------------------------------------------------------- #
# v1.5.0: profile-scoped optimization sections
#
# Each profile shows ONLY its own sections - no shared list that greys out.
# A tweak may belong to different sections in different profiles; network
# tweaks (net_stack / game_qos) now live exclusively on the Network tab.
# --------------------------------------------------------------------------- #
@dataclass(frozen=True)
class SectionSpec:
    key: str
    name: str
    detail: str
    tweaks: tuple[str, ...]


SECTIONS: dict[str, SectionSpec] = {
    # ---- Max FPS ------------------------------------------------------- #
    "cpu_sched": SectionSpec(
        key="cpu_sched",
        name="CPU & Scheduler Max Performance",
        detail="Keeps your processor focused on the game: foreground "
               "priority, all cores awake, faster disk access for the active "
               "app, gaming thread priority with a precise timer, and the "
               "Ultimate/High power plan with USB/PCIe power saving off.",
        tweaks=("scheduler", "core_parking", "io_priority", "mmcss",
                "power_plan", "dyn_tick"),
    ),
    "gpu_frame": SectionSpec(
        key="gpu_frame",
        name="GPU & Frame Pacing Boost",
        detail="Removes layers between the game and the graphics card: "
               "fullscreen optimizations and MPO off, hardware GPU "
               "scheduling on, Game Bar capture hooks off and lighter "
               "transparency effects.",
        tweaks=("fullscreen_opt", "gpu_sched", "game_dvr", "visual_fx",
                "mpo_off", "gpu_power_shader"),
    ),
    "bloat_clean": SectionSpec(
        key="bloat_clean",
        name="Deep Windows Bloat & Service Cleanup",
        detail="Stops Windows spending your resources in the background: "
               "telemetry and diagnostic services off, search indexing and "
               "background UWP apps off, plus tips, suggested apps and "
               "silent installs disabled.",
        tweaks=("svc_telemetry", "search_uwp", "bloat_tips",
                "sched_telemetry"),
    ),
    "mem_cache": SectionSpec(
        key="mem_cache",
        name="Smart Memory & Shader Cache Purge",
        detail="Frees RAM and reduces disk churn: trims idle working sets, "
               "clears standby memory and shader caches, disables "
               "hibernation and SysMain, and flushes the DNS cache.",
        tweaks=("ram_shader", "hibernation_off", "sysmain", "dns_refresh",
                "io_page_lock"),
    ),
    "stream_headroom": SectionSpec(
        key="stream_headroom",
        name="Streaming & Recording Headroom",
        detail="Keeps the encoder fed while you play: Xbox Game Bar capture "
               "hooks off (OBS/ShadowPlay do the work instead), MMCSS gives "
               "the game the High scheduling category, the texture streaming "
               "buffer is raised for smooth asset loads and the desktop "
               "composition stays light under load.",
        tweaks=("game_dvr", "mmcss", "io_page_lock", "visual_fx"),
    ),
    "storage_streaming": SectionSpec(
        key="storage_streaming",
        name="Texture & Asset Streaming Speed",
        detail="Feeds the game from disk faster: critical I/O of the active "
               "app gets high priority, the paging file/streaming buffer is "
               "tuned for large textures, SysMain prefetch noise is off and "
               "hibernation is disabled so nothing competes for the drive.",
        tweaks=("io_priority", "io_page_lock", "sysmain", "hibernation_off"),
    ),
    # ---- Low Latency --------------------------------------------------- #
    "input_usb": SectionSpec(
        key="input_usb",
        name="Input & USB/HID Polling Responsiveness",
        detail="Prioritises your input path: the foreground app gets "
               "scheduling priority and the high-performance power plan, "
               "with USB selective suspend and PCIe power saving off so "
               "mice, keyboards and controllers are polled without delays.",
        tweaks=("scheduler", "power_plan", "mouse_accel", "usb_input_lock"),
    ),
    "timer_mmcss": SectionSpec(
        key="timer_mmcss",
        name="Timer Resolution & MMCSS Thread Priority",
        detail="Gives games the MMCSS High scheduling category with a "
               "precise timer and keeps every CPU core awake, so frame "
               "pacing and input stay steady instead of waiting for a "
               "sleeping core.",
        tweaks=("mmcss", "core_parking"),
    ),
    "dwm_full": SectionSpec(
        key="dwm_full",
        name="DWM / Fullscreen Presentation Latency",
        detail="Cuts desktop composition latency: fullscreen optimizations "
               "and MPO off, GPU scheduling on, Game Bar capture hooks off "
               "and lighter visual effects.",
        tweaks=("fullscreen_opt", "visual_fx", "gpu_sched", "game_dvr",
                "frame_queue"),
    ),
    "kernel_latency": SectionSpec(
        key="kernel_latency",
        name="Kernel & Interrupt Latency Tuning",
        detail="Keeps interrupts and the kernel timer predictable: MSI "
               "interrupts for the GPU/USB controllers, a stable timer tick "
               "and every CPU core responsive.",
        tweaks=("msi_mode", "dyn_tick"),
    ),
    "display_latency": SectionSpec(
        key="display_latency",
        name="Display & VSync Latency Cut",
        detail="Shortens the road from pixel to panel: the flip queue is "
               "kept at one frame, multi-plane overlays and fullscreen "
               "optimizations are off and hardware GPU scheduling is on, so "
               "frames are presented as soon as the GPU finishes them.",
        tweaks=("frame_queue", "mpo_off", "gpu_sched", "fullscreen_opt"),
    ),
    # ---- Chill --------------------------------------------------------- #
    "quiet_power": SectionSpec(
        key="quiet_power",
        name="Balanced Quiet Power & Thermal Profile",
        detail="Keeps the PC calm and cool: balanced power plan, softer "
               "animations and transparency, and no Game Bar capture "
               "overhead - less heat and fan noise for everyday work.",
        tweaks=("power_plan", "visual_fx", "game_dvr", "thermal_cap"),
    ),
    "update_telemetry": SectionSpec(
        key="update_telemetry",
        name="Background Update & Telemetry Pause",
        detail="Quiets Windows in the background: telemetry and diagnostic "
               "services off, and tips, suggested apps and silent installs "
               "disabled so updates do not steal your bandwidth.",
        tweaks=("svc_telemetry", "bloat_tips", "delivery_bw"),
    ),
    "standby_trim": SectionSpec(
        key="standby_trim",
        name="Gentle Standby Memory Trim",
        detail="Light-touch memory hygiene: trims idle standby memory, "
               "clears shader caches and flushes DNS - no services "
               "disabled and no power changes.",
        tweaks=("ram_shader", "dns_refresh", "gentle_trim"),
    ),
    "quiet_comfort": SectionSpec(
        key="quiet_comfort",
        name="Quiet Background & Thermal Comfort",
        detail="Quiet while you work: search indexing and telemetry pause "
               "in the background, Windows Update downloads are throttled "
               "and the PCIe/USB link uses gentle power saving.",
        tweaks=("search_uwp", "delivery_bw", "pcie_power_save"),
    ),
    "thermal_quiet": SectionSpec(
        key="thermal_quiet",
        name="Thermal & Fan Comfort",
        detail="Stays cool and quiet: caps the CPU clock a little below the "
               "maximum so heat and fan noise drop noticeably, trims idle "
               "standby memory gently and lets the PCIe/USB link sleep "
               "between bursts of work.",
        tweaks=("thermal_cap", "gentle_trim", "pcie_power_save"),
    ),
    "focus_quiet": SectionSpec(
        key="focus_quiet",
        name="Focus & Distraction Silence",
        detail="A calmer desktop: tips, suggested apps and Start promotions "
               "are off, search indexing and background UWP apps pause, and "
               "Windows Update download bandwidth is throttled so nothing "
               "pops up or hogs the line while you work.",
        tweaks=("bloat_tips", "search_uwp", "delivery_bw"),
    ),
    "telemetry_bloat": SectionSpec(
        key="telemetry_bloat",
        name="Windows Telemetry & Bloat Cleanup",
        detail="Stops Windows' background chatter: telemetry and diagnostic "
               "services off (DiagTrack), Copilot and Widgets disabled, the "
               "Xbox Game Bar background DVR off and Start Menu suggestions "
               "silenced.",
        tweaks=("svc_telemetry", "copilot_widgets", "game_dvr", "bloat_tips",
                "bg_apps_presence"),
    ),
}

PROFILE_SECTIONS: dict[str, tuple[str, ...]] = {
    "max_fps": ("cpu_sched", "gpu_frame", "bloat_clean", "mem_cache",
                "stream_headroom", "storage_streaming", "telemetry_bloat"),
    "low_latency": ("input_usb", "timer_mmcss", "dwm_full",
                    "kernel_latency", "display_latency"),
    "chill": ("quiet_power", "update_telemetry", "standby_trim",
              "quiet_comfort", "thermal_quiet", "focus_quiet",
              "telemetry_bloat"),
}


def section_order(profile_key: str) -> tuple[str, ...]:
    """Ordered section keys rendered for *profile_key*."""
    return PROFILE_SECTIONS.get(profile_key, PROFILE_SECTIONS["max_fps"])


def sections_for(profile_key: str) -> list[SectionSpec]:
    """Section specs belonging to *profile_key*, in display order."""
    return [SECTIONS[key] for key in section_order(profile_key)]


def profile_section_keys(profile_key: str) -> tuple[str, ...]:
    """Every tweak key reachable from *profile_key*'s sections."""
    keys: list[str] = []
    for section in sections_for(profile_key):
        for tweak in section.tweaks:
            if tweak not in keys:
                keys.append(tweak)
    return tuple(keys)


@dataclass(frozen=True)
class ProfileSpec:
    key: str
    name: str
    subtitle: str
    detail: str
    default_enabled: list[str]
    power_mode: str = "high"  # "high" | "balanced" | "ultimate"


PROFILES: dict[str, ProfileSpec] = {
    "max_fps": ProfileSpec(
        key="max_fps",
        name="Max FPS (Full Performance)",
        subtitle="Deep Windows performance tuning",
        detail="Comprehensive FPS/latency profile: CPU/scheduler, GPU & frame pacing, deep Windows bloat & service cleanup, memory/shader purge, streaming headroom, texture & asset streaming and a Windows telemetry & bloat cleanup bundle.",
        default_enabled=[
            "scheduler", "svc_telemetry", "search_uwp", "game_dvr", "visual_fx",
            "power_plan", "ram_shader", "dns_refresh",
            "core_parking", "fullscreen_opt", "io_priority", "mmcss",
            "gpu_sched", "bloat_tips", "hibernation_off", "sysmain",
            "dyn_tick", "io_page_lock", "sched_telemetry", "mpo_off",
            "gpu_power_shader", "bg_apps_presence", "copilot_widgets",
        ],
        power_mode="ultimate",
    ),
    "low_latency": ProfileSpec(
        key="low_latency",
        name="Low Latency (High-End PC)",
        subtitle="Input-first, no RAM/background changes",
        detail="Leaves RAM/background apps untouched; focuses on input/USB polling responsiveness, MMCSS timer precision, unparked cores, a one-frame flip queue (display latency) and DWM presentation - five sections, network tweaks live on the Network tab.",
        default_enabled=["scheduler", "mmcss", "core_parking",
                         "mouse_accel", "usb_input_lock", "frame_queue",
                         "msi_mode", "dyn_tick", "mpo_off"],
        power_mode="high",
    ),
    "chill": ProfileSpec(
        key="chill",
        name="Chill / Quiet Mode",
        subtitle="Balanced & quiet",
        detail="Balanced power plan, calmer visuals, no Game DVR hooks, a gentle thermal cap, quiet background activity and a Windows telemetry & bloat cleanup bundle - seven sections, minimal intervention.",
        default_enabled=["power_plan", "dns_refresh", "visual_fx", "game_dvr",
                         "delivery_bw", "thermal_cap", "gentle_trim",
                         "search_uwp", "pcie_power_save", "copilot_widgets"],
        power_mode="balanced",
    ),
}

PROFILE_ORDER = ["max_fps", "low_latency", "chill"]

# Internal defaults for QoS policy creation (not user-editable).
DEFAULT_QOS_GAMES = ["RustClient.exe", "cs2.exe", "dota2.exe"]


def is_admin_mode() -> bool:
    return is_admin()


def _cfg(cfg: config.ConfigStore | None) -> config.ConfigStore:
    return cfg or config.store


def active_profile(cfg: config.ConfigStore | None = None) -> str:
    cfg = _cfg(cfg)
    name = str(cfg.get("profiles.active", "max_fps"))
    return name if name in PROFILES else "max_fps"


def set_active_profile(key: str, cfg: config.ConfigStore | None = None) -> None:
    if key not in PROFILES:
        return
    _cfg(cfg).update_local({"profiles": {"active": key}})


def profile_enabled(profile_key: str, cfg: config.ConfigStore | None = None) -> list[str]:
    cfg = _cfg(cfg)
    spec = PROFILES.get(profile_key) or PROFILES["max_fps"]
    raw = cfg.get(f"profiles.defs.{profile_key}.enabled")
    if not isinstance(raw, list):
        raw = list(spec.default_enabled)
    chosen = {str(k) for k in raw}
    # migrate old keys -> new keys when loading old local config
    migrated = set()
    for k in chosen:
        if k == "net_latency":
            migrated.add("net_stack")
        elif k == "smart_standby":
            migrated.add("ram_shader")
        elif k == "privacy":
            migrated.add("game_dvr")
        else:
            migrated.add(k)
    # v1.5.0: only tweaks reachable from this profile's own sections can
    # ever be applied - stale entries (e.g. network tweaks from v1.4)
    # are dropped instead of running invisibly.
    allowed = set(profile_section_keys(profile_key))
    return [k for k in TWEAKS if k in migrated and k in allowed]


def set_profile_enabled(profile_key: str, keys: list[str],
                        cfg: config.ConfigStore | None = None) -> None:
    cfg = _cfg(cfg)
    if profile_key not in PROFILES:
        return
    valid = [k for k in TWEAKS if k in set(keys)]
    cfg.update_local({"profiles": {"defs": {profile_key: {"enabled": valid}}}})


def profile_power_mode(profile_key: str, cfg: config.ConfigStore | None = None) -> str:
    cfg = _cfg(cfg)
    spec = PROFILES.get(profile_key) or PROFILES["max_fps"]
    mode = str(cfg.get(f"profiles.defs.{profile_key}.power_mode", spec.power_mode))
    return mode if mode in ("high", "balanced", "ultimate") else spec.power_mode


def enabled_tweaks(cfg: config.ConfigStore | None = None) -> list[str]:
    return profile_enabled(active_profile(cfg), cfg)


# --------------------------------------------------------------------------- #
# Apply / restore
# --------------------------------------------------------------------------- #

def _merge_registry(state: dict, local: RegSnapshot) -> None:
    existing = list(state.get("registry") or [])
    seen = {(e["hive"], e["path"], e["name"]) for e in existing}
    for entry in local.entries:
        key = (entry["hive"], entry["path"], entry["name"])
        if key not in seen:
            existing.append(entry)
            seen.add(key)
    state["registry"] = existing


def _persist(cfg: config.ConfigStore, state: dict) -> None:
    if (state.get("registry") or state.get("power_scheme")
            or state.get("priorities") or state.get("nic_power")
            or state.get("qos_policies") or state.get("applied_keys")
            or state.get("dns") or state.get("usb_pcie_tuned")
            or state.get("core_parking_prev")):
        cfg.save_state(state)
    else:
        cfg.clear_state()


def apply_tweak(key: str, cfg: config.ConfigStore | None = None,
                *, profile_key: str | None = None) -> ApplyReport:
    """Run a single tweak (raises SafetyBlock in preview)."""
    cfg = _cfg(cfg)
    spec = TWEAKS[key]  # KeyError on typos
    safety.require_live(spec.label)
    admin = is_admin_mode()
    report = ApplyReport()
    state = cfg.load_state()
    profile_key = profile_key or active_profile(cfg)

    if key == "scheduler":
        report.results += system.apply_scheduler(state)

    elif key == "svc_telemetry":
        report.results += system.apply_services_disable(state)

    elif key == "search_uwp":
        report.results += system.apply_search_indexer(state)
        report.results += system.apply_background_apps(state)

    elif key == "game_dvr":
        report.results += system.apply_game_dvr(state)
        # also apply privacy telemetry level via existing module (safe, recorded)
        report.results += privacy.apply(state)

    elif key == "visual_fx":
        report.results += system.apply_visual_fx(state)

    elif key == "power_plan":
        mode = profile_power_mode(profile_key, cfg)
        pref = "balanced" if mode == "balanced" else ("ultimate" if mode == "ultimate" else "high")
        report.results += power_plans.set_plan(power_plans.desired_guid(pref), state)
        # USB/PCIe power saving off for performance profiles
        if mode != "balanced":
            report.results += system.apply_usb_pcie_power(state)
        else:
            # ensure defaults if switching to chill
            report.results += system.revert_usb_pcie_power(state)

    elif key == "ram_shader":
        report.results += memory.apply(
            state,
            min_mb=int(cfg.get("tweaks.ram_clean_min_mb", 64)),
            max_targets=int(cfg.get("tweaks.ram_clean_max_targets", 24)),
        )
        report.results += memory.purge_shader_caches(state)

    elif key == "net_stack":
        snapshot = RegSnapshot.from_list(state.get("registry"))
        report.results += network.apply_tcp(
            snapshot, {"tcp_nodelay", "tcp_ack"}, admin=admin)
        report.results += network.apply_throttling(snapshot, admin=admin)
        report.results += network.apply_ps(
            nic=True, qos=False, games=[], state=state,
            admin=admin, dscp=int(cfg.get("tweaks.qos_dscp", 46)))
        _merge_registry(state, snapshot)

    elif key == "game_qos":
        report.results += network.apply_ps(
            nic=False, qos=True, games=list(DEFAULT_QOS_GAMES), state=state,
            admin=admin, dscp=int(cfg.get("tweaks.qos_dscp", 46)))
        report.results += updates.apply(state)

    elif key == "dns_refresh":
        from utils.win_utils import run_hidden
        try:
            cp = run_hidden(["ipconfig", "/flushdns"], timeout=10)
            ok = cp.returncode == 0
            report.results.append(TweakResult(
                key="dns_refresh", label=spec.label, ok=ok,
                message="DNS resolver cache flushed." if ok
                else "ipconfig /flushdns failed."))
        except Exception as exc:  # noqa: BLE001
            report.results.append(TweakResult(
                key="dns_refresh", label=spec.label, ok=False, message=str(exc)))

    elif key == "core_parking":
        report.results += system.apply_core_parking(state)

    elif key == "fullscreen_opt":
        report.results += system.apply_fullscreen_opt(state)

    elif key == "io_priority":
        report.results += system.apply_io_priority(state)

    elif key == "mmcss":
        report.results += system.apply_mmcss(state)

    elif key == "gpu_sched":
        report.results += system.apply_gpu_sched(state)

    elif key == "bloat_tips":
        report.results += system.apply_bloat_tips(state)

    elif key == "hibernation_off":
        report.results += system.apply_hibernation_off(state)

    elif key == "sysmain":
        report.results += system.apply_sysmain(state)

    elif key == "socket_tuning":
        snapshot = RegSnapshot.from_list(state.get("registry"))
        report.results += network.apply_socket_buffers(snapshot, admin=admin)
        _merge_registry(state, snapshot)

    elif key == "dyn_tick":
        report.results += system.apply_dynamic_tick(state)

    elif key == "io_page_lock":
        report.results += system.apply_io_page_lock(state)

    elif key == "sched_telemetry":
        report.results += system.apply_scheduled_telemetry(state)

    elif key == "mouse_accel":
        report.results += system.apply_mouse_accel(state)

    elif key == "usb_input_lock":
        report.results += system.apply_usb_input_lock(state)

    elif key == "frame_queue":
        report.results += system.apply_frame_queue(state)

    elif key == "delivery_bw":
        report.results += system.apply_delivery_bandwidth(state)

    elif key == "thermal_cap":
        report.results += system.apply_thermal_cap(state)

    elif key == "gentle_trim":
        report.results += system.apply_gentle_trim(state)

    elif key == "nic_offload":
        snapshot = RegSnapshot.from_list(state.get("registry"))
        report.results += network.apply_nic_offload(snapshot, admin=admin)
        _merge_registry(state, snapshot)

    elif key == "tcp_global":
        report.results += network.apply_tcp_global(admin=admin)

    elif key == "udp_priority":
        snapshot = RegSnapshot.from_list(state.get("registry"))
        report.results += network.apply_udp_priority(
            snapshot, state, admin=admin)
        _merge_registry(state, snapshot)

    elif key == "mpo_off":
        report.results += system.apply_mpo_off(state)

    elif key == "msi_mode":
        report.results += system.apply_msi_mode(state)

    elif key == "pcie_power_save":
        report.results += system.apply_pcie_power_save(state)

    elif key == "tcp_retry":
        snapshot = RegSnapshot.from_list(state.get("registry"))
        report.results += network.apply_tcp_retry(snapshot, admin=admin)
        _merge_registry(state, snapshot)

    elif key == "port_pool":
        snapshot = RegSnapshot.from_list(state.get("registry"))
        report.results += network.apply_port_pool(snapshot, admin=admin)
        _merge_registry(state, snapshot)

    elif key == "gpu_power_shader":
        report.results += system.apply_gpu_power_shader(state)

    elif key == "bg_apps_presence":
        report.results += system.apply_bg_apps_presence(state)

    elif key == "copilot_widgets":
        report.results += system.apply_copilot_widgets(state)

    applied = set(state.get("applied_keys") or [])
    applied.add(key)
    state["applied_keys"] = sorted(applied)
    state["active_profile"] = profile_key
    _persist(cfg, state)

    report.results = _soften_protected(report.results)
    report.per_key = {key: list(report.results)}
    log.info("tweak %s finished: %d ok, %d failed",
             key, report.ok_count, report.fail_count)
    return report


def apply_profile(profile_key: str | None = None,
                  cfg: config.ConfigStore | None = None) -> ApplyReport:
    """Apply all enabled tweaks for the active/selected profile."""
    cfg = _cfg(cfg)
    profile_key = profile_key or active_profile(cfg)
    if profile_key not in PROFILES:
        profile_key = "max_fps"
    keys = profile_enabled(profile_key, cfg)
    safety.require_live(f"Apply Profile: {PROFILES[profile_key].name}")
    report = ApplyReport()
    if not keys:
        report.results.append(TweakResult(
            key="apply", label="Apply Profile", ok=True, skipped=True,
            message="No tweaks selected in this profile - enable some toggles first."))
        return report
    for key in keys:
        sub = apply_tweak(key, cfg, profile_key=profile_key)
        report.results += sub.results
        report.per_key[key] = list(sub.results)
    log.info("Apply Profile (%s) finished: %d ok, %d failed",
             profile_key, report.ok_count, report.fail_count)
    return report


def apply_enabled(cfg: config.ConfigStore | None = None) -> ApplyReport:
    return apply_profile(active_profile(cfg), cfg)


def apply_gaming_boost(cfg: config.ConfigStore | None = None) -> ApplyReport:
    """1-click Gaming Network Boost (Network tab): TCP anti-jitter + throttling
    off + NIC power saving off + DSCP 46 QoS for the built-in game list, plus
    fast retry after packet loss and a wide ephemeral port pool.

    Everything is recorded (registry snapshot, NIC/QoS state) so the regular
    Restore Defaults puts it all back. Raises SafetyBlock in --preview.
    """
    cfg = _cfg(cfg)
    safety.require_live("Gaming Network Boost")
    admin = is_admin_mode()
    report = ApplyReport()
    state = cfg.load_state()
    snapshot = RegSnapshot.from_list(state.get("registry"))
    report.results += network.apply_tcp(
        snapshot, {"tcp_nodelay", "tcp_ack"}, admin=admin)
    report.results += network.apply_throttling(snapshot, admin=admin)
    report.results += network.apply_ps(
        nic=True, qos=True, games=list(DEFAULT_QOS_GAMES), state=state,
        admin=admin, dscp=int(cfg.get("tweaks.qos_dscp", 46)))
    report.results += network.apply_nic_offload(snapshot, admin=admin)
    report.results += network.apply_tcp_global(admin=admin)
    report.results += network.apply_udp_priority(snapshot, state, admin=admin)
    report.results += network.apply_tcp_retry(snapshot, admin=admin)
    report.results += network.apply_port_pool(snapshot, admin=admin)
    _merge_registry(state, snapshot)
    applied = set(state.get("applied_keys") or [])
    applied.update({"net_stack", "game_qos", "nic_offload", "tcp_global",
                    "udp_priority", "tcp_retry", "port_pool"})
    state["applied_keys"] = sorted(applied)
    _persist(cfg, state)
    report.results = _soften_protected(report.results)
    report.per_key = {"gaming_boost": list(report.results)}
    log.info("Gaming Network Boost finished: %d ok, %d failed",
             report.ok_count, report.fail_count)
    return report


def _restart_restored_services(snapshot: RegSnapshot) -> list[TweakResult]:
    """Best-effort: start services whose original Start type (2/3) is back.

    Registry restore puts the original start type back, but a service we
    stopped stays stopped until reboot - so Restore Defaults also issues an
    ``sc start`` for every service that was auto/manual before we disabled it.
    """
    from utils.win_utils import run_hidden

    wanted: list[str] = []
    for entry in snapshot.entries:
        if entry.get("name") != "Start" or not entry.get("existed"):
            continue
        path = str(entry.get("path") or "")
        if "\\Services\\" not in path:
            continue
        try:
            original = int(entry.get("value"))
        except (TypeError, ValueError):
            continue
        if original in (2, 3):  # SERVICE_AUTO_START / SERVICE_DEMAND_START
            svc = path.rsplit("\\", 1)[-1]
            if svc and svc not in wanted:
                wanted.append(svc)
    if not wanted:
        return []
    started: list[str] = []
    for svc in wanted:
        try:
            cp = run_hidden(["sc", "start", svc], timeout=15)
            if getattr(cp, "returncode", 1) == 0:
                started.append(svc)
        except Exception:  # noqa: BLE001
            log.debug("sc start %s failed", svc, exc_info=True)
    if started:
        return [TweakResult(
            key="services", label="Restart restored services", ok=True,
            message="Services running again: " + ", ".join(started) + ".")]
    return [TweakResult(
        key="services", label="Restart restored services", ok=True,
        skipped=True,
        message="Service start types restored (they resume on reboot).")]


def restore_defaults(cfg: config.ConfigStore | None = None) -> ApplyReport:
    """Revert everything the tweaks changed (raises SafetyBlock in preview)."""
    cfg = _cfg(cfg)
    safety.require_live("Restore Defaults")
    report = ApplyReport()
    state = cfg.load_state()
    if not state:
        report.results.append(TweakResult(
            key="restore", label="Restore Defaults", ok=True, skipped=True,
            message="Nothing has been applied yet - your PC is at defaults."))
        return report

    applied = set(state.get("applied_keys") or [])
    snapshot = RegSnapshot.from_list(state.get("registry"))
    if snapshot.entries:
        report.results += snapshot.restore_all()
        report.results += _restart_restored_services(snapshot)

    report.results += network.revert_ps(state)
    report.results += system.revert_usb_pcie_power(state)
    report.results += system.revert_core_parking(state)
    report.results += system.revert_extra_settings(state)

    if state.get("dns"):
        try:
            from core import dnsbench
            dnsbench.revert_dns(cfg)
            report.results.append(TweakResult(
                key="dns", label="Restore DNS", ok=True,
                message="Previous DNS servers restored."))
        except Exception as exc:  # noqa: BLE001
            report.results.append(TweakResult(
                key="dns", label="Restore DNS", ok=False, message=str(exc)))

    if state.get("power_scheme") is not None:
        report.results += power_plans.revert(state)

    if state.get("priorities"):
        report.results += priority.revert(state)

    if "ram_shader" in applied or "smart_standby" in applied:
        report.results += memory.revert(state)

    if "dns_refresh" in applied:
        report.results.append(TweakResult(
            key="dns_refresh", label="DNS Cache Refresh", ok=True, skipped=True,
            message="DNS flush has no persistent state to restore."))

    state.pop("privacy", None)
    state.pop("update_pause", None)
    cfg.clear_state()
    report.results = _soften_protected(report.results)
    log.info("Restore Defaults finished: %d result(s)", len(report.results))
    return report


def has_applied_changes(cfg: config.ConfigStore | None = None) -> bool:
    cfg = _cfg(cfg)
    state = cfg.load_state()
    return bool(
        state.get("registry") or state.get("power_scheme")
        or state.get("priorities") or state.get("nic_power")
        or state.get("qos_policies") or state.get("dns")
        or state.get("usb_pcie_tuned") or state.get("core_parking_prev")
        or state.get("applied_keys") or state.get("bcd_dynamictick") is not None
        or state.get("disabled_tasks") or state.get("processor_max_prev"))
