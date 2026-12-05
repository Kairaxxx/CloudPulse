"""v1.5.0 translation tables for CloudPulse.

The Russian and German tables live inline in :mod:`utils.i18n`; this
module carries:

* ``DE_EXTRA`` - German strings added after v1.4 (and the ones that were
  still missing),
* ``FR`` / ``ES`` - full French and Spanish tables (base tables in
  :mod:`utils.translations_fr` / :mod:`utils.translations_es` plus the
  v1.5.0 additions),
* ``ZH`` - full Simplified Chinese table.

Keys are the English source strings, exactly as they appear in the UI.
"""

from __future__ import annotations

from utils.translations_es import ES as _ES_BASE
from utils.translations_fr import FR as _FR_BASE

DE_EXTRA: dict[str, str] = {
    "Active connections": "Aktive Verbindungen",
    "Appearance": "Aussehen",
    "Apply Selected": "Auswahl anwenden",
    "Applying network tweaks…": "Netzwerk-Tweaks werden angewendet…",
    "Applying {name}…": "{name} wird angewendet…",
    "Arc gauges": "Bogenanzeigen",
    "Arms a Windows shutdown/restart/sleep after a delay you choose. Nothing happens until the timer fires and you can cancel it at any time. Arming is a real system action, so it is locked in --preview.":
        "Startet Herunterfahren/Neustart/Ruhezustand nach einer gewählten Verzögerung. Bis der Timer auslöst, passiert nichts, und du kannst ihn jederzeit abbrechen. Das Scharfstellen ist eine echte Systemaktion und daher in --preview gesperrt.",
    "Background Update & Telemetry Pause": "Update- und Telemetrie-Pause im Hintergrund",
    "Balanced Quiet Power & Thermal Profile": "Ausgeglichenes, leises Energie- und Temperaturprofil",
    "Balanced power plan, calmer visuals, no Game DVR hooks and a DNS refresh - minimal intervention.":
        "Ausgeglichener Energiesparplan, ruhigere Optik, keine Game-DVR-Hooks und ein DNS-Refresh – minimaler Eingriff.",
    "Behavior": "Verhalten",
    "Benchmark resolvers (read-only). Apply/flush actions are gated in --preview.":
        "Resolver benchmarken (nur lesen). Anwenden/Leeren ist in --preview gesperrt.",
    "CPU": "CPU",
    "CPU %": "CPU %",
    "CPU & Scheduler Max Performance": "CPU & Scheduler – maximale Leistung",
    "CPU and RAM match Windows Task Manager (% Processor Utility and total-minus-available). GPU uses nvidia-smi with a Windows GPU Engine counter fallback. PING shows latency, jitter and loss. Everything here is read-only.":
        "CPU und RAM entsprechen dem Windows Task-Manager (% Processor Utility und Gesamt minus verfügbar). Die GPU nutzt nvidia-smi mit Windows-GPU-Engine-Zähler als Fallback. PING zeigt Latenz, Jitter und Verlust. Alles hier ist nur lesend.",
    "CPU, GPU, RAM and ping at a glance. CPU and RAM match Task Manager; GPU shows load and temperature; PING shows the round-trip time to your server. Everything here is read-only - nothing on your PC is changed.":
        "CPU, GPU, RAM und Ping auf einen Blick. CPU und RAM entsprechen dem Task-Manager; die GPU zeigt Auslastung und Temperatur; PING zeigt die Antwortzeit zu deinem Server. Alles nur lesend – nichts an deinem PC wird verändert.",
    "Cache cleaner": "Cache-Reiniger",
    "Choose a palette, an accent colour, window opacity and whether cards glow. All of it is purely visual and changes instantly.":
        "Wähle Palette, Akzentfarbe, Fensterdeckkraft und ob Karten leuchten. Alles ist rein optisch und wirkt sofort.",
    "CloudPulse": "CloudPulse",
    "Compact upload/download throughput graph. Choose Mbps or MB/s in Settings. It is measured from Windows network counters.":
        "Kompaktes Diagramm für Upload/Download. Mbps oder MB/s wählst du in den Einstellungen. Gemessen wird über Windows-Netzzähler.",
    "Comprehensive FPS/latency profile: all four performance sections - scheduler, core parking, I/O priority, MMCSS/timer, Ultimate power + USB/PCIe, fullscreen/MPO, hardware GPU scheduling, Game DVR, visuals, telemetry services, indexing/UWP, tips off, RAM/shader cleanup and hibernation/SysMain off.":
        "Umfassendes FPS-/Latenzprofil: alle vier Leistungsbereiche – Scheduler, Core-Parking, I/O-Priorität, MMCSS/Timer, Ultimate-Energie + USB/PCIe, Vollbild/MPO, Hardware-GPU-Planung, Game DVR, Optik, Telemetriedienste, Indizierung/UWP, Tipps aus, RAM-/Shader-Bereinigung und Ruhezustand/SysMain aus.",
    "Comprehensive FPS/latency profile: scheduler, services, indexing/UWP, Game DVR, visuals, Ultimate power + USB/PCIe, core parking, fullscreen/MPO, I/O priority, MMCSS/timer, RAM/shader cleanup and network stack tuning.":
        "Umfassendes FPS-/Latenzprofil: Scheduler, Dienste, Indizierung/UWP, Game DVR, Optik, Ultimate-Energie + USB/PCIe, Core-Parking, Vollbild/MPO, I/O-Priorität, MMCSS/Timer, RAM-/Shader-Bereinigung und Netzwerk-Stack-Tuning.",
    "Connection stability": "Verbindungsstabilität",
    "Controls how often telemetry refreshes, which host is pinged, and whether network speed is shown in Mbps or MB/s. All monitoring is read-only.":
        "Steuert die Aktualisierungsrate der Telemetrie, den Ping-Zielhost und ob die Netzgeschwindigkeit in Mbps oder MB/s angezeigt wird. Das gesamte Monitoring ist nur lesend.",
    "Custom latency check": "Eigener Latenztest",
    "Cuts desktop composition latency: fullscreen optimizations and MPO off, GPU scheduling on, Game Bar capture hooks off and lighter visual effects.":
        "Senkt die Latenz der Desktop-Komposition: Vollbildoptimierungen und MPO aus, GPU-Planung an, Game-Bar-Aufnahme-Hooks aus und leichtere Effekte.",
    "DNS optimizer": "DNS-Optimierer",
    "DWM / Fullscreen Presentation Latency": "DWM-/Vollbild-Präsentationslatenz",
    "Disables DiagTrack and dmwappushservice (Connected User Experiences/telemetry).":
        "Deaktiviert DiagTrack und dmwappushservice (Connected User Experiences/Telemetrie).",
    "Disables WSearch indexing and background UWP apps (GlobalUserDisabled=1) to reduce background load.":
        "Deaktiviert die WSearch-Indizierung und Hintergrund-UWP-Apps (GlobalUserDisabled=1), um die Hintergrundlast zu senken.",
    "Disk": "Datenträger",
    "Done - {n} step(s) completed": "Fertig – {n} Schritt(e) erledigt",
    "Every release with its full date and a complete changelog. Click Open on a version to expand it; the newest release is open by default.":
        "Jede Version mit vollem Datum und vollständigem Changelog. Klicke bei einer Version auf Öffnen; die neueste ist standardmäßig offen.",
    "Every release with its full date and what changed in it. Open a version to read the notes; the newest release is open by default.":
        "Jede Version mit vollem Datum und den Änderungen. Öffne eine Version zum Lesen der Notizen; die neueste ist standardmäßig offen.",
    "Every running app with its CPU, memory, disk and network use. Sort by what is eating your PC or search for a name, then End Task or raise its priority. Windows idle noise is hidden and protected system processes are refused.":
        "Jede laufende App mit CPU-, Speicher-, Datenträger- und Netzwerknutzung. Sortiere nach dem, was deinen PC belastet, oder suche nach einem Namen, dann Aufgabe beenden oder Priorität erhöhen. Windows-Leerlauf wird ausgeblendet und geschützte Systemprozesse werden abgelehnt.",
    "Flushes DNS resolver cache (ipconfig /flushdns). No persistent system setting.":
        "Leert den DNS-Resolver-Cache (ipconfig /flushdns). Keine dauerhafte Systemeinstellung.",
    "Frees RAM and reduces disk churn: trims idle working sets, clears standby memory and shader caches, disables hibernation and SysMain, and flushes the DNS cache.":
        "Gibt RAM frei und reduziert Datenträgerlast: kürzt Leerlauf-Working-Sets, leert Standby-Speicher und Shader-Caches, deaktiviert Ruhezustand und SysMain und leert den DNS-Cache.",
    "Fully user-customizable combination of all available tweaks. Toggle only what you trust.":
        "Voll anpassbare Kombination aller Tweaks. Aktiviere nur, was du verstehst.",
    "GPU": "GPU",
    "GPU & Frame Pacing Boost": "GPU & Frame-Pacing-Boost",
    "Gentle Standby Memory Trim": "Sanfte Standby-Speicherbereinigung",
    "Gives games the MMCSS High scheduling category with a precise timer and keeps every CPU core awake, so frame pacing and input stay steady instead of waiting for a sleeping core.":
        "Gibt Spielen die MMCSS-Kategorie High mit präzisem Timer und hält alle CPU-Kerne wach, damit Frame-Pacing und Eingabe stabil bleiben, statt auf einen schlafenden Kern zu warten.",
    "Gives games the MMCSS High scheduling category, GPU priority 8 and enables high-resolution timer requests for lower input latency.":
        "Gibt Spielen die MMCSS-Kategorie High, GPU-Priorität 8 und aktiviert hochauflösende Timer für geringere Eingabelatenz.",
    "In preview mode every system mutation is blocked by a central guard. Telemetry, network probes and scans are read-only and stay live. Restore Defaults reverts everything recorded.":
        "Im Vorschaumodus blockiert eine zentrale Absicherung jede Systemänderung. Telemetrie, Netzwerkproben und Scans sind nur lesend und laufen weiter. Standard wiederherstellen macht alles Aufgezeichnete rückgängig.",
    "Input & USB/HID Polling Responsiveness": "Eingabe- & USB/HID-Polling-Reaktionsfähigkeit",
    "Keeps every CPU core unparked (minimum cores = 100%) so games never wait for a sleeping core to wake up.":
        "Hält alle CPU-Kerne entparkt (Minimum = 100%), damit Spiele nie auf einen schlafenden Kern warten.",
    "Keeps the PC calm and cool: balanced power plan, softer animations and transparency, and no Game Bar capture overhead - less heat and fan noise for everyday work.":
        "Hält den PC ruhig und kühl: ausgeglichener Energiesparplan, sanftere Animationen und Transparenz, kein Game-Bar-Aufnahme-Overhead – weniger Wärme und Lüftergeräusch im Alltag.",
    "Keeps your processor focused on the game: foreground priority, all cores awake, faster disk access for the active app, gaming thread priority with a precise timer, and the Ultimate/High power plan with USB/PCIe power saving off.":
        "Hält den Prozessor auf das Spiel fokussiert: Vordergrundpriorität, alle Kerne wach, schnellerer Datenträgerzugriff für die aktive App, Gaming-Thread-Priorität mit präzisem Timer und Ultimate-/High-Energiesparplan ohne USB/PCIe-Stromsparen.",
    "Latency chart": "Latenzdiagramm",
    "Leaves RAM/background apps untouched; focuses on input/USB polling responsiveness, MMCSS timer precision, unparked cores and clean fullscreen presentation.":
        "Lässt RAM und Hintergrund-Apps unberührt; Fokus auf Eingabe-/USB-Polling, MMCSS-Timer-Präzision, entparkte Kerne und saubere Vollbilddarstellung.",
    "Leaves RAM/background apps untouched; focuses on network stack, QoS, MMCSS/timer precision, core parking and a responsive scheduler.":
        "Lässt RAM und Hintergrund-Apps unberührt; Fokus auf Netzwerk-Stack, QoS, MMCSS-/Timer-Präzision, Core-Parking und einen reaktionsschnellen Scheduler.",
    "Light-touch memory hygiene: trims idle standby memory, clears shader caches and flushes DNS - no services disabled and no power changes.":
        "Sanfte Speicherhygiene: kürzt Leerlauf-Standby-Speicher, leert Shader-Caches und DNS – keine Dienste deaktiviert, keine Energieänderungen.",
    "Lists everything that starts with Windows for your user (HKCU Run + Startup folder). Disabling parks an entry - it is never deleted - so you can enable it again at any time.":
        "Listet alles, was bei Windows für deinen Benutzer startet (HKCU Run + Autostart-Ordner). Deaktivieren parkt einen Eintrag – er wird nie gelöscht – und kann jederzeit wieder aktiviert werden.",
    "Lists the apps that currently hold internet sockets, with the number of established connections. It is a read-only snapshot and refreshes automatically.":
        "Listet Apps mit aktiven Internet-Verbindungen und der Anzahl aufgebauter Verbindungen. Eine Nur-Lese-Momentaufnahme, die sich automatisch aktualisiert.",
    "Live CPU, GPU and RAM usage over the last minute. Hover the chart to read the exact value at any moment.":
        "Live-CPU-, GPU- und RAM-Auslastung der letzten Minute. Fahre über das Diagramm, um den genauen Wert an jedem Punkt zu lesen.",
    "Low-latency network tweaks that used to live on the Boost tab: TCP NoDelay and fast ACKs, network throttling off, NIC power saving off, game QoS priority and Windows updates paused. They change Windows settings, so they are locked in --preview; Restore Defaults on the Boost tab reverts them.":
        "Netzwerk-Tweaks mit niedriger Latenz, die früher im Boost-Tab lagen: TCP NoDelay und schnelle ACKs, Netzwerk-Drosselung aus, NIC-Stromsparen aus, Game-QoS-Priorität und Windows-Updates pausiert. Sie ändern Windows-Einstellungen und sind daher in --preview gesperrt; Standard wiederherstellen im Boost-Tab macht sie rückgängig.",
    "Marks game traffic DSCP 46 (EF) and pauses Windows auto-updates until Restore Defaults.":
        "Markiert Spielverkehr mit DSCP 46 (EF) und pausiert Windows-Auto-Updates bis zur Wiederherstellung.",
    "Measures how fast each public DNS resolver answers a real query. Applying the fastest DNS or flushing the network stack changes Windows settings, so those buttons are locked in --preview. The benchmark itself is read-only.":
        "Misst, wie schnell jeder öffentliche DNS-Resolver eine echte Anfrage beantwortet. Schnellsten DNS anwenden oder Netzwerk-Stack leeren ändert Windows-Einstellungen und ist daher in --preview gesperrt. Der Benchmark selbst ist nur lesend.",
    "Memory (MB)": "Speicher (MB)",
    "Monitoring": "Monitoring",
    "N/A - no GPU counter": "N/V – kein GPU-Zähler",
    "NETWORK & PING TWEAKS": "NETZWERK- & PING-TWEAKS",
    "Network & ping tweaks": "Netzwerk- & Ping-Tweaks",
    "Network speed": "Netzwerkgeschwindigkeit",
    "PID": "PID",
    "PING": "PING",
    "Ping and jitter to your target over the last minute. Lower is better; a flat line means a stable connection.":
        "Ping und Jitter zu deinem Ziel der letzten Minute. Niedriger ist besser; eine flache Linie bedeutet eine stabile Verbindung.",
    "Pings any host or IP you type. Add a port to use a TCP connect test, which works even when a server blocks ICMP. Useful for checking a specific game server.":
        "Pingt jeden eingegebenen Host oder jede IP. Mit Port wird ein TCP-Connect-Test genutzt, der auch funktioniert, wenn ein Server ICMP blockiert. Praktisch für einen bestimmten Spielserver.",
    "Pings real servers in Russia, Europe and Asia so you can see which region gives you the lowest latency. Ping All measures every server; Find Best Server highlights the fastest one. Only network probes are sent - nothing is changed.":
        "Pingt echte Server in Russland, Europa und Asien, damit du siehst, welche Region die niedrigste Latenz liefert. Alle anpingen misst jeden Server; Besten Server finden markiert den schnellsten. Es werden nur Netzwerkproben gesendet – nichts wird verändert.",
    "Power countdown": "Energie-Countdown",
    "Power plan": "Energiesparplan",
    "Prioritises your input path: the foreground app gets scheduling priority and the high-performance power plan, with USB selective suspend and PCIe power saving off so mice, keyboards and controllers are polled without delays.":
        "Priorisiert deinen Eingabeweg: Die Vordergrund-App erhält Scheduler-Priorität und den Hochleistungsplan, USB-Selective-Suspend und PCIe-Stromsparen sind aus, damit Maus, Tastatur und Controller ohne Verzögerung abgefragt werden.",
    "Process": "Prozess",
    "Process inspector": "Prozess-Inspektor",
    "Profile selected": "Profil ausgewählt",
    "Quick fixes for common Windows annoyances: restart Explorer (taskbar/desktop glitches), clear the Windows Update download cache, run a read-only DISM/SFC health check, and open the Sound / Display / Network control panels. Explorer restart and cache clearing change the system, so they are locked in --preview; the health check and shortcuts are read-only.":
        "Schnelle Hilfe bei typischen Windows-Ärgernissen: Explorer neu starten (Taskleisten-/Desktop-Glitches), Windows-Update-Download-Cache leeren, einen Nur-Lese-DISM/SFC-Gesundheitscheck ausführen und die Systemsteuerungen für Sound/Anzeige/Netzwerk öffnen. Explorer-Neustart und Cache-Leerung ändern das System und sind in --preview gesperrt; der Check und die Verknüpfungen sind nur lesend.",
    "Quiets Windows in the background: telemetry and diagnostic services off, and tips, suggested apps and silent installs disabled so updates do not steal your bandwidth.":
        "Macht Windows im Hintergrund leise: Telemetrie- und Diagnosedienste aus, Tipps, vorgeschlagene Apps und stille Installationen deaktiviert, damit Updates nicht deine Bandbreite stehlen.",
    "RAM": "RAM",
    "Raises the foreground app's disk I/O priority so game asset streaming is not queued behind background work.":
        "Erhöht die Datenträger-I/O-Priorität der Vordergrund-App, damit Spiel-Assets nicht hinter Hintergrundarbeit warten.",
    "Read-only preview mode — every system tweak is locked": "Nur-Lese-Vorschaumodus – jeder System-Tweak ist gesperrt",
    "Reduces Windows visual effects/transparency (VisualFXSetting=2, EnableTransparency=0) for snappier UI.":
        "Reduziert Windows-Effekte/Transparenz (VisualFXSetting=2, EnableTransparency=0) für eine flottere Oberfläche.",
    "Release notes": "Versionshinweise",
    "Removes layers between the game and the graphics card: fullscreen optimizations and MPO off, hardware GPU scheduling on, Game Bar capture hooks off and lighter transparency effects.":
        "Entfernt Schichten zwischen Spiel und Grafikkarte: Vollbildoptimierungen und MPO aus, Hardware-GPU-Planung an, Game-Bar-Aufnahme-Hooks aus und leichtere Transparenz.",
    "Rounded cards with friendly app names, status badges and inline resource bars. Filter by CPU/RAM/disk or search. End Task and High Priority are locked in --preview and never touch protected system processes.":
        "Abgerundete Karten mit verständlichen App-Namen, Status-Badges und Ressourcenbalken. Filtere nach CPU/RAM/Datenträger oder suche. Aufgabe beenden und Hohe Priorität sind in --preview gesperrt und berühren nie geschützte Systemprozesse.",
    "Safety model": "Sicherheitsmodell",
    "Scanning active sockets...": "Aktive Sockets werden gescannt...",
    "Scans temporary files, DirectX/NVIDIA/AMD shader caches, GPU driver caches and the Recycle Bin. Cleaning deletes only these whitelisted folders - never your documents. Caches rebuild automatically, so this is safe and reversible in practice.":
        "Scannt temporäre Dateien, DirectX/NVIDIA/AMD-Shader-Caches, GPU-Treiber-Caches und den Papierkorb. Die Reinigung löscht nur diese freigegebenen Ordner – nie deine Dokumente. Caches bauen sich neu auf, daher praktisch sicher und umkehrbar.",
    "Select at least one tweak to apply.": "Wähle mindestens einen Tweak zum Anwenden.",
    "Selected: {name} (PID {pid})": "Ausgewählt: {name} (PID {pid})",
    "Server radar": "Server-Radar",
    "Sets Win32PrioritySeparation=0x26 to favor foreground apps/games (less input stutter).":
        "Setzt Win32PrioritySeparation=0x26, um Vordergrund-Apps/Spiele zu bevorzugen (weniger Eingaberuckeln).",
    "Shows how hard your processor, graphics card and memory are working right now. CPU or GPU staying near 100% means the game is using everything it can; RAM climbing towards the total means memory is getting tight.":
        "Zeigt, wie stark Prozessor, Grafikkarte und Speicher gerade arbeiten. CPU oder GPU nahe 100% heißt, das Spiel nutzt alles; RAM nahe dem Maximum heißt, der Speicher wird knapp.",
    "Shows how long a signal takes to reach your game server. Ping is the round trip; jitter is how much it wobbles. Spikes here usually mean lag or packet loss.":
        "Zeigt, wie lange ein Signal zu deinem Spielserver braucht. Ping ist die Roundtrip-Zeit, Jitter die Schwankung. Ausschläge bedeuten meist Lag oder Paketverlust.",
    "Shows live ping, jitter and packet loss for your current target. The 20-packet stress test sends 20 quick pings to reveal loss spikes that a single ping misses. It is read-only.":
        "Zeigt live Ping, Jitter und Paketverlust für dein aktuelles Ziel. Der 20-Paket-Stresstest sendet 20 schnelle Pings und deckt Verlustspitzen auf, die ein einzelner Ping übersieht. Nur lesend.",
    "Shows the Windows power plans installed on this PC and which one is active. Switching plans changes CPU/GPU power behaviour immediately, so it is a gated action (locked in --preview).":
        "Zeigt die installierten Windows-Energiesparpläne und den aktiven. Wechseln ändert sofort das CPU-/GPU-Energieverhalten und ist daher gesperrt (in --preview).",
    "Shows the ping and jitter history for the current target. Hover the chart to inspect exact values at any point.":
        "Zeigt den Ping- und Jitter-Verlauf für das aktuelle Ziel. Fahre über das Diagramm, um genaue Werte an jedem Punkt zu sehen.",
    "Smart Memory & Shader Cache Purge": "Intelligente Speicher- & Shader-Cache-Bereinigung",
    "Smooth live curves for CPU, GPU and RAM with gradient fills, hover crosshair and Min/Avg/Max badges. GPU values are held between samples so the line stays continuous.":
        "Glatte Live-Kurven für CPU, GPU und RAM mit Verlaufsfüllung, Hover-Fadenkreuz und Min/Avg/Max-Badges. GPU-Werte werden zwischen Messungen gehalten, damit die Linie durchgehend bleibt.",
    "Startup manager": "Autostart-Manager",
    "Startup tab, tray icon, the Alt+G hotkey and autostart. Start with Windows writes a single HKCU Run entry, so it is locked in --preview. Config export/import is local file I/O.":
        "Start-Tab, Tray-Symbol, Alt+G-Hotkey und Autostart. „Mit Windows starten“ schreibt einen HKCU-Run-Eintrag und ist daher in --preview gesperrt. Konfig-Export/-Import ist lokale Datei-E/A.",
    "Stops Windows spending your resources in the background: telemetry and diagnostic services off, search indexing and background UWP apps off, plus tips, suggested apps and silent installs disabled.":
        "Windows verbraucht deine Ressourcen nicht mehr im Hintergrund: Telemetrie- und Diagnosedienste aus, Suchindizierung und Hintergrund-UWP-Apps aus, dazu Tipps, vorgeschlagene Apps und stille Installationen deaktiviert.",
    "Switches the whole interface between Russian, English, German, French, Spanish and Chinese instantly - no restart. Russian is the default.":
        "Schaltet die gesamte Oberfläche sofort zwischen Russisch, Englisch, Deutsch, Französisch, Spanisch und Chinesisch um – ohne Neustart. Russisch ist die Standardsprache.",
    "Switches to Ultimate/High performance (or Balanced for Chill) and disables USB selective suspend / PCIe ASPM power saving.":
        "Wechselt zu Ultimate/Höchstleistung (oder Ausgeglichen für Chill) und deaktiviert USB-Selective-Suspend / PCIe-ASPM-Stromsparen.",
    "System load chart": "Systemlastdiagramm",
    "TCPNoDelay=1, TcpAckFrequency=1, NetworkThrottlingIndex=0xFFFFFFFF, and NIC power-saving off for lower latency/jitter.":
        "TCPNoDelay=1, TcpAckFrequency=1, NetworkThrottlingIndex=0xFFFFFFFF und NIC-Stromsparen aus für niedrigere Latenz/Jitter.",
    "These low-latency network tweaks apply here instead of on the Boost tab. Restore Defaults on the Boost tab reverts them.":
        "Diese Netzwerk-Tweaks mit niedriger Latenz wirken hier statt im Boost-Tab. Standard wiederherstellen im Boost-Tab macht sie rückgängig.",
    "Timer Resolution & MMCSS Thread Priority": "Timer-Auflösung & MMCSS-Thread-Priorität",
    "Trims idle working sets, purges standby memory list, and clears known DirectX/NVIDIA/AMD shader caches.":
        "Kürzt Leerlauf-Working-Sets, leert die Standby-Speicherliste und bekannte DirectX/NVIDIA/AMD-Shader-Caches.",
    "Turns off GameDVR/AppCapture hooks (GameDVR_Enabled=0, AppCaptureEnabled=0) to avoid capture overhead.":
        "Deaktiviert GameDVR/AppCapture-Hooks (GameDVR_Enabled=0, AppCaptureEnabled=0), um Aufnahme-Overhead zu vermeiden.",
    "Turns off fullscreen optimizations and Multi-Plane Overlay (MPO) so exclusive-fullscreen games render without extra composition latency.":
        "Deaktiviert Vollbildoptimierungen und Multi-Plane Overlay (MPO), damit Exklusiv-Vollbildspiele ohne zusätzliche Kompositionslatenz rendern.",
    "Tweaks active since {time}": "Tweaks aktiv seit {time}",
    "Windows repair": "Windows-Reparatur",
    "{ok} applied, {fail} need attention": "{ok} angewendet, {fail} brauchen Aufmerksamkeit",
    "Read-only preview": "Nur-Lese-Vorschau",
    "{action} is locked while running in preview mode.":
        "{action} ist im Vorschaumodus gesperrt.",
    "CloudPulse was started with --preview for UI inspection, so no registry, power-plan, priority, memory, DNS or cleanup changes can happen.\n\nClose this window and run run.bat (without --preview) to use {action} for real.":
        "CloudPulse wurde mit --preview zur UI-Prüfung gestartet, daher sind keine Änderungen an Registry, Energiesparplan, Prioritäten, Speicher, DNS oder Bereinigung möglich.\n\nSchließe dieses Fenster und starte run.bat (ohne --preview), um {action} wirklich zu nutzen.",
    'CONFIGURATION BACKUP & SAFETY': 'KONFIGURATIONS-BACKUP & SICHERHEIT',
    'Configuration backup': 'Konfigurations-Backup',
    'Confirm before applying system tweaks': 'Vor Systemänderungen bestätigen',
    'Ask for confirmation before Apply Profile, DNS changes, cleanup and other system tweaks.': 'Vor Profil anwenden, DNS-Änderungen, Bereinigung und anderen System-Tweaks nachfragen.',
    'Your settings live in config.local.json - export a copy before big changes.': 'Deine Einstellungen liegen in config.local.json – exportiere vor großen Änderungen eine Kopie.',
    'Pure White & Black': 'Reines Weiß & Schwarz',
    'Amethyst Night': 'Amethyst-Nacht',
    'Obsidian Purple': 'Obsidian-Lila',
    'Pure Monochrome': 'Reines Monochrom',
    'Midnight Blue': 'Mitternachtsblau',
    'Crimson Dark': 'Karminrot dunkel',
    'Cyber Emerald': 'Cyber-Smaragd',
    'Purple': 'Lila',
    'Blue': 'Blau',
    'Cyan': 'Türkis',
    'Emerald': 'Smaragd',
    'Crimson': 'Karminrot',
    'Amber': 'Bernstein',
    'White': 'Weiß',
    'Neon Emerald': 'Neon-Smaragd',
    'Ice Cyan': 'Eis-Türkis',
    'Crimson Sunset': 'Karminroter Sonnenuntergang',
    'Cache cleaner, power plans, hardware specs and repair - scans are read-only.': 'Cache-Reiniger, Energiesparpläne, Hardware-Infos und Reparatur – Scans sind nur lesend.',
    'Include this target in the next clean': 'Dieses Ziel in die nächste Bereinigung aufnehmen',
    'Browser / WebView2 caches': 'Browser- / WebView2-Caches',
    'Windows Update & temp logs': 'Windows-Update- & Temp-Protokolle',
    'Balanced': 'Ausgeglichen',
    'High Performance': 'Höchstleistung',
    'Ultimate Performance': 'Ultimative Leistung',
    'HARDWARE & OS SPECS': 'HARDWARE- & OS-INFOS',
    'Hardware specs': 'Hardware-Infos',
    'Copy Specs': 'Specs kopieren',
    'Specs copied to clipboard.': 'Specs in die Zwischenablage kopiert.',
    'Active plan: {name}': 'Aktiver Plan: {name}',
    'Running {action}…': '{action} läuft…',
    'Flush DNS & Winsock Reset': 'DNS & Winsock zurücksetzen',
    'Clear DirectX/GPU Shader Cache': 'DirectX-/GPU-Shader-Cache leeren',
    'Reset Windows Audio Service': 'Windows-Audiodienst neu starten',
    'Motherboard': 'Mainboard',
    'Windows': 'Windows',
    'total reclaimable ≈ {mb} MB': 'gesamt freigebbar ≈ {mb} MB',
    'Russia & CIS': 'Russland & GUS',
    'Europe': 'Europa',
    'Asia': 'Asien',
    'Americas': 'Amerika',
    'NETWORK OPTIMIZER & ANTI-LAG': 'NETZWERK-OPTIMIERER & ANTI-LAG',
    'Network optimizer': 'Netzwerk-Optimierer',
    'Six low-latency optimizations - expand to choose.': 'Sechs Optimierungen für niedrige Latenz – zum Auswählen erweitern.',
    'Socket Buffer Tuning': 'Socket-Puffer-Tuning',
    'Raises the AFD send/receive socket buffers so bursts of game traffic are not dropped under load.': 'Vergrößert die AFD-Sende-/Empfangspuffer, damit Spiel-Traffic-Spitzen unter Last nicht verworfen werden.',
    'Network Optimizer & Anti-Lag': 'Netzwerk-Optimierer & Anti-Lag',
    'Six low-latency network optimizations: TCP NoDelay and fast ACKs, network throttling off, NIC power saving off, QoS DSCP priority for games and socket buffer tuning.': 'Sechs Netzwerk-Optimierungen für niedrige Latenz: TCP NoDelay und schnelle ACKs, Netzwerk-Drosselung aus, NIC-Stromsparen aus, QoS-DSCP-Priorität für Spiele und Socket-Puffer-Tuning.',
    'best': 'bester',
    'This power plan is not installed on this PC.': 'Dieser Energiesparplan ist auf diesem PC nicht installiert.',
    'User temp files (%TEMP%)': 'Temporäre Benutzerdateien (%TEMP%)',
    'DirectX shader cache': 'DirectX-Shader-Cache',
    'GPU driver caches': 'GPU-Treiber-Caches',
    'Recycle Bin': 'Papierkorb',
    "no reply": "keine Antwort",
    "not tested": "nicht getestet",
    "timeout": "Zeitüberschreitung",
    "idle": "Leerlauf",
    "host or IP (e.g. 1.1.1.1)": "Host oder IP (z. B. 1.1.1.1)",
    "port (optional, e.g. 443)": "Port (optional, z. B. 443)",
    "unstable": "instabil",
    "stable": "stabil",
    "live": "live",
    "cancelling…": "wird abgebrochen…",
    "No servers configured.": "Keine Server konfiguriert.",
    "No server replied (timeouts).": "Kein Server hat geantwortet (Timeouts).",
    "Benchmarking...": "Benchmark läuft...",
    "No DNS results.": "Keine DNS-Ergebnisse.",
    "Flushing DNS resolver + ARP cache…":
        "DNS-Resolver + ARP-Cache werden geleert…",
    "Enter a host or IP address.":
        "Gib einen Host oder eine IP-Adresse ein.",
    "Port must be a number.": "Der Port muss eine Zahl sein.",
    "Checking...": "Prüfe...",
    "scanning sizes…": "Größen werden gescannt…",
    "n/a": "n. v.",
    "cleanable": "bereinigbar",
    "empty": "leer",
    "no targets selected": "keine Ziele ausgewählt",
    "cleaning…": "wird bereinigt…",
    "clean failed": "Bereinigung fehlgeschlagen",
    "armed": "scharf",
    "timer cancelled": "Timer abgebrochen",
    "done": "fertig",
    "No power plans found.": "Keine Energiesparpläne gefunden.",
    "No plan selected.": "Kein Plan ausgewählt.",
    "Restarting Explorer…": "Explorer wird neu gestartet…",
    "Clearing Windows Update cache…":
        "Windows-Update-Cache wird geleert…",
    "End task": "Aufgabe beenden",
    "IP or hostname (e.g. 1.1.1.1)": "IP oder Hostname (z. B. 1.1.1.1)",
    "Revert every tweak CloudPulse has applied?":
        "Alle von CloudPulse angewendeten Tweaks rückgängig machen?",
}
FR: dict[str, str] = {}
ES: dict[str, str] = {}
ZH: dict[str, str] = {}

_FR_V15: dict[str, str] = {
    "Apply Selected": "Appliquer la sélection",
    "Applying network tweaks…": "Application des réglages réseau…",
    "Applying {name}…": "Application de {name}…",
    "Background Update & Telemetry Pause":
        "Pause des mises à jour et de la télémétrie",
    "Balanced Quiet Power & Thermal Profile":
        "Profil alimentation équilibrée et thermique",
    "CPU %": "CPU %",
    "CPU & Scheduler Max Performance":
        "CPU et ordonnanceur : performances maximales",
    "CPU, GPU, RAM and ping at a glance. CPU and RAM match Task Manager; GPU shows load and temperature; PING shows the round-trip time to your server. Everything here is read-only - nothing on your PC is changed.":
        "CPU, GPU, RAM et ping en un coup d'œil. CPU et RAM correspondent au Gestionnaire des tâches ; le GPU affiche la charge et la température ; PING indique le temps aller-retour vers votre serveur. Tout ici est en lecture seule - rien n'est modifié sur votre PC.",
    "Comprehensive FPS/latency profile: all four performance sections - scheduler, core parking, I/O priority, MMCSS/timer, Ultimate power + USB/PCIe, fullscreen/MPO, hardware GPU scheduling, Game DVR, visuals, telemetry services, indexing/UWP, tips off, RAM/shader cleanup and hibernation/SysMain off.":
        "Profil FPS/latence complet : les quatre sections de performance - ordonnanceur, stationnement des cœurs, priorité E/S, MMCSS/minuteur, alimentation Ultimate + USB/PCIe, plein écran/MPO, planification GPU matérielle, Game DVR, effets visuels, services de télémétrie, indexation/UWP, conseils désactivés, nettoyage RAM/shaders et hibernation/SysMain désactivés.",
    "Cuts desktop composition latency: fullscreen optimizations and MPO off, GPU scheduling on, Game Bar capture hooks off and lighter visual effects.":
        "Réduit la latence de composition du bureau : optimisations plein écran et MPO désactivées, planification GPU activée, hooks de capture Game Bar désactivés et effets visuels allégés.",
    "DWM / Fullscreen Presentation Latency":
        "Latence DWM / présentation plein écran",
    "Disk": "Disque",
    "Done - {n} step(s) completed": "Terminé - {n} étape(s) effectuée(s)",
    "Every release with its full date and what changed in it. Open a version to read the notes; the newest release is open by default.":
        "Chaque version avec sa date complète et les changements. Ouvrez une version pour lire les notes ; la plus récente est ouverte par défaut.",
    "Every running app with its CPU, memory, disk and network use. Sort by what is eating your PC or search for a name, then End Task or raise its priority. Windows idle noise is hidden and protected system processes are refused.":
        "Chaque application en cours avec son usage CPU, mémoire, disque et réseau. Triez par ce qui surcharge votre PC ou cherchez un nom, puis terminez la tâche ou augmentez sa priorité. Le bruit d'inactivité de Windows est masqué et les processus système protégés sont refusés.",
    "Frees RAM and reduces disk churn: trims idle working sets, clears standby memory and shader caches, disables hibernation and SysMain, and flushes the DNS cache.":
        "Libère la RAM et réduit l'activité disque : réduit les ensembles de travail inactifs, vide la mémoire standby et les caches de shaders, désactive l'hibernation et SysMain et vide le cache DNS.",
    "GPU & Frame Pacing Boost": "GPU et régularité des images",
    "Gentle Standby Memory Trim": "Nettoyage doux de la mémoire standby",
    "Gives games the MMCSS High scheduling category with a precise timer and keeps every CPU core awake, so frame pacing and input stay steady instead of waiting for a sleeping core.":
        "Donne aux jeux la catégorie MMCSS High avec un minuteur précis et garde tous les cœurs CPU éveillés, pour que la régularité des images et l'entrée restent stables au lieu d'attendre un cœur endormi.",
    "Input & USB/HID Polling Responsiveness":
        "Réactivité des entrées et du polling USB/HID",
    "Keeps the PC calm and cool: balanced power plan, softer animations and transparency, and no Game Bar capture overhead - less heat and fan noise for everyday work.":
        "Garde le PC calme et frais : alimentation équilibrée, animations et transparence adoucies, sans surcoût de capture Game Bar - moins de chaleur et de bruit pour le travail quotidien.",
    "Keeps your processor focused on the game: foreground priority, all cores awake, faster disk access for the active app, gaming thread priority with a precise timer, and the Ultimate/High power plan with USB/PCIe power saving off.":
        "Garde votre processeur concentré sur le jeu : priorité au premier plan, tous les cœurs éveillés, accès disque plus rapide pour l'application active, priorité des threads de jeu avec un minuteur précis, et le plan Ultimate/High performance avec l'économie d'énergie USB/PCIe désactivée.",
    "Leaves RAM/background apps untouched; focuses on input/USB polling responsiveness, MMCSS timer precision, unparked cores and clean fullscreen presentation.":
        "Laisse la RAM et les applications en arrière-plan intactes ; se concentre sur la réactivité des entrées/USB, la précision du minuteur MMCSS, les cœurs déstationnés et une présentation plein écran propre.",
    "Light-touch memory hygiene: trims idle standby memory, clears shader caches and flushes DNS - no services disabled and no power changes.":
        "Hygiène mémoire légère : réduit la mémoire standby inactive, vide les caches de shaders et le DNS - aucun service désactivé et aucun changement d'alimentation.",
    "Live CPU, GPU and RAM usage over the last minute. Hover the chart to read the exact value at any moment.":
        "Usage CPU, GPU et RAM en direct sur la dernière minute. Survolez le graphique pour lire la valeur exacte à tout moment.",
    "Low-latency network tweaks that used to live on the Boost tab: TCP NoDelay and fast ACKs, network throttling off, NIC power saving off, game QoS priority and Windows updates paused. They change Windows settings, so they are locked in --preview; Restore Defaults on the Boost tab reverts them.":
        "Réglages réseau à faible latence qui étaient sur l'onglet Boost : TCP NoDelay et ACK rapides, limitation réseau désactivée, économie d'énergie de la carte réseau désactivée, priorité QoS pour les jeux et mises à jour Windows en pause. Ils modifient les paramètres Windows, donc ils sont verrouillés en --preview ; Restaurer les valeurs par défaut sur l'onglet Boost les annule.",
    "Memory (MB)": "Mémoire (Mo)",
    "N/A - no GPU counter": "N/D - pas de compteur GPU",
    "NETWORK & PING TWEAKS": "RÉGLAGES RÉSEAU ET PING",
    "Network & ping tweaks": "Réglages réseau et ping",
    "PID": "PID",
    "Ping and jitter to your target over the last minute. Lower is better; a flat line means a stable connection.":
        "Ping et gigue vers votre cible sur la dernière minute. Plus bas c'est mieux ; une ligne plate signifie une connexion stable.",
    "Prioritises your input path: the foreground app gets scheduling priority and the high-performance power plan, with USB selective suspend and PCIe power saving off so mice, keyboards and controllers are polled without delays.":
        "Priorise votre chaîne d'entrée : l'application au premier plan obtient la priorité d'ordonnancement et le plan haute performance, avec la suspension sélective USB et l'économie d'énergie PCIe désactivées pour que souris, claviers et manettes soient interrogés sans délai.",
    "Process": "Processus",
    "Profile selected": "Profil sélectionné",
    "Quiets Windows in the background: telemetry and diagnostic services off, and tips, suggested apps and silent installs disabled so updates do not steal your bandwidth.":
        "Calme Windows en arrière-plan : services de télémétrie et de diagnostic désactivés, conseils, applications suggérées et installations silencieuses désactivés pour que les mises à jour ne volent pas votre bande passante.",
    "Read-only preview mode — every system tweak is locked":
        "Mode aperçu en lecture seule - chaque réglage système est verrouillé",
    "Removes layers between the game and the graphics card: fullscreen optimizations and MPO off, hardware GPU scheduling on, Game Bar capture hooks off and lighter transparency effects.":
        "Supprime des couches entre le jeu et la carte graphique : optimisations plein écran et MPO désactivées, planification GPU matérielle activée, hooks de capture Game Bar désactivés et transparence allégée.",
    "Select at least one tweak to apply.":
        "Sélectionnez au moins un réglage à appliquer.",
    "Selected: {name} (PID {pid})": "Sélectionné : {name} (PID {pid})",
    "Shows how hard your processor, graphics card and memory are working right now. CPU or GPU staying near 100% means the game is using everything it can; RAM climbing towards the total means memory is getting tight.":
        "Montre à quel point votre processeur, votre carte graphique et votre mémoire travaillent en ce moment. Un CPU ou GPU proche de 100 % signifie que le jeu utilise tout ce qu'il peut ; une RAM qui monte vers le total signifie que la mémoire se remplit.",
    "Shows how long a signal takes to reach your game server. Ping is the round trip; jitter is how much it wobbles. Spikes here usually mean lag or packet loss.":
        "Montre combien de temps un signal met pour atteindre votre serveur de jeu. Le ping est l'aller-retour ; la gigue est sa variation. Les pics signifient généralement du lag ou des pertes de paquets.",
    "Smart Memory & Shader Cache Purge":
        "Purge intelligente mémoire et cache de shaders",
    "Stops Windows spending your resources in the background: telemetry and diagnostic services off, search indexing and background UWP apps off, plus tips, suggested apps and silent installs disabled.":
        "Empêche Windows de dépenser vos ressources en arrière-plan : services de télémétrie et de diagnostic désactivés, indexation de recherche et applications UWP en arrière-plan désactivées, plus conseils, applications suggérées et installations silencieuses désactivés.",
    "Switches the whole interface between Russian, English, German, French, Spanish and Chinese instantly - no restart. Russian is the default.":
        "Bascule toute l'interface entre russe, anglais, allemand, français, espagnol et chinois instantanément - sans redémarrage. Le russe est la langue par défaut.",
    "These low-latency network tweaks apply here instead of on the Boost tab. Restore Defaults on the Boost tab reverts them.":
        "Ces réglages réseau à faible latence s'appliquent ici au lieu de l'onglet Boost. Restaurer les valeurs par défaut sur l'onglet Boost les annule.",
    "Timer Resolution & MMCSS Thread Priority":
        "Résolution du minuteur et priorité des threads MMCSS",
    "Tweaks active since {time}": "Réglages actifs depuis {time}",
    "{ok} applied, {fail} need attention":
        "{ok} appliqués, {fail} à vérifier",
    "Read-only preview": "Aperçu en lecture seule",
    "{action} is locked while running in preview mode.":
        "{action} est verrouillé en mode aperçu.",
    "CloudPulse was started with --preview for UI inspection, so no registry, power-plan, priority, memory, DNS or cleanup changes can happen.\n\nClose this window and run run.bat (without --preview) to use {action} for real.":
        "CloudPulse a été démarré avec --preview pour inspecter l'interface : aucune modification du registre, du plan d'alimentation, des priorités, de la mémoire, du DNS ou du nettoyage ne peut avoir lieu.\n\nFermez cette fenêtre et lancez run.bat (sans --preview) pour utiliser {action} pour de vrai.",
    "no reply": "pas de réponse",
    "not tested": "non testé",
    "timeout": "délai dépassé",
    "idle": "inactif",
    "host or IP (e.g. 1.1.1.1)": "hôte ou IP (ex. 1.1.1.1)",
    "port (optional, e.g. 443)": "port (facultatif, ex. 443)",
    "unstable": "instable",
    "stable": "stable",
    "live": "en direct",
    "cancelling…": "annulation…",
    "No servers configured.": "Aucun serveur configuré.",
    "No server replied (timeouts).":
        "Aucun serveur n'a répondu (délais dépassés).",
    "Benchmarking...": "Test en cours...",
    "No DNS results.": "Aucun résultat DNS.",
    "Flushing DNS resolver + ARP cache…":
        "Vidage du résolveur DNS et du cache ARP…",
    "Enter a host or IP address.": "Saisissez un hôte ou une adresse IP.",
    "Port must be a number.": "Le port doit être un nombre.",
    "Checking...": "Vérification...",
    "scanning sizes…": "analyse des tailles…",
    "n/a": "n/d",
    "cleanable": "nettoyable",
    "empty": "vide",
    "no targets selected": "aucune cible sélectionnée",
    "cleaning…": "nettoyage…",
    "clean failed": "échec du nettoyage",
    "armed": "armé",
    "timer cancelled": "minuteur annulé",
    "done": "terminé",
    "No power plans found.": "Aucun plan d'alimentation trouvé.",
    "No plan selected.": "Aucun plan sélectionné.",
    "Restarting Explorer…": "Redémarrage de l'Explorateur…",
    "Clearing Windows Update cache…": "Vidage du cache Windows Update…",
    "End task": "Terminer la tâche",
    "IP or hostname (e.g. 1.1.1.1)": "IP ou nom d'hôte (ex. 1.1.1.1)",
    "Revert every tweak CloudPulse has applied?":
        "Annuler tous les réglages appliqués par CloudPulse ?",
    'CONFIGURATION BACKUP & SAFETY': 'SAUVEGARDE DE CONFIGURATION ET SÉCURITÉ',
    'Configuration backup': 'Sauvegarde de configuration',
    'Confirm before applying system tweaks': "Confirmer avant d'appliquer des réglages système",
    'Ask for confirmation before Apply Profile, DNS changes, cleanup and other system tweaks.': 'Demander confirmation avant Appliquer le profil, les changements DNS, le nettoyage et les autres réglages système.',
    'Your settings live in config.local.json - export a copy before big changes.': 'Vos réglages vivent dans config.local.json - exportez une copie avant de gros changements.',
    'Pure White & Black': 'Blanc pur et noir',
    'Amethyst Night': 'Nuit améthyste',
    'Obsidian Purple': 'Violet obsidienne',
    'Pure Monochrome': 'Monochrome pur',
    'Midnight Blue': 'Bleu minuit',
    'Crimson Dark': 'Cramoisi sombre',
    'Cyber Emerald': 'Émeraude cyber',
    'Purple': 'Violet',
    'Blue': 'Bleu',
    'Cyan': 'Cyan',
    'Emerald': 'Émeraude',
    'Crimson': 'Cramoisi',
    'Amber': 'Ambre',
    'White': 'Blanc',
    'Neon Emerald': 'Émeraude néon',
    'Ice Cyan': 'Cyan glacé',
    'Crimson Sunset': 'Coucher de soleil cramoisi',
    'Cache cleaner, power plans, hardware specs and repair - scans are read-only.': "Nettoyeur de cache, plans d'alimentation, infos matérielles et réparation - les analyses sont en lecture seule.",
    'Include this target in the next clean': 'Inclure cette cible dans le prochain nettoyage',
    'Browser / WebView2 caches': 'Caches navigateur / WebView2',
    'Windows Update & temp logs': 'Journaux Windows Update et fichiers temporaires',
    'Balanced': 'Équilibré',
    'High Performance': 'Hautes performances',
    'Ultimate Performance': 'Performances ultimes',
    'HARDWARE & OS SPECS': 'MATÉRIEL ET SYSTÈME',
    'Hardware specs': 'Infos matérielles',
    'Copy Specs': 'Copier les specs',
    'Specs copied to clipboard.': 'Specs copiées dans le presse-papiers.',
    'Active plan: {name}': 'Plan actif : {name}',
    'Running {action}…': '{action} en cours…',
    'Flush DNS & Winsock Reset': 'Réinitialiser DNS et Winsock',
    'Clear DirectX/GPU Shader Cache': 'Vider le cache de shaders DirectX/GPU',
    'Reset Windows Audio Service': 'Redémarrer le service audio Windows',
    'Motherboard': 'Carte mère',
    'Windows': 'Windows',
    'total reclaimable ≈ {mb} MB': 'total récupérable ≈ {mb} Mo',
    'Russia & CIS': 'Russie et CEI',
    'Europe': 'Europe',
    'Asia': 'Asie',
    'Americas': 'Amériques',
    'NETWORK OPTIMIZER & ANTI-LAG': 'OPTIMISEUR RÉSEAU ET ANTI-LAG',
    'Network optimizer': 'Optimiseur réseau',
    'Six low-latency optimizations - expand to choose.': 'Six optimisations à faible latence - dépliez pour choisir.',
    'Socket Buffer Tuning': 'Réglage des tampons de socket',
    'Raises the AFD send/receive socket buffers so bursts of game traffic are not dropped under load.': "Augmente les tampons d'envoi/réception AFD pour que les pics de trafic de jeu ne soient pas perdus sous charge.",
    'Network Optimizer & Anti-Lag': 'Optimiseur réseau et anti-lag',
    'Six low-latency network optimizations: TCP NoDelay and fast ACKs, network throttling off, NIC power saving off, QoS DSCP priority for games and socket buffer tuning.': "Six optimisations réseau à faible latence : TCP NoDelay et ACKs rapides, limitation réseau désactivée, économie d'énergie de la carte réseau désactivée, priorité QoS DSCP pour les jeux et réglage des tampons de socket.",
    'best': 'meilleur',
    'This power plan is not installed on this PC.': "Ce plan d'alimentation n'est pas installé sur ce PC.",
    'User temp files (%TEMP%)': 'Fichiers temporaires utilisateur (%TEMP%)',
    'DirectX shader cache': 'Cache de shaders DirectX',
    'GPU driver caches': 'Caches de pilotes GPU',
    'Recycle Bin': 'Corbeille',
}

_ES_V15: dict[str, str] = {
    "Apply Selected": "Aplicar selección",
    "Applying network tweaks…": "Aplicando ajustes de red…",
    "Applying {name}…": "Aplicando {name}…",
    "Background Update & Telemetry Pause":
        "Pausa de actualizaciones y telemetría",
    "Balanced Quiet Power & Thermal Profile":
        "Perfil de energía silenciosa y térmica equilibrada",
    "CPU %": "CPU %",
    "CPU & Scheduler Max Performance":
        "CPU y planificador: rendimiento máximo",
    "CPU, GPU, RAM and ping at a glance. CPU and RAM match Task Manager; GPU shows load and temperature; PING shows the round-trip time to your server. Everything here is read-only - nothing on your PC is changed.":
        "CPU, GPU, RAM y ping de un vistazo. CPU y RAM coinciden con el Administrador de tareas; la GPU muestra carga y temperatura; PING muestra el tiempo de ida y vuelta a tu servidor. Todo aquí es de solo lectura: no se cambia nada en tu PC.",
    "Comprehensive FPS/latency profile: all four performance sections - scheduler, core parking, I/O priority, MMCSS/timer, Ultimate power + USB/PCIe, fullscreen/MPO, hardware GPU scheduling, Game DVR, visuals, telemetry services, indexing/UWP, tips off, RAM/shader cleanup and hibernation/SysMain off.":
        "Perfil completo de FPS/latencia: las cuatro secciones de rendimiento: planificador, aparcamiento de núcleos, prioridad de E/S, MMCSS/temporizador, energía Ultimate + USB/PCIe, pantalla completa/MPO, planificación de GPU por hardware, Game DVR, efectos visuales, servicios de telemetría, indexación/UWP, consejos desactivados, limpieza de RAM/shaders e hibernación/SysMain desactivados.",
    "Cuts desktop composition latency: fullscreen optimizations and MPO off, GPU scheduling on, Game Bar capture hooks off and lighter visual effects.":
        "Reduce la latencia de composición del escritorio: optimizaciones de pantalla completa y MPO desactivadas, planificación de GPU activada, hooks de captura de Game Bar desactivados y efectos visuales más ligeros.",
    "DWM / Fullscreen Presentation Latency":
        "Latencia de DWM / presentación a pantalla completa",
    "Disk": "Disco",
    "Done - {n} step(s) completed":
        "Hecho: {n} paso(s) completado(s)",
    "Every release with its full date and what changed in it. Open a version to read the notes; the newest release is open by default.":
        "Cada versión con su fecha completa y lo que cambió. Abre una versión para leer las notas; la más reciente está abierta por defecto.",
    "Every running app with its CPU, memory, disk and network use. Sort by what is eating your PC or search for a name, then End Task or raise its priority. Windows idle noise is hidden and protected system processes are refused.":
        "Cada aplicación en ejecución con su uso de CPU, memoria, disco y red. Ordena por lo que consume tu PC o busca por nombre, luego finaliza la tarea o sube su prioridad. El ruido inactivo de Windows se oculta y los procesos del sistema protegidos se rechazan.",
    "Frees RAM and reduces disk churn: trims idle working sets, clears standby memory and shader caches, disables hibernation and SysMain, and flushes the DNS cache.":
        "Libera RAM y reduce la actividad de disco: recorta conjuntos de trabajo inactivos, limpia la memoria standby y las cachés de shaders, desactiva la hibernación y SysMain, y vacía la caché DNS.",
    "GPU & Frame Pacing Boost": "GPU y estabilidad de fotogramas",
    "Gentle Standby Memory Trim": "Limpieza suave de memoria standby",
    "Gives games the MMCSS High scheduling category with a precise timer and keeps every CPU core awake, so frame pacing and input stay steady instead of waiting for a sleeping core.":
        "Da a los juegos la categoría MMCSS High con un temporizador preciso y mantiene todos los núcleos de CPU despiertos, para que el ritmo de fotogramas y la entrada sean estables en lugar de esperar a un núcleo dormido.",
    "Input & USB/HID Polling Responsiveness":
        "Respuesta de entrada y sondeo USB/HID",
    "Keeps the PC calm and cool: balanced power plan, softer animations and transparency, and no Game Bar capture overhead - less heat and fan noise for everyday work.":
        "Mantiene el PC tranquilo y fresco: plan de energía equilibrado, animaciones y transparencia más suaves, y sin coste de captura de Game Bar: menos calor y ruido para el trabajo diario.",
    "Keeps your processor focused on the game: foreground priority, all cores awake, faster disk access for the active app, gaming thread priority with a precise timer, and the Ultimate/High power plan with USB/PCIe power saving off.":
        "Mantiene tu procesador centrado en el juego: prioridad en primer plano, todos los núcleos despiertos, acceso a disco más rápido para la app activa, prioridad de hilos de juego con temporizador preciso y el plan Ultimate/Alto rendimiento con el ahorro de energía USB/PCIe desactivado.",
    "Leaves RAM/background apps untouched; focuses on input/USB polling responsiveness, MMCSS timer precision, unparked cores and clean fullscreen presentation.":
        "No toca la RAM ni las apps en segundo plano; se centra en la respuesta de entrada/USB, la precisión del temporizador MMCSS, los núcleos sin aparcar y una presentación a pantalla completa limpia.",
    "Light-touch memory hygiene: trims idle standby memory, clears shader caches and flushes DNS - no services disabled and no power changes.":
        "Higiene de memoria ligera: recorta la memoria standby inactiva, limpia cachés de shaders y DNS: sin desactivar servicios ni cambiar la energía.",
    "Live CPU, GPU and RAM usage over the last minute. Hover the chart to read the exact value at any moment.":
        "Uso de CPU, GPU y RAM en vivo durante el último minuto. Pasa el cursor por el gráfico para leer el valor exacto en cualquier momento.",
    "Low-latency network tweaks that used to live on the Boost tab: TCP NoDelay and fast ACKs, network throttling off, NIC power saving off, game QoS priority and Windows updates paused. They change Windows settings, so they are locked in --preview; Restore Defaults on the Boost tab reverts them.":
        "Ajustes de red de baja latencia que antes estaban en la pestaña Boost: TCP NoDelay y ACK rápidos, limitación de red desactivada, ahorro de energía de la tarjeta de red desactivado, prioridad QoS para juegos y actualizaciones de Windows en pausa. Cambian ajustes de Windows, así que están bloqueados en --preview; Restaurar valores predeterminados en la pestaña Boost los revierte.",
    "Memory (MB)": "Memoria (MB)",
    "N/A - no GPU counter": "N/D: sin contador de GPU",
    "NETWORK & PING TWEAKS": "AJUSTES DE RED Y PING",
    "Network & ping tweaks": "Ajustes de red y ping",
    "PID": "PID",
    "Ping and jitter to your target over the last minute. Lower is better; a flat line means a stable connection.":
        "Ping y jitter hacia tu objetivo durante el último minuto. Más bajo es mejor; una línea plana significa conexión estable.",
    "Prioritises your input path: the foreground app gets scheduling priority and the high-performance power plan, with USB selective suspend and PCIe power saving off so mice, keyboards and controllers are polled without delays.":
        "Prioriza tu ruta de entrada: la app en primer plano recibe prioridad de planificación y el plan de alto rendimiento, con la suspensión selectiva USB y el ahorro de energía PCIe desactivados para que ratón, teclado y mandos se sondeen sin retrasos.",
    "Process": "Proceso",
    "Profile selected": "Perfil seleccionado",
    "Quiets Windows in the background: telemetry and diagnostic services off, and tips, suggested apps and silent installs disabled so updates do not steal your bandwidth.":
        "Silencia Windows en segundo plano: servicios de telemetría y diagnóstico desactivados, y consejos, apps sugeridas e instalaciones silenciosas desactivados para que las actualizaciones no roben tu ancho de banda.",
    "Read-only preview mode — every system tweak is locked":
        "Modo de vista previa de solo lectura: cada ajuste del sistema está bloqueado",
    "Removes layers between the game and the graphics card: fullscreen optimizations and MPO off, hardware GPU scheduling on, Game Bar capture hooks off and lighter transparency effects.":
        "Elimina capas entre el juego y la tarjeta gráfica: optimizaciones de pantalla completa y MPO desactivadas, planificación de GPU por hardware activada, hooks de captura de Game Bar desactivados y transparencia más ligera.",
    "Select at least one tweak to apply.":
        "Selecciona al menos un ajuste para aplicar.",
    "Selected: {name} (PID {pid})": "Seleccionado: {name} (PID {pid})",
    "Shows how hard your processor, graphics card and memory are working right now. CPU or GPU staying near 100% means the game is using everything it can; RAM climbing towards the total means memory is getting tight.":
        "Muestra cuánto están trabajando ahora tu procesador, tarjeta gráfica y memoria. Un CPU o GPU cerca del 100 % significa que el juego usa todo lo posible; una RAM que sube hacia el total significa que la memoria se está llenando.",
    "Shows how long a signal takes to reach your game server. Ping is the round trip; jitter is how much it wobbles. Spikes here usually mean lag or packet loss.":
        "Muestra cuánto tarda una señal en llegar a tu servidor de juego. El ping es el viaje de ida y vuelta; el jitter es cuánto varía. Los picos suelen significar lag o pérdida de paquetes.",
    "Smart Memory & Shader Cache Purge":
        "Purga inteligente de memoria y caché de shaders",
    "Stops Windows spending your resources in the background: telemetry and diagnostic services off, search indexing and background UWP apps off, plus tips, suggested apps and silent installs disabled.":
        "Evita que Windows gaste tus recursos en segundo plano: servicios de telemetría y diagnóstico desactivados, indexación de búsqueda y apps UWP en segundo plano desactivadas, además de consejos, apps sugeridas e instalaciones silenciosas.",
    "Switches the whole interface between Russian, English, German, French, Spanish and Chinese instantly - no restart. Russian is the default.":
        "Cambia toda la interfaz entre ruso, inglés, alemán, francés, español y chino al instante, sin reiniciar. El ruso es el idioma predeterminado.",
    "These low-latency network tweaks apply here instead of on the Boost tab. Restore Defaults on the Boost tab reverts them.":
        "Estos ajustes de red de baja latencia se aplican aquí en vez de en la pestaña Boost. Restaurar valores predeterminados en la pestaña Boost los revierte.",
    "Timer Resolution & MMCSS Thread Priority":
        "Resolución del temporizador y prioridad de hilos MMCSS",
    "Tweaks active since {time}": "Ajustes activos desde {time}",
    "{ok} applied, {fail} need attention":
        "{ok} aplicados, {fail} requieren atención",
    "Read-only preview": "Vista previa de solo lectura",
    "{action} is locked while running in preview mode.":
        "{action} está bloqueado en modo de vista previa.",
    "CloudPulse was started with --preview for UI inspection, so no registry, power-plan, priority, memory, DNS or cleanup changes can happen.\n\nClose this window and run run.bat (without --preview) to use {action} for real.":
        "CloudPulse se inició con --preview para inspeccionar la interfaz, así que no puede haber cambios en el registro, plan de energía, prioridades, memoria, DNS ni limpieza.\n\nCierra esta ventana y ejecuta run.bat (sin --preview) para usar {action} de verdad.",
    "no reply": "sin respuesta",
    "not tested": "sin probar",
    "timeout": "tiempo agotado",
    "idle": "inactivo",
    "host or IP (e.g. 1.1.1.1)": "host o IP (p. ej. 1.1.1.1)",
    "port (optional, e.g. 443)": "puerto (opcional, p. ej. 443)",
    "unstable": "inestable",
    "stable": "estable",
    "live": "en vivo",
    "cancelling…": "cancelando…",
    "No servers configured.": "No hay servidores configurados.",
    "No server replied (timeouts).":
        "Ningún servidor respondió (tiempos agotados).",
    "Benchmarking...": "Probando...",
    "No DNS results.": "Sin resultados de DNS.",
    "Flushing DNS resolver + ARP cache…":
        "Vaciando el resolutor DNS y la caché ARP…",
    "Enter a host or IP address.": "Introduce un host o una dirección IP.",
    "Port must be a number.": "El puerto debe ser un número.",
    "Checking...": "Comprobando...",
    "scanning sizes…": "escaneando tamaños…",
    "n/a": "n/d",
    "cleanable": "limpiable",
    "empty": "vacío",
    "no targets selected": "no hay objetivos seleccionados",
    "cleaning…": "limpiando…",
    "clean failed": "falló la limpieza",
    "armed": "armado",
    "timer cancelled": "temporizador cancelado",
    "done": "hecho",
    "No power plans found.": "No se encontraron planes de energía.",
    "No plan selected.": "Ningún plan seleccionado.",
    "Restarting Explorer…": "Reiniciando el Explorador…",
    "Clearing Windows Update cache…":
        "Vaciando la caché de Windows Update…",
    "End task": "Finalizar tarea",
    "IP or hostname (e.g. 1.1.1.1)":
        "IP o nombre de host (p. ej. 1.1.1.1)",
    "Revert every tweak CloudPulse has applied?":
        "¿Revertir todos los ajustes aplicados por CloudPulse?",
    'CONFIGURATION BACKUP & SAFETY': 'COPIA DE CONFIGURACIÓN Y SEGURIDAD',
    'Configuration backup': 'Copia de configuración',
    'Confirm before applying system tweaks': 'Confirmar antes de aplicar ajustes del sistema',
    'Ask for confirmation before Apply Profile, DNS changes, cleanup and other system tweaks.': 'Pedir confirmación antes de Aplicar perfil, cambios de DNS, limpieza y otros ajustes del sistema.',
    'Your settings live in config.local.json - export a copy before big changes.': 'Tu configuración vive en config.local.json: exporta una copia antes de grandes cambios.',
    'Pure White & Black': 'Blanco puro y negro',
    'Amethyst Night': 'Noche amatista',
    'Obsidian Purple': 'Púrpura obsidiana',
    'Pure Monochrome': 'Monocromo puro',
    'Midnight Blue': 'Azul medianoche',
    'Crimson Dark': 'Carmesí oscuro',
    'Cyber Emerald': 'Esmeralda ciber',
    'Purple': 'Morado',
    'Blue': 'Azul',
    'Cyan': 'Cian',
    'Emerald': 'Esmeralda',
    'Crimson': 'Carmesí',
    'Amber': 'Ámbar',
    'White': 'Blanco',
    'Neon Emerald': 'Esmeralda neón',
    'Ice Cyan': 'Cian gélido',
    'Crimson Sunset': 'Atardecer carmesí',
    'Cache cleaner, power plans, hardware specs and repair - scans are read-only.': 'Limpiador de caché, planes de energía, datos del hardware y reparación: los escaneos son de solo lectura.',
    'Include this target in the next clean': 'Incluir este objetivo en la próxima limpieza',
    'Browser / WebView2 caches': 'Cachés de navegador / WebView2',
    'Windows Update & temp logs': 'Registros de Windows Update y temporales',
    'Balanced': 'Equilibrado',
    'High Performance': 'Alto rendimiento',
    'Ultimate Performance': 'Rendimiento máximo',
    'HARDWARE & OS SPECS': 'HARDWARE Y SISTEMA',
    'Hardware specs': 'Datos del hardware',
    'Copy Specs': 'Copiar specs',
    'Specs copied to clipboard.': 'Specs copiadas al portapapeles.',
    'Active plan: {name}': 'Plan activo: {name}',
    'Running {action}…': 'Ejecutando {action}…',
    'Flush DNS & Winsock Reset': 'Restablecer DNS y Winsock',
    'Clear DirectX/GPU Shader Cache': 'Borrar caché de shaders DirectX/GPU',
    'Reset Windows Audio Service': 'Reiniciar el servicio de audio de Windows',
    'Motherboard': 'Placa base',
    'Windows': 'Windows',
    'total reclaimable ≈ {mb} MB': 'total recuperable ≈ {mb} MB',
    'Russia & CIS': 'Rusia y CEI',
    'Europe': 'Europa',
    'Asia': 'Asia',
    'Americas': 'América',
    'NETWORK OPTIMIZER & ANTI-LAG': 'OPTIMIZADOR DE RED Y ANTI-LAG',
    'Network optimizer': 'Optimizador de red',
    'Six low-latency optimizations - expand to choose.': 'Seis optimizaciones de baja latencia: expande para elegir.',
    'Socket Buffer Tuning': 'Ajuste de búferes de socket',
    'Raises the AFD send/receive socket buffers so bursts of game traffic are not dropped under load.': 'Aumenta los búferes de envío/recepción AFD para que las ráfagas de tráfico del juego no se pierdan bajo carga.',
    'Network Optimizer & Anti-Lag': 'Optimizador de red y anti-lag',
    'Six low-latency network optimizations: TCP NoDelay and fast ACKs, network throttling off, NIC power saving off, QoS DSCP priority for games and socket buffer tuning.': 'Seis optimizaciones de red de baja latencia: TCP NoDelay y ACK rápidos, limitación de red desactivada, ahorro de energía de la tarjeta de red desactivado, prioridad QoS DSCP para juegos y ajuste de búferes de socket.',
    'best': 'mejor',
    'This power plan is not installed on this PC.': 'Este plan de energía no está instalado en este PC.',
    'User temp files (%TEMP%)': 'Archivos temporales de usuario (%TEMP%)',
    'DirectX shader cache': 'Caché de shaders DirectX',
    'GPU driver caches': 'Cachés de controladores GPU',
    'Recycle Bin': 'Papelera de reciclaje',
}

FR = {**_FR_BASE, **_FR_V15}
ES = {**_ES_BASE, **_ES_V15}

ZH: dict[str, str] = {
    "1-CLICK GAMING NETWORK BOOST": "一键游戏网络加速",
    "1-CLICK NETWORK STACK REPAIR": "一键修复网络堆栈",
    "20-Packet Loss Stress Test": "20 包丢包压力测试",
    "A complete low-latency network stack: TCP NoDelay and fast ACKs on every adapter, network throttling disabled, NIC power-saving off, DSCP 46 (EF) priority for your games and Windows auto-updates paused until Restore Defaults.":
        "完整的低延迟网络栈：所有网卡启用 TCP NoDelay 和快速 ACK，关闭网络节流和网卡节能，为游戏流量设置 DSCP 46 (EF) 优先级，并暂停 Windows 自动更新直到恢复默认设置。",
    "ABOUT": "关于",
    "APPEARANCE": "外观",
    "Accent color": "强调色",
    "Accurate live metrics (Task Manager style) - read-only. Nothing on your PC is changed.":
        "准确的实时指标（与任务管理器一致）——只读。不会更改你电脑上的任何内容。",
    "Action failed": "操作失败",
    "Active Network": "网络活跃",
    "Active connections": "活动连接",
    "Adds a single HKCU Run entry (gated in --preview).":
        "添加一条 HKCU Run 启动项（在 --preview 下被锁定）。",
    "Administrator": "管理员",
    "Administrator mode - every tweak is available.":
        "管理员模式——所有优化均可用。",
    "All": "全部",
    "All systems ready. Tweaks apply only when you press Apply Profile.":
        "一切就绪。只有按下「应用配置」时才会应用优化。",
    "Appearance": "外观",
    "Appearance, monitoring, behavior and config. Everything is saved locally to config.local.json.":
        "外观、监控、行为与配置。所有内容都保存在本地 config.local.json。",
    "Applied ✓": "已应用 ✓",
    "Applies the full anti-lag network stack in one click: TCP NoDelay and fast ACKs on every adapter, network throttling disabled, NIC power saving off and DSCP 46 (EF) priority for your games. Every change is recorded - Restore Defaults on the Boost tab puts it all back. Locked in --preview.":
        "一键应用完整的抗延迟网络栈：所有网卡启用 TCP NoDelay 和快速 ACK，关闭网络节流和网卡节能，为游戏设置 DSCP 46 (EF) 优先级。每项更改都会被记录——Boost 页的「恢复默认」可全部还原。在 --preview 下锁定。",
    "Apply": "应用",
    "Apply Fastest DNS": "应用最快的 DNS",
    "Apply Gaming Network Boost": "应用游戏网络加速",
    "Apply Profile": "应用配置",
    "Apply the active profile's enabled tweaks": "应用当前配置中已启用的优化",
    "Arc gauges": "弧形仪表",
    "Arming the countdown is a real system action (blocked in --preview). The countdown itself is read-only and ticks locally; Sleep uses SetSuspendState — no power-plan or hibernation changes.":
        "启动倒计时是真实的系统操作（在 --preview 下被阻止）。倒计时本身只读并在本地计时；睡眠使用 SetSuspendState，不改变电源计划或休眠设置。",
    "Arms a Windows shutdown/restart/sleep after a delay you choose. Nothing happens until the timer fires and you can cancel it at any time. Arming is a real system action, so it is locked in --preview.":
        "在你选择的延迟后执行 Windows 关机、重启或睡眠。计时器触发前不会发生任何事，且可随时取消。启动计时是真实系统操作，因此在 --preview 下锁定。",
    "BEHAVIOR & CONFIG": "行为与配置",
    "Balanced & quiet": "均衡且安静",
    "Balanced power plan, calmer visuals, no Game DVR hooks and a DNS refresh - minimal intervention.":
        "均衡电源计划、更平静的视觉效果、无 Game DVR 钩子并刷新 DNS——最小干预。",
    "Behavior": "行为",
    "Benchmark resolvers (read-only). Apply/flush actions are gated in --preview.":
        "测试解析器（只读）。应用/刷新操作在 --preview 下被锁定。",
    "Boost": "加速",
    "CACHE CLEANER": "缓存清理",
    "CONNECTION STABILITY & PACKET LOSS ANALYZER": "连接稳定性与丢包分析",
    "CPU": "CPU",
    "CPU & Scheduler": "CPU 与调度器",
    "CPU and RAM match Windows Task Manager (% Processor Utility and total-minus-available). GPU uses nvidia-smi with a Windows GPU Engine counter fallback. PING shows latency, jitter and loss. Everything here is read-only.":
        "CPU 和内存与任务管理器一致（% Processor Utility 和总量减可用量）。GPU 使用 nvidia-smi，并以 Windows GPU Engine 计数器作为后备。PING 显示延迟、抖动和丢包。此处全部为只读。",
    "CPU/RAM per-process from psutil counters; disk from byte deltas; network from active sockets. End Task / High Priority are locked in --preview and refuse protected system processes.":
        "每个进程的 CPU/内存来自 psutil 计数器；磁盘来自字节差值；网络来自活动套接字。结束任务/高优先级在 --preview 下锁定，并拒绝受保护的系统进程。",
    "CUSTOM SERVER LATENCY CHECK (IP:PORT)": "自定义服务器延迟检测 (IP:端口)",
    "Cache cleaner": "缓存清理",
    "Cache cleaner, startup manager and the power countdown — scans are read-only.":
        "缓存清理、启动项管理和电源倒计时——扫描为只读。",
    "Cancel": "取消",
    "Cancel timer": "取消计时器",
    "Card glow / border intensity": "卡片光晕 / 边框强度",
    "Check": "检测",
    "Check for Updates": "检查更新",
    "Chill / Quiet Mode": "静音 / 安静模式",
    "Choose a palette, an accent colour, window opacity and whether cards glow. All of it is purely visual and changes instantly.":
        "选择配色、强调色、窗口不透明度和卡片是否发光。全部只是视觉效果并立即生效。",
    "Clean Selected": "清理所选",
    "Clear Windows Update Cache": "清除 Windows 更新缓存",
    "Click anywhere outside to close": "点击外部任意位置关闭",
    "CloudPulse": "CloudPulse",
    "Collecting originals, then running the steps.":
        "正在收集原始值，然后执行步骤。",
    "Compact upload/download throughput graph. Choose Mbps or MB/s in Settings. It is measured from Windows network counters.":
        "紧凑的上传/下载流量图。在设置中选择 Mbps 或 MB/s。数据来自 Windows 网络计数器。",
    "Comprehensive FPS/latency profile: scheduler, services, indexing/UWP, Game DVR, visuals, Ultimate power + USB/PCIe, core parking, fullscreen/MPO, I/O priority, MMCSS/timer, RAM/shader cleanup and network stack tuning.":
        "全面的 FPS/延迟配置：调度器、服务、索引/UWP、Game DVR、视觉效果、终极性能 + USB/PCIe、核心停车、全屏/MPO、I/O 优先级、MMCSS/计时器、内存/着色器清理和网络栈调优。",
    "Config (config.local.json)": "配置 (config.local.json)",
    "Connection stability": "连接稳定性",
    "Controls how often telemetry refreshes, which host is pinged, and whether network speed is shown in Mbps or MB/s. All monitoring is read-only.":
        "控制遥测刷新频率、ping 目标主机，以及网速显示为 Mbps 还是 MB/s。所有监控均为只读。",
    "Custom (type IP:Port below)": "自定义（在下方输入 IP:端口）",
    "Custom Preset": "自定义预设",
    "Custom latency check": "自定义延迟检测",
    "Customize": "自定义",
    "Customize toggles if needed, then press Apply Profile.":
        "如需调整，请修改开关，然后按「应用配置」。",
    "DNS Cache Refresh": "刷新 DNS 缓存",
    "DNS OPTIMIZER & NETWORK STACK RESET": "DNS 优化与网络栈重置",
    "DNS optimizer": "DNS 优化器",
    "Deep Windows Bloat & Service Cleanup": "深度清理 Windows 冗余与服务",
    "Deep Windows performance tuning": "深度 Windows 性能调优",
    "Default ping target": "默认 ping 目标",
    "Default startup tab": "默认启动标签页",
    "Disable CPU Core Parking": "禁用 CPU 核心停车",
    "Disable Fullscreen Optimizations / MPO": "禁用全屏优化 / MPO",
    "Disable Hibernation": "禁用休眠",
    "Disable Search Indexing & Background UWP": "禁用搜索索引与后台 UWP",
    "Disable Telemetry & Diagnostics": "禁用遥测与诊断",
    "Disable Transparency & Animations": "禁用透明效果与动画",
    "Disable Windows Tips & Suggestions": "禁用 Windows 提示与建议",
    "Disable Xbox Game Bar / DVR": "禁用 Xbox Game Bar / DVR",
    "Disables DiagTrack and dmwappushservice (Connected User Experiences/telemetry).":
        "禁用 DiagTrack 和 dmwappushservice（连接用户体验/遥测）。",
    "Disables WSearch indexing and background UWP apps (GlobalUserDisabled=1) to reduce background load.":
        "禁用 WSearch 索引和后台 UWP 应用（GlobalUserDisabled=1），以降低后台负载。",
    "Disables the Superfetch caching service so games do not compete with background disk pre-fetching (Start=4, restored on demand).":
        "禁用 Superfetch 缓存服务，让游戏不再与后台磁盘预读竞争（Start=4，恢复时还原）。",
    "Disabling parks the entry (Run values move into a CloudPulseDisabled subkey, Startup files are renamed to .disabled) — nothing is ever deleted.":
        "禁用会将条目停放（Run 值移到 CloudPulseDisabled 子项，启动文件重命名为 .disabled）——绝不删除任何内容。",
    "Display settings": "显示设置",
    "Elevation declined - not restarted.": "已拒绝提权——未重启。",
    "Enable at least one tweak in the active profile.":
        "请在当前配置中至少启用一项优化。",
    "End Task": "结束任务",
    "Every release with its full date and a complete changelog. Click Open on a version to expand it; the newest release is open by default.":
        "每个版本都有完整日期和完整更新日志。点击版本的「打开」即可展开；最新版本默认展开。",
    "Every release with its full date, version badges (LATEST, BETA PREP, FIX) and NEW / IMPROVED / FIXED tags on each entry. Click Open on a version to expand it; the newest release is open by default.":
        "每个版本都有完整日期、版本徽章（LATEST、BETA PREP、FIX）以及每条记录的 NEW / IMPROVED / FIXED 标签。点击版本的「打开」即可展开；最新版本默认展开。",
    "Export config…": "导出配置…",
    "Find Best Server": "寻找最佳服务器",
    "Flush DNS & ARP + Reset Winsock": "刷新 DNS 和 ARP + 重置 Winsock",
    "Flush DNS / ARP": "刷新 DNS / ARP",
    "Flush DNS / ARP only": "仅刷新 DNS / ARP",
    "Flushes DNS resolver cache (ipconfig /flushdns). No persistent system setting.":
        "刷新 DNS 解析缓存（ipconfig /flushdns）。不会更改持久系统设置。",
    "Flushes the DNS resolver cache, clears the ARP/neighbor cache and resets Winsock to a clean state - the classic fix for 'can't connect' or weird lag after VPN or DNS experiments. Nothing is changed until you click the button (locked in --preview).":
        "刷新 DNS 解析缓存、清除 ARP/邻居缓存并将 Winsock 重置为干净状态——这是「无法连接」或 VPN/DNS 实验后异常延迟的经典修复方法。点击按钮前不会更改任何内容（在 --preview 下锁定）。",
    "Frees RAM and stops disk churn: trims idle working sets, purges the standby list and shader caches, disables hibernation (releases hiberfil.sys) and SysMain/Superfetch, and flushes the DNS resolver cache.":
        "释放内存并减少磁盘读写：收缩空闲工作集，清理待机列表和着色器缓存，禁用休眠（释放 hiberfil.sys）和 SysMain/Superfetch，并刷新 DNS 解析缓存。",
    "Full Network & Ping Anti-Lag Stack": "完整网络与 Ping 抗延迟栈",
    "Full Network Flush (DNS+ARP+Winsock)": "完整网络刷新 (DNS+ARP+Winsock)",
    "Fully user-customizable combination of all available tweaks. Toggle only what you trust.":
        "完全可自定义的所有优化组合。只开启你信任的项目。",
    "GAME & REGIONAL SERVER RADAR": "游戏与区域服务器雷达",
    "GPU": "GPU",
    "GPU & Frame Paging": "GPU 与帧调度",
    "Game QoS + Update Pause": "游戏 QoS + 暂停更新",
    "Gaming Network Boost": "游戏网络加速",
    "Gaming Network Boost, Smart DNS Optimizer, stack repair and a live latency analyzer with server radar. Probes are read-only.":
        "游戏网络加速、智能 DNS 优化器、网络栈修复以及带服务器雷达的实时延迟分析。所有探测均为只读。",
    "Gives games the MMCSS High scheduling category, GPU priority 8 and enables high-resolution timer requests for lower input latency.":
        "为游戏设置 MMCSS High 调度类别、GPU 优先级 8，并启用高精度计时器请求以降低输入延迟。",
    "Global hotkey (Alt+G)": "全局快捷键 (Alt+G)",
    "Hardware GPU Scheduling": "硬件 GPU 调度",
    "Heavy CPU": "CPU 占用高",
    "Hide": "隐藏",
    "High I/O Priority for Foreground Apps": "前台应用高 I/O 优先级",
    "High RAM": "内存占用高",
    "Import config…": "导入配置…",
    "In preview mode every system mutation is blocked by a central guard. Telemetry, network probes and scans are read-only and stay live. Restore Defaults reverts everything recorded.":
        "在预览模式下，所有系统更改都会被中央防护拦截。遥测、网络探测和扫描为只读并保持运行。「恢复默认」会还原所有已记录内容。",
    "Keeps every CPU core unparked (minimum cores = 100%) so games never wait for a sleeping core to wake up.":
        "保持所有 CPU 核心不休眠（最少核心 = 100%），让游戏无需等待沉睡的核心唤醒。",
    "Keeps the CPU responsive for games: foreground priority scheduling, unparked cores, high disk I/O priority, MMCSS gaming priority with precise timer resolution, and the Ultimate/High power plan with USB/PCIe power saving off.":
        "让 CPU 专注于游戏：前台优先级调度、所有核心唤醒、高磁盘 I/O 优先级、带精确计时器的 MMCSS 游戏优先级，以及关闭 USB/PCIe 节能的终极/高性能电源计划。",
    "LANGUAGE": "语言",
    "LATENCY - PING / JITTER": "延迟 - PING / 抖动",
    "LIVE": "实时",
    "LIVE ACTIVE CONNECTIONS VIEWER": "实时活动连接查看器",
    "Language": "语言",
    "Latency chart": "延迟图表",
    "Launch with Windows": "随 Windows 启动",
    "Leaves RAM/background apps untouched; focuses on network stack, QoS, MMCSS/timer precision, core parking and a responsive scheduler.":
        "不触碰内存和后台应用；专注于网络栈、QoS、MMCSS/计时器精度、核心停车和响应迅速的调度器。",
    "Lists everything that starts with Windows for your user (HKCU Run + Startup folder). Disabling parks an entry - it is never deleted - so you can enable it again at any time.":
        "列出随 Windows 启动的所有项目（HKCU Run + 启动文件夹）。禁用会停放条目——绝不删除——因此可随时重新启用。",
    "Lists the apps that currently hold internet sockets, with the number of established connections. It is a read-only snapshot and refreshes automatically.":
        "列出当前持有互联网套接字的应用及已建立的连接数。这是只读快照，会自动刷新。",
    "Live mode without administrator: registry, service, power, NIC and QoS tweaks need UAC elevation.":
        "无管理员权限的实时模式：注册表、服务、电源、网卡和 QoS 优化需要 UAC 提权。",
    "Locked in read-only preview mode": "在只读预览模式下锁定",
    "Low Latency (High-End PC)": "低延迟（高端 PC）",
    "MMCSS Gaming Priority + Timer Resolution": "MMCSS 游戏优先级 + 计时器精度",
    "MONITORING & NETWORK": "监控与网络",
    "Marks game traffic DSCP 46 (EF) and pauses Windows auto-updates until Restore Defaults.":
        "将游戏流量标记为 DSCP 46 (EF)，并暂停 Windows 自动更新直到恢复默认。",
    "Max FPS (Full Performance)": "最高 FPS（完整性能）",
    "Measures how fast Cloudflare, Google, Yandex, Quad9 and AdGuard answer a real query, then applies the fastest with one click. Applying DNS changes Windows settings, so it is locked in --preview. The benchmark itself is read-only.":
        "测量 Cloudflare、Google、Yandex、Quad9 和 AdGuard 响应真实查询的速度，并一键应用最快的。应用 DNS 会更改 Windows 设置，因此在 --preview 下锁定。测试本身为只读。",
    "Measures how fast each public DNS resolver answers a real query. Applying the fastest DNS or flushing the network stack changes Windows settings, so those buttons are locked in --preview. The benchmark itself is read-only.":
        "测量每个公共 DNS 解析器响应真实查询的速度。应用最快 DNS 或刷新网络栈会更改 Windows 设置，因此这些按钮在 --preview 下锁定。测试本身为只读。",
    "Monitor": "监控",
    "Monitoring": "监控",
    "NETWORK - UPLOAD / DOWNLOAD (MB/s)": "网络 - 上传 / 下载 (MB/s)",
    "NETWORK - UPLOAD / DOWNLOAD (Mbps)": "网络 - 上传 / 下载 (Mbps)",
    "Needs administrator": "需要管理员权限",
    "Network": "网络",
    "Network Stack Repair": "网络栈修复",
    "Network Stack Tuning": "网络栈调优",
    "Network Suite": "网络中心",
    "Network change (reversible)": "网络更改（可还原）",
    "Network connections": "网络连接",
    "Network speed": "网速",
    "Network speed unit": "网速单位",
    "Network-first, no RAM/background changes": "网络优先，不改动内存/后台应用",
    "No tweaks have been applied on this PC yet.": "此 PC 尚未应用任何优化。",
    "Nothing selected": "未选择任何内容",
    "Nothing to restore": "没有可恢复的内容",
    "OPTIMIZATION BUNDLES": "优化组合",
    "One click enables TCP anti-jitter, throttling off, NIC power saving off and game QoS (DSCP 46).":
        "一键启用 TCP 抗抖动、关闭节流、关闭网卡节能和游戏 QoS (DSCP 46)。",
    "One click: ipconfig /flushdns + ARP flush + netsh winsock reset. A reboot finishes the Winsock reset.":
        "一键：ipconfig /flushdns + 刷新 ARP + netsh winsock reset。重启后完成 Winsock 重置。",
    "Open": "打开",
    "Open Startup folder": "打开启动文件夹",
    "PING": "PING",
    "POWER COUNTDOWN": "电源倒计时",
    "PREVIEW": "预览",
    "PROCESS INSPECTOR": "进程检查器",
    "PROFILES": "配置",
    "Pick a profile, expand a bundle to customize real Windows optimizations, then press Apply Profile.":
        "选择配置，展开组合以自定义真实的 Windows 优化，然后按「应用配置」。",
    "Pick a profile, expand it to customize real Windows optimizations, then press Apply Profile.":
        "选择配置，展开以自定义真实的 Windows 优化，然后按「应用配置」。",
    "Ping All": "全部 Ping",
    "Pings any host or IP you type. Add a port to use a TCP connect test, which works even when a server blocks ICMP. Useful for checking a specific game server.":
        "Ping 你输入的任何主机或 IP。加上端口会使用 TCP 连接测试，即使服务器屏蔽 ICMP 也能工作。适合检查特定游戏服务器。",
    "Pings real servers in Russia, Europe and Asia so you can see which region gives you the lowest latency. Ping All measures every server; Find Best Server highlights the fastest one. Only network probes are sent - nothing is changed.":
        "Ping 俄罗斯、欧洲和亚洲的真实服务器，查看哪个区域延迟最低。「全部 Ping」测量每台服务器，「寻找最佳服务器」高亮最快的一台。只发送网络探测包——不更改任何内容。",
    "Power countdown": "电源倒计时",
    "Power plan": "电源计划",
    "Power setting (reversible)": "电源设置（可还原）",
    "Preview mode is on - every system tweak is locked. Telemetry and the ping radar stay live because they are read-only.":
        "预览模式已开启——所有系统优化均被锁定。遥测和 ping 雷达保持运行，因为它们只读。",
    "Process inspector": "进程检查器",
    "Putting back every recorded original value.": "正在还原所有已记录的原始值。",
    "Quick fixes for common Windows annoyances: restart Explorer (taskbar/desktop glitches), clear the Windows Update download cache, run a read-only DISM/SFC health check, and open the Sound / Display / Network control panels. Explorer restart and cache clearing change the system, so they are locked in --preview; the health check and shortcuts are read-only.":
        "常见 Windows 烦恼的快速修复：重启资源管理器（任务栏/桌面故障）、清除 Windows 更新下载缓存、运行只读 DISM/SFC 健康检查，以及打开声音 / 显示 / 网络控制面板。重启资源管理器和清除缓存会更改系统，因此在 --preview 下锁定；健康检查和快捷方式为只读。",
    "RAM": "内存",
    "READ-ONLY PREVIEW": "只读预览",
    "RELEASE NOTES": "更新日志",
    "RELEASE TIMELINE": "版本时间线",
    "ROADMAP": "路线图",
    "Raises the foreground app's disk I/O priority so game asset streaming is not queued behind background work.":
        "提高前台应用的磁盘 I/O 优先级，让游戏资源加载不再排在后台任务之后。",
    "Raises the selected process priority so the CPU schedules it sooner.":
        "提高所选进程的优先级，让 CPU 更早调度它。",
    "Read-only check: compares this build with a local update manifest (update_manifest.json) when present. No downloads.":
        "只读检查：将本版本与本地更新清单（update_manifest.json）比较。不会下载任何内容。",
    "Read-only preview - tweaks locked": "只读预览 - 优化已锁定",
    "Read-only preview — tweaks locked": "只读预览 — 优化已锁定",
    "Ready": "就绪",
    "Real-time stability analyzer, active connections viewer, DNS optimizer and latency checker. Probes are read-only.":
        "实时稳定性分析、活动连接查看器、DNS 优化器和延迟检测。所有探测均为只读。",
    "Reduces Windows visual effects/transparency (VisualFXSetting=2, EnableTransparency=0) for snappier UI.":
        "减少 Windows 视觉效果/透明度（VisualFXSetting=2，EnableTransparency=0），让界面更流畅。",
    "Refresh": "刷新",
    "Refresh list": "刷新列表",
    "Relaunch CloudPulse with administrator rights (Windows will ask for permission).":
        "以管理员权限重新启动 CloudPulse（Windows 会请求许可）。",
    "Release notes": "更新日志",
    "Release notes, roadmap, and a safe local update check.":
        "更新日志、路线图以及安全的本地更新检查。",
    "Release timeline": "版本时间线",
    "Removes layers between the game and the GPU: fullscreen optimizations and Multi-Plane Overlay off, hardware GPU scheduling on, Game Bar/DVR capture hooks off and reduced transparency/animations for a lighter compositor.":
        "移除游戏与显卡之间的层：关闭全屏优化和 MPO，开启硬件 GPU 调度，关闭 Game Bar/DVR 捕获钩子并减轻透明动画。",
    "Requires Admin": "需要管理员",
    "Reset to defaults": "恢复默认设置",
    "Restart Explorer": "重启资源管理器",
    "Restart Explorer and clearing the update cache are real actions (locked in --preview). The health check is read-only.":
        "重启资源管理器和清除更新缓存是真实操作（在 --preview 下锁定）。健康检查为只读。",
    "Restart as Administrator": "以管理员身份重启",
    "Restore": "恢复",
    "Restore Defaults": "恢复默认",
    "Restore Defaults puts everything back exactly as it was.":
        "「恢复默认」会将一切精确还原到原始状态。",
    "Restoring defaults…": "正在恢复默认值…",
    "Reversible": "可还原",
    "Revert every change made by Apply Profile": "撤销「应用配置」所做的所有更改",
    "Rounded cards with friendly app names, status badges and inline resource bars. Filter by CPU/RAM/disk or search. End Task and High Priority are locked in --preview and never touch protected system processes.":
        "圆角卡片，带友好的应用名称、状态徽章和内嵌资源条。可按 CPU/内存/磁盘筛选或搜索。结束任务和高优先级在 --preview 下锁定，且绝不会触碰受保护的系统进程。",
    "Run benchmark": "运行测试",
    "SAFETY & MODE": "安全与模式",
    "SMART DNS OPTIMIZER": "智能 DNS 优化器",
    "STARTUP MANAGER": "启动项管理",
    "SYSTEM LOAD - CPU / GPU / RAM %": "系统负载 - CPU / GPU / 内存 %",
    "Safe for your PC": "对你的 PC 安全",
    "Safety model": "安全模型",
    "Save ping target": "保存 ping 目标",
    "Save preset": "保存预设",
    "Scan sizes": "扫描大小",
    "Scanning active sockets...": "正在扫描活动套接字...",
    "Scans temporary files, DirectX/NVIDIA/AMD shader caches, GPU driver caches and the Recycle Bin. Cleaning deletes only these whitelisted folders - never your documents. Caches rebuild automatically, so this is safe and reversible in practice.":
        "扫描临时文件、DirectX/NVIDIA/AMD 着色器缓存、GPU 驱动缓存和回收站。清理只删除这些白名单文件夹——绝不删除你的文档。缓存会自动重建，因此实际安全且可逆。",
    "Scheduler responsiveness": "调度器响应",
    "Server radar": "服务器雷达",
    "Set High Priority": "设为高优先级",
    "Sets HwSchMode=2 so the GPU schedules its own work, cutting a small amount of driver overhead (reboot to activate).":
        "设置 HwSchMode=2，让 GPU 自行调度工作，减少少量驱动开销（需重启生效）。",
    "Sets Win32PrioritySeparation=0x26 to favor foreground apps/games (less input stutter).":
        "设置 Win32PrioritySeparation=0x26，优先前台应用/游戏（减少输入卡顿）。",
    "Settings": "设置",
    "Show CloudPulse in the notification area when running.":
        "运行时在通知区域显示 CloudPulse。",
    "Show/hide the window from anywhere.": "在任意位置显示/隐藏窗口。",
    "Shows live ping, jitter and packet loss for your current target. The 20-packet stress test sends 20 quick pings to reveal loss spikes that a single ping misses. It is read-only.":
        "显示当前目标的实时 ping、抖动和丢包。20 包压力测试会快速发送 20 个 ping，揭示单次 ping 看不到的丢包峰值。只读。",
    "Shows the Windows power plans installed on this PC and which one is active. Switching plans changes CPU/GPU power behaviour immediately, so it is a gated action (locked in --preview).":
        "显示此 PC 上安装的 Windows 电源计划及当前活动计划。切换计划会立即改变 CPU/GPU 功耗行为，因此属于受控操作（在 --preview 下锁定）。",
    "Shows the ping and jitter history for the current target. Hover the chart to inspect exact values at any point.":
        "显示当前目标的 ping 和抖动历史。将鼠标悬停在图表上可查看任意点的精确值。",
    "Sizes are scanned read-only. Only whitelisted caches are touched (%TEMP%, DirectX/NVIDIA shader caches, Recycle Bin).":
        "大小以只读方式扫描。只清理白名单缓存（%TEMP%、DirectX/NVIDIA 着色器缓存、回收站）。",
    "Smart DNS Optimizer": "智能 DNS 优化器",
    "Smart Memory & Cache Optimizer": "智能内存与缓存优化",
    "Smooth live curves for CPU, GPU and RAM with gradient fills, hover crosshair and Min/Avg/Max badges. GPU values are held between samples so the line stays continuous.":
        "CPU、GPU 和内存的平滑实时曲线，带渐变填充、悬停十字线和最小/平均/最大徽章。GPU 值在采样间保持，因此线条连续。",
    "Sound settings": "声音设置",
    "Standard user": "标准用户",
    "Standard user: some tweaks work; registry/service/power/NIC/QoS tweaks need \"Run as administrator\".":
        "标准用户：部分优化可用；注册表/服务/电源/网卡/QoS 优化需要「以管理员身份运行」。",
    "Standby RAM + Shader Cache Purge": "待机内存 + 着色器缓存清理",
    "Start CloudPulse without --preview to enable Apply Profile.":
        "不带 --preview 启动 CloudPulse 以启用「应用配置」。",
    "Start countdown": "开始倒计时",
    "Startup manager": "启动项管理",
    "Startup tab, tray icon, the Alt+G hotkey and autostart. Start with Windows writes a single HKCU Run entry, so it is locked in --preview. Config export/import is local file I/O.":
        "启动标签页、托盘图标、Alt+G 快捷键和自启动。「随 Windows 启动」会写入一条 HKCU Run 记录，因此在 --preview 下锁定。配置导出/导入为本地文件操作。",
    "Stop stress test": "停止压力测试",
    "Stops Windows spending your resources in the background: telemetry/diagnostic services off, search indexing and background UWP apps off, plus tips, suggested apps and silent app installs disabled.":
        "阻止 Windows 在后台消耗你的资源：关闭遥测/诊断服务、搜索索引和后台 UWP 应用，并禁用提示、推荐应用和静默安装。",
    "Stops the selected process. Protected system processes are refused.":
        "结束所选进程。受保护的系统进程会被拒绝。",
    "Switch to selected plan": "切换到所选计划",
    "Switches the whole interface between Russian, English and German instantly - no restart. Russian is the default.":
        "瞬间在俄语、英语和德语之间切换整个界面——无需重启。默认俄语。",
    "Switches to Ultimate/High performance (or Balanced for Chill) and disables USB selective suspend / PCIe ASPM power saving.":
        "切换到终极/高性能（安静模式使用均衡），并禁用 USB 选择性暂停 / PCIe ASPM 节能。",
    "SysMain / Superfetch Off": "关闭 SysMain / Superfetch",
    "System Health Check (DISM / SFC)": "系统健康检查 (DISM / SFC)",
    "System load chart": "系统负载图表",
    "System tray icon": "系统托盘图标",
    "TCPNoDelay=1, TcpAckFrequency=1, NetworkThrottlingIndex=0xFFFFFFFF, and NIC power-saving off for lower latency/jitter.":
        "TCPNoDelay=1、TcpAckFrequency=1、NetworkThrottlingIndex=0xFFFFFFFF，并关闭网卡节能以降低延迟/抖动。",
    "Telemetry refresh rate": "遥测刷新频率",
    "Theme": "主题",
    "Tip: run as administrator to unlock registry, service, QoS and update tweaks.":
        "提示：以管理员身份运行以解锁注册表、服务、QoS 和更新优化。",
    "Toggle individual optimizations. Changes are recorded for safe 1-click Restore Defaults.":
        "切换单项优化。更改会被记录，以便一键安全「恢复默认」。",
    "Toolbox": "工具箱",
    "Top CPU": "按 CPU",
    "Top Disk": "按磁盘",
    "Top RAM": "按内存",
    "Trims idle working sets, purges standby memory list, and clears known DirectX/NVIDIA/AMD shader caches.":
        "收缩空闲工作集，清除待机内存列表，并清理已知的 DirectX/NVIDIA/AMD 着色器缓存。",
    "Turns off GameDVR/AppCapture hooks (GameDVR_Enabled=0, AppCaptureEnabled=0) to avoid capture overhead.":
        "关闭 GameDVR/AppCapture 钩子（GameDVR_Enabled=0，AppCaptureEnabled=0），避免捕获开销。",
    "Turns off Start tips, suggested apps and silent app installs (ContentDeliveryManager) so Windows stops spending resources promoting things.":
        "关闭开始菜单提示、推荐应用和静默安装（ContentDeliveryManager），让 Windows 不再为推广消耗资源。",
    "Turns off fullscreen optimizations and Multi-Plane Overlay (MPO) so exclusive-fullscreen games render without extra composition latency.":
        "关闭全屏优化和 Multi-Plane Overlay (MPO)，让独占全屏游戏渲染时没有额外的合成延迟。",
    "Turns off hibernation so hiberfil.sys (often several GB of RAM/disk) is released after the next reboot. Sleep still works.":
        "关闭休眠，使 hiberfil.sys（常为数 GB）在下次重启后释放。睡眠仍然可用。",
    "Ultimate/High Power Plan + USB/PCIe": "终极/高性能电源计划 + USB/PCIe",
    "Updates": "更新",
    "Updates & News": "更新与新闻",
    "VERSION / UPDATE CHECK": "版本 / 更新检查",
    "WINDOWS POWER PLAN": "WINDOWS 电源计划",
    "WINDOWS REPAIR & QUICK ACTIONS": "WINDOWS 修复与快捷操作",
    "Waiting for Windows permission…": "等待 Windows 许可…",
    "What does this do?": "这是做什么的？",
    "Where the 20-packet loss/jitter check is sent.":
        "20 包丢包/抖动检测发送的目标。",
    "Window opacity (85% – 100%)": "窗口不透明度 (85% – 100%)",
    "Windows repair": "Windows 修复",
    "Your own mix": "你的组合",
    "active": "活动",
    "applied": "已应用",
    "applying…": "应用中…",
    "failed": "失败",
    "locked": "已锁定",
    "no timer armed": "计时器未启动",
    "off": "关",
    "search process...": "搜索进程...",
    "select": "选择",
    "selected": "已选择",
    "skipped": "已跳过",
    "waiting for GPU...": "等待 GPU...",
    # ---- v1.5.0 additions ------------------------------------------- #
    "Apply Selected": "应用所选",
    "Applying network tweaks…": "正在应用网络优化…",
    "Applying {name}…": "正在应用 {name}…",
    "Background Update & Telemetry Pause": "后台更新与遥测暂停",
    "Balanced Quiet Power & Thermal Profile": "均衡静音电源与温控配置",
    "CPU %": "CPU %",
    "CPU & Scheduler Max Performance": "CPU 与调度器最高性能",
    "CPU, GPU, RAM and ping at a glance. CPU and RAM match Task Manager; GPU shows load and temperature; PING shows the round-trip time to your server. Everything here is read-only - nothing on your PC is changed.":
        "CPU、GPU、内存和 ping 一目了然。CPU 和内存与任务管理器一致；GPU 显示负载和温度；PING 显示到服务器的往返时间。此处全部为只读——不会更改你电脑上的任何内容。",
    "Comprehensive FPS/latency profile: all four performance sections - scheduler, core parking, I/O priority, MMCSS/timer, Ultimate power + USB/PCIe, fullscreen/MPO, hardware GPU scheduling, Game DVR, visuals, telemetry services, indexing/UWP, tips off, RAM/shader cleanup and hibernation/SysMain off.":
        "全面的 FPS/延迟配置：全部四个性能部分——调度器、核心停车、I/O 优先级、MMCSS/计时器、终极电源 + USB/PCIe、全屏/MPO、硬件 GPU 调度、Game DVR、视觉效果、遥测服务、索引/UWP、关闭提示、内存/着色器清理以及关闭休眠/SysMain。",
    "Cuts desktop composition latency: fullscreen optimizations and MPO off, GPU scheduling on, Game Bar capture hooks off and lighter visual effects.":
        "降低桌面合成延迟：关闭全屏优化和 MPO，开启 GPU 调度，关闭 Game Bar 捕获钩子并减轻视觉效果。",
    "DWM / Fullscreen Presentation Latency": "DWM / 全屏呈现延迟",
    "Disk": "磁盘",
    "Done - {n} step(s) completed": "完成 - 已执行 {n} 个步骤",
    "Every release with its full date and what changed in it. Open a version to read the notes; the newest release is open by default.":
        "每个版本都有完整日期和变更内容。打开版本即可阅读说明；最新版本默认展开。",
    "Every running app with its CPU, memory, disk and network use. Sort by what is eating your PC or search for a name, then End Task or raise its priority. Windows idle noise is hidden and protected system processes are refused.":
        "每个运行中的应用及其 CPU、内存、磁盘和网络占用。按最耗资源排序或搜索名称，然后结束任务或提高优先级。Windows 空闲进程会被隐藏，受保护的系统进程会被拒绝。",
    "Frees RAM and reduces disk churn: trims idle working sets, clears standby memory and shader caches, disables hibernation and SysMain, and flushes the DNS cache.":
        "释放内存并减少磁盘读写：收缩空闲工作集，清理待机内存和着色器缓存，禁用休眠和 SysMain，并刷新 DNS 缓存。",
    "GPU & Frame Pacing Boost": "GPU 与帧稳定加速",
    "Gentle Standby Memory Trim": "温和待机内存清理",
    "Gives games the MMCSS High scheduling category with a precise timer and keeps every CPU core awake, so frame pacing and input stay steady instead of waiting for a sleeping core.":
        "为游戏设置 MMCSS High 调度类别并使用精确计时器，保持所有 CPU 核心唤醒，让帧节奏和输入保持稳定，而不是等待沉睡的核心。",
    "Input & USB/HID Polling Responsiveness": "输入与 USB/HID 轮询响应",
    "Keeps the PC calm and cool: balanced power plan, softer animations and transparency, and no Game Bar capture overhead - less heat and fan noise for everyday work.":
        "让 PC 安静凉爽：均衡电源计划、更柔和的动画和透明度、无 Game Bar 捕获开销——日常使用更少热量和风扇噪音。",
    "Keeps your processor focused on the game: foreground priority, all cores awake, faster disk access for the active app, gaming thread priority with a precise timer, and the Ultimate/High power plan with USB/PCIe power saving off.":
        "让处理器专注于游戏：前台优先级、所有核心唤醒、活动应用更快的磁盘访问、带精确计时器的游戏线程优先级，以及关闭 USB/PCIe 节能的终极/高性能电源计划。",
    "Leaves RAM/background apps untouched; focuses on input/USB polling responsiveness, MMCSS timer precision, unparked cores and clean fullscreen presentation.":
        "不触碰内存和后台应用；专注于输入/USB 轮询响应、MMCSS 计时器精度、不休眠的核心和干净的全屏呈现。",
    "Light-touch memory hygiene: trims idle standby memory, clears shader caches and flushes DNS - no services disabled and no power changes.":
        "轻量内存维护：清理空闲待机内存、着色器缓存和 DNS——不关闭服务，也不更改电源。",
    "Live CPU, GPU and RAM usage over the last minute. Hover the chart to read the exact value at any moment.":
        "最近一分钟的 CPU、GPU 和内存实时占用。将鼠标悬停在图表上可随时读取精确值。",
    "Low-latency network tweaks that used to live on the Boost tab: TCP NoDelay and fast ACKs, network throttling off, NIC power saving off, game QoS priority and Windows updates paused. They change Windows settings, so they are locked in --preview; Restore Defaults on the Boost tab reverts them.":
        "以前位于 Boost 页的低延迟网络优化：TCP NoDelay 和快速 ACK、关闭网络节流、关闭网卡节能、游戏 QoS 优先级并暂停 Windows 更新。它们会更改 Windows 设置，因此在 --preview 下锁定；Boost 页的「恢复默认」可还原。",
    "Memory (MB)": "内存 (MB)",
    "N/A - no GPU counter": "不可用 - 无 GPU 计数器",
    "NETWORK & PING TWEAKS": "网络与 PING 优化",
    "Network & ping tweaks": "网络与 PING 优化",
    "PID": "PID",
    "Ping and jitter to your target over the last minute. Lower is better; a flat line means a stable connection.":
        "最近一分钟到目标服务器的 ping 和抖动。越低越好；线条平稳表示连接稳定。",
    "Prioritises your input path: the foreground app gets scheduling priority and the high-performance power plan, with USB selective suspend and PCIe power saving off so mice, keyboards and controllers are polled without delays.":
        "优先处理输入路径：前台应用获得调度优先级和高性能电源计划，关闭 USB 选择性暂停和 PCIe 节能，让鼠标、键盘和手柄无延迟轮询。",
    "Process": "进程",
    "Profile selected": "已选择配置",
    "Quiets Windows in the background: telemetry and diagnostic services off, and tips, suggested apps and silent installs disabled so updates do not steal your bandwidth.":
        "让 Windows 在后台安静下来：关闭遥测和诊断服务，禁用提示、推荐应用和静默安装，让更新不再占用你的带宽。",
    "Read-only preview mode — every system tweak is locked":
        "只读预览模式 — 所有系统优化均已锁定",
    "Removes layers between the game and the graphics card: fullscreen optimizations and MPO off, hardware GPU scheduling on, Game Bar capture hooks off and lighter transparency effects.":
        "移除游戏与显卡之间的层：关闭全屏优化和 MPO，开启硬件 GPU 调度，关闭 Game Bar 捕获钩子并减轻透明效果。",
    "Select at least one tweak to apply.": "请至少选择一项要应用的优化。",
    "Selected: {name} (PID {pid})": "已选择：{name} (PID {pid})",
    "Shows how hard your processor, graphics card and memory are working right now. CPU or GPU staying near 100% means the game is using everything it can; RAM climbing towards the total means memory is getting tight.":
        "显示处理器、显卡和内存当前的忙碌程度。CPU 或 GPU 长期接近 100% 说明游戏已用尽可用性能；内存持续上升接近总量说明内存开始紧张。",
    "Shows how long a signal takes to reach your game server. Ping is the round trip; jitter is how much it wobbles. Spikes here usually mean lag or packet loss.":
        "显示信号到达游戏服务器所需的时间。Ping 是往返时间，抖动是它的波动幅度。这里的尖峰通常意味着卡顿或丢包。",
    "Smart Memory & Shader Cache Purge": "智能内存与着色器缓存清理",
    "Stops Windows spending your resources in the background: telemetry and diagnostic services off, search indexing and background UWP apps off, plus tips, suggested apps and silent installs disabled.":
        "阻止 Windows 在后台消耗你的资源：关闭遥测和诊断服务、搜索索引和后台 UWP 应用，并禁用提示、推荐应用和静默安装。",
    "Switches the whole interface between Russian, English, German, French, Spanish and Chinese instantly - no restart. Russian is the default.":
        "瞬间在俄语、英语、德语、法语、西班牙语和中文之间切换整个界面——无需重启。默认俄语。",
    "These low-latency network tweaks apply here instead of on the Boost tab. Restore Defaults on the Boost tab reverts them.":
        "这些低延迟网络优化在此处应用，而不是 Boost 页。Boost 页的「恢复默认」可还原它们。",
    "Timer Resolution & MMCSS Thread Priority": "计时器精度与 MMCSS 线程优先级",
    "Tweaks active since {time}": "优化自 {time} 起生效",
    "{ok} applied, {fail} need attention": "{ok} 项已应用，{fail} 项需要处理",
    "Read-only preview": "只读预览",
    "{action} is locked while running in preview mode.":
        "{action} 在预览模式下已锁定。",
    "CloudPulse was started with --preview for UI inspection, so no registry, power-plan, priority, memory, DNS or cleanup changes can happen.\n\nClose this window and run run.bat (without --preview) to use {action} for real.":
        "CloudPulse 以 --preview 启动用于界面检查，因此不会对注册表、电源计划、优先级、内存、DNS 或清理做任何更改。\n\n请关闭此窗口并运行 run.bat（不带 --preview）以真正使用 {action}。",
    "no reply": "无响应",
    "not tested": "未测试",
    "timeout": "超时",
    "idle": "空闲",
    "host or IP (e.g. 1.1.1.1)": "主机或 IP（例如 1.1.1.1）",
    "port (optional, e.g. 443)": "端口（可选，例如 443）",
    "unstable": "不稳定",
    "stable": "稳定",
    "live": "实时",
    "cancelling…": "正在取消…",
    "No servers configured.": "未配置服务器。",
    "No server replied (timeouts).": "没有服务器响应（超时）。",
    "Benchmarking...": "正在测试...",
    "No DNS results.": "没有 DNS 结果。",
    "Flushing DNS resolver + ARP cache…":
        "正在刷新 DNS 解析器和 ARP 缓存…",
    "Enter a host or IP address.": "请输入主机或 IP 地址。",
    "Port must be a number.": "端口必须是数字。",
    "Checking...": "正在检查...",
    "scanning sizes…": "正在扫描大小…",
    "n/a": "不可用",
    "cleanable": "可清理",
    "empty": "空",
    "no targets selected": "未选择目标",
    "cleaning…": "正在清理…",
    "clean failed": "清理失败",
    "armed": "已启动",
    "timer cancelled": "计时器已取消",
    "done": "完成",
    "No power plans found.": "未找到电源计划。",
    "No plan selected.": "未选择计划。",
    "Restarting Explorer…": "正在重启资源管理器…",
    "Clearing Windows Update cache…": "正在清除 Windows 更新缓存…",
    "End task": "结束任务",
    "IP or hostname (e.g. 1.1.1.1)": "IP 或主机名（例如 1.1.1.1）",
    "Revert every tweak CloudPulse has applied?":
        "撤销 CloudPulse 已应用的所有优化？",
    'CONFIGURATION BACKUP & SAFETY': '配置备份与安全',
    'Configuration backup': '配置备份',
    'Confirm before applying system tweaks': '应用系统优化前确认',
    'Ask for confirmation before Apply Profile, DNS changes, cleanup and other system tweaks.': '在「应用配置」、DNS 更改、清理和其他系统优化前询问确认。',
    'Your settings live in config.local.json - export a copy before big changes.': '你的设置保存在 config.local.json 中——大改动前请先导出一份副本。',
    'Pure White & Black': '纯白与纯黑',
    'Amethyst Night': '紫晶之夜',
    'Obsidian Purple': '曜石紫',
    'Pure Monochrome': '纯单色',
    'Midnight Blue': '午夜蓝',
    'Crimson Dark': '暗绯红',
    'Cyber Emerald': '赛博翠绿',
    'Purple': '紫色',
    'Blue': '蓝色',
    'Cyan': '青色',
    'Emerald': '翠绿',
    'Crimson': '绯红',
    'Amber': '琥珀',
    'White': '白色',
    'Neon Emerald': '霓虹翠绿',
    'Ice Cyan': '冰青',
    'Crimson Sunset': '绯红日落',
    'Cache cleaner, power plans, hardware specs and repair - scans are read-only.': '缓存清理、电源计划、硬件信息和修复——扫描均为只读。',
    'Include this target in the next clean': '在下次清理中包含此目标',
    'Browser / WebView2 caches': '浏览器 / WebView2 缓存',
    'Windows Update & temp logs': 'Windows 更新与临时日志',
    'Balanced': '均衡',
    'High Performance': '高性能',
    'Ultimate Performance': '卓越性能',
    'HARDWARE & OS SPECS': '硬件与系统信息',
    'Hardware specs': '硬件信息',
    'Copy Specs': '复制配置信息',
    'Specs copied to clipboard.': '配置信息已复制到剪贴板。',
    'Active plan: {name}': '当前计划：{name}',
    'Running {action}…': '正在执行 {action}…',
    'Flush DNS & Winsock Reset': '重置 DNS 与 Winsock',
    'Clear DirectX/GPU Shader Cache': '清除 DirectX/GPU 着色器缓存',
    'Reset Windows Audio Service': '重启 Windows 音频服务',
    'Motherboard': '主板',
    'Windows': 'Windows',
    'total reclaimable ≈ {mb} MB': '可释放总计 ≈ {mb} MB',
    'Russia & CIS': '俄罗斯与独联体',
    'Europe': '欧洲',
    'Asia': '亚洲',
    'Americas': '美洲',
    'NETWORK OPTIMIZER & ANTI-LAG': '网络加速器与防延迟',
    'Network optimizer': '网络加速器',
    'Six low-latency optimizations - expand to choose.': '六项低延迟优化——展开以选择。',
    'Socket Buffer Tuning': '套接字缓冲区调优',
    'Raises the AFD send/receive socket buffers so bursts of game traffic are not dropped under load.': '调大 AFD 发送/接收缓冲区，避免高负载下游戏流量突发被丢弃。',
    'Network Optimizer & Anti-Lag': '网络加速器与防延迟',
    'Six low-latency network optimizations: TCP NoDelay and fast ACKs, network throttling off, NIC power saving off, QoS DSCP priority for games and socket buffer tuning.': '六项真实的低延迟网络优化：TCP NoDelay 和快速 ACK、关闭网络节流、关闭网卡节能、游戏 QoS DSCP 优先级以及套接字缓冲区调优。',
    'best': '最佳',
    'This power plan is not installed on this PC.': '此电源计划未安装在此 PC 上。',
    'User temp files (%TEMP%)': '用户临时文件 (%TEMP%)',
    'DirectX shader cache': 'DirectX 着色器缓存',
    'GPU driver caches': 'GPU 驱动缓存',
    'Recycle Bin': '回收站',
}



# ---- v1.5.0 polish: final strings -------------------------------- #
_V15_POLISH: dict[str, dict[str, str]] = {
    'de': {
        'Top Net': 'Top-Netzwerk',
        'Active Disk': 'Datenträger aktiv',
        'Background': 'Hintergrund',
        'RAM OPTIMIZER': 'RAM-OPTIMIERUNG',
        'RAM optimizer': 'RAM-Optimierer',
        'Shows how much memory is in use, free and cached right now. Free Memory trims idle app working sets and clears the standby (cached) list, so Windows hands RAM back to your games. It is a real system action, so it is locked in --preview.': 'Zeigt, wie viel Speicher gerade belegt, frei und im Cache ist. Speicher freigeben kürzt Working Sets inaktiver Apps und leert die Standby-Liste, damit Windows RAM an deine Spiele zurückgibt. Es ist eine echte Systemaktion und in --preview gesperrt.',
        '{used} GB used of {total} GB ({pct}%)': '{used} GB von {total} GB belegt ({pct}%)',
        'Free: {free} GB   ·   Cached/standby: {cached} GB': 'Frei: {free} GB   ·   Cache/Standby: {cached} GB',
        'Free Memory': 'Speicher freigeben',
        'Freeing memory…': 'Speicher wird freigegeben…',
        'Apply Network Boost': 'Netzwerk-Boost anwenden',
        'Show individual network tweaks': 'Einzelne Netzwerk-Tweaks anzeigen',
        'Quick IP:Port presets for popular game and DNS servers.': 'Schnelle IP:Port-Presets für beliebte Spiel- und DNS-Server.',
        'Configuration backup': 'Konfigurations-Backup',
        'Keeps your settings safe: export config.local.json to a file, import it on any PC, or reset everything to defaults. The confirmation switch decides whether system tweaks ask you first before they run.': 'Hält deine Einstellungen sicher: config.local.json in eine Datei exportieren, auf jedem PC importieren oder alles auf Standard zurücksetzen. Der Bestätigungsschalter entscheidet, ob System-Tweaks vorher nachfragen.',
        'Measures how fast eight public DNS providers answer a real query, then applies the fastest with one click. Applying DNS changes Windows settings, so it is locked in --preview. The benchmark itself is read-only.': 'Misst, wie schnell acht öffentliche DNS-Anbieter eine echte Anfrage beantworten, und wendet den schnellsten per Klick an. DNS ändern betrifft Windows-Einstellungen und ist in --preview gesperrt. Der Benchmark selbst ist nur lesend.',
        'Pings real servers in Russia & CIS, Europe, Asia and the Americas so you can see which region gives you the lowest latency. Use the region pills to filter, Ping All to measure everything and Find Best Server to highlight the fastest one. Only network probes are sent - nothing is changed.': 'Pingt echte Server in Russland & GUS, Europa, Asien und Amerika, damit du die Region mit der niedrigsten Latenz siehst. Regions-Pills filtern, Alle anpingen misst alles und Besten Server finden markiert den schnellsten. Es werden nur Netzwerkproben gesendet – nichts wird verändert.',
        'Quick fixes for common Windows annoyances: restart Explorer (taskbar/desktop glitches), clear the Windows Update download cache, flush DNS + reset Winsock, clear shader caches, restart the audio service, run a read-only DISM/SFC health check, and open the Sound / Display / Network control panels. The actions change the system, so they are locked in --preview; the health check and shortcuts are read-only.': 'Schnelle Hilfe bei typischen Windows-Ärgernissen: Explorer neu starten, Update-Cache leeren, DNS + Winsock zurücksetzen, Shader-Caches leeren, Audiodienst neu starten, DISM/SFC prüfen und die Sound-/Anzeige-/Netzwerk-Panels öffnen. Die Aktionen ändern das System und sind in --preview gesperrt; Prüfung und Verknüpfungen sind nur lesend.',
        'Scans temporary files, DirectX/NVIDIA/AMD shader caches, GPU driver caches, browser caches, Windows update leftovers and the Recycle Bin. Cleaning deletes only these whitelisted folders - never your documents. Caches rebuild automatically, so this is safe and reversible in practice.': 'Scannt temporäre Dateien, DirectX/NVIDIA/AMD-Shader-Caches, GPU-Treiber-Caches, Browser-Caches, Update-Reste und den Papierkorb. Die Reinigung löscht nur diese freigegebenen Ordner – nie deine Dokumente. Caches bauen sich neu auf, daher praktisch sicher und umkehrbar.',
        'Six real latency optimizations for online games. Press Apply Network Boost for the whole preset, or expand the card and pick individual tweaks. Everything is recorded, so Restore Defaults on the Boost tab puts it back. Locked in --preview.': 'Sechs echte Latenz-Optimierungen für Online-Spiele. Drücke Netzwerk-Boost anwenden für das ganze Preset oder erweitere die Karte und wähle einzelne Tweaks. Alles wird aufgezeichnet, Standard wiederherstellen im Boost-Tab macht es rückgängig. In --preview gesperrt.',
        'Switches Windows between Balanced, High Performance and Ultimate Performance in one click. A faster plan keeps the CPU at higher clocks for games; Balanced saves power and heat. Every switch is recorded so Restore Defaults on the Boost tab can put the old plan back (locked in --preview).': 'Wechselt Windows per Klick zwischen Ausgeglichen, Höchstleistung und Ultimativer Leistung. Ein schnellerer Plan hält die CPU für Spiele hoch getaktet; Ausgeglichen spart Energie und Wärme. Jeder Wechsel wird aufgezeichnet, sodass Standard wiederherstellen im Boost-Tab den alten Plan zurückbringt (in --preview gesperrt).',
        'These network tweaks apply here instead of on the Boost tab. Restore Defaults on the Boost tab reverts them.': 'Diese Netzwerk-Tweaks wirken hier statt im Boost-Tab. Standard wiederherstellen im Boost-Tab macht sie rückgängig.',
        'Sizes are scanned read-only. Only whitelisted caches are touched (temp files, shader/GPU/browser caches, update logs, Recycle Bin).': 'Größen werden nur lesend gescannt. Nur freigegebene Caches werden angefasst (Temp-Dateien, Shader-/GPU-/Browser-Caches, Update-Protokolle, Papierkorb).',
        'Card glow / border intensity': 'Karten-Glow / Rahmenintensität',
        'Cache cleaner, power plans, memory optimizer and repair - scans are read-only.': 'Cache-Reiniger, Energiesparpläne, RAM-Optimierer und Reparatur – Scans sind nur lesend.',
    },
    'fr': {
        'Top Net': 'Top réseau',
        'Active Disk': 'Disque actif',
        'Background': 'Arrière-plan',
        'RAM OPTIMIZER': 'OPTIMISATION DE LA RAM',
        'RAM optimizer': 'Optimiseur de RAM',
        'Shows how much memory is in use, free and cached right now. Free Memory trims idle app working sets and clears the standby (cached) list, so Windows hands RAM back to your games. It is a real system action, so it is locked in --preview.': "Affiche la mémoire utilisée, libre et en cache en ce moment. Libérer la mémoire réduit les ensembles de travail des apps inactives et vide la liste standby, pour que Windows rende la RAM à vos jeux. C'est une vraie action système, verrouillée en --preview.",
        '{used} GB used of {total} GB ({pct}%)': '{used} Go utilisés sur {total} Go ({pct} %)',
        'Free: {free} GB   ·   Cached/standby: {cached} GB': 'Libre : {free} Go   ·   Cache/standby : {cached} Go',
        'Free Memory': 'Libérer la mémoire',
        'Freeing memory…': 'Libération de la mémoire…',
        'Apply Network Boost': 'Appliquer le boost réseau',
        'Show individual network tweaks': 'Afficher les réglages réseau individuels',
        'Quick IP:Port presets for popular game and DNS servers.': 'Préréglages IP:port rapides pour les serveurs de jeu et DNS populaires.',
        'Configuration backup': 'Sauvegarde de configuration',
        'Keeps your settings safe: export config.local.json to a file, import it on any PC, or reset everything to defaults. The confirmation switch decides whether system tweaks ask you first before they run.': "Garde vos réglages en sécurité : exportez config.local.json dans un fichier, importez-le sur n'importe quel PC ou réinitialisez tout. Le commutateur de confirmation décide si les réglages système demandent d'abord votre accord.",
        'Measures how fast eight public DNS providers answer a real query, then applies the fastest with one click. Applying DNS changes Windows settings, so it is locked in --preview. The benchmark itself is read-only.': "Mesure la rapidité de huit fournisseurs DNS publics sur une vraie requête, puis applique le plus rapide en un clic. Changer le DNS modifie Windows, donc c'est verrouillé en --preview. Le test lui-même est en lecture seule.",
        'Pings real servers in Russia & CIS, Europe, Asia and the Americas so you can see which region gives you the lowest latency. Use the region pills to filter, Ping All to measure everything and Find Best Server to highlight the fastest one. Only network probes are sent - nothing is changed.': "Ping de vrais serveurs en Russie et CEI, Europe, Asie et Amériques pour voir la région la plus rapide. Les pilules de région filtrent, Tout pinger mesure tout et Trouver le meilleur serveur met en avant le plus rapide. Seules des sondes réseau sont envoyées - rien n'est modifié.",
        'Quick fixes for common Windows annoyances: restart Explorer (taskbar/desktop glitches), clear the Windows Update download cache, flush DNS + reset Winsock, clear shader caches, restart the audio service, run a read-only DISM/SFC health check, and open the Sound / Display / Network control panels. The actions change the system, so they are locked in --preview; the health check and shortcuts are read-only.': "Correctifs rapides : redémarrer l'Explorateur, vider le cache Windows Update, réinitialiser DNS + Winsock, vider les caches de shaders, redémarrer le service audio, lancer un contrôle DISM/SFC en lecture seule et ouvrir les panneaux Son / Affichage / Réseau. Les actions modifient le système et sont verrouillées en --preview ; le contrôle et les raccourcis sont en lecture seule.",
        'Scans temporary files, DirectX/NVIDIA/AMD shader caches, GPU driver caches, browser caches, Windows update leftovers and the Recycle Bin. Cleaning deletes only these whitelisted folders - never your documents. Caches rebuild automatically, so this is safe and reversible in practice.': "Analyse les fichiers temporaires, les caches de shaders DirectX/NVIDIA/AMD, les caches de pilotes GPU, les caches navigateur, les restes de Windows Update et la Corbeille. Le nettoyage ne supprime que ces dossiers autorisés - jamais vos documents. Les caches se reconstruisent, c'est donc sûr et réversible en pratique.",
        'Six real latency optimizations for online games. Press Apply Network Boost for the whole preset, or expand the card and pick individual tweaks. Everything is recorded, so Restore Defaults on the Boost tab puts it back. Locked in --preview.': "Six vraies optimisations de latence pour les jeux en ligne. Appuyez sur Appliquer le boost réseau pour tout le préréglage, ou dépliez la carte pour choisir des réglages individuels. Tout est enregistré : Restaurer les valeurs par défaut sur l'onglet Boost annule. Verrouillé en --preview.",
        'Switches Windows between Balanced, High Performance and Ultimate Performance in one click. A faster plan keeps the CPU at higher clocks for games; Balanced saves power and heat. Every switch is recorded so Restore Defaults on the Boost tab can put the old plan back (locked in --preview).': "Bascule Windows entre Équilibré, Hautes performances et Performances ultimes en un clic. Un plan plus rapide garde le CPU à haute fréquence pour les jeux ; Équilibré économise énergie et chaleur. Chaque bascule est enregistrée pour que Restaurer les valeurs par défaut remette l'ancien plan (verrouillé en --preview).",
        'These network tweaks apply here instead of on the Boost tab. Restore Defaults on the Boost tab reverts them.': "Ces réglages réseau s'appliquent ici au lieu de l'onglet Boost. Restaurer les valeurs par défaut sur l'onglet Boost les annule.",
        'Sizes are scanned read-only. Only whitelisted caches are touched (temp files, shader/GPU/browser caches, update logs, Recycle Bin).': 'Les tailles sont analysées en lecture seule. Seuls les caches autorisés sont touchés (fichiers temporaires, caches shaders/GPU/navigateur, journaux de mise à jour, Corbeille).',
        'Card glow / border intensity': 'Lueur des cartes / intensité des bordures',
        'Cache cleaner, power plans, memory optimizer and repair - scans are read-only.': "Nettoyeur de cache, plans d'alimentation, optimiseur de mémoire et réparation - les analyses sont en lecture seule.",
    },
    'es': {
        'Top Net': 'Top red',
        'Active Disk': 'Disco activo',
        'Background': 'Segundo plano',
        'RAM OPTIMIZER': 'OPTIMIZACIÓN DE RAM',
        'RAM optimizer': 'Optimizador de RAM',
        'Shows how much memory is in use, free and cached right now. Free Memory trims idle app working sets and clears the standby (cached) list, so Windows hands RAM back to your games. It is a real system action, so it is locked in --preview.': 'Muestra la memoria en uso, libre y en caché ahora mismo. Liberar memoria recorta los conjuntos de trabajo de las apps inactivas y vacía la lista standby para que Windows devuelva RAM a tus juegos. Es una acción real del sistema, bloqueada en --preview.',
        '{used} GB used of {total} GB ({pct}%)': '{used} GB usados de {total} GB ({pct} %)',
        'Free: {free} GB   ·   Cached/standby: {cached} GB': 'Libre: {free} GB   ·   Caché/standby: {cached} GB',
        'Free Memory': 'Liberar memoria',
        'Freeing memory…': 'Liberando memoria…',
        'Apply Network Boost': 'Aplicar boost de red',
        'Show individual network tweaks': 'Mostrar ajustes de red individuales',
        'Quick IP:Port presets for popular game and DNS servers.': 'Presets rápidos de IP:puerto para servidores de juego y DNS populares.',
        'Configuration backup': 'Copia de configuración',
        'Keeps your settings safe: export config.local.json to a file, import it on any PC, or reset everything to defaults. The confirmation switch decides whether system tweaks ask you first before they run.': 'Mantiene tus ajustes a salvo: exporta config.local.json a un archivo, impórtalo en cualquier PC o restablece todo. El interruptor de confirmación decide si los ajustes del sistema te preguntan antes.',
        'Measures how fast eight public DNS providers answer a real query, then applies the fastest with one click. Applying DNS changes Windows settings, so it is locked in --preview. The benchmark itself is read-only.': 'Mide la rapidez de ocho proveedores DNS públicos con una consulta real y aplica el más rápido con un clic. Cambiar DNS modifica Windows, así que está bloqueado en --preview. La prueba en sí es de solo lectura.',
        'Pings real servers in Russia & CIS, Europe, Asia and the Americas so you can see which region gives you the lowest latency. Use the region pills to filter, Ping All to measure everything and Find Best Server to highlight the fastest one. Only network probes are sent - nothing is changed.': 'Hace ping a servidores reales en Rusia y CEI, Europa, Asia y América para ver qué región tiene menor latencia. Las píldoras de región filtran, Ping a todo mide todo y Buscar mejor servidor resalta el más rápido. Solo se envían sondas de red: nada cambia.',
        'Quick fixes for common Windows annoyances: restart Explorer (taskbar/desktop glitches), clear the Windows Update download cache, flush DNS + reset Winsock, clear shader caches, restart the audio service, run a read-only DISM/SFC health check, and open the Sound / Display / Network control panels. The actions change the system, so they are locked in --preview; the health check and shortcuts are read-only.': 'Arreglos rápidos: reiniciar el Explorador, vaciar la caché de Windows Update, restablecer DNS + Winsock, borrar cachés de shaders, reiniciar el servicio de audio, ejecutar una comprobación DISM/SFC de solo lectura y abrir los paneles Sonido / Pantalla / Red. Las acciones modifican el sistema y están bloqueadas en --preview; la comprobación y los accesos directos son de solo lectura.',
        'Scans temporary files, DirectX/NVIDIA/AMD shader caches, GPU driver caches, browser caches, Windows update leftovers and the Recycle Bin. Cleaning deletes only these whitelisted folders - never your documents. Caches rebuild automatically, so this is safe and reversible in practice.': 'Escanea archivos temporales, cachés de shaders DirectX/NVIDIA/AMD, cachés de controladores GPU, cachés de navegador, restos de Windows Update y la Papelera. La limpieza solo borra estas carpetas autorizadas, nunca tus documentos. Las cachés se reconstruyen, así que es seguro y reversible en la práctica.',
        'Six real latency optimizations for online games. Press Apply Network Boost for the whole preset, or expand the card and pick individual tweaks. Everything is recorded, so Restore Defaults on the Boost tab puts it back. Locked in --preview.': 'Seis optimizaciones reales de latencia para juegos online. Pulsa Aplicar boost de red para todo el preset o expande la tarjeta y elige ajustes individuales. Todo se registra: Restaurar valores predeterminados en la pestaña Boost lo revierte. Bloqueado en --preview.',
        'Switches Windows between Balanced, High Performance and Ultimate Performance in one click. A faster plan keeps the CPU at higher clocks for games; Balanced saves power and heat. Every switch is recorded so Restore Defaults on the Boost tab can put the old plan back (locked in --preview).': 'Cambia Windows entre Equilibrado, Alto rendimiento y Rendimiento máximo con un clic. Un plan más rápido mantiene la CPU a más frecuencia para juegos; Equilibrado ahorra energía y calor. Cada cambio se registra para que Restaurar valores predeterminados devuelva el plan anterior (bloqueado en --preview).',
        'These network tweaks apply here instead of on the Boost tab. Restore Defaults on the Boost tab reverts them.': 'Estos ajustes de red se aplican aquí en lugar de la pestaña Boost. Restaurar valores predeterminados en la pestaña Boost los revierte.',
        'Sizes are scanned read-only. Only whitelisted caches are touched (temp files, shader/GPU/browser caches, update logs, Recycle Bin).': 'Los tamaños se escanean en solo lectura. Solo se tocan las cachés autorizadas (temporales, cachés de shaders/GPU/navegador, registros de actualización, Papelera).',
        'Card glow / border intensity': 'Brillo de tarjetas / intensidad del borde',
        'Cache cleaner, power plans, memory optimizer and repair - scans are read-only.': 'Limpiador de caché, planes de energía, optimizador de memoria y reparación: los escaneos son de solo lectura.',
    },
    'zh': {
        'Top Net': '按网络',
        'Active Disk': '磁盘活跃',
        'Background': '后台',
        'RAM OPTIMIZER': '内存优化',
        'RAM optimizer': '内存优化器',
        'Shows how much memory is in use, free and cached right now. Free Memory trims idle app working sets and clears the standby (cached) list, so Windows hands RAM back to your games. It is a real system action, so it is locked in --preview.': '显示当前已用、可用和缓存的内存。释放内存会收缩空闲应用的工作集并清空待机列表，让 Windows 把内存还给游戏。这是真实的系统操作，在 --preview 下锁定。',
        '{used} GB used of {total} GB ({pct}%)': '已用 {used} GB / 共 {total} GB（{pct}%）',
        'Free: {free} GB   ·   Cached/standby: {cached} GB': '可用：{free} GB   ·   缓存/待机：{cached} GB',
        'Free Memory': '释放内存',
        'Freeing memory…': '正在释放内存…',
        'Apply Network Boost': '应用网络加速',
        'Show individual network tweaks': '显示单独的网络优化',
        'Quick IP:Port presets for popular game and DNS servers.': '常用游戏与 DNS 服务器的快捷 IP:端口 预设。',
        'Configuration backup': '配置备份',
        'Keeps your settings safe: export config.local.json to a file, import it on any PC, or reset everything to defaults. The confirmation switch decides whether system tweaks ask you first before they run.': '保护你的设置：将 config.local.json 导出为文件、在任意 PC 导入，或全部恢复默认。确认开关决定系统优化前是否先询问你。',
        'Measures how fast eight public DNS providers answer a real query, then applies the fastest with one click. Applying DNS changes Windows settings, so it is locked in --preview. The benchmark itself is read-only.': '测量八个公共 DNS 服务商响应真实查询的速度，并一键应用最快的。更改 DNS 会修改 Windows 设置，因此在 --preview 下锁定。测试本身为只读。',
        'Pings real servers in Russia & CIS, Europe, Asia and the Americas so you can see which region gives you the lowest latency. Use the region pills to filter, Ping All to measure everything and Find Best Server to highlight the fastest one. Only network probes are sent - nothing is changed.': 'Ping 俄罗斯与独联体、欧洲、亚洲和美洲的真实服务器，查看哪个区域延迟最低。区域标签可筛选，「全部 Ping」测量所有，「寻找最佳服务器」高亮最快的一台。只发送网络探测包，不更改任何内容。',
        'Quick fixes for common Windows annoyances: restart Explorer (taskbar/desktop glitches), clear the Windows Update download cache, flush DNS + reset Winsock, clear shader caches, restart the audio service, run a read-only DISM/SFC health check, and open the Sound / Display / Network control panels. The actions change the system, so they are locked in --preview; the health check and shortcuts are read-only.': '常见 Windows 问题的快速修复：重启资源管理器、清除 Windows 更新缓存、重置 DNS 和 Winsock、清除着色器缓存、重启音频服务、运行只读 DISM/SFC 检查，以及打开声音/显示/网络面板。这些操作会更改系统，因此在 --preview 下锁定；检查和快捷方式为只读。',
        'Scans temporary files, DirectX/NVIDIA/AMD shader caches, GPU driver caches, browser caches, Windows update leftovers and the Recycle Bin. Cleaning deletes only these whitelisted folders - never your documents. Caches rebuild automatically, so this is safe and reversible in practice.': '扫描临时文件、DirectX/NVIDIA/AMD 着色器缓存、GPU 驱动缓存、浏览器缓存、Windows 更新残留和回收站。清理只删除这些白名单文件夹，绝不删除你的文档。缓存会自动重建，因此实际安全且可逆。',
        'Six real latency optimizations for online games. Press Apply Network Boost for the whole preset, or expand the card and pick individual tweaks. Everything is recorded, so Restore Defaults on the Boost tab puts it back. Locked in --preview.': '六项真实的在线游戏延迟优化。按「应用网络加速」应用整套预设，或展开卡片选择单项优化。所有更改都会被记录，Boost 页的「恢复默认」可还原。在 --preview 下锁定。',
        'Switches Windows between Balanced, High Performance and Ultimate Performance in one click. A faster plan keeps the CPU at higher clocks for games; Balanced saves power and heat. Every switch is recorded so Restore Defaults on the Boost tab can put the old plan back (locked in --preview).': '一键在均衡、高性能和卓越性能之间切换 Windows 电源计划。更快的计划让 CPU 保持高频率以利游戏；均衡更省电、更凉。每次切换都会被记录，Boost 页的「恢复默认」可还原旧计划（在 --preview 下锁定）。',
        'These network tweaks apply here instead of on the Boost tab. Restore Defaults on the Boost tab reverts them.': '这些网络优化在此处应用，而不是 Boost 页。Boost 页的「恢复默认」可还原它们。',
        'Sizes are scanned read-only. Only whitelisted caches are touched (temp files, shader/GPU/browser caches, update logs, Recycle Bin).': '大小以只读方式扫描。只清理白名单缓存（临时文件、着色器/GPU/浏览器缓存、更新日志、回收站）。',
        'Card glow / border intensity': '卡片光晕 / 边框强度',
        'Cache cleaner, power plans, memory optimizer and repair - scans are read-only.': '缓存清理、电源计划、内存优化和修复——扫描均为只读。',
    },
}
DE_EXTRA.update(_V15_POLISH['de'])
FR.update(_V15_POLISH['fr'])
ES.update(_V15_POLISH['es'])
ZH.update(_V15_POLISH['zh'])


# ---- v1.5.0 polish: final runtime strings -------------------- #
_V15_LAST: dict[str, dict[str, str]] = {
    'de': {
        'The quick actions are real changes (locked in --preview). The health check is read-only.': 'Die Schnellaktionen ändern das System wirklich (in --preview gesperrt). Die Zustandsprüfung ist nur lesend.',
    },
    'fr': {
        'The quick actions are real changes (locked in --preview). The health check is read-only.': 'Les actions rapides modifient vraiment le système (verrouillées en --preview). Le contrôle de santé est en lecture seule.',
    },
    'es': {
        'The quick actions are real changes (locked in --preview). The health check is read-only.': 'Las acciones rápidas cambian el sistema de verdad (bloqueadas en --preview). La comprobación de salud es de solo lectura.',
    },
    'zh': {
        'The quick actions are real changes (locked in --preview). The health check is read-only.': '快捷操作会真正更改系统（在 --preview 下锁定）。健康检查为只读。',
    },
}
DE_EXTRA.update(_V15_LAST['de'])
FR.update(_V15_LAST['fr'])
ES.update(_V15_LAST['es'])
ZH.update(_V15_LAST['zh'])


# ---- v1.5.0 final: extra tweak strings --------------------------- #
_V15_TWEAKS: dict[str, dict[str, str]] = {
    'de': {
        'Dynamic Tick & Clock Jitter Off': 'Dynamischer Tick & Takt-Jitter aus',
        'Turns off the variable timer tick (bcdedit disabledynamictick yes) so frame times stay steady and micro-stutters disappear.': 'Deaktiviert den variablen Timer-Tick (bcdedit disabledynamictick yes), damit die Bildzeiten stabil bleiben und Mikro-Ruckler verschwinden.',
        'High Game Disk I/O Priority': 'Hohe Datenträger-I/O-Priorität für Spiele',
        'Raises IoPageLockLimit so open-world texture and asset streaming is not throttled by the memory manager.': 'Erhöht IoPageLockLimit, damit Texture- und Asset-Streaming in Open-World-Spielen nicht vom Speichermanager gebremst wird.',
        'Scheduled Telemetry Tasks Off': 'Geplante Telemetrie-Aufgaben aus',
        'Disables the Windows diagnostics and Customer Experience Improvement scheduled tasks so they stop stealing CPU during heavy scenes.': 'Deaktiviert Windows-Diagnose- und CEIP-Aufgaben, damit sie in schweren Szenen keine CPU stehlen.',
        'Raw Mouse Input (Acceleration Off)': 'Rohe Mauseingabe (Beschleunigung aus)',
        'Sets MouseSpeed=0 and clears both pointer thresholds so the cursor moves 1:1 with your hand.': 'Setzt MouseSpeed=0 und löscht beide Zeigerschwellen, damit sich der Zeiger 1:1 mit deiner Hand bewegt.',
        'USB/HID Power Saving Lock Off': 'USB/HID-Energiespar-Sperre aus',
        'Disables USB selective suspend for input devices so mice, keyboards and controllers never micro-sleep between polls.': 'Deaktiviert USB-Selective-Suspend für Eingabegeräte, damit Maus, Tastatur und Controller zwischen Abfragen nie einschlafen.',
        'Flip-Model & Frame Queue Tuning': 'Flip-Model & Frame-Queue-Tuning',
        'Enables the DirectX swap-effect upgrade (flip model) and disables VRR optimizations for the lowest click-to-photon display latency.': 'Aktiviert das DirectX-Swap-Effect-Upgrade (Flip-Model) und deaktiviert VRR-Optimierungen für minimale Klick-zu-Photon-Latenz.',
        'Limit Delivery Optimization Bandwidth': 'Delivery-Optimization-Bandbreite begrenzen',
        'Caps Windows background download bandwidth so updates and Store apps never saturate your connection while you browse.': 'Begrenzt Windows-Hintergrunddownloads, damit Updates und Store deine Verbindung beim Arbeiten nicht sättigen.',
        'Quiet Thermal Cap (85%)': 'Leiser Thermal-Deckel (85%)',
        'Limits the processor to 85% maximum - cooler, quieter fans with no noticeable slowdown for browsing or video.': 'Begrenzt den Prozessor auf 85% - kühler und leiser ohne spürbare Einbußen beim Surfen oder Video.',
        'Gentle Idle Working-Set Trim': 'Sanfte Working-Set-Bereinigung',
        'Trims only the largest idle processes and clears standby memory softly, keeping the desktop responsive without hard gaming locks.': 'Kürzt nur die größten inaktiven Prozesse und leert Standby-Speicher sanft - kein aggressives Gaming-Lock.',
        'LSO & Interrupt Moderation Off': 'LSO & Interrupt-Moderation aus',
        'Disables Large Send Offload and interrupt moderation on your adapters so packets are not batched - less burst delay in fast online games.': 'Deaktiviert Large Send Offload und Interrupt-Moderation, damit Pakete nicht gebündelt werden - weniger Burst-Verzögerung in schnellen Onlinespielen.',
        'TCP Auto-Tuning & ECN Tuning': 'TCP-Auto-Tuning & ECN',
        'Sets TCP auto-tuning back to normal and disables ECN, which stops some ISP routers from buffering packets and spiking your ping.': 'Setzt TCP-Auto-Tuning auf normal und deaktiviert ECN, damit manche ISP-Router keine Pakete puffern und deinen Ping hochtreiben.',
        'UDP Game Port Priority + P2P Off': 'UDP-Spielport-Priorität + P2P aus',
        'Marks UDP game ports with high QoS priority and disables Delivery Optimization peer-to-peer uploads that spike in-game ping.': 'Markiert UDP-Spielports mit hoher QoS-Priorität und deaktiviert Delivery-Optimization-P2P-Uploads, die den Ingame-Ping hochtreiben.',
        'NEW': 'NEU',
        'IMPROVED': 'VERBESSERT',
        'FIXED': 'BEHOBEN',
        'REMOVED': 'ENTFERNT',
    },
    'fr': {
        'Dynamic Tick & Clock Jitter Off': "Tick dynamique et gigue d'horloge désactivés",
        'Turns off the variable timer tick (bcdedit disabledynamictick yes) so frame times stay steady and micro-stutters disappear.': 'Désactive le tick variable du minuteur (bcdedit disabledynamictick yes) pour stabiliser les temps de frame et supprimer les micro-saccades.',
        'High Game Disk I/O Priority': 'Priorité disque élevée pour le jeu',
        'Raises IoPageLockLimit so open-world texture and asset streaming is not throttled by the memory manager.': 'Augmente IoPageLockLimit pour que le streaming de textures des jeux ouverts ne soit pas bridé par le gestionnaire mémoire.',
        'Scheduled Telemetry Tasks Off': 'Tâches de télémétrie planifiées désactivées',
        'Disables the Windows diagnostics and Customer Experience Improvement scheduled tasks so they stop stealing CPU during heavy scenes.': "Désactive les tâches de diagnostic Windows et du programme d'amélioration, qui volaient du CPU dans les scènes lourdes.",
        'Raw Mouse Input (Acceleration Off)': 'Entrée souris brute (accélération désactivée)',
        'Sets MouseSpeed=0 and clears both pointer thresholds so the cursor moves 1:1 with your hand.': 'Met MouseSpeed=0 et efface les deux seuils pour que le curseur suive votre main 1:1.',
        'USB/HID Power Saving Lock Off': "Verrou d'économie USB/HID désactivé",
        'Disables USB selective suspend for input devices so mice, keyboards and controllers never micro-sleep between polls.': "Désactive la suspension sélective USB des périphériques d'entrée : souris, clavier et manette ne dorment plus entre deux sondages.",
        'Flip-Model & Frame Queue Tuning': 'Réglage flip-model et file de frames',
        'Enables the DirectX swap-effect upgrade (flip model) and disables VRR optimizations for the lowest click-to-photon display latency.': 'Active la mise à niveau swap-effect de DirectX (flip-model) et désactive les optimisations VRR pour une latence clic→photon minimale.',
        'Limit Delivery Optimization Bandwidth': 'Limiter la bande passante Delivery Optimization',
        'Caps Windows background download bandwidth so updates and Store apps never saturate your connection while you browse.': 'Plafonne les téléchargements Windows en arrière-plan pour que mises à jour et Store ne saturent pas votre connexion.',
        'Quiet Thermal Cap (85%)': 'Plafond thermique silencieux (85%)',
        'Limits the processor to 85% maximum - cooler, quieter fans with no noticeable slowdown for browsing or video.': 'Limite le processeur à 85% - ventilateurs plus silencieux et plus frais sans ralentissement perceptible en navigation ou vidéo.',
        'Gentle Idle Working-Set Trim': 'Nettoyage doux des working sets',
        'Trims only the largest idle processes and clears standby memory softly, keeping the desktop responsive without hard gaming locks.': 'Réduit seulement les plus gros processus inactifs et vide doucement la mémoire standby, sans verrouillage agressif.',
        'LSO & Interrupt Moderation Off': "LSO et modération d'interruptions désactivés",
        'Disables Large Send Offload and interrupt moderation on your adapters so packets are not batched - less burst delay in fast online games.': "Désactive Large Send Offload et la modération d'interruptions pour que les paquets ne soient pas groupés - moins de latence en rafale.",
        'TCP Auto-Tuning & ECN Tuning': 'Auto-tuning TCP et ECN',
        'Sets TCP auto-tuning back to normal and disables ECN, which stops some ISP routers from buffering packets and spiking your ping.': "Remet l'auto-tuning TCP à normal et désactive ECN, pour éviter que certains routeurs FAI ne tamponnent les paquets et fassent grimper le ping.",
        'UDP Game Port Priority + P2P Off': 'Priorité des ports UDP du jeu + P2P off',
        'Marks UDP game ports with high QoS priority and disables Delivery Optimization peer-to-peer uploads that spike in-game ping.': 'Marque les ports UDP de jeu en priorité QoS haute et désactive les uploads P2P de Delivery Optimization qui font monter le ping.',
        'NEW': 'NOUVEAU',
        'IMPROVED': 'AMÉLIORÉ',
        'FIXED': 'CORRIGÉ',
        'REMOVED': 'SUPPRIMÉ',
    },
    'es': {
        'Dynamic Tick & Clock Jitter Off': 'Tick dinámico y jitter de reloj desactivados',
        'Turns off the variable timer tick (bcdedit disabledynamictick yes) so frame times stay steady and micro-stutters disappear.': 'Desactiva el tick variable del temporizador (bcdedit disabledynamictick yes) para mantener estables los tiempos de fotograma y quitar los micro-tirones.',
        'High Game Disk I/O Priority': 'Alta prioridad de disco para el juego',
        'Raises IoPageLockLimit so open-world texture and asset streaming is not throttled by the memory manager.': 'Sube IoPageLockLimit para que el streaming de texturas de mundos abiertos no lo frene el gestor de memoria.',
        'Scheduled Telemetry Tasks Off': 'Tareas de telemetría programadas desactivadas',
        'Disables the Windows diagnostics and Customer Experience Improvement scheduled tasks so they stop stealing CPU during heavy scenes.': 'Desactiva las tareas de diagnóstico de Windows y del programa de mejora, que robaban CPU en escenas pesadas.',
        'Raw Mouse Input (Acceleration Off)': 'Entrada de ratón sin procesar (aceleración desactivada)',
        'Sets MouseSpeed=0 and clears both pointer thresholds so the cursor moves 1:1 with your hand.': 'Pone MouseSpeed=0 y borra ambos umbrales para que el cursor se mueva 1:1 con tu mano.',
        'USB/HID Power Saving Lock Off': 'Bloqueo de ahorro USB/HID desactivado',
        'Disables USB selective suspend for input devices so mice, keyboards and controllers never micro-sleep between polls.': 'Desactiva la suspensión selectiva USB de dispositivos de entrada para que ratón, teclado y mando no se duerman entre sondeos.',
        'Flip-Model & Frame Queue Tuning': 'Ajuste de flip-model y cola de fotogramas',
        'Enables the DirectX swap-effect upgrade (flip model) and disables VRR optimizations for the lowest click-to-photon display latency.': 'Activa la mejora de swap-effect de DirectX (flip-model) y desactiva las optimizaciones VRR para mínima latencia clic→fotón.',
        'Limit Delivery Optimization Bandwidth': 'Limitar ancho de banda de Delivery Optimization',
        'Caps Windows background download bandwidth so updates and Store apps never saturate your connection while you browse.': 'Limita las descargas en segundo plano de Windows para que actualizaciones y Store no saturen la conexión.',
        'Quiet Thermal Cap (85%)': 'Tope térmico silencioso (85%)',
        'Limits the processor to 85% maximum - cooler, quieter fans with no noticeable slowdown for browsing or video.': 'Limita el procesador al 85% - ventiladores más silenciosos y fríos sin pérdida apreciable al navegar o ver vídeo.',
        'Gentle Idle Working-Set Trim': 'Limpieza suave de conjuntos de trabajo',
        'Trims only the largest idle processes and clears standby memory softly, keeping the desktop responsive without hard gaming locks.': 'Recorta solo los procesos inactivos más grandes y limpia la memoria standby con suavidad, sin bloqueos agresivos.',
        'LSO & Interrupt Moderation Off': 'LSO y moderación de interrupciones desactivados',
        'Disables Large Send Offload and interrupt moderation on your adapters so packets are not batched - less burst delay in fast online games.': 'Desactiva Large Send Offload y la moderación de interrupciones para que los paquetes no se agrupen: menos latencia en ráfaga.',
        'TCP Auto-Tuning & ECN Tuning': 'Auto-ajuste TCP y ECN',
        'Sets TCP auto-tuning back to normal and disables ECN, which stops some ISP routers from buffering packets and spiking your ping.': 'Vuelve el auto-ajuste TCP a normal y desactiva ECN, evitando que algunos routers del ISP buffericen paquetes y disparen el ping.',
        'UDP Game Port Priority + P2P Off': 'Prioridad de puertos UDP del juego + P2P off',
        'Marks UDP game ports with high QoS priority and disables Delivery Optimization peer-to-peer uploads that spike in-game ping.': 'Marca los puertos UDP de juego con alta prioridad QoS y desactiva las subidas P2P de Delivery Optimization que suben el ping.',
        'NEW': 'NUEVO',
        'IMPROVED': 'MEJORADO',
        'FIXED': 'CORREGIDO',
        'REMOVED': 'ELIMINADO',
    },
    'zh': {
        'Dynamic Tick & Clock Jitter Off': '动态时钟滴答与时钟抖动关闭',
        'Turns off the variable timer tick (bcdedit disabledynamictick yes) so frame times stay steady and micro-stutters disappear.': '关闭可变计时器滴答（bcdedit disabledynamictick yes），稳定帧时间、消除微小卡顿。',
        'High Game Disk I/O Priority': '游戏磁盘 I/O 高优先级',
        'Raises IoPageLockLimit so open-world texture and asset streaming is not throttled by the memory manager.': '提高 IoPageLockLimit，避免开放世界游戏的纹理与资源加载被内存管理器限制。',
        'Scheduled Telemetry Tasks Off': '关闭计划遥测任务',
        'Disables the Windows diagnostics and Customer Experience Improvement scheduled tasks so they stop stealing CPU during heavy scenes.': '禁用 Windows 诊断和客户体验改进计划任务，避免在重负载场景抢占 CPU。',
        'Raw Mouse Input (Acceleration Off)': '原始鼠标输入（关闭加速）',
        'Sets MouseSpeed=0 and clears both pointer thresholds so the cursor moves 1:1 with your hand.': '设置 MouseSpeed=0 并清零指针阈值，让光标与手部移动 1:1。',
        'USB/HID Power Saving Lock Off': '关闭 USB/HID 省电锁定',
        'Disables USB selective suspend for input devices so mice, keyboards and controllers never micro-sleep between polls.': '禁用输入设备的 USB 选择性暂停，让鼠标、键盘和手柄在轮询之间不会微休眠。',
        'Flip-Model & Frame Queue Tuning': 'Flip 模型与帧队列调优',
        'Enables the DirectX swap-effect upgrade (flip model) and disables VRR optimizations for the lowest click-to-photon display latency.': '启用 DirectX swap-effect 升级（Flip 模型）并关闭 VRR 优化，获得最低「点击到光子」延迟。',
        'Limit Delivery Optimization Bandwidth': '限制传递优化带宽',
        'Caps Windows background download bandwidth so updates and Store apps never saturate your connection while you browse.': '限制 Windows 后台下载带宽，更新和商店应用不再占满你的网络。',
        'Quiet Thermal Cap (85%)': '静音温度上限（85%）',
        'Limits the processor to 85% maximum - cooler, quieter fans with no noticeable slowdown for browsing or video.': '将处理器上限设为 85%——浏览或看视频时风扇更安静、更凉爽。',
        'Gentle Idle Working-Set Trim': '温和清理空闲工作集',
        'Trims only the largest idle processes and clears standby memory softly, keeping the desktop responsive without hard gaming locks.': '只收缩最大的空闲进程并轻柔清理待机内存，不进行激进的游戏锁定。',
        'LSO & Interrupt Moderation Off': '关闭 LSO 与中断节流',
        'Disables Large Send Offload and interrupt moderation on your adapters so packets are not batched - less burst delay in fast online games.': '关闭网卡的 Large Send Offload 和中断节流，避免数据包成批发送，减少快节奏网游的突发延迟。',
        'TCP Auto-Tuning & ECN Tuning': 'TCP 自动调优与 ECN',
        'Sets TCP auto-tuning back to normal and disables ECN, which stops some ISP routers from buffering packets and spiking your ping.': '将 TCP 自动调优恢复为 normal 并关闭 ECN，避免部分运营商路由器缓冲数据包导致 ping 飙升。',
        'UDP Game Port Priority + P2P Off': 'UDP 游戏端口优先 + 关闭 P2P',
        'Marks UDP game ports with high QoS priority and disables Delivery Optimization peer-to-peer uploads that spike in-game ping.': '为 UDP 游戏端口设置高 QoS 优先级，并关闭会拉高游戏 ping 的传递优化 P2P 上传。',
        'NEW': '新增',
        'IMPROVED': '改进',
        'FIXED': '修复',
        'REMOVED': '移除',
    },
}
DE_EXTRA.update(_V15_TWEAKS['de'])
FR.update(_V15_TWEAKS['fr'])
ES.update(_V15_TWEAKS['es'])
ZH.update(_V15_TWEAKS['zh'])


# ---- v1.5.1: surgical-fix strings -------------------------------- #
_V151_STRINGS: dict[str, dict[str, str]] = {
    'de': {
        'Nine low-latency optimizations - expand to choose.': 'Neun Optimierungen für niedrige Latenz – zum Auswählen erweitern.',
        'Target: -': 'Ziel: -',
        'Target: {host} (live telemetry ping)': 'Ziel: {host} (Live-Telemetrie-Ping)',
        '{mb} MB · {n} files': '{mb} MB · {n} Dateien',
    },
    'fr': {
        'Nine low-latency optimizations - expand to choose.': 'Neuf optimisations à faible latence - dépliez pour choisir.',
        'Target: -': 'Cible : -',
        'Target: {host} (live telemetry ping)': 'Cible : {host} (ping télémétrie en direct)',
        '{mb} MB · {n} files': '{mb} Mo · {n} fichiers',
    },
    'es': {
        'Nine low-latency optimizations - expand to choose.': 'Nueve optimizaciones de baja latencia: expande para elegir.',
        'Target: -': 'Objetivo: -',
        'Target: {host} (live telemetry ping)': 'Objetivo: {host} (ping de telemetría en vivo)',
        '{mb} MB · {n} files': '{mb} MB · {n} archivos',
    },
    'zh': {
        'Nine low-latency optimizations - expand to choose.': '九项低延迟优化——展开以选择。',
        'Target: -': '目标：-',
        'Target: {host} (live telemetry ping)': '目标：{host}（实时遥测 ping）',
        '{mb} MB · {n} files': '{mb} MB · {n} 个文件',
    },
}
DE_EXTRA.update(_V151_STRINGS['de'])
FR.update(_V151_STRINGS['fr'])
ES.update(_V151_STRINGS['es'])
ZH.update(_V151_STRINGS['zh'])


# ---- v1.5.2: fully translated changelog --------------------------- #
_V152_CHANGELOG: dict[str, dict[str, str]] = {
    'de': {
        'New theme, deeper Boost libraries and a final layout fix': 'Neues Theme, tiefere Boost-Bibliotheken und ein letzter Layout-Fix',
        'Task Manager parity, lighter app, cleaner toggles': 'Task-Manager-Parität, leichtere App, saubere Schalter',
        'Visual and core UI overhaul - public release': 'Visuelle und grundlegende UI-Überholung – öffentliches Release',
        'Real-action audit, Task Manager parity, bundle overhaul': 'Echtaktions-Audit, Task-Manager-Parität, Bundle-Überholung',
        'Languages, help popovers, deeper profiles, polished UI': 'Sprachen, Hilfe-Popovers, tiefere Profile, polierte UI',
        'Deep tweaks, Task Manager parity, Network Suite': 'Tiefe Tweaks, Task-Manager-Parität, Netzwerk-Suite',
        'Profiles, accurate monitor, updates feed': 'Profile, genauer Monitor, Updates-Feed',
        'Five-tab rebuild, toolbox, safety hardening': 'Neuaufbau mit fünf Tabs, Toolbox, Sicherheits-Härtung',
        'Initial release': 'Erste Veröffentlichung',
        'Added the Crimson Obsidian theme - deep charcoal black with rich ruby-red accents - to Settings.': 'Das neue grafisch-rubinrote Theme Crimson Obsidian wurde in den Einstellungen hinzugefügt.',
        'Added the Kernel & Interrupt Latency Tuning library to Low Latency: MSI interrupts for GPU/USB controllers, a stable timer tick and fully responsive cores.': 'Die Bibliothek „Kernel- & Interrupt-Latenz-Tuning“ kam zu Low Latency: MSI-Interrupts für GPU/USB, stabiler Timer-Tick und voll reaktionsfähige Kerne.',
        'Added the Quiet Background & Thermal Comfort library to Chill: background search and telemetry pause, update bandwidth is throttled and PCIe/USB use gentle power saving.': 'Die Bibliothek „Ruhiger Hintergrund & thermischer Komfort“ kam zu Chill: Hintergrundsuche und Telemetrie pausieren, Update-Bandbreite wird gedrosselt und PCIe/USB nutzt sanftes Stromsparen.',
        'Added Disable Multi-Plane Overlay (MPO) to the GPU & Frame Pacing library of Max FPS.': '„Multi-Plane Overlay (MPO) deaktivieren“ wurde zur GPU- & Frame-Pacing-Bibliothek von Max FPS hinzugefügt.',
        'Toolbox gained Rebuild Icon & Thumbnail Cache + Shell Refresh, a one-click fix for blank or broken Explorer icons.': 'Die Toolbox erhielt „Icon- & Thumbnail-Cache neu aufbauen + Shell aktualisieren“ – ein Klick gegen leere oder kaputte Explorer-Symbole.',
        'CPU % now comes from the native PerfOS_Processor counter, the same kernel counter Task Manager displays, and GPU telemetry is read directly from nvml.dll.': 'CPU % kommt jetzt vom nativen PerfOS_Processor-Zähler (derselbe Kernel-Zähler wie im Task-Manager), und GPU-Telemetrie wird direkt aus nvml.dll gelesen.',
        'The packet-target and preset selectors on Network ignore the mouse wheel - only a click changes them.': 'Die Ziel- und Preset-Auswahl im Netzwerk-Tab ignoriert das Mausrad – nur ein Klick ändert sie.',
        'Toolbox and Network no longer start scrolled under the titlebar: identical outer margins and an explicit scroll-to-top every time a page is shown.': 'Toolbox und Netzwerk starten nicht mehr unter die Titelleiste gescrollt: gleiche Außenabstände und ein explizites Scroll-nach-oben bei jedem Anzeigen.',
        'Removed the basic Sound and Display settings buttons from Windows Repair & Quick Actions.': 'Die einfachen Sound- und Anzeige-Schaltflächen wurden aus „Windows-Reparatur & Schnellaktionen“ entfernt.',
        "CPU % is read on Task Manager's own 1-second window and the CPU gauge shows the real boost clock instead of the base frequency.": 'CPU % wird im selben 1-Sekunden-Fenster wie im Task-Manager gelesen, und die CPU-Anzeige zeigt den echten Boost-Takt statt der Basisfrequenz.',
        "GPU % follows Task Manager's method - the busiest single engine instead of a sum - with nvidia-smi for VRAM and temperature.": 'GPU % folgt der Task-Manager-Methode – der beschäftigste einzelne Engine statt einer Summe – mit nvidia-smi für VRAM und Temperatur.',
        'CloudPulse itself is much lighter: GPU, process and temperature polling pause unless Monitor is visible, ping slows down elsewhere and graphs stop repainting off-tab.': 'CloudPulse selbst ist viel leichter: GPU-, Prozess- und Temperaturabfragen pausieren, wenn der Monitor-Tab nicht sichtbar ist, Ping verlangsamt sich anderswo und Diagramme zeichnen nicht neu außerhalb des Tabs.',
        'Toggle switches are a crisp 44x22 pill with a subtle border, one smooth animation and no glow artefacts.': 'Schalter sind jetzt knackige 44x22-Pillen mit feiner Umrandung, einer flüssigen Animation und ohne Glow-Artefakte.',
        'Every description label expands and wraps, so no setting text is clipped in any language.': 'Jedes Beschriftungsfeld dehnt sich und bricht um, damit in keiner Sprache Text abgeschnitten wird.',
        'Removed the redundant selected/off badges next to the Boost and Network toggles.': 'Die überflüssigen selected/off-Badges neben den Boost- und Netzwerk-Schaltern wurden entfernt.',
        'New CloudPulse app icon - a centred cloud and pulse mark in six sizes - used by the window, taskbar, tray and the built exe.': 'Neues CloudPulse-App-Icon – zentrierte Wolke mit Puls in sechs Größen – für Fenster, Taskleiste, Tray und die erstellte exe.',
        'The whole interface is available in six languages: Russian, English, German, French, Spanish and Simplified Chinese.': 'Die gesamte Oberfläche gibt es in sechs Sprachen: Russisch, Englisch, Deutsch, Französisch, Spanisch und vereinfachtes Chinesisch.',
        'Boost shows only the sections of the selected profile, and the network optimizations moved to their own Network card.': 'Boost zeigt nur noch die Bereiche des gewählten Profils, und die Netzwerk-Optimierungen zogen in ihre eigene Netzwerk-Karte.',
        'Network Optimizer & Anti-Lag card, a region-grouped server radar, eight DNS providers, a power-plan switcher and a live RAM optimizer in Toolbox.': 'Netzwerk-Optimierer & Anti-Lag-Karte, regionsgruppierter Server-Radar, acht DNS-Anbieter, ein Energiesparplan-Wechsler und ein Live-RAM-Optimierer in der Toolbox.',
        'Monitor shows large centred gauge values, full-width gauges and a process inspector with labelled columns.': 'Der Monitor zeigt große zentrierte Messwerte, Anzeigen über die volle Breite und einen Prozess-Inspektor mit beschrifteten Spalten.',
        'Settings gained two themes, three accent colours, a drag-only opacity slider and a configuration backup card.': 'Die Einstellungen erhielten zwei Themes, drei Akzentfarben, einen Deckkraft-Regler nur zum Ziehen und eine Konfigurations-Backup-Karte.',
        'Two PDH decoding bugs that could make CPU and GPU readings zero were fixed.': 'Zwei PDH-Dekodierungsfehler, die CPU- und GPU-Werte auf null setzen konnten, wurden behoben.',
        'The redundant Custom profile, the Startup Manager, the Power Timer and the PC specs card were removed.': 'Das überflüssige Custom-Profil, der Autostart-Manager, der Energie-Timer und die PC-Specs-Karte wurden entfernt.',
        'Administrator detection with a one-click Restart as Administrator banner, and every row now reports Applied or Requires Admin.': 'Administrator-Erkennung mit Ein-Klick-„Als Administrator neu starten“-Banner, und jede Zeile meldet jetzt Angewendet oder Administrator nötig.',
        'Boost was rebuilt around real optimization bundles with a help popover on each, and four more FPS tweaks were added.': 'Boost wurde um echte Optimierungs-Bundles mit je einem Hilfe-Popover neu gebaut, vier weitere FPS-Tweaks kamen dazu.',
        'Network tab: 1-click Gaming Network Boost, Smart DNS Optimizer, stack repair and a 20-packet loss check.': 'Netzwerk-Tab: 1-Klick-Gaming-Netzwerk-Boost, Smart-DNS-Optimierer, Stack-Reparatur und ein 20-Paket-Verlusttest.',
        'Telemetry moved closer to Task Manager, and the Monitor gauges and process cards were polished.': 'Die Telemetrie näherte sich dem Task-Manager, Monitor-Anzeigen und Prozesskarten wurden poliert.',
        'Updates became a release timeline with badges, dates and tagged changes.': 'Updates wurde zu einer Release-Timeline mit Badges, Daten und getaggten Änderungen.',
        'The empty network chart and header pill were removed, and Restore Defaults now restarts disabled services.': 'Das leere Netzwerkdiagramm und die Header-Pille wurden entfernt, und Standard wiederherstellen startet deaktivierte Dienste neu.',
        'A localisation engine with Russian, English and German, switchable live in Settings.': 'Eine Lokalisierungs-Engine mit Russisch, Englisch und Deutsch, live in den Einstellungen umschaltbar.',
        'Human-friendly help popovers on every tweak and utility.': 'Verständliche Hilfe-Popovers bei jedem Tweak und Tool.',
        'Mini Mode was removed for a clean 980x660 window with a Settings gear.': 'Mini-Modus entfernt für ein klares 980x660-Fenster mit Einstellungs-Zahnrad.',
        'Five themes, four deep Max FPS optimizations and a Monitor with four arc gauges.': 'Fünf Themes, vier tiefe Max-FPS-Optimierungen und ein Monitor mit vier Bogenanzeigen.',
        'Network got more servers and a DNS optimizer; Toolbox got a cache breakdown, Explorer restart and health check.': 'Netzwerk bekam mehr Server und einen DNS-Optimierer; Toolbox eine Cache-Aufschlüsselung, Explorer-Neustart und Gesundheitscheck.',
        'Max FPS grew to ten real optimizations and the Network Suite was introduced.': 'Max FPS wuchs auf zehn echte Optimierungen, die Netzwerk-Suite kam dazu.',
        'Monitor overhaul: Task Manager-style CPU and RAM accuracy, arc gauges and a modern process list.': 'Monitor-Überholung: CPU- und RAM-Genauigkeit wie im Task-Manager, Bogenanzeigen und eine moderne Prozessliste.',
        'UI polish: refined spacing, borders, hover states and smoother animations.': 'UI-Politur: feinere Abstände, Ränder, Hover-Zustände und flüssigere Animationen.',
        'Four customizable profiles with per-tweak toggles, an Updates tab and a compact Settings gear.': 'Vier anpassbare Profile mit Schaltern pro Tweak, ein Updates-Tab und ein kompaktes Einstellungs-Zahnrad.',
        'More accurate CPU, RAM, GPU and network metrics with smoother charts.': 'Genauere CPU-, RAM-, GPU- und Netzwerkwerte mit flüssigeren Diagrammen.',
        'The Boost / Monitor / Network / Toolbox / Settings layout with pill tabs.': 'Das Boost / Monitor / Netzwerk / Toolbox / Einstellungen-Layout mit Pillen-Tabs.',
        'Mini Mode, switchable themes, a tray icon and the Alt+G hotkey.': 'Mini-Modus, wechselbare Themes, Tray-Icon und der Alt+G-Hotkey.',
        'Cache cleaner, startup manager, power countdown and power-plan switcher.': 'Cache-Reiniger, Autostart-Manager, Energie-Countdown und Energiesparplan-Wechsler.',
        'Basic boost toggles with reversible Apply and Restore.': 'Basis-Boost-Schalter mit umkehrbarem Anwenden und Wiederherstellen.',
        'Live CPU, RAM and GPU telemetry with a simple ping radar.': 'Live-CPU-, RAM- und GPU-Telemetrie mit einem einfachen Ping-Radar.',
        'Read-only preview mode and a central safety guard.': 'Nur-Lese-Vorschaumodus und eine zentrale Sicherheitsabsicherung.',
        'LATEST': 'AKTUELL',
        'PUBLIC': 'ÖFFENTLICH',
        'FIX': 'FIX',
        'BETA PREP': 'BETA',
    },
    'fr': {
        'New theme, deeper Boost libraries and a final layout fix': 'Nouveau thème, bibliothèques Boost plus profondes et dernier correctif de mise en page',
        'Task Manager parity, lighter app, cleaner toggles': 'Parité avec le Gestionnaire des tâches, application plus légère, interrupteurs plus nets',
        'Visual and core UI overhaul - public release': "Refonte visuelle et de l'interface - version publique",
        'Real-action audit, Task Manager parity, bundle overhaul': 'Audit des actions réelles, parité Gestionnaire des tâches, refonte des ensembles',
        'Languages, help popovers, deeper profiles, polished UI': "Langues, bulles d'aide, profils plus profonds, interface polie",
        'Deep tweaks, Task Manager parity, Network Suite': 'Réglages profonds, parité Gestionnaire des tâches, suite réseau',
        'Profiles, accurate monitor, updates feed': 'Profils, moniteur précis, fil des mises à jour',
        'Five-tab rebuild, toolbox, safety hardening': 'Reconstruction en cinq onglets, boîte à outils, sécurité renforcée',
        'Initial release': 'Version initiale',
        'Added the Crimson Obsidian theme - deep charcoal black with rich ruby-red accents - to Settings.': 'Le nouveau thème graphito-rubis Crimson Obsidian a été ajouté aux Paramètres.',
        'Added the Kernel & Interrupt Latency Tuning library to Low Latency: MSI interrupts for GPU/USB controllers, a stable timer tick and fully responsive cores.': 'La bibliothèque « Réglage de la latence du noyau et des interruptions » rejoint Low Latency : interruptions MSI pour GPU/USB, tick de minuterie stable et cœurs pleinement réactifs.',
        'Added the Quiet Background & Thermal Comfort library to Chill: background search and telemetry pause, update bandwidth is throttled and PCIe/USB use gentle power saving.': "La bibliothèque « Arrière-plan silencieux et confort thermique » rejoint Chill : mise en pause de la recherche et de la télémétrie en arrière-plan, bande passante des mises à jour limitée et économie d'énergie douce PCIe/USB.",
        'Added Disable Multi-Plane Overlay (MPO) to the GPU & Frame Pacing library of Max FPS.': '« Désactiver Multi-Plane Overlay (MPO) » a été ajouté à la bibliothèque GPU et régularité des images de Max FPS.',
        'Toolbox gained Rebuild Icon & Thumbnail Cache + Shell Refresh, a one-click fix for blank or broken Explorer icons.': "La Boîte à outils accueille « Reconstruire le cache d'icônes et de vignettes + rafraîchir le shell », un correctif en un clic pour les icônes vides ou cassées de l'Explorateur.",
        'CPU % now comes from the native PerfOS_Processor counter, the same kernel counter Task Manager displays, and GPU telemetry is read directly from nvml.dll.': 'Le CPU % vient désormais du compteur natif PerfOS_Processor (le même compteur noyau que le Gestionnaire des tâches), et la télémétrie GPU est lue directement depuis nvml.dll.',
        'The packet-target and preset selectors on Network ignore the mouse wheel - only a click changes them.': 'Les sélecteurs de cible de paquets et de préréglages du réseau ignorent la molette - seul un clic les change.',
        'Toolbox and Network no longer start scrolled under the titlebar: identical outer margins and an explicit scroll-to-top every time a page is shown.': "Boîte à outils et Réseau ne s'ouvrent plus défilés sous la barre de titre : marges extérieures identiques et retour en haut explicite à chaque affichage.",
        'Removed the basic Sound and Display settings buttons from Windows Repair & Quick Actions.': 'Les boutons de base Son et Affichage ont été retirés de Réparation Windows et actions rapides.',
        "CPU % is read on Task Manager's own 1-second window and the CPU gauge shows the real boost clock instead of the base frequency.": "Le CPU % est lu dans la même fenêtre d'une seconde que le Gestionnaire des tâches, et la jauge CPU affiche la vraie fréquence boost au lieu de la fréquence de base.",
        "GPU % follows Task Manager's method - the busiest single engine instead of a sum - with nvidia-smi for VRAM and temperature.": "Le GPU % suit la méthode du Gestionnaire des tâches - le moteur unique le plus chargé au lieu d'une somme - avec nvidia-smi pour la VRAM et la température.",
        'CloudPulse itself is much lighter: GPU, process and temperature polling pause unless Monitor is visible, ping slows down elsewhere and graphs stop repainting off-tab.': "CloudPulse est bien plus léger : l'interrogation GPU, processus et température se met en pause quand Monitor n'est pas visible, le ping ralentit ailleurs et les graphiques ne se redessinent plus hors onglet.",
        'Toggle switches are a crisp 44x22 pill with a subtle border, one smooth animation and no glow artefacts.': 'Les interrupteurs sont de nets pilules 44x22 avec une bordure discrète, une seule animation fluide et aucun artefact de lueur.',
        'Every description label expands and wraps, so no setting text is clipped in any language.': "Chaque libellé de description s'étend et se coupe en lignes, donc aucun texte de réglage n'est tronqué dans aucune langue.",
        'Removed the redundant selected/off badges next to the Boost and Network toggles.': 'Les badges selected/off redondants à côté des interrupteurs Boost et Réseau ont été supprimés.',
        'New CloudPulse app icon - a centred cloud and pulse mark in six sizes - used by the window, taskbar, tray and the built exe.': "Nouvelle icône CloudPulse - un nuage centré avec un pouls en six tailles - pour la fenêtre, la barre des tâches, la zone de notification et l'exe généré.",
        'The whole interface is available in six languages: Russian, English, German, French, Spanish and Simplified Chinese.': "Toute l'interface est disponible en six langues : russe, anglais, allemand, français, espagnol et chinois simplifié.",
        'Boost shows only the sections of the selected profile, and the network optimizations moved to their own Network card.': "Boost n'affiche que les sections du profil sélectionné, et les optimisations réseau ont déménagé dans leur propre carte Réseau.",
        'Network Optimizer & Anti-Lag card, a region-grouped server radar, eight DNS providers, a power-plan switcher and a live RAM optimizer in Toolbox.': "Carte Optimiseur réseau et anti-lag, radar de serveurs groupés par région, huit fournisseurs DNS, sélecteur de plan d'alimentation et optimiseur RAM en direct dans la Boîte à outils.",
        'Monitor shows large centred gauge values, full-width gauges and a process inspector with labelled columns.': 'Monitor affiche de grandes valeurs centrées dans les jauges, des jauges pleine largeur et un inspecteur de processus à colonnes étiquetées.',
        'Settings gained two themes, three accent colours, a drag-only opacity slider and a configuration backup card.': "Les Paramètres gagnent deux thèmes, trois couleurs d'accent, un curseur d'opacité réservé au glisser et une carte de sauvegarde de configuration.",
        'Two PDH decoding bugs that could make CPU and GPU readings zero were fixed.': 'Deux bugs de décodage PDH qui pouvaient mettre les valeurs CPU et GPU à zéro ont été corrigés.',
        'The redundant Custom profile, the Startup Manager, the Power Timer and the PC specs card were removed.': "Le profil Custom redondant, le Gestionnaire de démarrage, le Minuteur d'alimentation et la carte des specs PC ont été supprimés.",
        'Administrator detection with a one-click Restart as Administrator banner, and every row now reports Applied or Requires Admin.': "Détection d'administrateur avec la bannière « Redémarrer en administrateur » en un clic, et chaque ligne indique Appliqué ou Administrateur requis.",
        'Boost was rebuilt around real optimization bundles with a help popover on each, and four more FPS tweaks were added.': "Boost reconstruit autour de vrais ensembles d'optimisation avec une bulle d'aide sur chacun, plus quatre réglages FPS supplémentaires.",
        'Network tab: 1-click Gaming Network Boost, Smart DNS Optimizer, stack repair and a 20-packet loss check.': 'Onglet Réseau : boost réseau gaming en un clic, optimiseur DNS intelligent, réparation de la pile et test de perte sur 20 paquets.',
        'Telemetry moved closer to Task Manager, and the Monitor gauges and process cards were polished.': 'La télémétrie se rapproche du Gestionnaire des tâches, jauges et cartes de processus du Monitor polies.',
        'Updates became a release timeline with badges, dates and tagged changes.': 'Updates devient une chronologie des versions avec badges, dates et changements étiquetés.',
        'The empty network chart and header pill were removed, and Restore Defaults now restarts disabled services.': "Le graphique réseau vide et la pilule d'en-tête ont été retirés, et Restaurer les valeurs par défaut redémarre les services désactivés.",
        'A localisation engine with Russian, English and German, switchable live in Settings.': 'Un moteur de localisation avec russe, anglais et allemand, commutable en direct dans les Paramètres.',
        'Human-friendly help popovers on every tweak and utility.': "Des bulles d'aide claires sur chaque réglage et outil.",
        'Mini Mode was removed for a clean 980x660 window with a Settings gear.': "Mini Mode supprimé pour une fenêtre propre 980x660 avec l'engrenage des Paramètres.",
        'Five themes, four deep Max FPS optimizations and a Monitor with four arc gauges.': 'Cinq thèmes, quatre optimisations Max FPS profondes et un Monitor à quatre jauges en arc.',
        'Network got more servers and a DNS optimizer; Toolbox got a cache breakdown, Explorer restart and health check.': "Le réseau gagne des serveurs et un optimiseur DNS ; la Boîte à outils un détail du cache, le redémarrage de l'Explorateur et un contrôle de santé.",
        'Max FPS grew to ten real optimizations and the Network Suite was introduced.': 'Max FPS passe à dix vraies optimisations et la suite réseau arrive.',
        'Monitor overhaul: Task Manager-style CPU and RAM accuracy, arc gauges and a modern process list.': 'Refonte du Monitor : précision CPU et RAM façon Gestionnaire des tâches, jauges en arc et liste de processus moderne.',
        'UI polish: refined spacing, borders, hover states and smoother animations.': "Polissage de l'interface : espacements, bordures, états de survol et animations plus fluides.",
        'Four customizable profiles with per-tweak toggles, an Updates tab and a compact Settings gear.': 'Quatre profils personnalisables avec interrupteurs par réglage, un onglet Updates et un engrenage de réglages compact.',
        'More accurate CPU, RAM, GPU and network metrics with smoother charts.': 'Des métriques CPU, RAM, GPU et réseau plus précises avec des graphiques plus fluides.',
        'The Boost / Monitor / Network / Toolbox / Settings layout with pill tabs.': 'La disposition Boost / Monitor / Réseau / Boîte à outils / Paramètres avec onglets pilules.',
        'Mini Mode, switchable themes, a tray icon and the Alt+G hotkey.': 'Mini Mode, thèmes commutables, icône de zone de notification et raccourci Alt+G.',
        'Cache cleaner, startup manager, power countdown and power-plan switcher.': "Nettoyeur de cache, gestionnaire de démarrage, compte à rebours d'alimentation et sélecteur de plan d'alimentation.",
        'Basic boost toggles with reversible Apply and Restore.': 'Interrupteurs de boost de base avec Appliquer et Restaurer réversibles.',
        'Live CPU, RAM and GPU telemetry with a simple ping radar.': 'Télémétrie CPU, RAM et GPU en direct avec un radar ping simple.',
        'Read-only preview mode and a central safety guard.': 'Mode aperçu en lecture seule et garde de sécurité central.',
        'LATEST': 'DERNIÈRE',
        'PUBLIC': 'PUBLIQUE',
        'FIX': 'CORRECTIF',
        'BETA PREP': 'BÊTA',
    },
    'es': {
        'New theme, deeper Boost libraries and a final layout fix': 'Nuevo tema, bibliotecas Boost más profundas y arreglo final de diseño',
        'Task Manager parity, lighter app, cleaner toggles': 'Paridad con el Administrador de tareas, app más ligera, interruptores más limpios',
        'Visual and core UI overhaul - public release': 'Renovación visual y de núcleo de la interfaz: lanzamiento público',
        'Real-action audit, Task Manager parity, bundle overhaul': 'Auditoría de acciones reales, paridad con el Administrador de tareas, renovación de paquetes',
        'Languages, help popovers, deeper profiles, polished UI': 'Idiomas, burbujas de ayuda, perfiles más profundos, interfaz pulida',
        'Deep tweaks, Task Manager parity, Network Suite': 'Ajustes profundos, paridad con el Administrador de tareas, suite de red',
        'Profiles, accurate monitor, updates feed': 'Perfiles, monitor preciso, feed de actualizaciones',
        'Five-tab rebuild, toolbox, safety hardening': 'Reconstrucción de cinco pestañas, caja de herramientas, seguridad reforzada',
        'Initial release': 'Lanzamiento inicial',
        'Added the Crimson Obsidian theme - deep charcoal black with rich ruby-red accents - to Settings.': 'Se añadió el nuevo tema grafito-rubí Crimson Obsidian en Ajustes.',
        'Added the Kernel & Interrupt Latency Tuning library to Low Latency: MSI interrupts for GPU/USB controllers, a stable timer tick and fully responsive cores.': 'La biblioteca «Ajuste de latencia del kernel e interrupciones» llega a Low Latency: interrupciones MSI para GPU/USB, tick del temporizador estable y núcleos totalmente reactivos.',
        'Added the Quiet Background & Thermal Comfort library to Chill: background search and telemetry pause, update bandwidth is throttled and PCIe/USB use gentle power saving.': 'La biblioteca «Fondo silencioso y confort térmico» llega a Chill: pausa de búsqueda y telemetría en segundo plano, ancho de banda de actualizaciones limitado y ahorro de energía suave en PCIe/USB.',
        'Added Disable Multi-Plane Overlay (MPO) to the GPU & Frame Pacing library of Max FPS.': 'Se añadió «Desactivar Multi-Plane Overlay (MPO)» a la biblioteca GPU y estabilidad de fotogramas de Max FPS.',
        'Toolbox gained Rebuild Icon & Thumbnail Cache + Shell Refresh, a one-click fix for blank or broken Explorer icons.': 'La caja de herramientas incorpora «Reconstruir caché de iconos y miniaturas + refrescar shell», un arreglo en un clic para iconos vacíos o rotos del Explorador.',
        'CPU % now comes from the native PerfOS_Processor counter, the same kernel counter Task Manager displays, and GPU telemetry is read directly from nvml.dll.': 'El CPU % ahora viene del contador nativo PerfOS_Processor (el mismo contador del kernel que muestra el Administrador de tareas) y la telemetría GPU se lee directamente de nvml.dll.',
        'The packet-target and preset selectors on Network ignore the mouse wheel - only a click changes them.': 'Los selectores de objetivo de paquetes y de presets de Red ignoran la rueda del ratón: solo cambian con un clic.',
        'Toolbox and Network no longer start scrolled under the titlebar: identical outer margins and an explicit scroll-to-top every time a page is shown.': 'Caja de herramientas y Red ya no se abren desplazadas bajo la barra de título: márgenes exteriores idénticos y vuelta arriba explícita cada vez que se muestra la página.',
        'Removed the basic Sound and Display settings buttons from Windows Repair & Quick Actions.': 'Se quitaron los botones básicos de Sonido y Pantalla de Reparación de Windows y acciones rápidas.',
        "CPU % is read on Task Manager's own 1-second window and the CPU gauge shows the real boost clock instead of the base frequency.": 'El CPU % se lee en la misma ventana de 1 segundo que el Administrador de tareas, y el medidor de CPU muestra la frecuencia boost real en vez de la base.',
        "GPU % follows Task Manager's method - the busiest single engine instead of a sum - with nvidia-smi for VRAM and temperature.": 'El GPU % sigue el método del Administrador de tareas: el motor único más ocupado en vez de una suma, con nvidia-smi para VRAM y temperatura.',
        'CloudPulse itself is much lighter: GPU, process and temperature polling pause unless Monitor is visible, ping slows down elsewhere and graphs stop repainting off-tab.': 'CloudPulse es mucho más ligero: el sondeo de GPU, procesos y temperatura se pausa si Monitor no está visible, el ping baja de ritmo en el resto y los gráficos dejan de repintarse fuera de la pestaña.',
        'Toggle switches are a crisp 44x22 pill with a subtle border, one smooth animation and no glow artefacts.': 'Los interruptores son píldoras 44x22 nítidas con borde sutil, una sola animación fluida y sin artefactos de brillo.',
        'Every description label expands and wraps, so no setting text is clipped in any language.': 'Cada etiqueta de descripción se expande y ajusta, así que ningún texto de ajustes se recorta en ningún idioma.',
        'Removed the redundant selected/off badges next to the Boost and Network toggles.': 'Se quitaron las insignias redundantes selected/off junto a los interruptores de Boost y Red.',
        'New CloudPulse app icon - a centred cloud and pulse mark in six sizes - used by the window, taskbar, tray and the built exe.': 'Nuevo icono de CloudPulse: nube centrada con pulso en seis tamaños, para ventana, barra de tareas, bandeja y el exe generado.',
        'The whole interface is available in six languages: Russian, English, German, French, Spanish and Simplified Chinese.': 'Toda la interfaz está disponible en seis idiomas: ruso, inglés, alemán, francés, español y chino simplificado.',
        'Boost shows only the sections of the selected profile, and the network optimizations moved to their own Network card.': 'Boost muestra solo las secciones del perfil seleccionado, y las optimizaciones de red pasaron a su propia tarjeta de Red.',
        'Network Optimizer & Anti-Lag card, a region-grouped server radar, eight DNS providers, a power-plan switcher and a live RAM optimizer in Toolbox.': 'Tarjeta Optimizador de red y anti-lag, radar de servidores agrupado por región, ocho proveedores DNS, selector de plan de energía y optimizador de RAM en vivo en la caja de herramientas.',
        'Monitor shows large centred gauge values, full-width gauges and a process inspector with labelled columns.': 'Monitor muestra valores grandes centrados en los medidores, medidores a todo el ancho y un inspector de procesos con columnas etiquetadas.',
        'Settings gained two themes, three accent colours, a drag-only opacity slider and a configuration backup card.': 'Ajustes ganó dos temas, tres colores de acento, un deslizador de opacidad solo para arrastrar y una tarjeta de copia de configuración.',
        'Two PDH decoding bugs that could make CPU and GPU readings zero were fixed.': 'Se corrigieron dos fallos de decodificación PDH que podían dejar a cero las lecturas de CPU y GPU.',
        'The redundant Custom profile, the Startup Manager, the Power Timer and the PC specs card were removed.': 'Se eliminaron el perfil Custom redundante, el Gestor de inicio, el Temporizador de energía y la tarjeta de specs del PC.',
        'Administrator detection with a one-click Restart as Administrator banner, and every row now reports Applied or Requires Admin.': 'Detección de administrador con banner «Reiniciar como administrador» en un clic, y cada fila informa Aplicado o Requiere admin.',
        'Boost was rebuilt around real optimization bundles with a help popover on each, and four more FPS tweaks were added.': 'Boost reconstruido con paquetes reales de optimización y burbuja de ayuda en cada uno; se añadieron cuatro ajustes FPS más.',
        'Network tab: 1-click Gaming Network Boost, Smart DNS Optimizer, stack repair and a 20-packet loss check.': 'Pestaña Red: boost de red gaming en un clic, optimizador DNS inteligente, reparación de pila y prueba de pérdida de 20 paquetes.',
        'Telemetry moved closer to Task Manager, and the Monitor gauges and process cards were polished.': 'La telemetría se acercó al Administrador de tareas y se pulieron medidores y tarjetas del Monitor.',
        'Updates became a release timeline with badges, dates and tagged changes.': 'Updates pasó a ser una línea de tiempo con insignias, fechas y cambios etiquetados.',
        'The empty network chart and header pill were removed, and Restore Defaults now restarts disabled services.': 'Se quitaron el gráfico de red vacío y la píldora de cabecera; Restaurar valores predeterminados reinicia servicios desactivados.',
        'A localisation engine with Russian, English and German, switchable live in Settings.': 'Un motor de localización con ruso, inglés y alemán, cambiable en vivo en Ajustes.',
        'Human-friendly help popovers on every tweak and utility.': 'Burbujas de ayuda claras en cada ajuste y utilidad.',
        'Mini Mode was removed for a clean 980x660 window with a Settings gear.': 'Se eliminó Mini Mode para una ventana limpia de 980x660 con el engranaje de Ajustes.',
        'Five themes, four deep Max FPS optimizations and a Monitor with four arc gauges.': 'Cinco temas, cuatro optimizaciones profundas de Max FPS y un Monitor con cuatro medidores de arco.',
        'Network got more servers and a DNS optimizer; Toolbox got a cache breakdown, Explorer restart and health check.': 'La Red ganó más servidores y un optimizador DNS; la caja de herramientas, desglose de caché, reinicio del Explorador y comprobación de salud.',
        'Max FPS grew to ten real optimizations and the Network Suite was introduced.': 'Max FPS llegó a diez optimizaciones reales y se presentó la suite de Red.',
        'Monitor overhaul: Task Manager-style CPU and RAM accuracy, arc gauges and a modern process list.': 'Renovación de Monitor: precisión de CPU y RAM estilo Administrador de tareas, medidores de arco y una lista de procesos moderna.',
        'UI polish: refined spacing, borders, hover states and smoother animations.': 'Pulido de UI: espaciados, bordes, estados hover y animaciones más suaves.',
        'Four customizable profiles with per-tweak toggles, an Updates tab and a compact Settings gear.': 'Cuatro perfiles personalizables con interruptores por ajuste, pestaña Updates y un engranaje de ajustes compacto.',
        'More accurate CPU, RAM, GPU and network metrics with smoother charts.': 'Métricas de CPU, RAM, GPU y red más precisas con gráficos más suaves.',
        'The Boost / Monitor / Network / Toolbox / Settings layout with pill tabs.': 'La disposición Boost / Monitor / Red / Caja de herramientas / Ajustes con pestañas píldora.',
        'Mini Mode, switchable themes, a tray icon and the Alt+G hotkey.': 'Mini Mode, temas cambiables, icono en la bandeja y atajo Alt+G.',
        'Cache cleaner, startup manager, power countdown and power-plan switcher.': 'Limpiador de caché, gestor de inicio, cuenta atrás de energía y selector de plan de energía.',
        'Basic boost toggles with reversible Apply and Restore.': 'Interruptores básicos de boost con Aplicar y Restaurar reversibles.',
        'Live CPU, RAM and GPU telemetry with a simple ping radar.': 'Telemetría en vivo de CPU, RAM y GPU con un radar ping simple.',
        'Read-only preview mode and a central safety guard.': 'Modo de vista previa de solo lectura y guarda central de seguridad.',
        'LATEST': 'ÚLTIMA',
        'PUBLIC': 'PÚBLICA',
        'FIX': 'CORRECCIÓN',
        'BETA PREP': 'BETA',
    },
    'zh': {
        'New theme, deeper Boost libraries and a final layout fix': '新主题、更深的 Boost 优化库与最终布局修复',
        'Task Manager parity, lighter app, cleaner toggles': '与任务管理器一致、应用更轻量、开关更简洁',
        'Visual and core UI overhaul - public release': '界面与核心全面升级——正式发布',
        'Real-action audit, Task Manager parity, bundle overhaul': '真实操作审查、任务管理器一致、优化包重构',
        'Languages, help popovers, deeper profiles, polished UI': '多语言、帮助气泡、更深的配置与打磨界面',
        'Deep tweaks, Task Manager parity, Network Suite': '深度优化、任务管理器一致、网络套件',
        'Profiles, accurate monitor, updates feed': '配置、精确监控、更新动态',
        'Five-tab rebuild, toolbox, safety hardening': '五个标签页重构、工具箱、安全加固',
        'Initial release': '首个版本',
        'Added the Crimson Obsidian theme - deep charcoal black with rich ruby-red accents - to Settings.': '在设置中新增石墨-红宝石配色主题 Crimson Obsidian。',
        'Added the Kernel & Interrupt Latency Tuning library to Low Latency: MSI interrupts for GPU/USB controllers, a stable timer tick and fully responsive cores.': '为 Low Latency 新增「内核与中断延迟调优」库：GPU/USB 控制器的 MSI 中断、稳定的计时器滴答和完全响应的核心。',
        'Added the Quiet Background & Thermal Comfort library to Chill: background search and telemetry pause, update bandwidth is throttled and PCIe/USB use gentle power saving.': '为 Chill 新增「安静后台与热舒适」库：后台搜索与遥测暂停、更新带宽限速，并以温和方式节省 PCIe/USB 电力。',
        'Added Disable Multi-Plane Overlay (MPO) to the GPU & Frame Pacing library of Max FPS.': '在 Max FPS 的 GPU 与帧稳定库中新增「禁用多平面叠加 (MPO)」。',
        'Toolbox gained Rebuild Icon & Thumbnail Cache + Shell Refresh, a one-click fix for blank or broken Explorer icons.': '工具箱新增「重建图标与缩略图缓存 + 刷新资源管理器」，一键修复空白或损坏的资源管理器图标。',
        'CPU % now comes from the native PerfOS_Processor counter, the same kernel counter Task Manager displays, and GPU telemetry is read directly from nvml.dll.': 'CPU % 现在来自原生 PerfOS_Processor 计数器（任务管理器显示的同一内核计数器），GPU 遥测直接读取 nvml.dll。',
        'The packet-target and preset selectors on Network ignore the mouse wheel - only a click changes them.': '网络页的数据包目标和预设选择器忽略鼠标滚轮，只有点击才会改变。',
        'Toolbox and Network no longer start scrolled under the titlebar: identical outer margins and an explicit scroll-to-top every time a page is shown.': '工具箱和网络页不再在标题栏下滚动打开：统一的外边距，并在每次显示页面时显式回到顶部。',
        'Removed the basic Sound and Display settings buttons from Windows Repair & Quick Actions.': '从 Windows 修复与快捷操作中移除基础的音效与显示设置按钮。',
        "CPU % is read on Task Manager's own 1-second window and the CPU gauge shows the real boost clock instead of the base frequency.": 'CPU % 在与任务管理器相同的 1 秒窗口内读取，CPU 仪表显示真实加速频率而非基础频率。',
        "GPU % follows Task Manager's method - the busiest single engine instead of a sum - with nvidia-smi for VRAM and temperature.": 'GPU % 遵循任务管理器的方法：取最繁忙的单个引擎而非求和，并用 nvidia-smi 提供显存和温度。',
        'CloudPulse itself is much lighter: GPU, process and temperature polling pause unless Monitor is visible, ping slows down elsewhere and graphs stop repainting off-tab.': 'CloudPulse 本身更轻量：监控页不可见时暂停 GPU、进程和温度轮询，其他位置降低 ping 频率，图表不在当前标签页时停止重绘。',
        'Toggle switches are a crisp 44x22 pill with a subtle border, one smooth animation and no glow artefacts.': '开关改为清晰的 44x22 胶囊形，带细微边框、单一流畅动画且无光晕伪影。',
        'Every description label expands and wraps, so no setting text is clipped in any language.': '每个描述标签都会自动换行并拉伸，任何语言下都不会被截断。',
        'Removed the redundant selected/off badges next to the Boost and Network toggles.': '移除 Boost 和网络开关旁多余的 selected/off 徽章。',
        'New CloudPulse app icon - a centred cloud and pulse mark in six sizes - used by the window, taskbar, tray and the built exe.': '新的 CloudPulse 应用图标——居中的云朵与脉冲标记，六种尺寸——用于窗口、任务栏、托盘和生成的 exe。',
        'The whole interface is available in six languages: Russian, English, German, French, Spanish and Simplified Chinese.': '整个界面支持六种语言：俄语、英语、德语、法语、西班牙语和简体中文。',
        'Boost shows only the sections of the selected profile, and the network optimizations moved to their own Network card.': 'Boost 只显示所选配置的区块，网络优化移到独立的网络卡片。',
        'Network Optimizer & Anti-Lag card, a region-grouped server radar, eight DNS providers, a power-plan switcher and a live RAM optimizer in Toolbox.': '网络加速器与防延迟卡片、按区域分组的服务器雷达、八个 DNS 服务商、电源计划切换器和工具箱中的实时内存优化器。',
        'Monitor shows large centred gauge values, full-width gauges and a process inspector with labelled columns.': '监控页显示居中的大号仪表数值、全宽仪表以及带列标题的进程检查器。',
        'Settings gained two themes, three accent colours, a drag-only opacity slider and a configuration backup card.': '设置为两套主题、三种强调色、仅可拖动的透明度滑块和配置备份卡片。',
        'Two PDH decoding bugs that could make CPU and GPU readings zero were fixed.': '修复了两个可能导致 CPU 和 GPU 读数为零的 PDH 解码错误。',
        'The redundant Custom profile, the Startup Manager, the Power Timer and the PC specs card were removed.': '移除了多余的 Custom 配置、启动项管理器、电源计时器和 PC 配置信息卡片。',
        'Administrator detection with a one-click Restart as Administrator banner, and every row now reports Applied or Requires Admin.': '管理员检测与一键「以管理员身份重启」横幅，每行都会报告已应用或需要管理员。',
        'Boost was rebuilt around real optimization bundles with a help popover on each, and four more FPS tweaks were added.': 'Boost 以真实优化包重建，每个都带帮助气泡，并新增四项 FPS 优化。',
        'Network tab: 1-click Gaming Network Boost, Smart DNS Optimizer, stack repair and a 20-packet loss check.': '网络页：一键游戏网络加速、智能 DNS 优化器、网络栈修复和 20 包丢包检测。',
        'Telemetry moved closer to Task Manager, and the Monitor gauges and process cards were polished.': '遥测更接近任务管理器，监控仪表与进程卡片得到打磨。',
        'Updates became a release timeline with badges, dates and tagged changes.': '更新页变为带徽章、日期和标签化变更的版本时间线。',
        'The empty network chart and header pill were removed, and Restore Defaults now restarts disabled services.': '移除空的网络图表与标题胶囊，恢复默认现在会重启被禁用的服务。',
        'A localisation engine with Russian, English and German, switchable live in Settings.': '支持俄语、英语和德语的本地化引擎，可在设置中即时切换。',
        'Human-friendly help popovers on every tweak and utility.': '每个优化项和工具都有通俗的帮助气泡。',
        'Mini Mode was removed for a clean 980x660 window with a Settings gear.': '移除 Mini Mode，改为简洁的 980x660 窗口与设置齿轮。',
        'Five themes, four deep Max FPS optimizations and a Monitor with four arc gauges.': '五套主题、四项深度 Max FPS 优化以及带四个弧形仪表的监控页。',
        'Network got more servers and a DNS optimizer; Toolbox got a cache breakdown, Explorer restart and health check.': '网络页新增服务器和 DNS 优化器；工具箱新增缓存明细、资源管理器重启和健康检查。',
        'Max FPS grew to ten real optimizations and the Network Suite was introduced.': 'Max FPS 扩展到十项真实优化，并推出网络套件。',
        'Monitor overhaul: Task Manager-style CPU and RAM accuracy, arc gauges and a modern process list.': '监控页重构：任务管理器级别的 CPU 与内存精度、弧形仪表和现代进程列表。',
        'UI polish: refined spacing, borders, hover states and smoother animations.': '界面打磨：更精细的间距、边框、悬停状态和更流畅的动画。',
        'Four customizable profiles with per-tweak toggles, an Updates tab and a compact Settings gear.': '四个可自定义配置，带逐项开关、更新标签页和紧凑的设置齿轮。',
        'More accurate CPU, RAM, GPU and network metrics with smoother charts.': '更准确的 CPU、内存、GPU 和网络指标，图表更流畅。',
        'The Boost / Monitor / Network / Toolbox / Settings layout with pill tabs.': 'Boost / 监控 / 网络 / 工具箱 / 设置 五标签布局与胶囊式标签。',
        'Mini Mode, switchable themes, a tray icon and the Alt+G hotkey.': 'Mini Mode、可切换主题、托盘图标和 Alt+G 快捷键。',
        'Cache cleaner, startup manager, power countdown and power-plan switcher.': '缓存清理、启动项管理、电源倒计时和电源计划切换。',
        'Basic boost toggles with reversible Apply and Restore.': '基础加速开关，支持可逆的应用与恢复。',
        'Live CPU, RAM and GPU telemetry with a simple ping radar.': '实时 CPU、内存和 GPU 遥测与简单的 ping 雷达。',
        'Read-only preview mode and a central safety guard.': '只读预览模式和中央安全防护。',
        'LATEST': '最新',
        'PUBLIC': '公开发布',
        'FIX': '修复版',
        'BETA PREP': '测试准备',
    },
}
DE_EXTRA.update(_V152_CHANGELOG['de'])
FR.update(_V152_CHANGELOG['fr'])
ES.update(_V152_CHANGELOG['es'])
ZH.update(_V152_CHANGELOG['zh'])


# ---- v1.5.2: network optimizer changelog line --------------------- #
_V152_NET: dict[str, dict[str, str]] = {
    'de': {
        'The Network Optimizer now applies nine real ping optimizations: LSO and interrupt moderation off, TCP auto-tuning/ECN tuning and UDP game-port priority with Delivery Optimization P2P off joined the original six.': 'Der Netzwerk-Optimierer wendet jetzt neun echte Ping-Optimierungen an: LSO und Interrupt-Moderation aus, TCP-Auto-Tuning/ECN-Tuning und UDP-Spielport-Priorität mit deaktiviertem Delivery-Optimization-P2P kamen zu den ursprünglichen sechs hinzu.',
    },
    'fr': {
        'The Network Optimizer now applies nine real ping optimizations: LSO and interrupt moderation off, TCP auto-tuning/ECN tuning and UDP game-port priority with Delivery Optimization P2P off joined the original six.': "L'optimiseur réseau applique désormais neuf vraies optimisations de ping : LSO et modération d'interruptions désactivés, réglage auto-tuning TCP/ECN et priorité des ports UDP de jeu avec P2P Delivery Optimization désactivé rejoignent les six d'origine.",
    },
    'es': {
        'The Network Optimizer now applies nine real ping optimizations: LSO and interrupt moderation off, TCP auto-tuning/ECN tuning and UDP game-port priority with Delivery Optimization P2P off joined the original six.': 'El optimizador de red ahora aplica nueve optimizaciones reales de ping: LSO y moderación de interrupciones desactivados, ajuste de auto-tuning TCP/ECN y prioridad de puertos UDP de juego con P2P de Delivery Optimization desactivado se suman a las seis originales.',
    },
    'zh': {
        'The Network Optimizer now applies nine real ping optimizations: LSO and interrupt moderation off, TCP auto-tuning/ECN tuning and UDP game-port priority with Delivery Optimization P2P off joined the original six.': '网络加速器现在应用九项真实的 ping 优化：关闭 LSO 与中断节流、TCP 自动调优/ECN 调整，以及带传递优化 P2P 关闭的 UDP 游戏端口优先级，与原有六项合计九项。',
    },
}
DE_EXTRA.update(_V152_NET['de'])
FR.update(_V152_NET['fr'])
ES.update(_V152_NET['es'])
ZH.update(_V152_NET['zh'])


# ---- v1.5.2: horizontal rows + width fixes ------------------------ #
_V152_ROWS: dict[str, dict[str, str]] = {
    'de': {
        'Controls stay in horizontal rows: power plans, repair actions, flush buttons and the language / theme pickers wrap naturally instead of stacking into tall columns.': 'Steuerelemente bleiben in horizontalen Reihen: Energiesparpläne, Reparaturaktionen, Netzwerk-Reset und Sprach-/Theme-Auswahl umbrechen natürlich statt in hohen Spalten zu stapeln.',
        'Boost section titles wrap too, so every page now fits the window width - no card is ever cut off horizontally.': 'Auch die Boost-Bereichstitel brechen jetzt um, sodass jede Seite in die Fensterbreite passt - keine Karte wird mehr horizontal abgeschnitten.',
    },
    'fr': {
        'Controls stay in horizontal rows: power plans, repair actions, flush buttons and the language / theme pickers wrap naturally instead of stacking into tall columns.': "Les contrôles restent sur des lignes horizontales : plans d'alimentation, actions de réparation, boutons réseau et sélecteurs de langue/thème s'enroulent naturellement au lieu de s'empiler en colonnes.",
        'Boost section titles wrap too, so every page now fits the window width - no card is ever cut off horizontally.': "Les titres de sections Boost se coupent aussi sur plusieurs lignes : chaque page tient désormais dans la largeur de la fenêtre, aucune carte n'est plus tronquée.",
    },
    'es': {
        'Controls stay in horizontal rows: power plans, repair actions, flush buttons and the language / theme pickers wrap naturally instead of stacking into tall columns.': 'Los controles siguen en filas horizontales: planes de energía, acciones de reparación, botones de red y selectores de idioma/tema se ajustan en varias líneas en lugar de apilarse en columnas altas.',
        'Boost section titles wrap too, so every page now fits the window width - no card is ever cut off horizontally.': 'Los títulos de sección de Boost también se ajustan, así que cada página cabe en el ancho de la ventana: ninguna tarjeta se corta.',
    },
    'zh': {
        'Controls stay in horizontal rows: power plans, repair actions, flush buttons and the language / theme pickers wrap naturally instead of stacking into tall columns.': '控件保持横向排列：电源计划、修复操作、网络重置按钮以及语言/主题选择器会自然换行，而不是堆成高列。',
        'Boost section titles wrap too, so every page now fits the window width - no card is ever cut off horizontally.': 'Boost 分区标题也会自动换行，因此每个页面都适配窗口宽度，不再有任何卡片被横向截断。',
    },
}
DE_EXTRA.update(_V152_ROWS['de'])
FR.update(_V152_ROWS['fr'])
ES.update(_V152_ROWS['es'])
ZH.update(_V152_ROWS['zh'])
