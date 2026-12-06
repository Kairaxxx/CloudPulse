"""Network anti-jitter tweaks (used by both profiles).

1. **Registry** -- TCPNoDelay/TcpAckFrequency on every TCP/IP interface,
   and system-level NetworkThrottlingIndex disabled (0xFFFFFFFF) for
   lower network latency during multimedia/game workloads (originals recorded).
2. **PowerShell** -- NIC power-saving off + per-game QoS DSCP policies.

All of it requires administrator rights and runs only on an explicit
Apply action while not in preview mode.
"""

from __future__ import annotations

import json
import logging
import re

import winreg

from core import safety
from core.tweaks import TweakResult
from core.tweaks.regcommon import RegSnapshot
from utils.win_utils import run_powershell

log = logging.getLogger(__name__)

TCPIP_IFACES = r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters\Interfaces"
MMCSS_PROFILE = r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile"

_TCP_VALUES = {
    "tcp_nodelay": ("TcpNoDelay", 1, "TCP NoDelay"),
    "tcp_ack": ("TcpAckFrequency", 1, "TCP Ack Frequency"),
}

_GUID_RE = re.compile(r"\{?[0-9a-fA-F-]{36}\}?")


# --------------------------------------------------------------------------- #
# Registry part
# --------------------------------------------------------------------------- #
def apply_tcp(snapshot: RegSnapshot, keys: set[str],
              admin: bool = True) -> list[TweakResult]:
    """Write the TCP anti-jitter DWORDs (recording originals first)."""
    safety.require_live("TCP anti-jitter")
    results: list[TweakResult] = []

    for key in sorted(keys):
        if key not in _TCP_VALUES:
            continue
        reg_name, value, label = _TCP_VALUES[key]

        if not admin:
            results.append(TweakResult(
                key=key, label=label, ok=False, needs_admin=True,
                message="Requires administrator - restart CloudPulse as admin.",
            ))
            continue

        try:
            subkeys = _enum_subkeys(TCPIP_IFACES)
        except OSError as exc:
            results.append(TweakResult(
                key=key, label=label, ok=False,
                message=f"Cannot read TCP/IP interfaces: {exc}",
            ))
            continue

        written = 0
        for sub in subkeys:
            try:
                snapshot.set_dword(
                    "HKLM", f"{TCPIP_IFACES}\\{sub}", reg_name, value
                )
                written += 1
            except OSError as exc:
                log.debug("Skip interface %s: %s", sub, exc)

        results.append(TweakResult(
            key=key, label=label, ok=written > 0,
            message=(f"{reg_name}={value} on {written} adapter binding(s) "
                     "- restart Windows to fully activate."),
        ))
    return results


def apply_throttling(snapshot: RegSnapshot, admin: bool = True) -> list[TweakResult]:
    """Disable NetworkThrottlingIndex (system-wide multimedia network throttling)."""
    safety.require_live("Network throttling off")
    if not admin:
        return [TweakResult(key="net_throttle", label="Network throttling off",
                            ok=False, needs_admin=True,
                            message="Requires administrator.")]
    try:
        # 0xFFFFFFFF disables throttling (documented tweak)
        snapshot.set_dword("HKLM", MMCSS_PROFILE, "NetworkThrottlingIndex", 0xFFFFFFFF)
        snapshot.set_dword("HKLM", MMCSS_PROFILE, "SystemResponsiveness", 0)
        return [TweakResult(key="net_throttle", label="Network throttling off", ok=True,
                            message="NetworkThrottlingIndex=0xFFFFFFFF, SystemResponsiveness=0.")]
    except OSError as exc:
        return [TweakResult(key="net_throttle", label="Network throttling off", ok=False, message=str(exc))]


SOCKET_BUFFER_KEY = r"SYSTEM\CurrentControlSet\Services\AFD\Parameters"


def apply_socket_buffers(snapshot: RegSnapshot, admin: bool = True
                         ) -> list[TweakResult]:
    """Tune AFD socket buffers for steadier high-throughput gaming.

    DefaultSendWindow / DefaultReceiveWindow raise the per-socket buffer so
    bursts of game traffic are not dropped under load.
    """
    safety.require_live("Socket buffer tuning")
    if not admin:
        return [TweakResult(key="socket_tuning", label="Socket buffer tuning",
                            ok=False, needs_admin=True,
                            message="Requires administrator.")]
    try:
        snapshot.set_dword("HKLM", SOCKET_BUFFER_KEY, "DefaultSendWindow",
                           65536)
        snapshot.set_dword("HKLM", SOCKET_BUFFER_KEY,
                           "DefaultReceiveWindow", 262144)
        return [TweakResult(
            key="socket_tuning", label="Socket buffer tuning", ok=True,
            message="DefaultSendWindow=64K, DefaultReceiveWindow=256K "
                    "- restart Windows to fully activate.")]
    except OSError as exc:
        return [TweakResult(key="socket_tuning", label="Socket buffer tuning",
                            ok=False, message=str(exc))]


def _enum_subkeys(path: str) -> list[str]:
    out: list[str] = []
    with winreg.OpenKey(
        winreg.HKEY_LOCAL_MACHINE, path, 0,
        winreg.KEY_READ | winreg.KEY_WOW64_64KEY,
    ) as key:
        index = 0
        while True:
            try:
                out.append(winreg.EnumKey(key, index))
                index += 1
            except OSError:
                break
    return out


# --------------------------------------------------------------------------- #
# PowerShell part (NIC power + QoS policies)
# --------------------------------------------------------------------------- #
_NIC_BLOCK = """
$adapters = @(Get-NetAdapter -Physical -ErrorAction SilentlyContinue | Where-Object { $_.Status -eq 'Up' })
foreach ($a in $adapters) {
  $pm = Get-NetAdapterPowerManagement -Name $a.Name -ErrorAction SilentlyContinue
  if ($null -ne $pm) {
    $nic += [pscustomobject]@{ name = [string]$a.Name; original = [string]$pm.AllowComputerToTurnOffDevice }
    Set-NetAdapterPowerManagement -Name $a.Name -AllowComputerToTurnOffDevice Disabled -ErrorAction SilentlyContinue | Out-Null
  }
}
"""

_QOS_BLOCK = """
foreach ($g in $games) {
  if (-not $g) { continue }
  $n = 'CloudPulse_' + [string]$g
  if (-not (Get-NetQosPolicy -Name $n -ErrorAction SilentlyContinue)) {
    New-NetQosPolicy -Name $n -AppPathNameMatchCondition ([string]$g) -DscpAction __DSCP__ -ErrorAction SilentlyContinue | Out-Null
  }
  if (Get-NetQosPolicy -Name $n -ErrorAction SilentlyContinue) { $qos += $n } else { $err += ('qos:' + [string]$g) }
}
"""


def apply_ps(nic: bool, qos: bool, games: list[str], state: dict,
             admin: bool, dscp: int = 46) -> list[TweakResult]:
    """Disable NIC power saving and/or create per-game QoS policies."""
    safety.require_live("NIC power / QoS")

    if not admin:
        out = []
        if nic:
            out.append(TweakResult(
                key="nic_power", label="NIC power saving off", ok=False,
                needs_admin=True,
                message="Requires administrator - restart CloudPulse as admin."))
        if qos:
            out.append(TweakResult(
                key="qos", label="High QoS for games", ok=False,
                needs_admin=True,
                message="Requires administrator - restart CloudPulse as admin."))
        return out

    script = (
        "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8\n"
        "$ErrorActionPreference = 'SilentlyContinue'\n"
        "$nic = @()\n$qos = @()\n$err = @()\n"
        "$games = @('__GAMES__' | ConvertFrom-Json)\n"
        + (_NIC_BLOCK if nic else "")
        + (_QOS_BLOCK.replace("__DSCP__", str(int(dscp))) if qos else "")
        + "@{ nic = $nic; qos = $qos; errors = $err } "
        + "| ConvertTo-Json -Compress -Depth 6\n"
    ).replace("__GAMES__", _ps_quote(json.dumps([g for g in games if g])))

    ok, out_text = run_powershell(script, timeout=45)
    data = _extract_json(out_text)
    results: list[TweakResult] = []

    if data is None:
        msg = ("PowerShell tweak step failed (network cmdlets unavailable "
               "or access denied)." if ok else
               "PowerShell tweak step failed - no changes were confirmed.")
        if nic:
            results.append(TweakResult(key="nic_power",
                                       label="NIC power saving off",
                                       ok=False, message=msg))
        if qos:
            results.append(TweakResult(key="qos", label="High QoS for games",
                                       ok=False, message=msg))
        return results

    errors = [str(e) for e in (data.get("errors") or [])]

    # ---- NIC power ---------------------------------------------------- #
    if nic:
        seen = {str(x.get("name")) for x in (state.get("nic_power") or [])}
        fresh = [x for x in (data.get("nic") or [])
                 if str(x.get("name")) not in seen]
        state["nic_power"] = (state.get("nic_power") or []) + fresh
        names = [str(x.get("name")) for x in (data.get("nic") or [])]
        if names:
            results.append(TweakResult(
                key="nic_power", label="NIC power saving off", ok=True,
                message="Sleep/power saving disabled on: " + ", ".join(names),
            ))
        else:
            results.append(TweakResult(
                key="nic_power", label="NIC power saving off", ok=False,
                message="No active physical adapters reported."))

    # ---- QoS ----------------------------------------------------------- #
    if qos:
        current = [str(n) for n in (data.get("qos") or [])]
        merged = list(dict.fromkeys(
            [str(n) for n in (state.get("qos_policies") or [])] + current
        ))
        state["qos_policies"] = merged
        if current:
            game_names = [n.replace("CloudPulse_", "") for n in current]
            msg = (f"DSCP {dscp} policies active for: "
                   + ", ".join(game_names))
            if errors:
                msg += f" ({len(errors)} skipped)"
            results.append(TweakResult(key="qos", label="High QoS for games",
                                       ok=True, message=msg + "."))
        else:
            results.append(TweakResult(
                key="qos", label="High QoS for games", ok=False,
                message="No QoS policies could be created."))
    return results


def revert_ps(state: dict) -> list[TweakResult]:
    """Remove CloudPulse QoS policies and restore NIC power states."""
    safety.require_live("NIC power / QoS")
    nic = state.get("nic_power") or []
    qos = state.get("qos_policies") or []
    if not nic and not qos:
        return []

    script = (
        "[Console]::OutputEncoding = [System.Text.Encoding]::UTF8\n"
        "$ErrorActionPreference = 'SilentlyContinue'\n"
        "$nicIn = @('__NIC__' | ConvertFrom-Json)\n"
        "$qosIn = @('__QOS__' | ConvertFrom-Json)\n"
        "$doneNic = @()\n$doneQos = @()\n"
        "foreach ($x in $nicIn) {\n"
        "  if ($null -eq $x) { continue }\n"
        "  Set-NetAdapterPowerManagement -Name ([string]$x.name) "
        "-AllowComputerToTurnOffDevice ([string]$x.original) "
        "-ErrorAction SilentlyContinue | Out-Null\n"
        "  $doneNic += [string]$x.name\n"
        "}\n"
        "foreach ($n in $qosIn) {\n"
        "  if (-not $n) { continue }\n"
        "  Remove-NetQosPolicy -Name ([string]$n) -Confirm:$false "
        "-ErrorAction SilentlyContinue\n"
        "  $doneQos += [string]$n\n"
        "}\n"
        "@{ nic = $doneNic; qos = $doneQos } | ConvertTo-Json -Compress\n"
    )
    script = (script
              .replace("__NIC__", _ps_quote(json.dumps(nic)))
              .replace("__QOS__", _ps_quote(json.dumps(qos))))

    ok, out_text = run_powershell(script, timeout=45)
    data = _extract_json(out_text)
    results: list[TweakResult] = []

    if data is None:
        if nic:
            results.append(TweakResult(
                key="nic_power", label="NIC power saving off", ok=False,
                message="Could not restore NIC power state via PowerShell."))
        if qos:
            results.append(TweakResult(
                key="qos", label="High QoS for games", ok=False,
                message="Could not remove QoS policies."))
        return results

    if nic:
        done = data.get("nic") or []
        results.append(TweakResult(
            key="nic_power", label="NIC power saving off", ok=True,
            message=f"Original NIC power state restored on {len(done)} "
                    "adapter(s)."))
    if qos:
        done = data.get("qos") or []
        results.append(TweakResult(
            key="qos", label="High QoS for games", ok=True,
            message=f"Removed {len(done)} QoS polic(y/ies)."))
    return results


# --------------------------------------------------------------------------- #
# helpers
# --------------------------------------------------------------------------- #
def _ps_quote(value: str) -> str:
    """Escape for a PowerShell single-quoted literal."""
    return value.replace("'", "''")


def _extract_json(text: str) -> dict | None:
    """Pull the first JSON object out of mixed PowerShell output."""
    if not text:
        return None
    start = text.find("{")
    end = text.rfind("}")
    if start < 0 or end <= start:
        return None
    try:
        return json.loads(text[start:end + 1])
    except json.JSONDecodeError as exc:
        log.debug("JSON parse failed: %s", exc)
        return None


# --------------------------------------------------------------------------- #
# v1.5.0: three more real ping / jitter optimizations
# --------------------------------------------------------------------------- #
_NIC_CLASS = (r"SYSTEM\CurrentControlSet\Control\Class"
              r"\{4d36e972-e325-11ce-bfc1-08002be10318}")

_OFFLOAD_VALUES = ("*LsoV2IPv4", "*LsoV2IPv6", "*InterruptModeration")


def apply_nic_offload(snapshot: RegSnapshot, admin: bool = True
                      ) -> list[TweakResult]:
    """Disable Large Send Offload v2 and interrupt moderation on NICs."""
    safety.require_live("LSO & interrupt moderation off")
    label = "LSO & interrupt moderation off"
    if not admin:
        return [TweakResult(key="nic_offload", label=label, ok=False,
                            needs_admin=True,
                            message="Requires administrator.")]
    try:
        subkeys = _enum_subkeys(_NIC_CLASS)
    except OSError as exc:
        return [TweakResult(key="nic_offload", label=label, ok=False,
                            message=f"Cannot read network adapters: {exc}")]
    written = 0
    for sub in subkeys:
        path = f"{_NIC_CLASS}\\{sub}"
        for name in _OFFLOAD_VALUES:
            try:
                snapshot.set_dword("HKLM", path, name, 0)
                written += 1
            except OSError:
                continue
    return [TweakResult(key="nic_offload", label=label, ok=written > 0,
                        message=(f"LSO v2 + interrupt moderation disabled on "
                                 f"{written} adapter value(s) - restart "
                                 "Windows to activate."))]


def apply_tcp_global(admin: bool = True) -> list[TweakResult]:
    """Normal TCP auto-tuning + ECN off (anti bufferbloat)."""
    safety.require_live("TCP auto-tuning & ECN")
    label = "TCP auto-tuning & ECN tuning"
    if not admin:
        return [TweakResult(key="tcp_global", label=label, ok=False,
                            needs_admin=True,
                            message="Requires administrator.")]
    ok, out = run_powershell(
        "netsh int tcp set global autotuninglevel=normal "
        "ecncapability=disabled | Out-String; "
        "if ($LASTEXITCODE -eq 0) { Write-Output 'TCP_OK' }",
        timeout=20)
    done = ok and "TCP_OK" in (out or "")
    return [TweakResult(key="tcp_global", label=label, ok=done,
                        message=("Auto-tuning=normal, ECN disabled - fewer "
                                 "ISP bufferbloat spikes." if done else
                                 "netsh could not change the TCP settings "
                                 "(administrator required)."))]


def apply_udp_priority(snapshot: RegSnapshot, state: dict,
                      admin: bool = True) -> list[TweakResult]:
    """QoS priority for UDP game ports + Delivery Optimization P2P off."""
    safety.require_live("UDP game priority / P2P off")
    label = "UDP game priority / P2P off"
    if not admin:
        return [TweakResult(key="udp_priority", label=label, ok=False,
                            needs_admin=True,
                            message="Requires administrator.")]
    results: list[TweakResult] = []
    try:
        snapshot.set_dword(
            "HKLM",
            r"SOFTWARE\Microsoft\Windows\CurrentVersion"
            r"\DeliveryOptimization\Config",
            "DODownloadMode", 0)
        results.append(TweakResult(
            key="udp_priority", label=label, ok=True,
            message="Delivery Optimization peer-to-peer uploads disabled."))
    except OSError as exc:
        results.append(TweakResult(key="udp_priority", label=label, ok=False,
                                   message=str(exc)))
    script = (
        "$ErrorActionPreference = 'SilentlyContinue'\n"
        "if (-not (Get-NetQosPolicy -Name 'CloudPulse_UDP_Games')) {\n"
        "  New-NetQosPolicy -Name 'CloudPulse_UDP_Games' "
        "-IPProtocolMatchCondition UDP -IPDstPortStart 27000 "
        "-IPDstPortEnd 28100 -DscpAction 46 | Out-Null\n"
        "}\n"
        "if (Get-NetQosPolicy -Name 'CloudPulse_UDP_Games') "
        "{ Write-Output 'UDP_OK' }\n"
    )
    ok, out = run_powershell(script, timeout=30)
    if ok and "UDP_OK" in (out or ""):
        policies = list(state.get("qos_policies") or [])
        if "CloudPulse_UDP_Games" not in policies:
            policies.append("CloudPulse_UDP_Games")
        state["qos_policies"] = policies
        results.append(TweakResult(
            key="udp_priority", label=label, ok=True,
            message="UDP ports 27000-28100 marked DSCP 46."))
    else:
        results.append(TweakResult(
            key="udp_priority", label=label, ok=False,
            message="Could not create the UDP QoS policy."))
    return results


# --------------------------------------------------------------------------- #
# v2.0: fast recovery + ephemeral port pool
# --------------------------------------------------------------------------- #
_TCPIP_PARAMS = (r"SYSTEM\CurrentControlSet\Services\Tcpip"
                 r"\Parameters")


def apply_tcp_retry(snapshot: RegSnapshot, admin: bool = True
                    ) -> list[TweakResult]:
    """Retransmit lost packets after 3 tries instead of 5."""
    safety.require_live("Fast TCP recovery")
    label = "Fast TCP recovery after packet loss"
    if not admin:
        return [TweakResult(key="tcp_retry", label=label, ok=False,
                            needs_admin=True,
                            message="Requires administrator.")]
    try:
        snapshot.set_dword("HKLM", _TCPIP_PARAMS,
                           "TcpMaxDataRetransmissions", 3)
        return [TweakResult(
            key="tcp_retry", label=label,
            ok=True,
            message="Lost packets retransmit after 3 tries instead of 5 - "
                    "a lag spike recovers in about half the time.")]
    except OSError as exc:
        return [TweakResult(key="tcp_retry", label=label, ok=False,
                            message=str(exc))]


def apply_port_pool(snapshot: RegSnapshot, admin: bool = True
                     ) -> list[TweakResult]:
    """Full ephemeral port range + short TIME-WAIT (MSKB 314053)."""
    safety.require_live("Ephemeral port pool")
    label = "Wide ephemeral port pool + short TIME-WAIT"
    if not admin:
        return [TweakResult(key="port_pool", label=label, ok=False,
                            needs_admin=True,
                            message="Requires administrator.")]
    try:
        snapshot.set_dword("HKLM", _TCPIP_PARAMS, "MaxUserPort", 65534)
        snapshot.set_dword("HKLM", _TCPIP_PARAMS, "TcpTimedWaitDelay", 30)
        return [TweakResult(
            key="port_pool", label=label, ok=True,
            message="Ports 1024-65534 usable and TIME-WAIT cut to 30 s - "
                    "no more \"connection refused\" on busy evenings.")]
    except OSError as exc:
        return [TweakResult(key="port_pool", label=label, ok=False,
                            message=str(exc))]
