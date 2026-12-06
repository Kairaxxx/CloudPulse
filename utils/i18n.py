"""Tiny localisation engine for CloudPulse (v1.5.0).

Supported languages (Russian is the default):

* ``ru`` - Русский
* ``en`` - English
* ``de`` - Deutsch
* ``fr`` - Français
* ``es`` - Español
* ``zh`` - 中文 (简体)

Strings are keyed by their English source text, so wrapping an existing
literal is as simple as ``i18n.bind(label, "Monitor")``.  Missing keys fall
back to English, and a missing language falls back to Russian.

Russian and German live inline below; the French, Spanish, Chinese and
the German supplement tables live in :mod:`utils.translations_extra` so
this module stays readable.

Widgets registered through :func:`bind` are tracked with weak references and
retranslated live when :func:`set_language` is called - no restart needed.
"""

from __future__ import annotations

import logging
import weakref
from typing import Any

log = logging.getLogger(__name__)

from utils.translations_extra import DE_EXTRA, ES, FR, ZH  # noqa: E402

LANGUAGES: dict[str, str] = {
    "ru": "Русский",
    "en": "English",
    "de": "Deutsch",
    "fr": "Français",
    "es": "Español",
    "zh": "中文 (简体)",
    "ko": "한국어",
}
DEFAULT_LANGUAGE = "ru"

_language: str = DEFAULT_LANGUAGE


# --------------------------------------------------------------------------- #
# Translations (English source -> Russian / German)
# --------------------------------------------------------------------------- #
TRANSLATIONS: dict[str, dict[str, str]] = {
    "ru": {
        # chrome / tabs
        "Boost": "Буст",
        "Monitor": "Монитор",
        "Network": "Сеть",
        "Toolbox": "Инструменты",
        "Updates": "Обновления",
        "Settings": "Настройки",
        "PREVIEW": "ПРЕДПРОСМОТР",
        "CloudPulse": "CloudPulse",
        # boost
        "Pick a profile, expand it to customize real Windows optimizations, then press Apply Profile.":
            "Выберите профиль, разверните его для настройки реальных оптимизаций Windows и нажмите «Применить профиль».",
        "Apply Profile": "Применить профиль",
        "Restore Defaults": "Вернуть по умолчанию",
        "Customize": "Настроить",
        "Hide": "Скрыть",
        "active": "активен",
        "select": "выбрать",
        "off": "выкл",
        "selected": "выбрано",
        "applying…": "применяется…",
        "applied": "применено",
        "skipped": "пропущено",
        "failed": "ошибка",
        "locked": "заблокировано",
        "Ready": "Готово",
        "Administrator": "Администратор",
        "Standard user": "Обычный пользователь",
        "Toggle individual optimizations. Changes are recorded for safe 1-click Restore Defaults.":
            "Переключайте отдельные оптимизации. Изменения записываются для безопасного возврата одной кнопкой.",
        "PROFILES": "ПРОФИЛИ",
        "Read-only preview — tweaks locked": "Только предпросмотр — изменения заблокированы",
        "Start CloudPulse without --preview to enable Apply Profile.":
            "Запустите CloudPulse без --preview, чтобы включить «Применить профиль».",
        "Max FPS (Full Performance)": "Max FPS (полная производительность)",
        "Low Latency (High-End PC)": "Низкая задержка (мощный ПК)",
        "Chill / Quiet Mode": "Тихий / спокойный режим",
        "Custom Preset": "Свой профиль",
        "Deep Windows performance tuning": "Глубокая настройка производительности Windows",
        "Network-first, no RAM/background changes": "Сначала сеть, без чистки RAM и фоновых приложений",
        "Balanced & quiet": "Сбалансированно и тихо",
        "Your own mix": "Ваш набор",
        # tweaks
        "Scheduler responsiveness": "Отзывчивость планировщика",
        "Disable Telemetry & Diagnostics": "Отключить телеметрию и диагностику",
        "Disable Search Indexing & Background UWP": "Отключить индексацию и фоновые UWP",
        "Disable Xbox Game Bar / DVR": "Отключить Xbox Game Bar / DVR",
        "Disable Transparency & Animations": "Отключить прозрачность и анимации",
        "Ultimate/High Power Plan + USB/PCIe": "Максимальный план питания + USB/PCIe",
        "Standby RAM + Shader Cache Purge": "Очистка standby RAM и кэша шейдеров",
        "Network Stack Tuning": "Настройка сетевого стека",
        "Game QoS + Update Pause": "Game QoS + пауза обновлений",
        "DNS Cache Refresh": "Сброс кэша DNS",
        "Disable CPU Core Parking": "Отключить парковку ядер CPU",
        "Disable Fullscreen Optimizations / MPO": "Отключить оптимизации полного экрана / MPO",
        "High I/O Priority for Foreground Apps": "Высокий приоритет ввода-вывода",
        "MMCSS Gaming Priority + Timer Resolution": "Приоритет MMCSS и разрешение таймера",
        # monitor
        "Accurate live metrics (Task Manager style) - read-only. Nothing on your PC is changed.":
            "Точные живые метрики (как в Диспетчере задач) — только чтение. Ничего не изменяется.",
        "SYSTEM LOAD - CPU / GPU / RAM %": "НАГРУЗКА СИСТЕМЫ — CPU / GPU / RAM %",
        "LATENCY - PING / JITTER": "ЗАДЕРЖКА — PING / JITTER",
        "NETWORK - UPLOAD / DOWNLOAD (Mbps)": "СЕТЬ — ОТДАЧА / ЗАГРУЗКА (Мбит/с)",
        "NETWORK - UPLOAD / DOWNLOAD (MB/s)": "СЕТЬ — ОТДАЧА / ЗАГРУЗКА (МБ/с)",
        "PROCESS INSPECTOR": "ИНСПЕКТОР ПРОЦЕССОВ",
        "All": "Все",
        "Top CPU": "По CPU",
        "Top RAM": "По памяти",
        "Top Disk": "По диску",
        "search process...": "поиск процесса...",
        "End Task": "Завершить",
        "Set High Priority": "Высокий приоритет",
        "Heavy CPU": "Высокий CPU",
        "High RAM": "Много ОЗУ",
        "Active Network": "Активная сеть",
        "CPU": "CPU",
        "GPU": "GPU",
        "RAM": "RAM",
        "PING": "PING",
        "waiting for GPU...": "ожидание GPU...",
        # network
        "Network Suite": "Сетевой центр",
        "Real-time stability analyzer, active connections viewer, DNS optimizer and latency checker. Probes are read-only.":
            "Анализатор стабильности, активные подключения, оптимизатор DNS и проверка задержки. Все пробы только для чтения.",
        "CONNECTION STABILITY & PACKET LOSS ANALYZER": "СТАБИЛЬНОСТЬ СОЕДИНЕНИЯ И ПОТЕРИ ПАКЕТОВ",
        "LIVE ACTIVE CONNECTIONS VIEWER": "АКТИВНЫЕ ПОДКЛЮЧЕНИЯ",
        "DNS OPTIMIZER & NETWORK STACK RESET": "ОПТИМИЗАТОР DNS И СБРОС СЕТИ",
        "CUSTOM SERVER LATENCY CHECK (IP:PORT)": "ПРОВЕРКА ЗАДЕРЖКИ СЕРВЕРА (IP:PORT)",
        "GAME & REGIONAL SERVER RADAR": "РАДАР ИГРОВЫХ И РЕГИОНАЛЬНЫХ СЕРВЕРОВ",
        "Ping All": "Пинговать все",
        "Find Best Server": "Найти лучший сервер",
        "Run benchmark": "Запустить тест",
        "Apply Fastest DNS": "Применить быстрый DNS",
        "Flush DNS / ARP": "Сбросить DNS / ARP",
        "Full Network Flush (DNS+ARP+Winsock)": "Полный сброс сети (DNS+ARP+Winsock)",
        "20-Packet Loss Stress Test": "Стресс-тест 20 пакетов",
        "Stop stress test": "Остановить тест",
        "Refresh": "Обновить",
        "Check": "Проверить",
        "Save preset": "Сохранить пресет",
        # toolbox
        "Cache cleaner, startup manager and the power countdown — scans are read-only.":
            "Очистка кэша, автозагрузка и таймер питания — сканирование только для чтения.",
        "CACHE CLEANER": "ОЧИСТКА КЭША",
        "STARTUP MANAGER": "АВТОЗАГРУЗКА",
        "POWER COUNTDOWN": "ТАЙМЕР ПИТАНИЯ",
        "WINDOWS POWER PLAN": "ПЛАН ПИТАНИЯ WINDOWS",
        "WINDOWS REPAIR & QUICK ACTIONS": "РЕМОНТ WINDOWS И БЫСТРЫЕ ДЕЙСТВИЯ",
        "Scan sizes": "Сканировать",
        "Clean Selected": "Очистить выбранное",
        "Refresh list": "Обновить список",
        "Open Startup folder": "Открыть папку автозагрузки",
        "Start countdown": "Запустить таймер",
        "Cancel timer": "Отменить таймер",
        "Switch to selected plan": "Переключить план",
        "Restart Explorer": "Перезапустить Проводник",
        "Clear Windows Update Cache": "Очистить кэш обновлений",
        "System Health Check (DISM / SFC)": "Проверка здоровья системы (DISM / SFC)",
        "Sound settings": "Настройки звука",
        "Display settings": "Настройки экрана",
        "Network connections": "Сетевые подключения",
        "no timer armed": "таймер не запущен",
        # updates
        "Updates & News": "Обновления и новости",
        "Release notes, roadmap, and a safe local update check.":
            "Заметки о выпусках, планы и безопасная локальная проверка обновлений.",
        "VERSION / UPDATE CHECK": "ВЕРСИЯ / ПРОВЕРКА ОБНОВЛЕНИЙ",
        "RELEASE NOTES": "ИСТОРИЯ ВЕРСИЙ",
        "ROADMAP": "ПЛАНЫ",
        "Check for Updates": "Проверить обновления",
        # settings
        "Appearance, monitoring, behavior and config. Everything is saved locally to config.local.json.":
            "Внешний вид, мониторинг, поведение и конфигурация. Всё сохраняется локально в config.local.json.",
        "APPEARANCE": "ВНЕШНИЙ ВИД",
        "MONITORING & NETWORK": "МОНИТОРИНГ И СЕТЬ",
        "BEHAVIOR & CONFIG": "ПОВЕДЕНИЕ И КОНФИГ",
        "SAFETY & MODE": "БЕЗОПАСНОСТЬ И РЕЖИМ",
        "ABOUT": "О ПРОГРАММЕ",
        "Language": "Язык",
        "Theme": "Тема",
        "Accent color": "Акцентный цвет",
        "Window opacity (85% – 100%)": "Прозрачность окна (85–100%)",
        "Card glow / border intensity": "Свечение карточек / яркость рамок",
        "Telemetry refresh rate": "Частота телеметрии",
        "Default ping target": "Цель пинга по умолчанию",
        "Save ping target": "Сохранить цель пинга",
        "Network speed unit": "Единица скорости сети",
        "Default startup tab": "Стартовая вкладка",
        "System tray icon": "Значок в трее",
        "Show CloudPulse in the notification area when running.":
            "Показывать CloudPulse в области уведомлений.",
        "Global hotkey (Alt+G)": "Глобальная горячая клавиша (Alt+G)",
        "Show/hide the window from anywhere.": "Показывать/скрывать окно откуда угодно.",
        "Launch with Windows": "Запуск с Windows",
        "Adds a single HKCU Run entry (gated in --preview).":
            "Добавляет одну запись в HKCU\\Run (заблокировано в --preview).",
        "Config (config.local.json)": "Конфиг (config.local.json)",
        "Export config…": "Экспорт конфига…",
        "Import config…": "Импорт конфига…",
        "Reset to defaults": "Сбросить настройки",
        "READ-ONLY PREVIEW": "ТОЛЬКО ПРОСМОТР",
        "LIVE": "ЖИВОЙ РЕЖИМ",
        # misc
        "Refresh": "Обновить",
        "Cancel": "Отмена",
        "Apply": "Применить",
        "Restore": "Восстановить",
        "Open": "Открыть",
        "Scanning active sockets...": "Сканирование активных сокетов...",
        "Benchmark resolvers (read-only). Apply/flush actions are gated in --preview.":
            "Тест резолверов (только чтение). Применение и сброс заблокированы в --preview.",
        "What does this do?": "Что это делает?",
        "Click anywhere outside to close": "Нажмите снаружи, чтобы закрыть",
        "Safe for your PC": "Безопасно для ПК",
        "Reversible": "Обратимо",
        "Needs administrator": "Нужен администратор",
        "Network change (reversible)": "Изменение сети (обратимо)",
        "Power setting (reversible)": "Настройка питания (обратимо)",
        "Apply the active profile's enabled tweaks": "Применить включённые твики активного профиля",
        "LANGUAGE": "ЯЗЫК",
        "Locked in read-only preview mode": "Заблокировано в режиме просмотра",
        "Raises the selected process priority so the CPU schedules it sooner.": "Повышает приоритет процесса, чтобы CPU выделял его раньше.",
        "Revert every change made by Apply Profile": "Отменить все изменения, сделанные «Применить профиль»",
        "Stops the selected process. Protected system processes are refused.": "Завершает выбранный процесс. Защищённые системные процессы не затрагиваются.",
        "Preview mode is on - every system tweak is locked. Telemetry and the ping radar stay live because they are read-only.": "Включён режим просмотра — все системные изменения заблокированы. Телеметрия и пинг работают, потому что только читают данные.",
        "Standard user: some tweaks work; registry/service/power/NIC/QoS tweaks need \"Run as administrator\".": "Обычный пользователь: часть твиков работает; для реестра, служб, питания, NIC и QoS нужен запуск от администратора.",
        "All systems ready. Tweaks apply only when you press Apply Profile.": "Всё готово. Твики применяются только по кнопке «Применить профиль».",
        "Read-only preview - tweaks locked": "Только просмотр — изменения заблокированы",
        "Sizes are scanned read-only. Only whitelisted caches are touched (%TEMP%, DirectX/NVIDIA shader caches, Recycle Bin).": "Размеры сканируются только для чтения. Очищаются лишь разрешённые кэши (%TEMP%, кэши шейдеров DirectX/NVIDIA, Корзина).",
        "Disabling parks the entry (Run values move into a CloudPulseDisabled subkey, Startup files are renamed to .disabled) — nothing is ever deleted.": "Отключение паркует запись (значения Run переносятся в подраздел CloudPulseDisabled, файлы автозагрузки переименовываются в .disabled) — ничего не удаляется.",
        "Arming the countdown is a real system action (blocked in --preview). The countdown itself is read-only and ticks locally; Sleep uses SetSuspendState — no power-plan or hibernation changes.": "Запуск таймера — реальное действие (заблокировано в --preview). Сам отсчёт идёт локально; Sleep использует SetSuspendState без изменения плана питания.",
        "Restart Explorer and clearing the update cache are real actions (locked in --preview). The health check is read-only.": "Перезапуск Проводника и очистка кэша обновлений — реальные действия (заблокированы в --preview). Проверка здоровья только читает данные.",
        "CPU/RAM per-process from psutil counters; disk from byte deltas; network from active sockets. End Task / High Priority are locked in --preview and refuse protected system processes.": "CPU/RAM процессов из счётчиков psutil; диск по дельтам байт; сеть по активным сокетам. Завершение и приоритет заблокированы в --preview и не трогают защищённые процессы.",
        "Read-only check: compares this build with a local update manifest (update_manifest.json) when present. No downloads.": "Проверка только для чтения: сравнивает сборку с локальным манифестом update_manifest.json. Без загрузок.",
        # tweak details
        "Sets Win32PrioritySeparation=0x26 to favor foreground apps/games (less input stutter).": "Ставит Win32PrioritySeparation=0x26, чтобы активное приложение или игра получали больше времени CPU (меньше рывков ввода).",
        "Disables DiagTrack and dmwappushservice (Connected User Experiences/telemetry).": "Отключает DiagTrack и dmwappushservice — службы телеметрии и диагностики Windows.",
        "Disables WSearch indexing and background UWP apps (GlobalUserDisabled=1) to reduce background load.": "Отключает индексацию WSearch и фоновые UWP-приложения (GlobalUserDisabled=1), снижая фоновую нагрузку.",
        "Turns off GameDVR/AppCapture hooks (GameDVR_Enabled=0, AppCaptureEnabled=0) to avoid capture overhead.": "Отключает хуки GameDVR/AppCapture (GameDVR_Enabled=0, AppCaptureEnabled=0), чтобы убрать накладные расходы записи.",
        "Reduces Windows visual effects/transparency (VisualFXSetting=2, EnableTransparency=0) for snappier UI.": "Уменьшает визуальные эффекты и прозрачность Windows (VisualFXSetting=2, EnableTransparency=0) для более отзывчивого интерфейса.",
        "Switches to Ultimate/High performance (or Balanced for Chill) and disables USB selective suspend / PCIe ASPM power saving.": "Переключает на план «Максимальная производительность» (или «Сбалансированный» для тихого режима) и отключает энергосбережение USB/PCIe.",
        "Trims idle working sets, purges standby memory list, and clears known DirectX/NVIDIA/AMD shader caches.": "Сжимает рабочие наборы простаивающих процессов, очищает standby-память и известные кэши шейдеров DirectX/NVIDIA/AMD.",
        "TCPNoDelay=1, TcpAckFrequency=1, NetworkThrottlingIndex=0xFFFFFFFF, and NIC power-saving off for lower latency/jitter.": "TCPNoDelay=1, TcpAckFrequency=1, NetworkThrottlingIndex=0xFFFFFFFF и отключение энергосбережения сетевой карты для меньшей задержки.",
        "Marks game traffic DSCP 46 (EF) and pauses Windows auto-updates until Restore Defaults.": "Помечает игровой трафик DSCP 46 (EF) и приостанавливает автообновление Windows до восстановления настроек.",
        "Flushes DNS resolver cache (ipconfig /flushdns). No persistent system setting.": "Сбрасывает кэш DNS (ipconfig /flushdns). Постоянные настройки системы не меняются.",
        "Keeps every CPU core unparked (minimum cores = 100%) so games never wait for a sleeping core to wake up.": "Держит все ядра CPU активными (минимум ядер = 100%), чтобы игры не ждали пробуждения «спящего» ядра.",
        "Turns off fullscreen optimizations and Multi-Plane Overlay (MPO) so exclusive-fullscreen games render without extra composition latency.": "Отключает оптимизации полного экрана и Multi-Plane Overlay (MPO), чтобы эксклюзивный полный экран рендерился без лишней задержки композиции.",
        "Raises the foreground app's disk I/O priority so game asset streaming is not queued behind background work.": "Повышает приоритет дискового ввода-вывода активного приложения, чтобы подгрузка игровых ресурсов не стояла в очереди за фоновыми задачами.",
        "Gives games the MMCSS High scheduling category, GPU priority 8 and enables high-resolution timer requests for lower input latency.": "Даёт играм категорию MMCSS High, приоритет GPU 8 и включает запросы таймера высокой точности для меньшей задержки ввода.",
        # profile details
        "Comprehensive FPS/latency profile: scheduler, services, indexing/UWP, Game DVR, visuals, Ultimate power + USB/PCIe, core parking, fullscreen/MPO, I/O priority, MMCSS/timer, RAM/shader cleanup and network stack tuning.": "Комплексный профиль FPS/задержки: планировщик, службы, индексация/UWP, Game DVR, визуальные эффекты, максимальное питание + USB/PCIe, парковка ядер, полный экран/MPO, приоритет ввода-вывода, MMCSS/таймер, очистка RAM/шейдеров и настройка сети.",
        "Leaves RAM/background apps untouched; focuses on network stack, QoS, MMCSS/timer precision, core parking and a responsive scheduler.": "Не трогает RAM и фоновые приложения; фокус на сетевом стеке, QoS, точности MMCSS/таймера, парковке ядер и отзывчивом планировщике.",
        "Balanced power plan, calmer visuals, no Game DVR hooks and a DNS refresh - minimal intervention.": "Сбалансированный план питания, спокойные визуальные эффекты, без хуков Game DVR и со сбросом DNS — минимальное вмешательство.",
        "Fully user-customizable combination of all available tweaks. Toggle only what you trust.": "Полностью настраиваемая комбинация всех доступных твиков. Включайте только то, что понимаете.",
        # info popovers
        "Arc gauges": "Дуговые индикаторы",
        "CPU and RAM match Windows Task Manager (% Processor Utility and total-minus-available). GPU uses nvidia-smi with a Windows GPU Engine counter fallback. PING shows latency, jitter and loss. Everything here is read-only.": "CPU и RAM совпадают с Диспетчером задач (% Processor Utility и «всего минус доступно»). GPU берётся из nvidia-smi, а при его отсутствии — из счётчика GPU Engine. PING показывает задержку, джиттер и потери. Всё только для чтения.",
        "System load chart": "График нагрузки системы",
        "Smooth live curves for CPU, GPU and RAM with gradient fills, hover crosshair and Min/Avg/Max badges. GPU values are held between samples so the line stays continuous.": "Плавные живые кривые CPU, GPU и RAM с градиентной заливкой, перекрестием при наведении и бейджами Min/Avg/Max. Значения GPU удерживаются между замерами, поэтому линия непрерывна.",
        "Latency chart": "График задержки",
        "Shows the ping and jitter history for the current target. Hover the chart to inspect exact values at any point.": "Показывает историю пинга и джиттера для текущей цели. Наведите курсор, чтобы увидеть точные значения в любой точке.",
        "Network speed": "Скорость сети",
        "Compact upload/download throughput graph. Choose Mbps or MB/s in Settings. It is measured from Windows network counters.": "Компактный график отдачи и загрузки. Единицы Mbps или MB/s выбираются в настройках. Данные берутся из сетевых счётчиков Windows.",
        "Process inspector": "Инспектор процессов",
        "Rounded cards with friendly app names, status badges and inline resource bars. Filter by CPU/RAM/disk or search. End Task and High Priority are locked in --preview and never touch protected system processes.": "Округлые карточки с понятными именами приложений, статус-бейджами и встроенными полосами ресурсов. Фильтры по CPU/RAM/диску и поиск. Завершение и приоритет заблокированы в --preview и не трогают защищённые процессы.",
        "Connection stability": "Стабильность соединения",
        "Shows live ping, jitter and packet loss for your current target. The 20-packet stress test sends 20 quick pings to reveal loss spikes that a single ping misses. It is read-only.": "Показывает живой пинг, джиттер и потери пакетов для текущей цели. Стресс-тест из 20 пакетов выявляет всплески потерь, которые не видит одиночный пинг. Только чтение.",
        "Server radar": "Радар серверов",
        "Pings real servers in Russia, Europe and Asia so you can see which region gives you the lowest latency. Ping All measures every server; Find Best Server highlights the fastest one. Only network probes are sent - nothing is changed.": "Пингует реальные серверы в России, Европе и Азии, чтобы найти регион с минимальной задержкой. «Пинговать все» измеряет каждый сервер, «Найти лучший» подсвечивает самый быстрый. Отправляются только сетевые пробы — ничего не меняется.",
        "Active connections": "Активные подключения",
        "Lists the apps that currently hold internet sockets, with the number of established connections. It is a read-only snapshot and refreshes automatically.": "Список приложений, которые держат интернет-соединения, с числом установленных подключений. Это снимок только для чтения, обновляется автоматически.",
        "DNS optimizer": "Оптимизатор DNS",
        "Measures how fast each public DNS resolver answers a real query. Applying the fastest DNS or flushing the network stack changes Windows settings, so those buttons are locked in --preview. The benchmark itself is read-only.": "Измеряет скорость ответа публичных DNS-серверов на реальный запрос. Применение DNS или сброс сети меняют настройки Windows, поэтому кнопки заблокированы в --preview. Сам тест только читает данные.",
        "Custom latency check": "Своя проверка задержки",
        "Pings any host or IP you type. Add a port to use a TCP connect test, which works even when a server blocks ICMP. Useful for checking a specific game server.": "Пингует любой введённый хост или IP. С портом используется TCP-подключение — это работает, даже если сервер блокирует ICMP. Удобно для проверки конкретного игрового сервера.",
        "Cache cleaner": "Очистка кэша",
        "Scans temporary files, DirectX/NVIDIA/AMD shader caches, GPU driver caches and the Recycle Bin. Cleaning deletes only these whitelisted folders - never your documents. Caches rebuild automatically, so this is safe and reversible in practice.": "Сканирует временные файлы, кэши шейдеров DirectX/NVIDIA/AMD, кэши драйверов GPU и Корзину. Очистка удаляет только эти разрешённые папки — никогда ваши документы. Кэши создаются заново, поэтому это безопасно и обратимо на практике.",
        "Startup manager": "Менеджер автозагрузки",
        "Lists everything that starts with Windows for your user (HKCU Run + Startup folder). Disabling parks an entry - it is never deleted - so you can enable it again at any time.": "Показывает всё, что запускается с Windows для вашего пользователя (HKCU Run + папка автозагрузки). Отключение паркует запись — она не удаляется — и её можно вернуть в любой момент.",
        "Power countdown": "Таймер питания",
        "Arms a Windows shutdown/restart/sleep after a delay you choose. Nothing happens until the timer fires and you can cancel it at any time. Arming is a real system action, so it is locked in --preview.": "Запускает выключение, перезагрузку или сон Windows через выбранную задержку. Ничего не произойдёт до срабатывания, и таймер можно отменить. Запуск — реальное действие, поэтому заблокирован в --preview.",
        "Power plan": "План питания",
        "Shows the Windows power plans installed on this PC and which one is active. Switching plans changes CPU/GPU power behaviour immediately, so it is a gated action (locked in --preview).": "Показывает установленные планы питания Windows и активный из них. Переключение сразу меняет поведение питания CPU/GPU, поэтому это защищённое действие (заблокировано в --preview).",
        "Windows repair": "Ремонт Windows",
        "Quick fixes for common Windows annoyances: restart Explorer (taskbar/desktop glitches), clear the Windows Update download cache, run a read-only DISM/SFC health check, and open the Sound / Display / Network control panels. Explorer restart and cache clearing change the system, so they are locked in --preview; the health check and shortcuts are read-only.": "Быстрые исправления частых проблем Windows: перезапуск Проводника, очистка кэша загрузок обновлений, проверка здоровья DISM/SFC и открытие панелей звука, экрана и сети. Перезапуск Проводника и очистка кэша меняют систему и заблокированы в --preview; проверка и ярлыки только читают.",
        "Language": "Язык",
        "Switches the whole interface between Russian, English, German, French, Spanish and Chinese instantly - no restart. Russian is the default.": "Мгновенно переключает весь интерфейс между русским, английским, немецким, французским, испанским и китайским без перезапуска. Русский — по умолчанию.",
        "Appearance": "Внешний вид",
        "Choose a palette, an accent colour, window opacity and whether cards glow. All of it is purely visual and changes instantly.": "Выберите палитру, акцентный цвет, прозрачность окна и свечение карточек. Всё это чисто визуально и применяется сразу.",
        "Monitoring": "Мониторинг",
        "Controls how often telemetry refreshes, which host is pinged, and whether network speed is shown in Mbps or MB/s. All monitoring is read-only.": "Управляет частотой телеметрии, целью пинга и единицами скорости сети (Mbps или MB/s). Весь мониторинг только читает данные.",
        "Behavior": "Поведение",
        "Startup tab, tray icon, the Alt+G hotkey and autostart. Start with Windows writes a single HKCU Run entry, so it is locked in --preview. Config export/import is local file I/O.": "Стартовая вкладка, значок в трее, горячая клавиша Alt+G и автозапуск. «Запуск с Windows» пишет одну запись в HKCU\\Run и заблокирован в --preview. Экспорт/импорт конфига — локальные файлы.",
        "Safety model": "Модель безопасности",
        "In preview mode every system mutation is blocked by a central guard. Telemetry, network probes and scans are read-only and stay live. Restore Defaults reverts everything recorded.": "В режиме просмотра любое изменение системы блокируется центральным предохранителем. Телеметрия, сетевые пробы и сканирование только читают данные. «Вернуть по умолчанию» откатывает всё записанное.",
        "Release notes": "История версий",
        "Every release with its full date and a complete changelog. Click Open on a version to expand it; the newest release is open by default.": "Каждый выпуск с полной датой и подробным списком изменений. Нажмите «Открыть» у версии, чтобы развернуть её; последняя версия открыта по умолчанию.",
        # ---- v1.4.0: boost bundles ---------------------------------- #
        "Pick a profile, expand a bundle to customize real Windows optimizations, then press Apply Profile.":
            "Выберите профиль, раскройте пакет, чтобы настроить настоящие оптимизации Windows, затем нажмите «Применить профиль».",
        "OPTIMIZATION BUNDLES": "ПАКЕТЫ ОПТИМИЗАЦИИ",
        "Toggle individual optimizations. Changes are recorded for safe 1-click Restore Defaults.":
            "Переключайте отдельные оптимизации. Изменения записываются, чтобы «Вернуть по умолчанию» откатило всё в 1 клик.",
        "Applied ✓": "Применено ✓",
        "Requires Admin": "Нужен администратор",
        "CPU & Scheduler": "CPU и планировщик",
        "GPU & Frame Paging": "GPU и вывод кадров",
        "Deep Windows Bloat & Service Cleanup": "Глубокая очистка Windows от мусора и служб",
        "Smart Memory & Cache Optimizer": "Умный оптимизатор памяти и кэша",
        "Full Network & Ping Anti-Lag Stack": "Полный сетевой антилаг-стек",
        "Keeps the CPU responsive for games: foreground priority scheduling, unparked cores, high disk I/O priority, MMCSS gaming priority with precise timer resolution, and the Ultimate/High power plan with USB/PCIe power saving off.":
            "Держит CPU отзывчивым для игр: приоритет активного приложения, все ядра разблокированы, высокий приоритет диска, категория MMCSS High с точным таймером и план «Максимальная производительность» с отключённым энергосбережением USB/PCIe.",
        "Removes layers between the game and the GPU: fullscreen optimizations and Multi-Plane Overlay off, hardware GPU scheduling on, Game Bar/DVR capture hooks off and reduced transparency/animations for a lighter compositor.":
            "Убирает слои между игрой и GPU: отключены оптимизации полного экрана и MPO, включено аппаратное планирование GPU, отключены хуки записи Game Bar/DVR и уменьшены прозрачность/анимации для лёгкого композитора.",
        "Stops Windows spending your resources in the background: telemetry/diagnostic services off, search indexing and background UWP apps off, plus tips, suggested apps and silent app installs disabled.":
            "Windows перестаёт тратить ресурсы в фоне: отключены службы телеметрии и диагностики, индексация поиска и фоновые UWP-приложения, а также советы, рекомендованные приложения и тихая установка.",
        "Frees RAM and stops disk churn: trims idle working sets, purges the standby list and shader caches, disables hibernation (releases hiberfil.sys) and SysMain/Superfetch, and flushes the DNS resolver cache.":
            "Освобождает RAM и прекращает нагрузку на диск: сжимает простаивающие рабочие наборы, чистит standby-память и кэши шейдеров, отключает гибернацию (освобождает hiberfil.sys) и SysMain/Superfetch, сбрасывает кэш DNS.",
        "A complete low-latency network stack: TCP NoDelay and fast ACKs on every adapter, network throttling disabled, NIC power-saving off, DSCP 46 (EF) priority for your games and Windows auto-updates paused until Restore Defaults.":
            "Полный сетевой стек с низкой задержкой: TCP NoDelay и быстрые ACK на всех адаптерах, отключён троттлинг сети и энергосбережение NIC, приоритет DSCP 46 (EF) для ваших игр и пауза автообновлений Windows до «Вернуть по умолчанию».",
        # ---- v1.4.0: new tweaks -------------------------------------- #
        "Hardware GPU Scheduling": "Аппаратное планирование GPU",
        "Sets HwSchMode=2 so the GPU schedules its own work, cutting a small amount of driver overhead (reboot to activate).":
            "Ставит HwSchMode=2, чтобы GPU планировал работу сам — это убирает часть накладных расходов драйвера (нужна перезагрузка).",
        "Disable Windows Tips & Suggestions": "Отключить советы и предложения Windows",
        "Turns off Start tips, suggested apps and silent app installs (ContentDeliveryManager) so Windows stops spending resources promoting things.":
            "Отключает советы в меню «Пуск», рекомендованные приложения и тихую установку (ContentDeliveryManager), чтобы Windows не тратила ресурсы на рекламу.",
        "Disable Hibernation": "Отключить гибернацию",
        "Turns off hibernation so hiberfil.sys (often several GB of RAM/disk) is released after the next reboot. Sleep still works.":
            "Отключает гибернацию, чтобы hiberfil.sys (часто несколько ГБ) был освобождён после перезагрузки. Сон продолжает работать.",
        "SysMain / Superfetch Off": "Отключить SysMain / Superfetch",
        "Disables the Superfetch caching service so games do not compete with background disk pre-fetching (Start=4, restored on demand).":
            "Отключает службу кэширования Superfetch, чтобы игры не конкурировали с фоновой предзагрузкой на диск (Start=4, восстанавливается при откате).",
        # ---- v1.4.0: elevation banner -------------------------------- #
        "Live mode without administrator: registry, service, power, NIC and QoS tweaks need UAC elevation.":
            "Живой режим без администратора: правки реестра, служб, питания, NIC и QoS требуют повышения прав (UAC).",
        "Restart as Administrator": "Перезапуск от имени администратора",
        "Relaunch CloudPulse with administrator rights (Windows will ask for permission).":
            "Перезапустить CloudPulse с правами администратора (Windows запросит разрешение).",
        "Waiting for Windows permission…": "Ожидание разрешения Windows…",
        "Elevation declined - not restarted.": "Повышение прав отклонено — перезапуск отменён.",
        # ---- v1.4.0: network tab ------------------------------------- #
        "Gaming Network Boost, Smart DNS Optimizer, stack repair and a live latency analyzer with server radar. Probes are read-only.":
            "Игровой сетевой буст, умный оптимизатор DNS, ремонт стека и анализатор задержки с радаром серверов. Пробы только для чтения.",
        "1-CLICK GAMING NETWORK BOOST": "ИГРОВОЙ СЕТЕВОЙ БУСТ В 1 КЛИК",
        "Apply Gaming Network Boost": "Применить игровой сетевой буст",
        "One click enables TCP anti-jitter, throttling off, NIC power saving off and game QoS (DSCP 46).":
            "Один клик: TCP-антиджиттер, троттлинг выключен, энергосбережение NIC выключено и игровой QoS (DSCP 46).",
        "Gaming Network Boost": "Игровой сетевой буст",
        "Applies the full anti-lag network stack in one click: TCP NoDelay and fast ACKs on every adapter, network throttling disabled, NIC power saving off and DSCP 46 (EF) priority for your games. Every change is recorded - Restore Defaults on the Boost tab puts it all back. Locked in --preview.":
            "Применяет полный антилаг-сетевой стек в один клик: TCP NoDelay и быстрые ACK на всех адаптерах, троттлинг отключён, энергосбережение NIC выключено, приоритет DSCP 46 (EF) для ваших игр. Каждое изменение записывается — «Вернуть по умолчанию» на вкладке Boost откатит всё. Заблокировано в --preview.",
        "SMART DNS OPTIMIZER": "УМНЫЙ ОПТИМИЗАТОР DNS",
        "Smart DNS Optimizer": "Умный оптимизатор DNS",
        "Measures how fast Cloudflare, Google, Yandex, Quad9 and AdGuard answer a real query, then applies the fastest with one click. Applying DNS changes Windows settings, so it is locked in --preview. The benchmark itself is read-only.":
            "Измеряет, как быстро Cloudflare, Google, Yandex, Quad9 и AdGuard отвечают на реальный запрос, и применяет самый быстрый в 1 клик. Применение DNS меняет настройки Windows, поэтому заблокировано в --preview. Сам тест только читает данные.",
        "1-CLICK NETWORK STACK REPAIR": "РЕМОНТ СЕТЕВОГО СТЕКА В 1 КЛИК",
        "Network Stack Repair": "Ремонт сетевого стека",
        "Flushes the DNS resolver cache, clears the ARP/neighbor cache and resets Winsock to a clean state - the classic fix for 'can't connect' or weird lag after VPN or DNS experiments. Nothing is changed until you click the button (locked in --preview).":
            "Сбрасывает кэш DNS, очищает ARP/соседский кэш и возвращает Winsock в чистое состояние — классическое лекарство от «нет соединения» и странного лага после VPN или экспериментов с DNS. Ничего не меняется до нажатия кнопки (заблокировано в --preview).",
        "Flush DNS & ARP + Reset Winsock": "Сброс DNS и ARP + сброс Winsock",
        "Flush DNS / ARP only": "Только сброс DNS / ARP",
        "One click: ipconfig /flushdns + ARP flush + netsh winsock reset. A reboot finishes the Winsock reset.":
            "Один клик: ipconfig /flushdns + сброс ARP + netsh winsock reset. Сброс Winsock завершится после перезагрузки.",
        "Where the 20-packet loss/jitter check is sent.":
            "Куда отправляется проверка потерь и джиттера из 20 пакетов.",
        "Custom (type IP:Port below)": "Свой (введите IP:порт ниже)",
        # ---- v1.4.0: boost statuses ----------------------------------- #
        "Customize toggles if needed, then press Apply Profile.":
            "При необходимости настройте переключатели и нажмите «Применить профиль».",
        "Nothing selected": "Ничего не выбрано",
        "Enable at least one tweak in the active profile.":
            "Включите хотя бы один твик в активном профиле.",
        "Collecting originals, then running the steps.":
            "Сбор оригинальных значений, затем выполнение шагов.",
        "Nothing to restore": "Нечего восстанавливать",
        "No tweaks have been applied on this PC yet.":
            "На этом ПК ещё не применялись твики.",
        "Restoring defaults…": "Восстановление значений по умолчанию…",
        "Putting back every recorded original value.":
            "Возврат всех записанных оригинальных значений.",
        "Action failed": "Действие не удалось",
        "Restore Defaults puts everything back exactly as it was.":
            "«Вернуть по умолчанию» возвращает всё точно в исходное состояние.",
        "Administrator mode - every tweak is available.":
            "Режим администратора — доступны все твики.",
        "Tip: run as administrator to unlock registry, service, QoS and update tweaks.":
            "Совет: запустите от имени администратора, чтобы открыть твики реестра, служб, QoS и обновлений.",
        # ---- v1.4.0: updates timeline --------------------------------- #
        "RELEASE TIMELINE": "ХРОНОЛОГИЯ ВЫПУСКОВ",
        "Release timeline": "Хронология выпусков",
        "Every release with its full date and what changed in it. Open a version to read the notes; the newest release is open by default.":
            "Каждый выпуск с полной датой и списком изменений. Откройте версию, чтобы прочитать заметки; последняя версия открыта по умолчанию.",
        # ---- v1.5.0: profile-specific sections ------------------------ #
        "CPU & Scheduler Max Performance": "Максимум CPU и планировщика",
        "GPU & Frame Pacing Boost": "GPU и стабильность кадров",
        "Smart Memory & Shader Cache Purge": "Очистка памяти и кэша шейдеров",
        "Input & USB/HID Polling Responsiveness": "Отзывчивость ввода и опрос USB/HID",
        "Timer Resolution & MMCSS Thread Priority": "Точность таймера и приоритет потоков MMCSS",
        "DWM / Fullscreen Presentation Latency": "Задержка DWM и полноэкранного режима",
        "Balanced Quiet Power & Thermal Profile": "Тихий энергобаланс и температура",
        "Background Update & Telemetry Pause": "Пауза обновлений и телеметрии",
        "Gentle Standby Memory Trim": "Мягкая очистка standby-памяти",
        "Keeps your processor focused on the game: foreground priority, all cores awake, faster disk access for the active app, gaming thread priority with a precise timer, and the Ultimate/High power plan with USB/PCIe power saving off.":
            "Держит процессор сфокусированным на игре: приоритет активному приложению, все ядра активны, быстрый доступ к диску, игровой приоритет потоков с точным таймером и план «Максимальная производительность» с отключённым энергосбережением USB/PCIe.",
        "Removes layers between the game and the graphics card: fullscreen optimizations and MPO off, hardware GPU scheduling on, Game Bar capture hooks off and lighter transparency effects.":
            "Убирает слои между игрой и видеокартой: отключены оптимизации полного экрана и MPO, включено аппаратное планирование GPU, отключены хуки записи Game Bar и облегчены эффекты прозрачности.",
        "Stops Windows spending your resources in the background: telemetry and diagnostic services off, search indexing and background UWP apps off, plus tips, suggested apps and silent installs disabled.":
            "Windows перестаёт тратить ресурсы в фоне: отключены службы телеметрии и диагностики, индексация поиска и фоновые UWP-приложения, а также советы, рекомендованные приложения и тихая установка.",
        "Frees RAM and reduces disk churn: trims idle working sets, clears standby memory and shader caches, disables hibernation and SysMain, and flushes the DNS cache.":
            "Освобождает RAM и снижает нагрузку на диск: сжимает простаивающие рабочие наборы, очищает standby-память и кэши шейдеров, отключает гибернацию и SysMain, сбрасывает кэш DNS.",
        "Prioritises your input path: the foreground app gets scheduling priority and the high-performance power plan, with USB selective suspend and PCIe power saving off so mice, keyboards and controllers are polled without delays.":
            "Приоритет пути ввода: активное приложение получает приоритет планирования и производительный план питания, а выборочная приостановка USB и энергосбережение PCIe отключены, чтобы мышь, клавиатура и геймпад опрашивались без задержек.",
        "Gives games the MMCSS High scheduling category with a precise timer and keeps every CPU core awake, so frame pacing and input stay steady instead of waiting for a sleeping core.":
            "Даёт играм категорию MMCSS High с точным таймером и держит все ядра CPU активными, чтобы стабильность кадров и ввод не ждали пробуждения «спящего» ядра.",
        "Cuts desktop composition latency: fullscreen optimizations and MPO off, GPU scheduling on, Game Bar capture hooks off and lighter visual effects.":
            "Снижает задержку композиции рабочего стола: отключены оптимизации полного экрана и MPO, включено планирование GPU, отключены хуки записи Game Bar и облегчены визуальные эффекты.",
        "Keeps the PC calm and cool: balanced power plan, softer animations and transparency, and no Game Bar capture overhead - less heat and fan noise for everyday work.":
            "Держит ПК спокойным и прохладным: сбалансированный план питания, мягкие анимации и прозрачность, без накладных расходов записи Game Bar — меньше тепла и шума вентиляторов в повседневной работе.",
        "Quiets Windows in the background: telemetry and diagnostic services off, and tips, suggested apps and silent installs disabled so updates do not steal your bandwidth.":
            "Успокаивает Windows в фоне: отключены службы телеметрии и диагностики, советы, рекомендованные приложения и тихая установка, чтобы обновления не забирали ваш трафик.",
        "Light-touch memory hygiene: trims idle standby memory, clears shader caches and flushes DNS - no services disabled and no power changes.":
            "Лёгкая гигиена памяти: очищает простаивающую standby-память, кэши шейдеров и сбрасывает DNS — без отключения служб и изменения питания.",
        "Comprehensive FPS/latency profile: all four performance sections - scheduler, core parking, I/O priority, MMCSS/timer, Ultimate power + USB/PCIe, fullscreen/MPO, hardware GPU scheduling, Game DVR, visuals, telemetry services, indexing/UWP, tips off, RAM/shader cleanup and hibernation/SysMain off.":
            "Комплексный профиль FPS/задержки: все четыре раздела производительности — планировщик, парковка ядер, приоритет ввода-вывода, MMCSS/таймер, максимальное питание + USB/PCIe, полный экран/MPO, аппаратное планирование GPU, Game DVR, визуальные эффекты, службы телеметрии, индексация/UWP, отключение советов, очистка RAM/шейдеров и гибернации/SysMain.",
        "Leaves RAM/background apps untouched; focuses on input/USB polling responsiveness, MMCSS timer precision, unparked cores and clean fullscreen presentation.":
            "Не трогает RAM и фоновые приложения; фокус на отзывчивости ввода/USB, точности таймера MMCSS, разблокированных ядрах и чистом полноэкранном выводе.",
        "Profile selected": "Профиль выбран",
        # ---- v1.5.0: network tab tweaks -------------------------------- #
        "NETWORK & PING TWEAKS": "СЕТЕВЫЕ ТВИКИ И ПИНГ",
        "Network & ping tweaks": "Сетевые твики и пинг",
        "Low-latency network tweaks that used to live on the Boost tab: TCP NoDelay and fast ACKs, network throttling off, NIC power saving off, game QoS priority and Windows updates paused. They change Windows settings, so they are locked in --preview; Restore Defaults on the Boost tab reverts them.":
            "Низколатентные сетевые твики, которые раньше были на вкладке Boost: TCP NoDelay и быстрые ACK, отключение троттлинга сети и энергосбережения NIC, приоритет QoS для игр и пауза обновлений Windows. Они меняют настройки Windows, поэтому заблокированы в --preview; «Вернуть по умолчанию» на вкладке Boost откатит их.",
        "These low-latency network tweaks apply here instead of on the Boost tab. Restore Defaults on the Boost tab reverts them.":
            "Эти низколатентные сетевые твики применяются здесь, а не на вкладке Boost. «Вернуть по умолчанию» на вкладке Boost откатит их.",
        "Apply Selected": "Применить выбранное",
        "Select at least one tweak to apply.": "Выберите хотя бы один твик для применения.",
        "Applying network tweaks…": "Применение сетевых твиков…",
        # ---- v1.5.0: monitor ------------------------------------------ #
        "CPU, GPU, RAM and ping at a glance. CPU and RAM match Task Manager; GPU shows load and temperature; PING shows the round-trip time to your server. Everything here is read-only - nothing on your PC is changed.":
            "CPU, GPU, RAM и пинг одним взглядом. CPU и RAM совпадают с Диспетчером задач; GPU показывает нагрузку и температуру; PING — время отклика до сервера. Всё только для чтения — ничего на ПК не меняется.",
        "Shows how hard your processor, graphics card and memory are working right now. CPU or GPU staying near 100% means the game is using everything it can; RAM climbing towards the total means memory is getting tight.":
            "Показывает, насколько сейчас загружены процессор, видеокарта и память. CPU или GPU у 100% означают, что игра использует всё возможное; RAM, растущая к максимуму, говорит о нехватке памяти.",
        "Live CPU, GPU and RAM usage over the last minute. Hover the chart to read the exact value at any moment.":
            "Живая загрузка CPU, GPU и RAM за последнюю минуту. Наведите курсор, чтобы увидеть точное значение в любой момент.",
        "Shows how long a signal takes to reach your game server. Ping is the round trip; jitter is how much it wobbles. Spikes here usually mean lag or packet loss.":
            "Показывает, сколько сигнал идёт до игрового сервера. Пинг — это полный путь туда и обратно, джиттер — его разброс. Всплески обычно означают лаг или потерю пакетов.",
        "Ping and jitter to your target over the last minute. Lower is better; a flat line means a stable connection.":
            "Пинг и джиттер до вашей цели за последнюю минуту. Чем ниже, тем лучше; ровная линия — стабильное соединение.",
        "Every running app with its CPU, memory, disk and network use. Sort by what is eating your PC or search for a name, then End Task or raise its priority. Windows idle noise is hidden and protected system processes are refused.":
            "Каждое запущенное приложение с его CPU, памятью, диском и сетью. Сортируйте по тому, что нагружает ПК, или ищите по имени, затем завершите задачу или повысьте приоритет. Простой Windows скрыт, а защищённые системные процессы не затрагиваются.",
        "Process": "Процесс",
        "PID": "PID",
        "CPU %": "CPU %",
        "Memory (MB)": "Память (МБ)",
        "Disk": "Диск",
        "Network": "Сеть",
        "N/A - no GPU counter": "Н/Д — нет счётчика GPU",
        # ---- v1.5.0: misc --------------------------------------------- #
        "Read-only preview mode — every system tweak is locked":
            "Режим только для просмотра — все системные изменения заблокированы",
        "{ok} applied, {fail} need attention":
            "{ok} применено, {fail} требует внимания",
        "Done - {n} step(s) completed": "Готово — выполнено шагов: {n}",
        "Applying {name}…": "Применяю {name}…",
        "Tweaks active since {time}": "Твики активны с {time}",
        "Selected: {name} (PID {pid})": "Выбрано: {name} (PID {pid})",
        "Read-only preview": "Только для просмотра",
        "{action} is locked while running in preview mode.":
            "{action} заблокировано в режиме просмотра.",
        "CloudPulse was started with --preview for UI inspection, so no registry, power-plan, priority, memory, DNS or cleanup changes can happen.\n\nClose this window and run run.bat (without --preview) to use {action} for real.":
            "CloudPulse запущен с --preview для просмотра интерфейса, поэтому изменения реестра, плана питания, приоритетов, памяти, DNS и очистки невозможны.\n\nЗакройте это окно и запустите run.bat (без --preview), чтобы использовать «{action}» по-настоящему.",
        'CONFIGURATION BACKUP & SAFETY': 'РЕЗЕРВНАЯ КОПИЯ И БЕЗОПАСНОСТЬ КОНФИГА',
        'Configuration backup': 'Резервная копия конфигурации',
        'Confirm before applying system tweaks': 'Подтверждать системные изменения',
        'Ask for confirmation before Apply Profile, DNS changes, cleanup and other system tweaks.': 'Спрашивать подтверждение перед «Применить профиль», сменой DNS, очисткой и другими системными изменениями.',
        'Your settings live in config.local.json - export a copy before big changes.': 'Ваши настройки хранятся в config.local.json — перед большими изменениями сохраните копию.',
        'Pure White & Black': 'Чистый белый и чёрный',
        'Amethyst Night': 'Аметистовая ночь',
        'Obsidian Purple': 'Обсидиан фиолетовый',
        'Pure Monochrome': 'Чистый монохром',
        'Midnight Blue': 'Полуночный синий',
        'Crimson Dark': 'Тёмный багровый',
        'Cyber Emerald': 'Кибер-изумруд',
        'Purple': 'Фиолетовый',
        'Blue': 'Синий',
        'Cyan': 'Голубой',
        'Emerald': 'Изумрудный',
        'Crimson': 'Багровый',
        'Amber': 'Янтарный',
        'White': 'Белый',
        'Neon Emerald': 'Неоновый изумруд',
        'Ice Cyan': 'Ледяной циан',
        'Crimson Sunset': 'Багровый закат',
        'Cache cleaner, power plans, hardware specs and repair - scans are read-only.': 'Очистка кэша, планы питания, характеристики ПК и ремонт — сканирование только для чтения.',
        'Include this target in the next clean': 'Включить эту цель в следующую очистку',
        'Browser / WebView2 caches': 'Кэши браузеров / WebView2',
        'Windows Update & temp logs': 'Логи обновлений и временные файлы Windows',
        'Balanced': 'Сбалансированный',
        'High Performance': 'Высокая производительность',
        'Ultimate Performance': 'Максимальная производительность',
        'HARDWARE & OS SPECS': 'ХАРАКТЕРИСТИКИ ПК И ОС',
        'Hardware specs': 'Характеристики ПК',
        'Copy Specs': 'Копировать характеристики',
        'Specs copied to clipboard.': 'Характеристики скопированы в буфер обмена.',
        'Active plan: {name}': 'Активный план: {name}',
        'Running {action}…': 'Выполняется {action}…',
        'Flush DNS & Winsock Reset': 'Сброс DNS и Winsock',
        'Clear DirectX/GPU Shader Cache': 'Очистить кэш шейдеров DirectX/GPU',
        'Reset Windows Audio Service': 'Перезапустить службу аудио Windows',
        'Motherboard': 'Материнская плата',
        'Windows': 'Windows',
        'total reclaimable ≈ {mb} MB': 'всего можно освободить ≈ {mb} МБ',
        'Russia & CIS': 'Россия и СНГ',
        'Europe': 'Европа',
        'Asia': 'Азия',
        'Americas': 'Америка',
        'NETWORK OPTIMIZER & ANTI-LAG': 'СЕТЕВОЙ УСКОРИТЕЛЬ И АНТИ-ЛАГ',
        'Network optimizer': 'Сетевой ускоритель',
        'Six low-latency optimizations - expand to choose.': 'Шесть низколатентных оптимизаций — разверните, чтобы выбрать.',
        'Socket Buffer Tuning': 'Настройка буферов сокетов',
        'Raises the AFD send/receive socket buffers so bursts of game traffic are not dropped under load.': 'Увеличивает буферы отправки/приёма сокетов AFD, чтобы всплески игрового трафика не терялись под нагрузкой.',
        'Network Optimizer & Anti-Lag': 'Сетевой ускоритель и анти-лаг',
        'Six low-latency network optimizations: TCP NoDelay and fast ACKs, network throttling off, NIC power saving off, QoS DSCP priority for games and socket buffer tuning.': 'Шесть низколатентных сетевых оптимизаций: TCP NoDelay и быстрые ACK, отключение троттлинга сети и энергосбережения NIC, приоритет QoS DSCP для игр и настройка буферов сокетов.',
        'best': 'лучший',
        'User temp files (%TEMP%)': 'Временные файлы пользователя (%TEMP%)',
        'DirectX shader cache': 'Кэш шейдеров DirectX',
        'GPU driver caches': 'Кэши драйверов GPU',
        'Recycle Bin': 'Корзина',
        'This power plan is not installed on this PC.': 'Этот план питания не установлен на этом ПК.',
        "no reply": "нет ответа",
        "not tested": "не проверено",
        "timeout": "таймаут",
        "idle": "простой",
        "host or IP (e.g. 1.1.1.1)": "хост или IP (например 1.1.1.1)",
        "port (optional, e.g. 443)": "порт (необязательно, например 443)",
        "unstable": "нестабильно",
        "stable": "стабильно",
        "live": "в реальном времени",
        "cancelling…": "отмена…",
        "No servers configured.": "Серверы не настроены.",
        "No server replied (timeouts).": "Ни один сервер не ответил (таймауты).",
        "Benchmarking...": "Тестирование...",
        "No DNS results.": "Нет результатов DNS.",
        "Flushing DNS resolver + ARP cache…":
            "Сброс DNS-резолвера и ARP-кэша…",
        "Enter a host or IP address.": "Введите хост или IP-адрес.",
        "Port must be a number.": "Порт должен быть числом.",
        "Checking...": "Проверка...",
        "scanning sizes…": "сканирование размеров…",
        "n/a": "н/д",
        "cleanable": "можно очистить",
        "empty": "пусто",
        "no targets selected": "цели не выбраны",
        "cleaning…": "очистка…",
        "clean failed": "очистка не удалась",
        "armed": "запущен",
        "timer cancelled": "таймер отменён",
        "done": "готово",
        "No power plans found.": "Планы питания не найдены.",
        "No plan selected.": "План не выбран.",
        "Restarting Explorer…": "Перезапуск Проводника…",
        "Clearing Windows Update cache…":
            "Очистка кэша обновлений Windows…",
        "End task": "Завершить задачу",
        "IP or hostname (e.g. 1.1.1.1)":
            "IP или имя хоста (например 1.1.1.1)",
        "Revert every tweak CloudPulse has applied?":
            "Отменить все твики, применённые CloudPulse?",
        'Top Net': 'По сети',
        'Active Disk': 'Активный диск',
        'Background': 'Фоновый',
        'RAM OPTIMIZER': 'ОПТИМИЗАЦИЯ ОЗУ',
        'RAM optimizer': 'Оптимизатор ОЗУ',
        'Shows how much memory is in use, free and cached right now. Free Memory trims idle app working sets and clears the standby (cached) list, so Windows hands RAM back to your games. It is a real system action, so it is locked in --preview.': 'Показывает, сколько памяти занято, свободно и в кэше прямо сейчас. «Освободить память» сжимает рабочие наборы простаивающих приложений и очищает standby-список, чтобы Windows отдала ОЗУ вашим играм. Это реальное действие, поэтому в --preview оно заблокировано.',
        '{used} GB used of {total} GB ({pct}%)': 'Использовано {used} ГБ из {total} ГБ ({pct}%)',
        'Free: {free} GB   ·   Cached/standby: {cached} GB': 'Свободно: {free} ГБ   ·   Кэш/standby: {cached} ГБ',
        'Free Memory': 'Освободить память',
        'Freeing memory…': 'Освобождение памяти…',
        'Apply Network Boost': 'Применить сетевой буст',
        'Show individual network tweaks': 'Показать отдельные сетевые твики',
        'Quick IP:Port presets for popular game and DNS servers.': 'Быстрые пресеты IP:порт для популярных игровых и DNS-серверов.',
        'Configuration backup': 'Резервная копия конфигурации',
        'Keeps your settings safe: export config.local.json to a file, import it on any PC, or reset everything to defaults. The confirmation switch decides whether system tweaks ask you first before they run.': 'Сохраняет настройки в безопасности: экспорт config.local.json в файл, импорт на любом ПК или сброс к значениям по умолчанию. Переключатель подтверждения решает, спрашивать ли перед системными изменениями.',
        'Measures how fast eight public DNS providers answer a real query, then applies the fastest with one click. Applying DNS changes Windows settings, so it is locked in --preview. The benchmark itself is read-only.': 'Измеряет, как быстро восемь публичных DNS-провайдеров отвечают на реальный запрос, и применяет самый быстрый в 1 клик. Применение DNS меняет настройки Windows, поэтому заблокировано в --preview. Сам тест только читает данные.',
        'Pings real servers in Russia & CIS, Europe, Asia and the Americas so you can see which region gives you the lowest latency. Use the region pills to filter, Ping All to measure everything and Find Best Server to highlight the fastest one. Only network probes are sent - nothing is changed.': 'Пингует реальные серверы в России и СНГ, Европе, Азии и Америке, чтобы найти регион с минимальной задержкой. Фильтруйте по регионам, «Пинговать все» измеряет всё, «Найти лучший сервер» подсвечивает самый быстрый. Отправляются только сетевые пробы — ничего не меняется.',
        'Quick fixes for common Windows annoyances: restart Explorer (taskbar/desktop glitches), clear the Windows Update download cache, flush DNS + reset Winsock, clear shader caches, restart the audio service, run a read-only DISM/SFC health check, and open the Sound / Display / Network control panels. The actions change the system, so they are locked in --preview; the health check and shortcuts are read-only.': 'Быстрые исправления частых проблем Windows: перезапуск Проводника, очистка кэша обновлений, сброс DNS + Winsock, очистка кэшей шейдеров, перезапуск аудиослужбы, проверка DISM/SFC и панели звука/экрана/сети. Действия меняют систему и заблокированы в --preview; проверка и ярлыки только читают.',
        'Scans temporary files, DirectX/NVIDIA/AMD shader caches, GPU driver caches, browser caches, Windows update leftovers and the Recycle Bin. Cleaning deletes only these whitelisted folders - never your documents. Caches rebuild automatically, so this is safe and reversible in practice.': 'Сканирует временные файлы, кэши шейдеров DirectX/NVIDIA/AMD, кэши драйверов GPU, кэши браузеров, остатки обновлений Windows и Корзину. Очистка удаляет только эти разрешённые папки — никогда ваши документы. Кэши создаются заново, поэтому это безопасно и обратимо.',
        'Six real latency optimizations for online games. Press Apply Network Boost for the whole preset, or expand the card and pick individual tweaks. Everything is recorded, so Restore Defaults on the Boost tab puts it back. Locked in --preview.': 'Шесть реальных оптимизаций задержки для онлайн-игр. Нажмите «Применить сетевой буст» для всего пресета или разверните карточку и выберите отдельные твики. Всё записывается, поэтому «Вернуть по умолчанию» на вкладке Boost откатит изменения. Заблокировано в --preview.',
        'Switches Windows between Balanced, High Performance and Ultimate Performance in one click. A faster plan keeps the CPU at higher clocks for games; Balanced saves power and heat. Every switch is recorded so Restore Defaults on the Boost tab can put the old plan back (locked in --preview).': 'Переключает Windows между «Сбалансированный», «Высокая производительность» и «Максимальная производительность» в 1 клик. Быстрый план держит CPU на высоких частотах для игр; сбалансированный экономит энергию и тепло. Каждое переключение записывается, и «Вернуть по умолчанию» на вкладке Boost вернёт прежний план (заблокировано в --preview).',
        'These network tweaks apply here instead of on the Boost tab. Restore Defaults on the Boost tab reverts them.': 'Эти сетевые твики применяются здесь, а не на вкладке Boost. «Вернуть по умолчанию» на вкладке Boost откатит их.',
        'Sizes are scanned read-only. Only whitelisted caches are touched (temp files, shader/GPU/browser caches, update logs, Recycle Bin).': 'Размеры сканируются только для чтения. Очищаются лишь разрешённые кэши (временные файлы, кэши шейдеров/GPU/браузеров, логи обновлений, Корзина).',
        'Card glow / border intensity': 'Свечение карточек / яркость рамок',
        'Cache cleaner, power plans, memory optimizer and repair - scans are read-only.': 'Очистка кэша, планы питания, оптимизатор ОЗУ и ремонт — сканирование только для чтения.',
        'The quick actions are real changes (locked in --preview). The health check is read-only.': 'Быстрые действия реально меняют систему (заблокированы в --preview). Проверка здоровья только читает данные.',
        'Dynamic Tick & Clock Jitter Off': 'Динамический тик и дрожание таймера выключены',
        'Turns off the variable timer tick (bcdedit disabledynamictick yes) so frame times stay steady and micro-stutters disappear.': 'Отключает переменный тик таймера (bcdedit disabledynamictick yes), чтобы время кадра оставалось стабильным и исчезли микрорывки.',
        'High Game Disk I/O Priority': 'Высокий приоритет диска для игр',
        'Raises IoPageLockLimit so open-world texture and asset streaming is not throttled by the memory manager.': 'Повышает IoPageLockLimit, чтобы подгрузка текстур и ресурсов открытого мира не тормозилась менеджером памяти.',
        'Scheduled Telemetry Tasks Off': 'Задачи телеметрии по расписанию выключены',
        'Disables the Windows diagnostics and Customer Experience Improvement scheduled tasks so they stop stealing CPU during heavy scenes.': 'Отключает задачи диагностики Windows и программы улучшения качества, чтобы они не забирали CPU в тяжёлых сценах.',
        'Raw Mouse Input (Acceleration Off)': 'Сырой ввод мыши (ускорение выключено)',
        'Sets MouseSpeed=0 and clears both pointer thresholds so the cursor moves 1:1 with your hand.': 'Ставит MouseSpeed=0 и обнуляет пороги указателя, чтобы курсор двигался 1:1 с вашей рукой.',
        'USB/HID Power Saving Lock Off': 'Блокировка энергосбережения USB/HID',
        'Disables USB selective suspend for input devices so mice, keyboards and controllers never micro-sleep between polls.': 'Отключает выборочную приостановку USB для устройств ввода, чтобы мышь, клавиатура и геймпад не засыпали между опросами.',
        'Flip-Model & Frame Queue Tuning': 'Flip-модель и настройка очереди кадров',
        'Enables the DirectX swap-effect upgrade (flip model) and disables VRR optimizations for the lowest click-to-photon display latency.': 'Включает обновление swap-effect DirectX (flip-модель) и отключает VRR-оптимизации для минимальной задержки «клик → фотон».',
        'Limit Delivery Optimization Bandwidth': 'Ограничить трафик Delivery Optimization',
        'Caps Windows background download bandwidth so updates and Store apps never saturate your connection while you browse.': 'Ограничивает фоновую загрузку Windows, чтобы обновления и Store не забивали канал во время работы.',
        'Quiet Thermal Cap (85%)': 'Тихий тепловой лимит (85%)',
        'Limits the processor to 85% maximum - cooler, quieter fans with no noticeable slowdown for browsing or video.': 'Ограничивает процессор 85% максимумом — вентиляторы тише и холоднее без заметных потерь при браузере и видео.',
        'Gentle Idle Working-Set Trim': 'Мягкая очистка рабочих наборов',
        'Trims only the largest idle processes and clears standby memory softly, keeping the desktop responsive without hard gaming locks.': 'Сжимает только крупные простаивающие процессы и аккуратно чистит standby-память, не зажимая систему как игровой твик.',
        'LSO & Interrupt Moderation Off': 'LSO и модуляция прерываний выключены',
        'Disables Large Send Offload and interrupt moderation on your adapters so packets are not batched - less burst delay in fast online games.': 'Отключает Large Send Offload и модуляцию прерываний на адаптерах, чтобы пакеты не собирались пачками — меньше задержек в быстрых играх.',
        'TCP Auto-Tuning & ECN Tuning': 'TCP авто-настройка и ECN',
        'Sets TCP auto-tuning back to normal and disables ECN, which stops some ISP routers from buffering packets and spiking your ping.': 'Возвращает авто-настройку TCP в normal и отключает ECN, чтобы часть роутеров провайдера не буферизовала пакеты и не поднимала пинг.',
        'UDP Game Port Priority + P2P Off': 'Приоритет UDP-портов игр + P2P выключен',
        'Marks UDP game ports with high QoS priority and disables Delivery Optimization peer-to-peer uploads that spike in-game ping.': 'Помечает UDP-порты игр высоким приоритетом QoS и отключает P2P-загрузки Delivery Optimization, которые поднимают пинг.',
        'NEW': 'ДОБАВЛЕНО',
        'IMPROVED': 'ДОРАБОТАНО',
        'FIXED': 'ИСПРАВЛЕНО',
        'REMOVED': 'УДАЛЕНО',
        'Nine low-latency optimizations - expand to choose.': 'Девять низколатентных оптимизаций — разверните, чтобы выбрать.',
        'Target: -': 'Цель: -',
        'Target: {host} (live telemetry ping)': 'Цель: {host} (живой пинг телеметрии)',
        '{mb} MB · {n} files': '{mb} МБ · {n} файлов',
        'New theme, deeper Boost libraries and a final layout fix': 'Новая тема, глубже библиотеки Boost и финальная правка вёрстки',
        'Task Manager parity, lighter app, cleaner toggles': 'Паритет с Диспетчером задач, легче приложение, чище переключатели',
        'Visual and core UI overhaul - public release': 'Визуальное и базовое обновление интерфейса — пу��личный релиз',
        'Real-action audit, Task Manager parity, bundle overhaul': 'Аудит реальных действий, паритет с Диспетчером задач, переработка пакетов',
        'Languages, help popovers, deeper profiles, polished UI': 'Языки, подсказки, глубже профили, отполированный интерфейс',
        'Deep tweaks, Task Manager parity, Network Suite': 'Глубокие твики, паритет с Диспетчером задач, сетевой центр',
        'Profiles, accurate monitor, updates feed': 'Профили, точный монитор, лента обновлений',
        'Five-tab rebuild, toolbox, safety hardening': 'Перестройка на пять вкладок, инструменты, усиление безопасности',
        'Initial release': 'Первый выпуск',
        'Added the Crimson Obsidian theme - deep charcoal black with rich ruby-red accents - to Settings.': 'В раздел «Настройки» добавлена новая графитово-рубиновая тема оформления Crimson Obsidian.',
        'Added the Kernel & Interrupt Latency Tuning library to Low Latency: MSI interrupts for GPU/USB controllers, a stable timer tick and fully responsive cores.': 'В профиль Low Latency добавлена библиотека «Настройка задержек ядра и прерываний»: MSI-прерывания для GPU/USB, стабильный тик таймера и полная отзывчивость ядер.',
        'Added the Quiet Background & Thermal Comfort library to Chill: background search and telemetry pause, update bandwidth is throttled and PCIe/USB use gentle power saving.': 'В профиль Chill добавлена библиотека «Тихий фон и тепловой комфорт»: пауза фоновой индексации и телеметрии, ограничение трафика обновлений и мягкое энергосбережение PCIe/USB.',
        'Added Disable Multi-Plane Overlay (MPO) to the GPU & Frame Pacing library of Max FPS.': 'В библиотеку GPU и стабильности кадров профиля Max FPS добавлено «Отключение Multi-Plane Overlay (MPO)».',
        'Toolbox gained Rebuild Icon & Thumbnail Cache + Shell Refresh, a one-click fix for blank or broken Explorer icons.': 'В «Инструментах» появилось «Пересобрать кэш значков и миниатюр + обновить проводник» — исправление пустых или сломанных значков в 1 клик.',
        'CPU % now comes from the native PerfOS_Processor counter, the same kernel counter Task Manager displays, and GPU telemetry is read directly from nvml.dll.': 'CPU % теперь берётся из нативного счётчика PerfOS_Processor (тот же счётчик ядра, что показывает Диспетчер задач), а телеметрия GPU читается напрямую из nvml.dll.',
        'The packet-target and preset selectors on Network ignore the mouse wheel - only a click changes them.': 'Селекторы цели пакетов и пресетов на вкладке «Сеть» игнорируют колесо мыши — меняются только кликом.',
        'Toolbox and Network no longer start scrolled under the titlebar: identical outer margins and an explicit scroll-to-top every time a page is shown.': '«Инструменты» и «Сеть» больше не открываются прокрученными под заголовком: одинаковые внешние отступы и явный сброс прокрутки вверх при каждом показе страницы.',
        'Removed the basic Sound and Display settings buttons from Windows Repair & Quick Actions.': 'Из «Ремонта Windows и быстрых действий» удалены базовые кнопки настройки звука и экрана.',
        "CPU % is read on Task Manager's own 1-second window and the CPU gauge shows the real boost clock instead of the base frequency.": 'CPU % считывается в том же 1-секундном окне, что и в Диспетчере задач, а индикатор CPU показывает реальную частоту буста вместо базовой.',
        "GPU % follows Task Manager's method - the busiest single engine instead of a sum - with nvidia-smi for VRAM and temperature.": 'GPU % следует методике Диспетчера задач — самый нагруженный отдельный движок вместо суммы, а nvidia-smi даёт VRAM и температуру.',
        'CloudPulse itself is much lighter: GPU, process and temperature polling pause unless Monitor is visible, ping slows down elsewhere and graphs stop repainting off-tab.': 'Сам CloudPulse стал заметно легче: опрос GPU, процессов и температур приостанавливается, когда вкладка «Монитор» не видна, пинг замедляется в остальных местах, а графики не перерисовываются вне вкладки.',
        'Toggle switches are a crisp 44x22 pill with a subtle border, one smooth animation and no glow artefacts.': 'Переключатели стали чёткими пилюлями 44x22 с тонкой рамкой, одной плавной анимацией и без артефактов свечения.',
        'Every description label expands and wraps, so no setting text is clipped in any language.': 'Каждая подпись описания растягивается и переносится, поэтому текст настроек не обрезается ни в одном языке.',
        'Removed the redundant selected/off badges next to the Boost and Network toggles.': 'Убраны лишние бейджи selected/off рядом с переключателями Boost и Network.',
        'New CloudPulse app icon - a centred cloud and pulse mark in six sizes - used by the window, taskbar, tray and the built exe.': 'Новый значок CloudPulse — облако с пульсом по центру в шести размерах — для окна, панели задач, трея и собранного exe.',
        'The whole interface is available in six languages: Russian, English, German, French, Spanish and Simplified Chinese.': 'Весь интерфейс доступен на шести языках: русский, английский, немецкий, французский, испанский и упрощённый китайский.',
        'Boost shows only the sections of the selected profile, and the network optimizations moved to their own Network card.': 'Boost показывает только разделы выбранного профиля, а сетевые оптимизации переехали в отдельную карточку «Сеть».',
        'Network Optimizer & Anti-Lag card, a region-grouped server radar, eight DNS providers, a power-plan switcher and a live RAM optimizer in Toolbox.': 'Карточка «Сетевой ускоритель и анти-лаг», радар серверов по регионам, восемь DNS-провайдеров, переключатель планов питания и живой оптимизатор ОЗУ в «Инструментах».',
        'Monitor shows large centred gauge values, full-width gauges and a process inspector with labelled columns.': '«Монитор» показывает крупные значения в центре индикаторов, индикаторы на всю ширину и инспектор процессов с подписанными колонками.',
        'Settings gained two themes, three accent colours, a drag-only opacity slider and a configuration backup card.': 'В «Настройках» появились две темы, три акцентных цвета, ползунок прозрачности только для перетаскивания и карточка резервной копии конфигурации.',
        'Two PDH decoding bugs that could make CPU and GPU readings zero were fixed.': 'Исправлены две ошибки декодирования PDH, из-за которых показания CPU и GPU могли обнуляться.',
        'The redundant Custom profile, the Startup Manager, the Power Timer and the PC specs card were removed.': 'Удалены лишний профиль Custom, менеджер автозагрузки, таймер питания и карточка характеристик ПК.',
        'Administrator detection with a one-click Restart as Administrator banner, and every row now reports Applied or Requires Admin.': 'Определение администратора с кнопкой «Перезапустить от имени администратора», и каждая строка теперь сообщает «Применено» или «Нужен администратор».',
        'Boost was rebuilt around real optimization bundles with a help popover on each, and four more FPS tweaks were added.': 'Boost переработан вокруг реальных пакетов оптимизации с подсказкой на каждом, и добавлены ещё четыре FPS-твика.',
        'Network tab: 1-click Gaming Network Boost, Smart DNS Optimizer, stack repair and a 20-packet loss check.': 'Вкладка «Сеть»: игровой сетевой буст в 1 клик, умный оптимизатор DNS, ремонт стека и проверка потерь на 20 пакетах.',
        'Telemetry moved closer to Task Manager, and the Monitor gauges and process cards were polished.': 'Телеметрия стала ближе к Диспетчеру задач, индикаторы и карточки процессов «Монитора» отполированы.',
        'Updates became a release timeline with badges, dates and tagged changes.': '«Обновления» стали лентой релизов с бейджами, датами и тегированными изменениями.',
        'The empty network chart and header pill were removed, and Restore Defaults now restarts disabled services.': 'Удалены пустой сетевой график и пилюля в заголовке, а «Вернуть по умолчанию» теперь перезапускает отключённые службы.',
        'A localisation engine with Russian, English and German, switchable live in Settings.': 'Механизм локализации с русским, английским и немецким, переключаемым вживую в «Настройках».',
        'Human-friendly help popovers on every tweak and utility.': 'Понятные подсказки на каждом твике и утилите.',
        'Mini Mode was removed for a clean 980x660 window with a Settings gear.': 'Mini Mode удалён ради чистого окна 980x660 с шестерёнкой настроек.',
        'Five themes, four deep Max FPS optimizations and a Monitor with four arc gauges.': 'Пять тем, четыре глубокие оптимизации Max FPS и «Монитор» с четырьмя дуговыми индикаторами.',
        'Network got more servers and a DNS optimizer; Toolbox got a cache breakdown, Explorer restart and health check.': 'В «Сети» больше серверов и оптимизатор DNS; в «Инструментах» разбивка кэша, перезапуск Проводника и проверка здоровья.',
        'Max FPS grew to ten real optimizations and the Network Suite was introduced.': 'Max FPS вырос до десяти реальных оптимизаций, появился сетевой центр.',
        'Monitor overhaul: Task Manager-style CPU and RAM accuracy, arc gauges and a modern process list.': 'Переработка «Монитора»: точность CPU и RAM как в Диспетчере задач, дуговые индикаторы и современный список процессов.',
        'UI polish: refined spacing, borders, hover states and smoother animations.': 'Полировка интерфейса: отступы, рамки, hover-состояния и плавные анимации.',
        'Four customizable profiles with per-tweak toggles, an Updates tab and a compact Settings gear.': 'Четыре настраиваемых профиля с переключателями по каждому твику, вкладка «Обновления» и компактная шестерёнка настроек.',
        'More accurate CPU, RAM, GPU and network metrics with smoother charts.': 'Более точные метрики CPU, RAM, GPU и сети с плавными графиками.',
        'The Boost / Monitor / Network / Toolbox / Settings layout with pill tabs.': 'Раскладка Boost / Монитор / Сеть / Инструменты / Настройки с пилюлями-вкладками.',
        'Mini Mode, switchable themes, a tray icon and the Alt+G hotkey.': 'Mini Mode, переключаемые темы, значок в трее и горячая клавиша Alt+G.',
        'Cache cleaner, startup manager, power countdown and power-plan switcher.': 'Очистка кэша, менеджер автозагрузки, таймер питания и переключатель планов питания.',
        'Basic boost toggles with reversible Apply and Restore.': 'Базовые переключатели буста с обратимыми «Применить» и «Восстановить».',
        'Live CPU, RAM and GPU telemetry with a simple ping radar.': 'Живая телеметрия CPU, RAM и GPU с простым пинг-радаром.',
        'Read-only preview mode and a central safety guard.': 'Режим просмотра только для чтения и центральная защита.',
        'LATEST': 'ПОСЛЕДНЯЯ',
        'PUBLIC': 'ПУБЛИЧНАЯ',
        'FIX': 'ИСПРАВЛЕНИЕ',
        'BETA PREP': 'БЕТА',
        'The Network Optimizer now applies nine real ping optimizations: LSO and interrupt moderation off, TCP auto-tuning/ECN tuning and UDP game-port priority with Delivery Optimization P2P off joined the original six.': 'Сетевой ускоритель теперь применяет девять реальных оптимизаций пинга: отключение LSO и модуляции прерываний, настройка TCP auto-tuning/ECN и приоритет UDP-портов игр с отключением P2P передачи Optimization присоединились к исходным шести.',
        'Controls stay in horizontal rows: power plans, repair actions, flush buttons and the language / theme pickers wrap naturally instead of stacking into tall columns.': 'Управление остаётся в горизонтальных строках: планы питания, действия ремонта, кнопки сброса сети и выбор языка/темы переносятся естественно, а не складываются в высокие столбцы.',
        'Boost section titles wrap too, so every page now fits the window width - no card is ever cut off horizontally.': 'Заголовки разделов Boost теперь тоже переносятся, поэтому каждая страница помещается в окно по ширине — ни одна карточка не обрезается.',
    },
    "de": {
        "Boost": "Boost",
        "Monitor": "Monitor",
        "Network": "Netzwerk",
        "Toolbox": "Werkzeuge",
        "Updates": "Updates",
        "Settings": "Einstellungen",
        "PREVIEW": "VORSCHAU",
        "Pick a profile, expand it to customize real Windows optimizations, then press Apply Profile.":
            "Wähle ein Profil, erweitere es für echte Windows-Optimierungen und drücke „Profil anwenden“.",
        "Apply Profile": "Profil anwenden",
        "Restore Defaults": "Standard wiederherstellen",
        "Customize": "Anpassen",
        "Hide": "Ausblenden",
        "active": "aktiv",
        "select": "wählen",
        "off": "aus",
        "selected": "ausgewählt",
        "applying…": "wird angewendet…",
        "applied": "angewendet",
        "skipped": "übersprungen",
        "failed": "fehlgeschlagen",
        "locked": "gesperrt",
        "Ready": "Bereit",
        "Administrator": "Administrator",
        "Standard user": "Standardbenutzer",
        "Toggle individual optimizations. Changes are recorded for safe 1-click Restore Defaults.":
            "Einzelne Optimierungen umschalten. Änderungen werden für die sichere Wiederherstellung erfasst.",
        "PROFILES": "PROFILE",
        "Read-only preview — tweaks locked": "Nur Vorschau — Änderungen gesperrt",
        "Start CloudPulse without --preview to enable Apply Profile.":
            "Starte CloudPulse ohne --preview, um „Profil anwenden“ zu aktivieren.",
        "Max FPS (Full Performance)": "Max FPS (volle Leistung)",
        "Low Latency (High-End PC)": "Niedrige Latenz (High-End-PC)",
        "Chill / Quiet Mode": "Leiser / ruhiger Modus",
        "Custom Preset": "Eigenes Profil",
        "Deep Windows performance tuning": "Tiefgehende Windows-Leistungsoptimierung",
        "Network-first, no RAM/background changes": "Netzwerk zuerst, keine RAM-/Hintergrundänderungen",
        "Balanced & quiet": "Ausgeglichen & leise",
        "Your own mix": "Deine Mischung",
        "Scheduler responsiveness": "Reaktionsfähigkeit des Schedulers",
        "Disable Telemetry & Diagnostics": "Telemetrie & Diagnose deaktivieren",
        "Disable Search Indexing & Background UWP": "Suche & Hintergrund-UWP deaktivieren",
        "Disable Xbox Game Bar / DVR": "Xbox Game Bar / DVR deaktivieren",
        "Disable Transparency & Animations": "Transparenz & Animationen deaktivieren",
        "Ultimate/High Power Plan + USB/PCIe": "Höchstleistung + USB/PCIe",
        "Standby RAM + Shader Cache Purge": "Standby-RAM + Shader-Cache leeren",
        "Network Stack Tuning": "Netzwerk-Stack-Tuning",
        "Game QoS + Update Pause": "Game-QoS + Update-Pause",
        "DNS Cache Refresh": "DNS-Cache erneuern",
        "Disable CPU Core Parking": "CPU-Core-Parking deaktivieren",
        "Disable Fullscreen Optimizations / MPO": "Vollbildoptimierungen / MPO deaktivieren",
        "High I/O Priority for Foreground Apps": "Hohe E/A-Priorität für Vordergrund-Apps",
        "MMCSS Gaming Priority + Timer Resolution": "MMCSS-Gaming-Priorität + Timer-Auflösung",
        "Accurate live metrics (Task Manager style) - read-only. Nothing on your PC is changed.":
            "Genaue Live-Metriken (wie Task-Manager) – schreibgeschützt. Nichts wird verändert.",
        "SYSTEM LOAD - CPU / GPU / RAM %": "SYSTEMLAST – CPU / GPU / RAM %",
        "LATENCY - PING / JITTER": "LATENZ – PING / JITTER",
        "NETWORK - UPLOAD / DOWNLOAD (Mbps)": "NETZWERK – UPLOAD / DOWNLOAD (Mbit/s)",
        "NETWORK - UPLOAD / DOWNLOAD (MB/s)": "NETZWERK – UPLOAD / DOWNLOAD (MB/s)",
        "PROCESS INSPECTOR": "PROZESS-INSPEKTOR",
        "All": "Alle",
        "Top CPU": "Top-CPU",
        "Top RAM": "Top-RAM",
        "Top Disk": "Top-Datenträger",
        "search process...": "Prozess suchen...",
        "End Task": "Task beenden",
        "Set High Priority": "Hohe Priorität",
        "Heavy CPU": "Hohe CPU",
        "High RAM": "Viel RAM",
        "Active Network": "Netzwerk aktiv",
        "waiting for GPU...": "warte auf GPU...",
        "Network Suite": "Netzwerk-Zentrum",
        "Real-time stability analyzer, active connections viewer, DNS optimizer and latency checker. Probes are read-only.":
            "Echtzeit-Stabilitätsanalyse, aktive Verbindungen, DNS-Optimierer und Latenzprüfung. Alle Prüfungen sind schreibgeschützt.",
        "CONNECTION STABILITY & PACKET LOSS ANALYZER": "VERBINDUNGSSTABILITÄT & PAKETVERLUST",
        "LIVE ACTIVE CONNECTIONS VIEWER": "AKTIVE VERBINDUNGEN",
        "DNS OPTIMIZER & NETWORK STACK RESET": "DNS-OPTIMIERER & NETZWERK-RESET",
        "CUSTOM SERVER LATENCY CHECK (IP:PORT)": "SERVER-LATENZPRÜFUNG (IP:PORT)",
        "GAME & REGIONAL SERVER RADAR": "GAME- & REGIONAL-SERVER-RADAR",
        "Ping All": "Alle anpingen",
        "Find Best Server": "Besten Server finden",
        "Run benchmark": "Benchmark starten",
        "Apply Fastest DNS": "Schnellsten DNS anwenden",
        "Flush DNS / ARP": "DNS / ARP leeren",
        "Full Network Flush (DNS+ARP+Winsock)": "Kompletter Netzwerk-Reset (DNS+ARP+Winsock)",
        "20-Packet Loss Stress Test": "20-Paket-Verlusttest",
        "Stop stress test": "Test stoppen",
        "Refresh": "Aktualisieren",
        "Check": "Prüfen",
        "Save preset": "Preset speichern",
        "Cache cleaner, startup manager and the power countdown — scans are read-only.":
            "Cache-Reiniger, Autostart-Manager und Energie-Countdown – Scans sind schreibgeschützt.",
        "CACHE CLEANER": "CACHE-REINIGER",
        "STARTUP MANAGER": "AUTOSTART-MANAGER",
        "POWER COUNTDOWN": "ENERGIE-COUNTDOWN",
        "WINDOWS POWER PLAN": "WINDOWS-ENERGIEPLAN",
        "WINDOWS REPAIR & QUICK ACTIONS": "WINDOWS-REPARATUR & SCHNELLAKTIONEN",
        "Scan sizes": "Größen scannen",
        "Clean Selected": "Auswahl reinigen",
        "Refresh list": "Liste aktualisieren",
        "Open Startup folder": "Autostart-Ordner öffnen",
        "Start countdown": "Countdown starten",
        "Cancel timer": "Timer abbrechen",
        "Switch to selected plan": "Zum gewählten Plan wechseln",
        "Restart Explorer": "Explorer neu starten",
        "Clear Windows Update Cache": "Windows-Update-Cache leeren",
        "System Health Check (DISM / SFC)": "Systemzustand prüfen (DISM / SFC)",
        "Sound settings": "Soundeinstellungen",
        "Display settings": "Anzeigeeinstellungen",
        "Network connections": "Netzwerkverbindungen",
        "no timer armed": "kein Timer aktiv",
        "Updates & News": "Updates & Neuigkeiten",
        "Release notes, roadmap, and a safe local update check.":
            "Versionshinweise, Roadmap und eine sichere lokale Update-Prüfung.",
        "VERSION / UPDATE CHECK": "VERSION / UPDATE-PRÜFUNG",
        "RELEASE NOTES": "VERSIONSHINWEISE",
        "ROADMAP": "ROADMAP",
        "Check for Updates": "Nach Updates suchen",
        "Appearance, monitoring, behavior and config. Everything is saved locally to config.local.json.":
            "Aussehen, Monitoring, Verhalten und Konfiguration. Alles wird lokal in config.local.json gespeichert.",
        "APPEARANCE": "AUSSEHEN",
        "MONITORING & NETWORK": "MONITORING & NETZWERK",
        "BEHAVIOR & CONFIG": "VERHALTEN & KONFIG",
        "SAFETY & MODE": "SICHERHEIT & MODUS",
        "ABOUT": "ÜBER",
        "Language": "Sprache",
        "Theme": "Design",
        "Accent color": "Akzentfarbe",
        "Window opacity (85% – 100%)": "Fensterdeckkraft (85–100 %)",
        "Card glow / border intensity": "Karten-Glow / Rahmenstärke",
        "Telemetry refresh rate": "Telemetrie-Aktualisierungsrate",
        "Default ping target": "Standard-Ping-Ziel",
        "Save ping target": "Ping-Ziel speichern",
        "Network speed unit": "Netzwerk-Geschwindigkeitseinheit",
        "Default startup tab": "Standard-Starttab",
        "System tray icon": "Systemtray-Symbol",
        "Show CloudPulse in the notification area when running.":
            "CloudPulse im Infobereich anzeigen.",
        "Global hotkey (Alt+G)": "Globaler Hotkey (Alt+G)",
        "Show/hide the window from anywhere.": "Fenster von überall ein-/ausblenden.",
        "Launch with Windows": "Mit Windows starten",
        "Adds a single HKCU Run entry (gated in --preview).":
            "Fügt einen HKCU-Run-Eintrag hinzu (in --preview gesperrt).",
        "Config (config.local.json)": "Konfig (config.local.json)",
        "Export config…": "Konfig exportieren…",
        "Import config…": "Konfig importieren…",
        "Reset to defaults": "Auf Standard zurücksetzen",
        "READ-ONLY PREVIEW": "SCHREIBGESCHÜTZTE VORSCHAU",
        "LIVE": "LIVE",
        "Cancel": "Abbrechen",
        "Apply": "Anwenden",
        "Restore": "Wiederherstellen",
        "Open": "Öffnen",
        "What does this do?": "Was bewirkt das?",
        "Click anywhere outside to close": "Zum Schließen außerhalb klicken",
        "Safe for your PC": "Sicher für deinen PC",
        "Reversible": "Umkehrbar",
        "Needs administrator": "Administrator nötig",
        "Network change (reversible)": "Netzwerkänderung (umkehrbar)",
        "Power setting (reversible)": "Energieeinstellung (umkehrbar)",
        "Apply the active profile's enabled tweaks": "Aktivierte Tweaks des aktiven Profils anwenden",
        "LANGUAGE": "SPRACHE",
        "Locked in read-only preview mode": "Im schreibgeschützten Vorschaumodus gesperrt",
        "Raises the selected process priority so the CPU schedules it sooner.": "Erhöht die Priorität des Prozesses, damit die CPU ihn früher einplant.",
        "Revert every change made by Apply Profile": "Alle Änderungen von „Profil anwenden“ zurücknehmen",
        "Stops the selected process. Protected system processes are refused.": "Beendet den gewählten Prozess. Geschützte Systemprozesse werden abgelehnt.",
        "Preview mode is on - every system tweak is locked. Telemetry and the ping radar stay live because they are read-only.": "Vorschaumodus aktiv – alle Systemänderungen sind gesperrt. Telemetrie und Ping laufen weiter, weil sie nur lesen.",
        "Standard user: some tweaks work; registry/service/power/NIC/QoS tweaks need \"Run as administrator\".": "Standardbenutzer: Einige Tweaks funktionieren; Registry/Dienste/Energie/NIC/QoS brauchen Administratorrechte.",
        "All systems ready. Tweaks apply only when you press Apply Profile.": "Alles bereit. Tweaks werden nur über „Profil anwenden“ ausgeführt.",
        "Read-only preview - tweaks locked": "Nur Vorschau – Tweaks gesperrt",
        "Sizes are scanned read-only. Only whitelisted caches are touched (%TEMP%, DirectX/NVIDIA shader caches, Recycle Bin).": "Größen werden schreibgeschützt gescannt. Nur freigegebene Caches werden berührt (%TEMP%, DirectX/NVIDIA-Shader-Caches, Papierkorb).",
        "Disabling parks the entry (Run values move into a CloudPulseDisabled subkey, Startup files are renamed to .disabled) — nothing is ever deleted.": "Deaktivieren parkt den Eintrag (Run-Werte wandern in den Unterschlüssel CloudPulseDisabled, Autostart-Dateien werden in .disabled umbenannt) – nichts wird gelöscht.",
        "Arming the countdown is a real system action (blocked in --preview). The countdown itself is read-only and ticks locally; Sleep uses SetSuspendState — no power-plan or hibernation changes.": "Der Countdown ist eine echte Systemaktion (in --preview gesperrt). Der Countdown selbst läuft lokal; Sleep nutzt SetSuspendState ohne Energieplan-Änderungen.",
        "Restart Explorer and clearing the update cache are real actions (locked in --preview). The health check is read-only.": "Explorer-Neustart und Update-Cache-Leerung sind echte Aktionen (in --preview gesperrt). Die Zustandsprüfung ist schreibgeschützt.",
        "CPU/RAM per-process from psutil counters; disk from byte deltas; network from active sockets. End Task / High Priority are locked in --preview and refuse protected system processes.": "CPU/RAM pro Prozess aus psutil-Zählern; Datenträger aus Byte-Deltas; Netzwerk aus aktiven Sockets. Task beenden / Priorität sind in --preview gesperrt und lehnen geschützte Prozesse ab.",
        "Read-only check: compares this build with a local update manifest (update_manifest.json) when present. No downloads.": "Schreibgeschützte Prüfung: vergleicht den Build mit einem lokalen Update-Manifest (update_manifest.json). Keine Downloads.",
        # ---- v1.4.0: boost bundles ---------------------------------- #
        "Pick a profile, expand a bundle to customize real Windows optimizations, then press Apply Profile.":
            "Wähle ein Profil, klappe ein Bundle auf, um echte Windows-Optimierungen anzupassen, und drücke dann „Profil anwenden“.",
        "OPTIMIZATION BUNDLES": "OPTIMIERUNGS-BUNDLES",
        "Toggle individual optimizations. Changes are recorded for safe 1-click Restore Defaults.":
            "Einzelne Optimierungen umschalten. Änderungen werden aufgezeichnet, damit „Standard wiederherstellen“ alles rückgängig macht.",
        "Applied ✓": "Angewendet ✓",
        "Requires Admin": "Administrator nötig",
        "CPU & Scheduler": "CPU & Scheduler",
        "GPU & Frame Paging": "GPU & Frame-Paging",
        "Deep Windows Bloat & Service Cleanup": "Tiefe Windows-Bloat- und Dienstbereinigung",
        "Smart Memory & Cache Optimizer": "Intelligenter Speicher- & Cache-Optimierer",
        "Full Network & Ping Anti-Lag Stack": "Kompletter Netzwerk- & Ping-Anti-Lag-Stack",
        "Keeps the CPU responsive for games: foreground priority scheduling, unparked cores, high disk I/O priority, MMCSS gaming priority with precise timer resolution, and the Ultimate/High power plan with USB/PCIe power saving off.":
            "Hält die CPU für Spiele reaktiv: Priorisierung des Vordergrunds, entparkte Kerne, hohe Datenträger-I/O-Priorität, MMCSS-Gaming-Kategorie mit präziser Timer-Auflösung und der Ultimate/High-Energieplan ohne USB/PCIe-Energiesparmodus.",
        "Removes layers between the game and the GPU: fullscreen optimizations and Multi-Plane Overlay off, hardware GPU scheduling on, Game Bar/DVR capture hooks off and reduced transparency/animations for a lighter compositor.":
            "Entfernt Schichten zwischen Spiel und GPU: Vollbildoptimierungen und Multi-Plane Overlay aus, hardwaregesteuerte GPU-Taktung an, Game Bar/DVR-Aufnahmehooks aus und weniger Transparenz/Animationen für einen leichteren Compositor.",
        "Stops Windows spending your resources in the background: telemetry/diagnostic services off, search indexing and background UWP apps off, plus tips, suggested apps and silent app installs disabled.":
            "Hält Windows davon ab, im Hintergrund Ihre Ressourcen zu verbrauchen: Telemetrie-/Diagnosedienste aus, Suchindizierung und Hintergrund-UWP-Apps aus, dazu Tipps, Vorschläge und stille Installationen deaktiviert.",
        "Frees RAM and stops disk churn: trims idle working sets, purges the standby list and shader caches, disables hibernation (releases hiberfil.sys) and SysMain/Superfetch, and flushes the DNS resolver cache.":
            "Gibt RAM frei und beruhigt die Festplatte: kürzt inaktive Working Sets, leert die Standby-Liste und Shader-Caches, deaktiviert den Ruhezustand (gibt hiberfil.sys frei) und SysMain/Superfetch und leert den DNS-Resolver-Cache.",
        "A complete low-latency network stack: TCP NoDelay and fast ACKs on every adapter, network throttling disabled, NIC power-saving off, DSCP 46 (EF) priority for your games and Windows auto-updates paused until Restore Defaults.":
            "Kompletter Netzwerk-Stack mit niedriger Latenz: TCP NoDelay und schnelle ACKs auf jedem Adapter, Netzwerk-Drosselung aus, NIC-Energiesparmodus aus, DSCP-46-(EF)-Priorität für Ihre Spiele und Windows-Auto-Updates pausiert bis „Standard wiederherstellen“.",
        # ---- v1.4.0: new tweaks -------------------------------------- #
        "Hardware GPU Scheduling": "Hardware-GPU-Taktung",
        "Sets HwSchMode=2 so the GPU schedules its own work, cutting a small amount of driver overhead (reboot to activate).":
            "Setzt HwSchMode=2, damit die GPU ihre Arbeit selbst plant – das spart etwas Treiber-Overhead (Neustart nötig).",
        "Disable Windows Tips & Suggestions": "Windows-Tipps & Vorschläge deaktivieren",
        "Turns off Start tips, suggested apps and silent app installs (ContentDeliveryManager) so Windows stops spending resources promoting things.":
            "Schaltet Start-Tipps, vorgeschlagene Apps und stille Installationen (ContentDeliveryManager) ab, damit Windows keine Ressourcen für Werbung verschwendet.",
        "Disable Hibernation": "Ruhezustand deaktivieren",
        "Turns off hibernation so hiberfil.sys (often several GB of RAM/disk) is released after the next reboot. Sleep still works.":
            "Schaltet den Ruhezustand ab, damit hiberfil.sys (oft mehrere GB) nach dem nächsten Neustart freigegeben wird. Der Sleep-Modus funktioniert weiter.",
        "SysMain / Superfetch Off": "SysMain / Superfetch aus",
        "Disables the Superfetch caching service so games do not compete with background disk pre-fetching (Start=4, restored on demand).":
            "Deaktiviert den Superfetch-Cachedienst, damit Spiele nicht mit dem Vorladen im Hintergrund konkurrieren (Start=4, bei Wiederherstellung zurückgesetzt).",
        # ---- v1.4.0: elevation banner -------------------------------- #
        "Live mode without administrator: registry, service, power, NIC and QoS tweaks need UAC elevation.":
            "Live-Modus ohne Administrator: Registry-, Dienst-, Energie-, NIC- und QoS-Tweaks brauchen UAC-Rechte.",
        "Restart as Administrator": "Als Administrator neu starten",
        "Relaunch CloudPulse with administrator rights (Windows will ask for permission).":
            "CloudPulse mit Administratorrechten neu starten (Windows fragt nach der Erlaubnis).",
        "Waiting for Windows permission…": "Warte auf Windows-Berechtigung…",
        "Elevation declined - not restarted.": "Rechteerweiterung abgelehnt – nicht neu gestartet.",
        # ---- v1.4.0: network tab ------------------------------------- #
        "Gaming Network Boost, Smart DNS Optimizer, stack repair and a live latency analyzer with server radar. Probes are read-only.":
            "Gaming-Netzwerk-Boost, intelligenter DNS-Optimierer, Stack-Reparatur und ein Latenzanalysator mit Server-Radar. Sonden sind schreibgeschützt.",
        "1-CLICK GAMING NETWORK BOOST": "GAMING-NETZWERK-BOOST IN 1 KLICK",
        "Apply Gaming Network Boost": "Gaming-Netzwerk-Boost anwenden",
        "One click enables TCP anti-jitter, throttling off, NIC power saving off and game QoS (DSCP 46).":
            "Ein Klick aktiviert TCP-Anti-Jitter, Drosselung aus, NIC-Energiesparmodus aus und Spiel-QoS (DSCP 46).",
        "Gaming Network Boost": "Gaming-Netzwerk-Boost",
        "Applies the full anti-lag network stack in one click: TCP NoDelay and fast ACKs on every adapter, network throttling disabled, NIC power saving off and DSCP 46 (EF) priority for your games. Every change is recorded - Restore Defaults on the Boost tab puts it all back. Locked in --preview.":
            "Wendet den kompletten Anti-Lag-Netzwerk-Stack mit einem Klick an: TCP NoDelay und schnelle ACKs auf jedem Adapter, Netzwerk-Drosselung aus, NIC-Energiesparmodus aus und DSCP-46-(EF)-Priorität für Ihre Spiele. Jede Änderung wird aufgezeichnet – „Standard wiederherstellen“ im Boost-Tab stellt alles zurück. In --preview gesperrt.",
        "SMART DNS OPTIMIZER": "INTELLIGENTER DNS-OPTIMIERER",
        "Smart DNS Optimizer": "Intelligenter DNS-Optimierer",
        "Measures how fast Cloudflare, Google, Yandex, Quad9 and AdGuard answer a real query, then applies the fastest with one click. Applying DNS changes Windows settings, so it is locked in --preview. The benchmark itself is read-only.":
            "Misst, wie schnell Cloudflare, Google, Yandex, Quad9 und AdGuard eine echte Anfrage beantworten, und wendet den schnellsten mit einem Klick an. DNS-Anwendung ändert Windows-Einstellungen und ist daher in --preview gesperrt. Der Test selbst ist schreibgeschützt.",
        "1-CLICK NETWORK STACK REPAIR": "NETZWERK-STACK-REPARATUR IN 1 KLICK",
        "Network Stack Repair": "Netzwerk-Stack-Reparatur",
        "Flushes the DNS resolver cache, clears the ARP/neighbor cache and resets Winsock to a clean state - the classic fix for 'can't connect' or weird lag after VPN or DNS experiments. Nothing is changed until you click the button (locked in --preview).":
            "Leert den DNS-Resolver-Cache, bereinigt den ARP/Nachbar-Cache und setzt Winsock auf einen sauberen Zustand zurück – der Klassiker gegen „keine Verbindung“ und komischen Lag nach VPN- oder DNS-Experimenten. Erst ein Klick auf den Knopf ändert etwas (in --preview gesperrt).",
        "Flush DNS & ARP + Reset Winsock": "DNS & ARP leeren + Winsock zurücksetzen",
        "Flush DNS / ARP only": "Nur DNS / ARP leeren",
        "One click: ipconfig /flushdns + ARP flush + netsh winsock reset. A reboot finishes the Winsock reset.":
            "Ein Klick: ipconfig /flushdns + ARP-Leerung + netsh winsock reset. Ein Neustart schließt den Winsock-Reset ab.",
        "Where the 20-packet loss/jitter check is sent.":
            "Wohin die 20-Paket-Verlust-/Jitter-Prüfung gesendet wird.",
        "Custom (type IP:Port below)": "Benutzerdefiniert (IP:Port unten eingeben)",
        # ---- v1.4.0: boost statuses ----------------------------------- #
        "Customize toggles if needed, then press Apply Profile.":
            "Passe die Schalter bei Bedarf an und drücke dann „Profil anwenden“.",
        "Nothing selected": "Nichts ausgewählt",
        "Enable at least one tweak in the active profile.":
            "Aktiviere mindestens einen Tweak im aktiven Profil.",
        "Collecting originals, then running the steps.":
            "Originalwerte werden gesammelt, dann laufen die Schritte.",
        "Nothing to restore": "Nichts wiederherzustellen",
        "No tweaks have been applied on this PC yet.":
            "Auf diesem PC wurden noch keine Tweaks angewendet.",
        "Restoring defaults…": "Standardwerte werden wiederhergestellt…",
        "Putting back every recorded original value.":
            "Jeder aufgezeichnete Originalwert wird zurückgesetzt.",
        "Action failed": "Aktion fehlgeschlagen",
        "Restore Defaults puts everything back exactly as it was.":
            "„Standard wiederherstellen“ setzt alles genau auf den Ausgangszustand zurück.",
        "Administrator mode - every tweak is available.":
            "Administratormodus – alle Tweaks verfügbar.",
        "Tip: run as administrator to unlock registry, service, QoS and update tweaks.":
            "Tipp: als Administrator ausführen, um Registry-, Dienst-, QoS- und Update-Tweaks freizuschalten.",
        # ---- v1.4.0: updates timeline --------------------------------- #
        "RELEASE TIMELINE": "VERSIONS-CHRONIK",
        "Release timeline": "Versions-Chronik",
        "Every release with its full date, version badges (LATEST, BETA PREP, FIX) and NEW / IMPROVED / FIXED tags on each entry. Click Open on a version to expand it; the newest release is open by default.":
            "Jeder Release mit vollständigem Datum, Versions-Badges (LATEST, BETA PREP, FIX) und den Tags NEW / IMPROVED / FIXED pro Eintrag. Klicke auf Öffnen, um eine Version aufzuklappen; die neueste Version ist standardmäßig offen.",
    },
}

# v1.5.0: French, Spanish, Chinese + German supplement live in
# utils/translations_extra.py to keep this module readable.
TRANSLATIONS["de"].update(DE_EXTRA)
TRANSLATIONS["fr"] = FR
TRANSLATIONS["es"] = ES
TRANSLATIONS["zh"] = ZH

# v2.0: every new string of the 2.0 release lives in
# utils/translations_v2.py (five languages, one table each).
from utils.translations_v2 import V2 as _V2  # noqa: E402

for _code, _table in _V2.items():
    TRANSLATIONS.setdefault(_code, {}).update(_table)
del _code, _table

# Korean (한국어) - the seventh language - lives in its own table.
from utils.translations_ko import KO as _KO  # noqa: E402
from utils.translations_release import RELEASE as _RELEASE  # noqa: E402

for _code, _table in _RELEASE.items():
    TRANSLATIONS.setdefault(_code, {}).update(_table)
TRANSLATIONS.setdefault("ko", {}).update(_KO)
del _KO, _RELEASE, _code, _table


# --------------------------------------------------------------------------- #
# Live-bound widgets (weak references so deleted widgets never leak)
# --------------------------------------------------------------------------- #
_bindings: list[tuple[weakref.ref, str, str]] = []


def tr(text: str, **fmt: Any) -> str:
    """Translate *text* into the active language (English fallback)."""
    table = TRANSLATIONS.get(_language, {})
    out = table.get(text)
    if out is None:
        out = text
    if fmt:
        try:
            out = out.format(**fmt)
        except (KeyError, IndexError):
            pass
    return out


def language() -> str:
    return _language


def language_label(code: str | None = None) -> str:
    return LANGUAGES.get(code or _language, LANGUAGES[DEFAULT_LANGUAGE])


def set_language(code: str) -> bool:
    """Switch language live. Returns False for unsupported codes."""
    global _language
    code = str(code or "").lower()
    if code not in LANGUAGES:
        return False
    _language = code
    retranslate()
    log.info("language = %s", code)
    return True


def bind(widget: Any, text: str, attr: str = "text") -> Any:
    """Register a widget attribute for live retranslation.

    ``attr`` may be ``text``, ``toolTip``, ``placeholder``, ``title`` or
    ``windowTitle``.  Returns the widget for convenient inline use.
    """
    try:
        _bindings.append((weakref.ref(widget), text, attr))
    except TypeError:  # some non-QObject helpers do not support weakrefs
        pass
    _apply(widget, text, attr)
    return widget


def _apply(widget: Any, text: str, attr: str) -> None:
    try:
        value = tr(text)
        if attr == "text":
            widget.setText(value)
        elif attr == "toolTip":
            widget.setToolTip(value)
        elif attr == "placeholder":
            widget.setPlaceholderText(value)
        elif attr == "title":
            widget.setTitle(value)
        elif attr == "windowTitle":
            widget.setWindowTitle(value)
    except RuntimeError:  # C++ object already deleted
        pass
    except Exception:  # noqa: BLE001 - i18n must never crash the UI
        log.debug("i18n bind failed for %r", text, exc_info=True)


def retranslate() -> None:
    """Re-apply every registered binding (called on language change)."""
    alive: list[tuple[weakref.ref, str, str]] = []
    for ref, text, attr in _bindings:
        widget = ref()
        if widget is None:
            continue
        _apply(widget, text, attr)
        alive.append((ref, text, attr))
    _bindings[:] = alive


def reset_bindings() -> None:
    """Drop all bindings (tests / window teardown)."""
    _bindings.clear()
