"""v2.0 translations - every new string of the 2.0 release, five languages.

Keys are the English source text (the same convention as
:mod:`utils.i18n`).  The tables are merged into ``i18n.TRANSLATIONS`` when
:mod:`utils.i18n` is imported, so this module only has to stay a plain
``{lang: {source: translation}}`` dictionary.

Content groups:

* the six new Boost libraries and every string they introduced
* the two new Network Optimizer tweaks
* Settings: Window & Closing, density, new themes and accents
* the Network Optimizer stress test + nine-optimization copy
* Toolbox: crash-dump cleanup target and the clock resync repair
* the new Games and Health & Benchmark tabs
* the v2.0.0 changelog entry
* a handful of pre-1.5.2 gaps the v2.0 audit found (MPO, MSI, PCIe…)
"""

from __future__ import annotations

# --------------------------------------------------------------------------- #
# Russian (default language)
# --------------------------------------------------------------------------- #
RU: dict[str, str] = {
    # ---- Boost libraries (v2.0) ---------------------------------------- #
    "Streaming & Recording Headroom": "Запас для трансляций и записей",
    "Keeps the encoder fed while you play: Xbox Game Bar capture hooks off "
    "(OBS/ShadowPlay do the work instead), MMCSS gives the game the High "
    "scheduling category, the texture streaming buffer is raised for smooth "
    "asset loads and the desktop composition stays light under load.":
        "Держит кодировщик с запасом во время игры: захват Xbox Game Bar "
        "отключён (его делают OBS/ShadowPlay), MMCSS отдаёт игре категорию "
        "High, буфер подгрузки текстур увеличен для плавной загрузки "
        "ресурсов, а композиция рабочего стола остаётся лёгкой под "
        "нагрузкой.",
    "Texture & Asset Streaming Speed": "Скорость подгрузки текстур и ассетов",
    "Feeds the game from disk faster: critical I/O of the active app gets "
    "high priority, the paging file/streaming buffer is tuned for large "
    "textures, SysMain prefetch noise is off and hibernation is disabled so "
    "nothing competes for the drive.":
        "Быстрее кормит игру с диска: критический ввод-вывод активного "
        "приложения получает высокий приоритет, файл подкачки и буфер "
        "потоковой загрузки настроены под большие текстуры, предзагрузка "
        "SysMain отключена, а гибернация выключена, чтобы ничто не "
        "конкурировало за диск.",
    "Display & VSync Latency Cut": "Сокращение задержки дисплея и VSync",
    "Shortens the road from pixel to panel: the flip queue is kept at one "
    "frame, multi-plane overlays and fullscreen optimizations are off and "
    "hardware GPU scheduling is on, so frames are presented as soon as the "
    "GPU finishes them.":
        "Сокращает путь от пикселя до панели: очередь кадров держится в "
        "один кадр, многослойные наложения и полноэкранные оптимизации "
        "отключены, аппаратное планирование GPU включено — кадры выводятся "
        "сразу, как только GPU их закончил.",
    "Network Jitter & Packet Priority": "Сетевой джиттер и приоритет пакетов",
    "Lowers ping and jitter: TCP NoDelay and fast ACKs, network throttling "
    "off, QoS DSCP priority for game traffic and UDP packets marked ahead "
    "of downloads and video streams.":
        "Снижает пинг и джиттер: TCP NoDelay и быстрые ACK, ограничение "
        "сети отключено, приоритет QoS DSCP для игрового трафика и "
        "UDP-пакеты, помеченные впереди загрузок и видеопотоков.",
    "Thermal & Fan Comfort": "Тепловой режим и тихие вентиляторы",
    "Stays cool and quiet: caps the CPU clock a little below the maximum "
    "so heat and fan noise drop noticeably, trims idle standby memory "
    "gently and lets the PCIe/USB link sleep between bursts of work.":
        "Остаётся прохладным и тихим: ограничивает частоту CPU чуть ниже "
        "максимума, чтобы тепло и шум вентиляторов заметно снизились, "
        "мягко подрезает резерв памяти и даёт шине PCIe/USB засыпать между "
        "всплесками работы.",
    "Focus & Distraction Silence": "Концентрация без отвлечений",
    "A calmer desktop: tips, suggested apps and Start promotions are off, "
    "search indexing and background UWP apps pause, and Windows Update "
    "download bandwidth is throttled so nothing pops up or hogs the line "
    "while you work.":
        "Спокойный рабочий стол: отключены советы, рекомендуемые приложения "
        "и реклама в «Пуске», индексация поиска и фоновые UWP-приложения на "
        "паузе, а загрузки Windows Update ограничены — ничего не мешает и "
        "не перехватывает канал во время работы.",

    # ---- older libraries the v2.0 audit found untranslated -------------- #
    "Disable Multi-Plane Overlay (MPO)": "Отключить многослойное наложение (MPO)",
    "Turns off MPO so games bypass an extra desktop composition plane - "
    "fewer flicker and frame-pacing issues, especially on multi-monitor "
    "setups.":
        "Отключает MPO, чтобы игры обошли дополнительную плоскость "
        "композиции рабочего стола — меньше мерцаний и сбоев кадров, "
        "особенно на нескольких мониторах.",
    "MSI Mode for GPU & USB": "Режим MSI для GPU и USB",
    "Enables message-signaled interrupts for the GPU and USB controllers - "
    "lower interrupt latency and fewer DPC spikes.":
        "Включает прерывания с адресацией сообщениями для GPU и "
        "USB-контроллеров — ниже задержка прерываний и меньше всплесков "
        "DPC.",
    "Gentle PCIe/USB Power Saving": "Мягкое энергосбережение PCIe/USB",
    "Sets PCIe ASPM to moderate power savings so the link idles cooler and "
    "quieter while browsing.":
        "Переводит PCIe ASPM в режим умеренной экономии, чтобы шина была "
        "прохладнее и тише во время просмотра веба.",
    "Kernel & Interrupt Latency Tuning": "Настройка задержек ядра и прерываний",
    "Keeps interrupts and the kernel timer predictable: MSI interrupts for "
    "the GPU/USB controllers, a stable timer tick and every CPU core "
    "responsive.":
        "Держит прерывания и таймер ядра предсказуемыми: MSI-прерывания для "
        "контроллеров GPU/USB, стабильный тик таймера и отзывчивые ядра CPU.",
    "Quiet Background & Thermal Comfort": "Тихий фон и тепловой комфорт",
    "Quiet while you work: search indexing and telemetry pause in the "
    "background, Windows Update downloads are throttled and the PCIe/USB "
    "link uses gentle power saving.":
        "Тихо, пока вы работаете: индексация поиска и телеметрия на паузе в "
        "фоне, загрузки Windows Update ограничены, а связка PCIe/USB "
        "использует мягкое энергосбережение.",
    "Selected": "Выбрано",
    "Rebuild Icon & Thumbnail Cache": "Пересобрать кэш значков и миниатюр",
    "Rebuild Icon & Thumbnail Cache + Shell Refresh":
        "Пересобрать кэш значков и миниатюр + обновить проводник",

    # ---- Network Optimizer (v2.0) --------------------------------------- #
    "Fast TCP Recovery After Loss": "Быстрое восстановление TCP при потерях",
    "Retransmits a lost packet after 3 tries instead of 5 "
    "(TcpMaxDataRetransmissions=3), so one dropped packet costs well under "
    "a second instead of the full back-off.":
        "Передаёт потерянный пакет после 3 попыток вместо 5 "
        "(TcpMaxDataRetransmissions=3), поэтому один выброшенный пакет "
        "стоит доли секунды вместо полного отката.",
    "Wide Ephemeral Port Pool + Short TIME-WAIT":
        "Широкий пул эфемерных портов + короткий TIME-WAIT",
    "Opens the full 65534-port user range and cuts TIME-WAIT to 30 s "
    "(MaxUserPort / TcpTimedWaitDelay), so a busy game, launcher and voice "
    "chat never run out of connections.":
        "Открывает полный пользовательский диапазон из 65534 портов и "
        "сокращает TIME-WAIT до 30 с (MaxUserPort / TcpTimedWaitDelay), "
        "поэтому игре, лаунчеру и голосовому чату никогда не хватает "
        "соединений.",

    # ---- Settings (v2.0) ------------------------------------------------- #
    "WINDOW & CLOSING": "ОКНО И ЗАКРЫТИЕ",
    "Window and closing": "Окно и закрытие",
    "Decides what the X button does - keep CloudPulse running in the "
    "system tray, or close it completely - and how tight the interface "
    "feels. Both apply instantly and are saved to config.local.json.":
        "Решает, что делает кнопка X — оставить CloudPulse в системном "
        "трее или закрыть полностью, — а также насколько плотным будет "
        "интерфейс. Обе настройки применяются сразу и сохраняются в "
        "config.local.json.",
    "Close button (X) minimizes to tray": "Кнопка закрытия (X) сворачивает в трей",
    "CloudPulse keeps running quietly in the notification area; use the "
    "tray menu to quit for real.":
        "CloudPulse продолжает тихо работать в области уведомлений; "
        "используйте меню трея, чтобы выйти полностью.",
    "Interface density": "Плотность интерфейса",
    "Comfortable keeps generous card padding; Compact tightens buttons, "
    "inputs and page margins so more fits on screen.":
        "«Комфорт» оставляет просторные отступы карточек; «Компактный» "
        "уплотняет кнопки, поля и поля страниц, чтобы на экран помещалось "
        "больше.",
    "Startup tab, tray icon, the Alt+G hotkey, autostart and the "
    "confirmation prompt before system tweaks. Start with Windows writes "
    "a single HKCU Run entry, so it is locked in --preview.":
        "Вкладка запуска, значок в трее, горячая клавиша Alt+G, "
        "автозапуск и подтверждение перед системными твиками. «Запуск с "
        "Windows» пишет одну запись в HKCU Run, поэтому заблокирован в "
        "--preview.",
    "Amber Graphite": "Янтарный графит",
    "Forest Slate": "Лесной сланец",
    "Solar Black & Gold": "Солнечное золото на чёрном",
    "Vibrant Pink": "Ярко-розовый",
    "Crimson Red": "Алый",
    "Tangerine Orange": "Мандариновый",
    "Solar Gold": "Солнечное золото",

    # ---- Boost page / profile copy (v2.0) ------------------------------- #
    "Comprehensive FPS/latency profile: seven sections - scheduler, core "
    "parking, I/O priority, MMCSS/timer, Ultimate power + USB/PCIe, "
    "fullscreen/MPO, hardware GPU scheduling, Game DVR, visuals, "
    "telemetry services, indexing/UWP, tips off, RAM/shader cleanup, "
    "hibernation/SysMain off, streaming headroom and the network anti-lag "
    "stack.":
        "Комплексный профиль FPS и задержек: семь разделов — "
        "планировщик, разблокировка ядер, приоритет ввода-вывода, "
        "MMCSS/таймер, питание Ultimate + USB/PCIe, полноэкранный режим и "
        "MPO, аппаратное планирование GPU, Game DVR, визуальные эффекты, "
        "службы телеметрии, индексация и UWP, отключение советов, очистка "
        "RAM и шейдеров, отключение гибернации и SysMain, запас для "
        "трансляций и сетевой антилаг-стек.",
    "Leaves RAM/background apps untouched; focuses on input/USB polling "
    "responsiveness, MMCSS timer precision, unparked cores, a one-frame "
    "flip queue (display latency) and the low-jitter network stack - six "
    "sections, no background service changes.":
        "Не трогает RAM и фоновые приложения; делает ставку на "
        "отзывчивость ввода и USB, точность таймера MMCSS, незасыпающие "
        "ядра, очередь кадров в один кадр (задержка дисплея) и сетевой "
        "стек с низким джиттером — шесть разделов, без изменения фоновых "
        "служб.",
    "Balanced power plan, calmer visuals, no Game DVR hooks, a gentle "
    "thermal cap and quiet background activity - six sections, minimal "
    "intervention.":
        "Сбалансированная схема питания, спокойная картинка, без хуков "
        "Game DVR, мягкое ограничение частоты и тихая фоновая работа — "
        "шесть разделов, минимальное вмешательство.",

    # ---- Games tab ------------------------------------------------------ #
    "Games": "Игры",
    "Your Steam / Epic / GOG library, a live session log and per-game "
    "auto-boost. Scanning is read-only.":
        "Ваши библиотеки Steam / Epic / GOG, живой журнал сессий и "
        "автоускорение для каждой игры. Сканирование только читает данные.",
    "INSTALLED GAMES": "УСТАНОВЛЕННЫЕ ИГРЫ",
    "Installed games": "Установленные игры",
    "Reads the Steam, Epic and GOG manifests plus any folder you added in "
    "config.local.json, then watches for running game processes. Turn on "
    "auto-boost for a title and CloudPulse applies the gaming network "
    "boost the moment it starts. Locked in --preview.":
        "Читает манифесты Steam, Epic и GOG, а также любые папки из "
        "config.local.json, и следит за запущенными игровыми процессами. "
        "Включите автоускорение для игры — и CloudPulse применит сетевое "
        "ускорение в момент её запуска. Заблокировано в --preview.",
    "SESSION LOG": "ЖУРНАЛ СЕССИЙ",
    "Session log": "Журнал сессий",
    "Every detected play session: when it started, how long it lasted and "
    "whether auto-boost applied the gaming network boost. The history is "
    "stored in config.local.json and capped at the newest 40 entries. "
    "Read-only data.":
        "Каждая обнаруженная игровая сессия: когда началась, сколько "
        "длилась и применялось ли автоускорение сетевых твиков. История "
        "хранится в config.local.json и ограничена последними 40 записями. "
        "Данные только для чтения.",
    "Rescan library": "Пересканировать библиотеки",
    "Scanning libraries…": "Сканируем библиотеки…",
    "scanning…": "сканирование…",
    "No games found yet - install Steam / Epic / GOG games, or add a "
    "folder to games.extra_dirs in config.local.json.":
        "Игры пока не найдены — установите игры из Steam / Epic / GOG или "
        "добавьте папку в games.extra_dirs в config.local.json.",
    "No titles in the Steam / Epic / GOG libraries.":
        "В библиотеках Steam / Epic / GOG нет игр.",
    "No sessions yet - start a game and it appears here.":
        "Сессий пока нет — запустите игру, и она появится здесь.",
    "played {m} min": "сыграно {m} мин",
    "never played": "не запускалась",
    "in session": "идёт сессия",
    "{m} min": "{m} мин",
    "{n} title(s) found · {r} running right now.":
        "найдено игр: {n} · запущено сейчас: {r}",
    "Auto-boost is locked in --preview: {name} would get the gaming "
    "network boost now.":
        "Автоускорение заблокировано в --preview: {name} сейчас получил "
        "бы сетевое ускорение для игр.",
    "Auto-boost saved for {name} - locked in --preview.":
        "Автоускорение сохранено для {name} — заблокировано в --preview.",
    "Boosting {name}…": "Ускоряем {name}…",
    "Boost applied with notes - run as administrator for the full stack.":
        "Буст применён с замечаниями — запустите от имени администратора "
        "для полного набора.",
    "{n} step(s) done - Restore Defaults puts it back.":
        "выполнено шагов: {n} — «Сброс к настройкам по умолчанию» вернёт "
        "всё обратно.",

    # ---- Health & Benchmark tab ----------------------------------------- #
    "Health": "Здоровье",
    "Health & Benchmark": "Здоровье и тестирование",
    "Disk health, a pre-game readiness checklist and a short benchmark "
    "that produces your CloudPulse Score. Read-only.":
        "Состояние дисков, чек-лист готовности перед игрой и короткий "
        "тест, дающий ваш балл CloudPulse. Только чтение.",
    "CLOUDPULSE SCORE": "БАЛЛ CLOUDPULSE",
    "CloudPulse Score": "Балл CloudPulse",
    "A 30-second benchmark hashes data on every core and measures memory "
    "bandwidth, then combines the result with the readiness checklist "
    "into one 0-100 score. It runs no installers, writes no files and "
    "changes no settings - pure computation.":
        "30-секундный тест хеширует данные на каждом ядре и измеряет "
        "пропускную способность памяти, а результат вместе с чек-листом "
        "готовности складывается в один балл от 0 до 100. Никаких "
        "установщиков, файлов и настроек — чистые вычисления.",
    "Run 30-Second Benchmark": "Запустить 30-секундный тест",
    "Idle - press run to measure this PC.":
        "Ожидание — нажмите запуск, чтобы оценить этот ПК.",
    "Benchmark running for {s} seconds - keep using the PC normally.":
        "Тест идёт {s} секунд — пользуйтесь компьютером как обычно.",
    "CPU {cpu} ops/s per core · memory {mem} GB/s · readiness {ready}% · "
    "{threads} threads":
        "CPU {cpu} опр/с на ядро · память {mem} ГБ/с · готовность {ready}"
        "% · {threads} потоков",
    "Done in {s}s - nothing was changed on this PC.":
        "Готово за {s} с — на этом ПК ничего не изменено.",
    "not run": "не запускался",
    "READINESS CHECKLIST": "ЧЕК-ЛИСТ ГОТОВНОСТИ",
    "Readiness": "Готовность",
    "Six quick, non-mutating checks - free RAM, system drive space, "
    "pagefile, the active power plan, the Windows Time service and a "
    "pending reboot. Fix hints tell you where to go; the checklist itself "
    "never changes anything.":
        "Шесть быстрых проверок без изменений: свободная RAM, место на "
        "системном диске, файл подкачки, активная схема питания, служба "
        "Windows Time и ожидающая перезагрузки. Подсказки говорят, куда "
        "идти; сам чек-лист ничего не меняет.",
    "Re-check": "Проверить снова",
    "Checking…": "Проверяем…",
    "{p}% ready": "готовность {p}%",
    "ready": "готово",
    "check": "к проверке",
    "unknown": "неизвестно",
    "STORAGE HEALTH (SMART)": "СОСТОЯНИЕ ДИСКОВ (SMART)",
    "Disk health": "Состояние дисков",
    "Asks Windows for every physical disk's SMART health status with "
    "Get-PhysicalDisk. A healthy drive reports \"Healthy\"; anything "
    "else deserves a backup before the next long session. Purely a query "
    "- nothing on the drive is touched.":
        "Запрашивает у Windows состояние SMART каждого физического диска "
        "через Get-PhysicalDisk. Исправный диск отвечает «Healthy»; любое "
        "другое значение — повод сделать резервную копию перед длинной "
        "сессией. Только запрос — сам диск не затрагивается.",
    "Refresh SMART": "Обновить SMART",
    "Querying disks…": "Запрашиваем диски…",
    "No SMART data available - Windows did not return any physical disk "
    "(virtual machines sometimes report none).":
        "Нет данных SMART — Windows не вернула ни одного физического "
        "диска (в виртуальных машинах их иногда нет).",
    "no disks reported": "диски не найдены",
    "{n} disk(s) · {h} healthy": "дисков: {n} · исправно: {h}",

    # ---- Toolbox (v2.0) -------------------------------------------------- #
    "Resync System Clock (Windows Time)":
        "Синхронизировать системные часы (Windows Time)",
    "Quick fixes for common Windows annoyances: restart Explorer "
    "(taskbar/desktop glitches), clear the Windows Update download cache, "
    "flush DNS + reset Winsock, clear shader caches, restart the audio "
    "service, rebuild the icon/thumbnail cache, run a read-only DISM/SFC "
    "health check and open the Network control panel. The actions change "
    "the system, so they are locked in --preview; the health check is "
    "read-only.":
        "Быстрые исправления типичных проблем Windows: перезапуск "
        "Проводника (сбои панели задач и рабочего стола), очистка кэша "
        "загрузок Windows Update, сброс DNS и Winsock, очистка кэшей "
        "шейдеров, перезапуск службы звука, пересборка кэша значков и "
        "миниатюр, проверка DISM/SFC только на чтение и открытие панели "
        "управления «Сеть». Действия меняют систему, поэтому в --preview "
        "они заблокированы; проверка здоровья только читает данные.",

    # ---- v2.0.0 changelog ------------------------------------------------ #
    "MAJOR RELEASE - Games, Health & Benchmark and the v2.0 refresh":
        "КРУПНОЕ ОБНОВЛЕНИЕ — игры, здоровье с тестированием и обновление "
        "интерфейса v2.0",
    "Added the Games tab: it scans your Steam, Epic and GOG libraries, "
    "watches running game processes, keeps a session log and applies a "
    "per-game auto-boost the moment a title starts.":
        "Добавлена вкладка «Игры»: она сканирует библиотеки Steam, Epic и "
        "GOG, отслеживает запущенные игровые процессы, ведёт журнал "
        "сессий и включает автоускорение для игры в момент её запуска.",
    "Added the Health & Benchmark tab: SMART disk health, a six-point "
    "pre-game readiness checklist and a 30-second benchmark that produces "
    "the CloudPulse Score out of 100.":
        "Добавлена вкладка «Здоровье и тестирование»: состояние дисков "
        "SMART, чек-лист готовности из шести пунктов и 30-секундный тест, "
        "дающий балл CloudPulse по шкале от 0 до 100.",
    "Added six Boost libraries - Streaming & Recording Headroom and "
    "Texture & Asset Streaming Speed for Max FPS, Display & VSync Latency "
    "Cut and Network Jitter & Packet Priority for Low Latency, Thermal & "
    "Fan Comfort and Focus & Distraction Silence for Chill.":
        "Добавлено шесть библиотек буста: «Запас для трансляций и "
        "записей» и «Скорость подгрузки текстур и ассетов» для Max FPS, "
        "«Сокращение задержки дисплея и VSync» и «Сетевой джиттер и "
        "приоритет пакетов» для Low Latency, «Тепловой режим и тихие "
        "вентиляторы» и «Концентрация без отвлечений» для Chill.",
    "Added Fast TCP Recovery and a Wide Ephemeral Port Pool to the "
    "Network Optimizer; the accelerator now runs nine optimizations end "
    "to end, joined by a DNS flush row.":
        "В оптимизатор сети добавлены быстрое восстановление TCP и "
        "расширенный пул эфемерных портов; теперь ускоритель выполняет "
        "девять оптимизаций подряд, а их дополняет строка сброса DNS.",
    "Added the Solar Black & Gold and Amber Graphite themes plus four new "
    "accent colours (Vibrant Pink, Crimson Red, Tangerine Orange, Solar "
    "Gold) in a tight 2x4 picker.":
        "Добавлены темы «Солнечное золото на чёрном» и «Янтарный графит» "
        "плюс четыре новых акцентных цвета (ярко-розовый, алый, "
        "мандариновый, солнечное золото) в компактной сетке 2x4.",
    "The interface was refreshed for v2.0: seven pill tabs, new glyphs for "
    "Boost, Monitor, Toolbox, Games and Health, and a cleaner titlebar.":
        "Интерфейс обновлён для v2.0: семь пилюль-вкладок, новые "
        "пиктограммы для Boost, Monitor, Toolbox, Games и Health и более "
        "чистый заголовок окна.",
    "Settings gained a Window & Closing section - close (X) can minimize "
    "to the tray and a Comfortable/Compact density switch tightens every "
    "card and control.":
        "В Настройках появился раздел «Окно и закрытие»: кнопку X можно "
        "настроить на сворачивание в трей, а переключатель плотности "
        "«Комфорт/Компакт» уплотняет все карточки и элементы управления.",
    "The Network stress test picks its packet count with compact 10 | 20 "
    "| 30 | 50 | 100 pills, the server radar added Nizhny Novgorod and "
    "Minsk alongside Khabarovsk and Samara, and Smart DNS swapped the "
    "retired Level3 resolvers for NextDNS 45.90.28.0.":
        "Компактные пилюли 10 | 20 | 30 | 50 | 100 выбирают число пакетов "
        "в сетевом тесте, радар серверов пополнился Нижним Новгородом и "
        "Минском рядом с Хабаровском и Самарой, а Smart DNS заменил "
        "выведенные из эксплуатации резолверы Level3 на NextDNS "
        "45.90.28.0.",
    "Toolbox gained an NVIDIA / DirectX crash dumps & telemetry logs "
    "cleanup target and a Resync System Clock (Windows Time) repair "
    "action.":
        "В Инструменты добавлена цель очистки «дампы сбоев NVIDIA / "
        "DirectX и журналы телеметрии» и действие восстановления "
        "«Синхронизация системных часов (Windows Time)».",
    "Toolbox content can no longer run wider than its viewport - rows "
    "shrink or wrap instead of clipping off the right edge.":
        "Содержимое Инструментов больше не может выходить за пределы "
        "своей области прокрутки — строки ужимаются или переносятся, а не "
        "обрезаются справа.",
    "Opening Settings clears the tab highlight, so no pill stays lit "
    "behind the Settings page, and every hover tooltip was removed in "
    "favour of the click info buttons.":
        "При открытии Настроек подсветка вкладки снимается, поэтому за "
        "страницей Настроек не остаётся горящей пилюли, а все всплывающие "
        "подсказки при наведении удалены — остались только информаторы ⓘ.",
    "Removed the Pure White & Black and Crimson Obsidian themes and the "
    "standalone Configuration Backup card from Settings (export/import "
    "moved out of the release).":
        "Удалены темы «Чистый чёрно-белый» и «Багровый обсидиан» и "
        "отдельная карточка резервного копирования конфигурации в "
        "Настройках (экспорт и импорт выведены из релиза).",
}

# --------------------------------------------------------------------------- #
# German
# --------------------------------------------------------------------------- #
DE: dict[str, str] = {
    # ---- Boost libraries (v2.0) ---------------------------------------- #
    "Streaming & Recording Headroom": "Streaming- & Aufnahme-Headroom",
    "Keeps the encoder fed while you play: Xbox Game Bar capture hooks off "
    "(OBS/ShadowPlay do the work instead), MMCSS gives the game the High "
    "scheduling category, the texture streaming buffer is raised for smooth "
    "asset loads and the desktop composition stays light under load.":
        "Hält den Encoder gefüllt: Xbox-Game-Bar-Aufnahmhaken aus (OBS und "
        "ShadowPlay übernehmen), MMCSS gibt dem Spiel die Kategorie High, "
        "der Puffer für das Textur-Streaming wird angehoben und die "
        "Desktop-Komposition bleibt unter Last leicht.",
    "Texture & Asset Streaming Speed": "Tempo von Textur- & Asset-Streaming",
    "Feeds the game from disk faster: critical I/O of the active app gets "
    "high priority, the paging file/streaming buffer is tuned for large "
    "textures, SysMain prefetch noise is off and hibernation is disabled so "
    "nothing competes for the drive.":
        "Speist das Spiel schneller von der Platte: kritisches I/O der "
        "aktiven App mit hoher Priorität, Auslagerungsdatei und "
        "Streaming-Puffer für große Texturen abgestimmt, SysMain-Vorabladen "
        "aus und Hibernation deaktiviert, damit nichts um die Platte "
        "konkurriert.",
    "Display & VSync Latency Cut": "Display- & VSync-Latenz reduzieren",
    "Shortens the road from pixel to panel: the flip queue is kept at one "
    "frame, multi-plane overlays and fullscreen optimizations are off and "
    "hardware GPU scheduling is on, so frames are presented as soon as the "
    "GPU finishes them.":
        "Verkürzt den Weg vom Pixel zum Panel: die Flip-Queue bleibt bei "
        "einem Bild, Multi-Plane-Overlays und Vollbildoptimierungen sind "
        "aus, hardwaregesteuertes GPU-Scheduling ist an - Bilder erscheinen "
        "sobald die GPU sie fertig hat.",
    "Network Jitter & Packet Priority": "Netzwerk-Jitter & Paketpriorität",
    "Lowers ping and jitter: TCP NoDelay and fast ACKs, network throttling "
    "off, QoS DSCP priority for game traffic and UDP packets marked ahead "
    "of downloads and video streams.":
        "Senkt Ping und Jitter: TCP NoDelay und schnelle ACKs, "
        "Netzwerk-Drosselung aus, QoS-DSCP-Priorität für Spielverkehr und "
        "UDP-Pakete vor Downloads und Videostreams markiert.",
    "Thermal & Fan Comfort": "Thermik- & Lüfterkomfort",
    "Stays cool and quiet: caps the CPU clock a little below the maximum "
    "so heat and fan noise drop noticeably, trims idle standby memory "
    "gently and lets the PCIe/USB link sleep between bursts of work.":
        "Bleibt kühl und leise: drosselt die CPU-Taktung leicht unter das "
        "Maximum, damit Wärme und Lüftergeräusch spürbar sinken, trimmt "
        "Leerlauf-Speicher sanft und lässt die PCIe/USB-Verbindung zwischen "
        "Arbeitsphasen schlafen.",
    "Focus & Distraction Silence": "Fokus ohne Ablenkung",
    "A calmer desktop: tips, suggested apps and Start promotions are off, "
    "search indexing and background UWP apps pause, and Windows Update "
    "download bandwidth is throttled so nothing pops up or hogs the line "
    "while you work.":
        "Eine ruhigere Oberfläche: Tipps, Vorschläge und Start-Empfehlungen "
        "sind aus, Suchindexierung und Hintergrund-UWP-Apps pausieren und "
        "die Bandbreite von Windows-Updates wird gedrosselt, damit nichts "
        "aufpopt oder die Leitung belegt, während Sie arbeiten.",

    # ---- older libraries the v2.0 audit found untranslated -------------- #
    "Disable Multi-Plane Overlay (MPO)": "Multi-Plane-Overlay (MPO) deaktivieren",
    "Turns off MPO so games bypass an extra desktop composition plane - "
    "fewer flicker and frame-pacing issues, especially on multi-monitor "
    "setups.":
        "Schaltet MPO ab, damit Spiele eine zusätzliche "
        "Desktop-Kompositionsebene umgehen - weniger Flackern und "
        "Frame-Pacing-Probleme, besonders auf Multi-Monitor-Setups.",
    "MSI Mode for GPU & USB": "MSI-Modus für GPU & USB",
    "Enables message-signaled interrupts for the GPU and USB controllers - "
    "lower interrupt latency and fewer DPC spikes.":
        "Aktiviert nachrichtsignalierte Interrupts für GPU- und "
        "USB-Controller - niedrigere Interrupt-Latenz und weniger "
        "DPC-Spitzen.",
    "Gentle PCIe/USB Power Saving": "Sanftes PCIe/USB-Energiesparen",
    "Sets PCIe ASPM to moderate power savings so the link idles cooler and "
    "quieter while browsing.":
        "Setzt PCIe ASPM auf moderate Energiesparung, damit die Leitung "
        "beim Surfen kühler und leiser im Leerlauf läuft.",
    "Kernel & Interrupt Latency Tuning": "Kernel- & Interrupt-Latenz-Tuning",
    "Keeps interrupts and the kernel timer predictable: MSI interrupts for "
    "the GPU/USB controllers, a stable timer tick and every CPU core "
    "responsive.":
        "Hält Interrupts und Kernel-Timer vorhersehbar: MSI-Interrupts für "
        "die GPU/USB-Controller, ein stabiler Timer-Tick und "
        "reaktionsfähige CPU-Kerne.",
    "Quiet Background & Thermal Comfort": "Ruhiger Hintergrund & thermischer Komfort",
    "Quiet while you work: search indexing and telemetry pause in the "
    "background, Windows Update downloads are throttled and the PCIe/USB "
    "link uses gentle power saving.":
        "Ruhig beim Arbeiten: Suchindexierung und Telemetrie pausieren im "
        "Hintergrund, Windows-Update-Downloads werden gedrosselt und die "
        "PCIe/USB-Verbindung nutzt sanftes Energiesparen.",
    "Selected": "Ausgewählt",
    "Rebuild Icon & Thumbnail Cache": "Icon- & Thumbnail-Cache neu aufbauen",
    "Rebuild Icon & Thumbnail Cache + Shell Refresh":
        "Icon- & Thumbnail-Cache neu aufbauen + Shell aktualisieren",

    # ---- Network Optimizer (v2.0) --------------------------------------- #
    "Fast TCP Recovery After Loss": "Schnelle TCP-Wiederherstellung nach Verlusten",
    "Retransmits a lost packet after 3 tries instead of 5 "
    "(TcpMaxDataRetransmissions=3), so one dropped packet costs well under "
    "a second instead of the full back-off.":
        "Sendet ein verlorenes Paket nach 3 statt 5 Versuchen erneut "
        "(TcpMaxDataRetransmissions=3), damit ein einzelnes verlorenes "
        "Paket deutlich unter einer Sekunde kostet statt des vollen "
        "Back-offs.",
    "Wide Ephemeral Port Pool + Short TIME-WAIT":
        "Breites Ephemeral-Port-Pool + kurzes TIME-WAIT",
    "Opens the full 65534-port user range and cuts TIME-WAIT to 30 s "
    "(MaxUserPort / TcpTimedWaitDelay), so a busy game, launcher and voice "
    "chat never run out of connections.":
        "Öffnet den vollen Benutzerbereich von 65534 Ports und kürzt "
        "TIME-WAIT auf 30 s (MaxUserPort / TcpTimedWaitDelay), damit ein "
        "ausgelastetes Spiel, der Launcher und Sprachchat nie Verbindungen "
        "ausgehen.",

    # ---- Settings (v2.0) ------------------------------------------------- #
    "WINDOW & CLOSING": "FENSTER & SCHLIESSEN",
    "Window and closing": "Fenster und Schließen",
    "Decides what the X button does - keep CloudPulse running in the "
    "system tray, or close it completely - and how tight the interface "
    "feels. Both apply instantly and are saved to config.local.json.":
        "Legt fest, was die X-Schaltfläche tut - CloudPulse im "
        "System-Tray laufen lassen oder vollständig schließen - und wie "
        "dicht die Oberfläche wirkt. Beides greift sofort und wird in "
        "config.local.json gespeichert.",
    "Close button (X) minimizes to tray": "Schließen-Schalter (X) minimiert in den Tray",
    "CloudPulse keeps running quietly in the notification area; use the "
    "tray menu to quit for real.":
        "CloudPulse läuft weiterhin ruhig im Benachrichtigungsbereich; "
        "über das Tray-Menü beenden Sie es wirklich.",
    "Interface density": "Oberflächendichte",
    "Comfortable keeps generous card padding; Compact tightens buttons, "
    "inputs and page margins so more fits on screen.":
        "Komfort behält großzügige Karten-Abstände; Kompakt verdichtet "
        "Schaltflächen, Eingaben und Seitenränder, damit mehr auf den "
        "Bildschirm passt.",
    "Startup tab, tray icon, the Alt+G hotkey, autostart and the "
    "confirmation prompt before system tweaks. Start with Windows writes "
    "a single HKCU Run entry, so it is locked in --preview.":
        "Start-Tab, Tray-Symbol, Alt+G-Hotkey, Autostart und die "
        "Bestätigungsabfrage vor System-Tweaks. Mit Windows starten "
        "schreibt einen einzelnen HKCU-Run-Eintrag und ist daher in "
        "--preview gesperrt.",
    "Amber Graphite": "Bernstein-Graphit",
    "Forest Slate": "Wald-Schiefer",
    "Solar Black & Gold": "Schwarz mit Solargold",
    "Vibrant Pink": "Knallrosa",
    "Crimson Red": "Karminrot",
    "Tangerine Orange": "Mandarinenorange",
    "Solar Gold": "Solargold",

    # ---- Boost page / profile copy (v2.0) ------------------------------- #
    "Comprehensive FPS/latency profile: seven sections - scheduler, core "
    "parking, I/O priority, MMCSS/timer, Ultimate power + USB/PCIe, "
    "fullscreen/MPO, hardware GPU scheduling, Game DVR, visuals, "
    "telemetry services, indexing/UWP, tips off, RAM/shader cleanup, "
    "hibernation/SysMain off, streaming headroom and the network anti-lag "
    "stack.":
        "Umfassendes FPS/Latenz-Profil: sieben Abschnitte - Scheduler, "
        "Core-Parking, I/O-Priorität, MMCSS/Timer, Ultimate-Energie + "
        "USB/PCIe, Vollbild/MPO, hardwaregesteuertes GPU-Scheduling, Game "
        "DVR, Optik, Telemetrie-Dienste, Indexierung/UWP, Tipps aus, "
        "RAM/Shader-Bereinigung, Hibernation/SysMain aus, "
        "Streaming-Headroom und der Anti-Lag-Netzwerkstack.",
    "Leaves RAM/background apps untouched; focuses on input/USB polling "
    "responsiveness, MMCSS timer precision, unparked cores, a one-frame "
    "flip queue (display latency) and the low-jitter network stack - six "
    "sections, no background service changes.":
        "Lässt RAM und Hintergrundapps unangetastet; setzt auf "
        "Eingabe-/USB-Polling-Reaktionsfähigkeit, MMCSS-Timerpräzision, "
        "ungeparkte Kerne, eine Ein-Bild-Flip-Queue (Display-Latenz) und "
        "den niedrig-Jitter-Netzwerkstack - sechs Abschnitte, keine "
        "Änderungen an Hintergrunddiensten.",
    "Balanced power plan, calmer visuals, no Game DVR hooks, a gentle "
    "thermal cap and quiet background activity - six sections, minimal "
    "intervention.":
        "Ausgewogener Energiesplan, ruhigere Optik, keine Game-DVR-Hooks, "
        "eine sanfte Drosselung der Taktrate und leiser "
        "Hintergrundbetrieb - sechs Abschnitte, minimale Eingriffe.",

    # ---- Games tab ------------------------------------------------------ #
    "Games": "Spiele",
    "Your Steam / Epic / GOG library, a live session log and per-game "
    "auto-boost. Scanning is read-only.":
        "Ihre Steam-/Epic-/GOG-Bibliotheken, ein live "
        "Sitzungsprotokoll und Auto-Boost pro Spiel. Das Scannen ist nur "
        "lesend.",
    "INSTALLED GAMES": "INSTALLIERTE SPIELE",
    "Installed games": "Installierte Spiele",
    "Reads the Steam, Epic and GOG manifests plus any folder you added in "
    "config.local.json, then watches for running game processes. Turn on "
    "auto-boost for a title and CloudPulse applies the gaming network "
    "boost the moment it starts. Locked in --preview.":
        "Liest die Manifeste von Steam, Epic und GOG sowie jeden Ordner "
        "aus config.local.json und beobachtet laufende Spielsprozesse. "
        "Aktivieren Sie Auto-Boost für einen Titel, und CloudPulse wendet "
        "den Gaming-Netzwerk-Boost genau dann an, wenn es startet. In "
        "--preview gesperrt.",
    "SESSION LOG": "SITZUNGSPROTOKOLL",
    "Session log": "Sitzungsprotokoll",
    "Every detected play session: when it started, how long it lasted and "
    "whether auto-boost applied the gaming network boost. The history is "
    "stored in config.local.json and capped at the newest 40 entries. "
    "Read-only data.":
        "Jede erkannte Spielsitzung: wann sie begann, wie lange sie "
        "dauerte und ob der Auto-Boost den Gaming-Netzwerk-Boost angewendet "
        "hat. Die Historie liegt in config.local.json und ist auf die "
        "neuesten 40 Einträge begrenzt. Nur lesende Daten.",
    "Rescan library": "Bibliothek neu einlesen",
    "Scanning libraries…": "Bibliotheken werden durchsucht…",
    "scanning…": "Scan läuft…",
    "No games found yet - install Steam / Epic / GOG games, or add a "
    "folder to games.extra_dirs in config.local.json.":
        "Noch keine Spiele gefunden - installieren Sie Steam-/Epic-/"
        "GOG-Spiele oder tragen Sie einen Ordner in games.extra_dirs in "
        "config.local.json ein.",
    "No titles in the Steam / Epic / GOG libraries.":
        "Keine Titel in den Steam-/Epic-/GOG-Bibliotheken.",
    "No sessions yet - start a game and it appears here.":
        "Noch keine Sitzungen - starten Sie ein Spiel, dann erscheint es "
        "hier.",
    "played {m} min": "{m} Min gespielt",
    "never played": "nie gespielt",
    "in session": "läuft",
    "{m} min": "{m} Min",
    "{n} title(s) found · {r} running right now.":
        "{n} Titel gefunden · {r} gerade aktiv",
    "Auto-boost is locked in --preview: {name} would get the gaming "
    "network boost now.":
        "Auto-Boost ist in --preview gesperrt: {name} würde jetzt den "
        "Gaming-Netzwerk-Boost erhalten.",
    "Auto-boost saved for {name} - locked in --preview.":
        "Auto-Boost für {name} gespeichert - in --preview gesperrt.",
    "Boosting {name}…": "{name} wird beschleunigt…",
    "Boost applied with notes - run as administrator for the full stack.":
        "Boost mit Hinweisen angewendet - für den vollen Satz als "
        "Administrator ausführen.",
    "{n} step(s) done - Restore Defaults puts it back.":
        "{n} Schritte ausgeführt - Auf Standard zurücksetzen stellt alles "
        "wieder her.",

    # ---- Health & Benchmark tab ----------------------------------------- #
    "Health": "Gesundheit",
    "Health & Benchmark": "Gesundheit & Benchmark",
    "Disk health, a pre-game readiness checklist and a short benchmark "
    "that produces your CloudPulse Score. Read-only.":
        "Festplattenzustand, eine Vorbereitungsliste vor dem Gaming und "
        "ein kurzer Benchmark, der Ihren CloudPulse-Score liefert. Nur "
        "lesend.",
    "CLOUDPULSE SCORE": "CLOUDPULSE-SCORE",
    "CloudPulse Score": "CloudPulse-Score",
    "A 30-second benchmark hashes data on every core and measures memory "
    "bandwidth, then combines the result with the readiness checklist "
    "into one 0-100 score. It runs no installers, writes no files and "
    "changes no settings - pure computation.":
        "Ein 30-Sekunden-Benchmark hasht Daten auf jedem Kern, misst die "
        "Speicherbandbreite und kombiniert das Ergebnis mit der "
        "Bereitschaftsliste zu einem einzigen Score von 0-100. Er startet "
        "keine Installer, schreibt keine Dateien und ändert keine "
        "Einstellungen - reine Berechnung.",
    "Run 30-Second Benchmark": "30-Sekunden-Benchmark starten",
    "Idle - press run to measure this PC.":
        "Leerlauf - auf Start drücken, um diesen PC zu messen.",
    "Benchmark running for {s} seconds - keep using the PC normally.":
        "Der Benchmark läuft {s} Sekunden - nutzen Sie den PC ganz normal "
        "weiter.",
    "CPU {cpu} ops/s per core · memory {mem} GB/s · readiness {ready}% · "
    "{threads} threads":
        "CPU {cpu} Ops/s pro Kern · Speicher {mem} GB/s · Bereitschaft "
        "{ready}% · {threads} Threads",
    "Done in {s}s - nothing was changed on this PC.":
        "In {s} s fertig - auf diesem PC wurde nichts verändert.",
    "not run": "nicht ausgeführt",
    "READINESS CHECKLIST": "BEREITSCHAFTSLISTE",
    "Readiness": "Bereitschaft",
    "Six quick, non-mutating checks - free RAM, system drive space, "
    "pagefile, the active power plan, the Windows Time service and a "
    "pending reboot. Fix hints tell you where to go; the checklist itself "
    "never changes anything.":
        "Sechs schnelle Prüfungen ohne Änderungen - freier RAM, Platz auf "
        "dem Systemlaufwerk, Auslagerungsdatei, aktiver Energiesplan, "
        "Windows-Time-Dienst und ein anstehender Neustart. Die Hinweise "
        "zeigen, wo Sie hin müssen; die Liste selbst ändert nichts.",
    "Re-check": "Erneut prüfen",
    "Checking…": "Wird geprüft…",
    "{p}% ready": "{p}% bereit",
    "ready": "bereit",
    "check": "prüfen",
    "unknown": "unbekannt",
    "STORAGE HEALTH (SMART)": "FESTPLATTENZUSTAND (SMART)",
    "Disk health": "Festplattenzustand",
    "Asks Windows for every physical disk's SMART health status with "
    "Get-PhysicalDisk. A healthy drive reports \"Healthy\"; anything "
    "else deserves a backup before the next long session. Purely a query "
    "- nothing on the drive is touched.":
        "Fragt Windows den SMART-Zustand jeder Festplatte per "
        "Get-PhysicalDisk ab. Ein gesunder Datenträger meldet \"Healthy\"; "
        "alles andere verdient ein Backup vor der nächsten langen "
        "Sitzung. Rein eine Abfrage - der Datenträger wird nicht "
        "angefasst.",
    "Refresh SMART": "SMART aktualisieren",
    "Querying disks…": "Festplatten werden abgefragt…",
    "No SMART data available - Windows did not return any physical disk "
    "(virtual machines sometimes report none).":
        "Keine SMART-Daten - Windows hat keine physische Festplatte "
        "zurückgegeben (virtuelle Meld manchmal keine).",
    "no disks reported": "keine Festplatten gemeldet",
    "{n} disk(s) · {h} healthy": "{n} Festplatten · {h} gesund",

    # ---- Toolbox (v2.0) -------------------------------------------------- #
    "Resync System Clock (Windows Time)":
        "Systemuhr neu synchronisieren (Windows Time)",
    "Quick fixes for common Windows annoyances: restart Explorer "
    "(taskbar/desktop glitches), clear the Windows Update download cache, "
    "flush DNS + reset Winsock, clear shader caches, restart the audio "
    "service, rebuild the icon/thumbnail cache, run a read-only DISM/SFC "
    "health check and open the Network control panel. The actions change "
    "the system, so they are locked in --preview; the health check is "
    "read-only.":
        "Schnelle Fixes für typische Windows-Ärgernisse: Explorer neu "
        "starten (Taskleisten-/Desktop-Fehler), den Windows-Update-Cache "
        "leeren, DNS + Winsock zurücksetzen, Shader-Cache leeren, "
        "Audiodienst neu starten, den Icon-/Thumbnail-Cache neu aufbauen, "
        "eine nur-lesende DISM/SFC-Prüfung ausführen und die "
        "Netzwerk-Systemsteuerung öffnen. Die Aktionen ändern das System "
        "und sind daher in --preview gesperrt; die Gesundheitsprüfung ist "
        "nur lesend.",

    # ---- v2.0.0 changelog ------------------------------------------------ #
    "MAJOR RELEASE - Games, Health & Benchmark and the v2.0 refresh":
        "GRANDES UPDATE - Spiele, Gesundheit & Benchmark und das "
        "v2.0-Refresh",
    "Added the Games tab: it scans your Steam, Epic and GOG libraries, "
    "watches running game processes, keeps a session log and applies a "
    "per-game auto-boost the moment a title starts.":
        "Neuer Tab Spiele: Er durchsucht Ihre Steam-, Epic- und "
        "GOG-Bibliotheken, beobachtet laufende Spielsprozesse, führt ein "
        "Sitzungsprotokoll und aktiviert den Auto-Boost für ein Spiel, "
        "sobald es startet.",
    "Added the Health & Benchmark tab: SMART disk health, a six-point "
    "pre-game readiness checklist and a 30-second benchmark that produces "
    "the CloudPulse Score out of 100.":
        "Neuer Tab Gesundheit & Benchmark: SMART-Zustand der "
        "Festplatten, eine sechspunktige Vorbereitungsliste vor dem Gaming "
        "und ein 30-Sekunden-Benchmark, der den CloudPulse-Score aus 100 "
        "Punkten liefert.",
    "Added six Boost libraries - Streaming & Recording Headroom and "
    "Texture & Asset Streaming Speed for Max FPS, Display & VSync Latency "
    "Cut and Network Jitter & Packet Priority for Low Latency, Thermal & "
    "Fan Comfort and Focus & Distraction Silence for Chill.":
        "Sechs neue Boost-Bibliotheken: Streaming- & Aufnahme-Headroom und "
        "Tempo von Textur- & Asset-Streaming für Max FPS, Display- & "
        "VSync-Latenz reduzieren und Netzwerk-Jitter & Paketpriorität für "
        "Low Latency, Thermik- & Lüfterkomfort und Fokus ohne Ablenkung "
        "für Chill.",
    "Added Fast TCP Recovery and a Wide Ephemeral Port Pool to the "
    "Network Optimizer; the accelerator now runs nine optimizations end "
    "to end, joined by a DNS flush row.":
        "Zum Netzwerk-Optimierer kamen schnelle TCP-Wiederherstellung und "
        "ein breites Ephemeral-Port-Pool dazu; der Beschleuniger führt nun "
        "neun Optimierungen durchgängig aus, ergänzt um eine Zeile zum "
        "DNS-Flush.",
    "Added the Solar Black & Gold and Amber Graphite themes plus four new "
    "accent colours (Vibrant Pink, Crimson Red, Tangerine Orange, Solar "
    "Gold) in a tight 2x4 picker.":
        "Neue Themes Schwarz mit Solargold und Bernstein-Graphit plus "
        "vier neue Akzentfarben (Knallrosa, Karminrot, Mandarinenorange, "
        "Solargold) im kompakten 2x4-Wähler.",
    "The interface was refreshed for v2.0: seven pill tabs, new glyphs for "
    "Boost, Monitor, Toolbox, Games and Health, and a cleaner titlebar.":
        "Die Oberfläche wurde für v2.0 aufgefrischt: sieben Pillen-Tabs, "
        "neue Glyphen für Boost, Monitor, Toolbox, Games und Health und "
        "eine klarere Titelleiste.",
    "Settings gained a Window & Closing section - close (X) can minimize "
    "to the tray and a Comfortable/Compact density switch tightens every "
    "card and control.":
        "In den Einstellungen gab es den Abschnitt Fenster & Schließen - "
        "X kann in den Tray minimieren, und ein Komfort/Kompakt-"
        "Dichteschalter verdichtet jede Karte und jedes Bedienelement.",
    "The Network stress test picks its packet count with compact 10 | 20 "
    "| 30 | 50 | 100 pills, the server radar added Nizhny Novgorod and "
    "Minsk alongside Khabarovsk and Samara, and Smart DNS swapped the "
    "retired Level3 resolvers for NextDNS 45.90.28.0.":
        "Der Netzwerk-Stresstest wählt die Paketanzahl mit kompakten 10 | "
        "20 | 30 | 50 | 100-Pillen, das Server-Radar ergänzte Nischni "
        "Nowgorod und Minsk neben Chabarowsk und Samara, und Smart DNS "
        "tauschte die stillgelegten Level3-Resolver gegen NextDNS "
        "45.90.28.0.",
    "Toolbox gained an NVIDIA / DirectX crash dumps & telemetry logs "
    "cleanup target and a Resync System Clock (Windows Time) repair "
    "action.":
        "Die Toolbox erhielt ein NVIDIA-/DirectX-Crashdump- und "
        "Telemetrie-Log-Bereinigungsziel sowie die Reparaturaktion "
        "Systemuhr neu synchronisieren (Windows Time).",
    "Toolbox content can no longer run wider than its viewport - rows "
    "shrink or wrap instead of clipping off the right edge.":
        "Der Toolbox-Inhalt kann nicht mehr breiter als sein Viewport "
        "werden - Zeilen schrumpfen oder umbrechen, statt rechts "
        "abgeschnitten zu werden.",
    "Opening Settings clears the tab highlight, so no pill stays lit "
    "behind the Settings page, and every hover tooltip was removed in "
    "favour of the click info buttons.":
        "Das Öffnen von Einstellungen licht die Tab-Hervorhebung, damit "
        "hinter der Einstellungsseite keine Pille leuchtet, und alle "
        "Hover-Tooltips wurden entfernt - es gibt nur noch die "
        "Info-Buttons ⓘ.",
    "Removed the Pure White & Black and Crimson Obsidian themes and the "
    "standalone Configuration Backup card from Settings (export/import "
    "moved out of the release).":
        "Die Themes Pure White & Black und Crimson Obsidian sowie die "
        "eigenständige Konfigurations-Backup-Karte in den Einstellungen "
        "wurden entfernt (Export/Import entfällt aus dem Release).",
}

# --------------------------------------------------------------------------- #
# French
# --------------------------------------------------------------------------- #
FR: dict[str, str] = {
    # ---- Boost libraries (v2.0) ---------------------------------------- #
    "Streaming & Recording Headroom": "Marge pour diffusion et enregistrement",
    "Keeps the encoder fed while you play: Xbox Game Bar capture hooks off "
    "(OBS/ShadowPlay do the work instead), MMCSS gives the game the High "
    "scheduling category, the texture streaming buffer is raised for smooth "
    "asset loads and the desktop composition stays light under load.":
        "Alimente l'encodeur pendant le jeu : hooks de capture Xbox Game "
        "Bar désactivés (OBS et ShadowPlay s'en chargent), MMCSS donne au "
        "jeu la catégorie High, le tampon de streaming des textures est "
        "relevé pour des chargements fluides et la composition du bureau "
        "reste légère sous charge.",
    "Texture & Asset Streaming Speed": "Vitesse de streaming des textures et assets",
    "Feeds the game from disk faster: critical I/O of the active app gets "
    "high priority, the paging file/streaming buffer is tuned for large "
    "textures, SysMain prefetch noise is off and hibernation is disabled so "
    "nothing competes for the drive.":
        "Alimente le jeu plus vite depuis le disque : les E/S critiques de "
        "l'application active passent en priorité haute, le fichier "
        "d'échange et le tampon de streaming sont réglés pour les grandes "
        "textures, le préchargement SysMain est coupé et l'hibernation est "
        "désactivée pour que rien ne concurrence le disque.",
    "Display & VSync Latency Cut": "Réduction de la latence d'affichage et VSync",
    "Shortens the road from pixel to panel: the flip queue is kept at one "
    "frame, multi-plane overlays and fullscreen optimizations are off and "
    "hardware GPU scheduling is on, so frames are presented as soon as the "
    "GPU finishes them.":
        "Raccourcit le chemin du pixel au panneau : la file d'attente reste "
        "à une image, les superpositions multiplans et optimisations plein "
        "écran sont coupées et l'ordonnancement matériel du GPU est activé, "
        "pour présenter les images dès qu'elles sont prêtes.",
    "Network Jitter & Packet Priority": "Gigue réseau et priorité des paquets",
    "Lowers ping and jitter: TCP NoDelay and fast ACKs, network throttling "
    "off, QoS DSCP priority for game traffic and UDP packets marked ahead "
    "of downloads and video streams.":
        "Réduit ping et gigue : TCP NoDelay et ACK rapides, bridage réseau "
        "désactivé, priorité QoS DSCP pour le trafic de jeu et paquets UDP "
        "marqués avant les téléchargements et flux vidéo.",
    "Thermal & Fan Comfort": "Confort thermique et ventilateurs",
    "Stays cool and quiet: caps the CPU clock a little below the maximum "
    "so heat and fan noise drop noticeably, trims idle standby memory "
    "gently and lets the PCIe/USB link sleep between bursts of work.":
        "Reste frais et silencieux : limite légèrement l'horloge du "
        "processeur pour que chaleur et bruit des ventilateurs baissent "
        "nettement, allège doucement la mémoire inactive et laisse la "
        "liaison PCIe/USB dormir entre les rafales de travail.",
    "Focus & Distraction Silence": "Concentration sans distraction",
    "A calmer desktop: tips, suggested apps and Start promotions are off, "
    "search indexing and background UWP apps pause, and Windows Update "
    "download bandwidth is throttled so nothing pops up or hogs the line "
    "while you work.":
        "Un bureau plus calme : conseils, applications suggérées et "
        "promotions du menu Démarrer désactivés, indexation de recherche "
        "et applications UWP en arrière-plan en pause, et la bande "
        "passante de téléchargement Windows Update limitée pour que rien "
        "ne surgisse ni ne monopolise la ligne pendant votre travail.",

    # ---- older libraries the v2.0 audit found untranslated -------------- #
    "Disable Multi-Plane Overlay (MPO)": "Désactiver les superpositions multiplans (MPO)",
    "Turns off MPO so games bypass an extra desktop composition plane - "
    "fewer flicker and frame-pacing issues, especially on multi-monitor "
    "setups.":
        "Désactive le MPO pour que les jeux contournent une couche de "
        "composition supplémentaire - moins de scintillement et de "
        "problèmes de cadence, surtout en multi-écrans.",
    "MSI Mode for GPU & USB": "Mode MSI pour GPU et USB",
    "Enables message-signaled interrupts for the GPU and USB controllers - "
    "lower interrupt latency and fewer DPC spikes.":
        "Active les interruptions signalées par message pour le GPU et les "
        "contrôleurs USB - latence d'interruption réduite et pics DPC en "
        "moins.",
    "Gentle PCIe/USB Power Saving": "Économie PCIe/USB douce",
    "Sets PCIe ASPM to moderate power savings so the link idles cooler and "
    "quieter while browsing.":
        "Passe PCIe ASPM en économie modérée pour que la liaison reste plus "
        "fraîche et plus silencieuse pendant la navigation.",
    "Kernel & Interrupt Latency Tuning": "Réglage de la latence du noyau et des interruptions",
    "Keeps interrupts and the kernel timer predictable: MSI interrupts for "
    "the GPU/USB controllers, a stable timer tick and every CPU core "
    "responsive.":
        "Garde les interruptions et le minuteur du noyau prévisibles : "
        "interruptions MSI pour les contrôleurs GPU/USB, une horloge de "
        "minuteur stable et chaque cœur CPU réactif.",
    "Quiet Background & Thermal Comfort": "Confort thermique en arrière-plan",
    "Quiet while you work: search indexing and telemetry pause in the "
    "background, Windows Update downloads are throttled and the PCIe/USB "
    "link uses gentle power saving.":
        "Silencieux pendant votre travail : indexation de recherche et "
        "télémétrie en pause en arrière-plan, téléchargements Windows "
        "Update bridés et liaison PCIe/USB en économie douce.",
    "Selected": "Sélectionné",
    "Rebuild Icon & Thumbnail Cache": "Reconstruire le cache d'icônes et de vignettes",
    "Rebuild Icon & Thumbnail Cache + Shell Refresh":
        "Reconstruire le cache d'icônes et de vignettes + rafraîchir le shell",

    # ---- Network Optimizer (v2.0) --------------------------------------- #
    "Fast TCP Recovery After Loss": "Reprise TCP rapide après perte",
    "Retransmits a lost packet after 3 tries instead of 5 "
    "(TcpMaxDataRetransmissions=3), so one dropped packet costs well under "
    "a second instead of the full back-off.":
        "Renvoie un paquet perdu après 3 essais au lieu de 5 "
        "(TcpMaxDataRetransmissions=3), si bien qu'un paquet perdu coûte "
        "bien moins d'une seconde plutôt que le délai d'attente complet.",
    "Wide Ephemeral Port Pool + Short TIME-WAIT":
        "Large pool de ports éphémères + TIME-WAIT court",
    "Opens the full 65534-port user range and cuts TIME-WAIT to 30 s "
    "(MaxUserPort / TcpTimedWaitDelay), so a busy game, launcher and voice "
    "chat never run out of connections.":
        "Ouvre la plage utilisateur complète de 65534 ports et réduit "
        "TIME-WAIT à 30 s (MaxUserPort / TcpTimedWaitDelay), pour qu'un "
        "jeu chargé, son lanceur et la discussion vocale ne manquent jamais "
        "de connexions.",

    # ---- Settings (v2.0) ------------------------------------------------- #
    "WINDOW & CLOSING": "FENÊTRE ET FERMETURE",
    "Window and closing": "Fenêtre et fermeture",
    "Decides what the X button does - keep CloudPulse running in the "
    "system tray, or close it completely - and how tight the interface "
    "feels. Both apply instantly and are saved to config.local.json.":
        "Décide ce que fait le bouton X - garder CloudPulse dans le "
        "plateau système ou le fermer complètement - et la densité de "
        "l'interface. Les deux s'appliquent instantanément et sont "
        "enregistrés dans config.local.json.",
    "Close button (X) minimizes to tray": "Le bouton Fermer (X) minimise dans la zone de notification",
    "CloudPulse keeps running quietly in the notification area; use the "
    "tray menu to quit for real.":
        "CloudPulse continue de fonctionner discrètement dans la zone de "
        "notification ; utilisez le menu du plateau pour quitter "
        "réellement.",
    "Interface density": "Densité de l'interface",
    "Comfortable keeps generous card padding; Compact tightens buttons, "
    "inputs and page margins so more fits on screen.":
        "Confort conserve des marges généreuses dans les cartes ; Compact "
        "resserre boutons, champs et marges de page pour afficher "
        "davantage.",
    "Startup tab, tray icon, the Alt+G hotkey, autostart and the "
    "confirmation prompt before system tweaks. Start with Windows writes "
    "a single HKCU Run entry, so it is locked in --preview.":
        "Onglet de démarrage, icône du plateau, raccourci Alt+G, "
        "démarrage automatique et demande de confirmation avant les "
        "réglages système. « Démarrer avec Windows » écrit une seule entrée "
        "HKCU Run, elle est donc verrouillée en --preview.",
    "Amber Graphite": "Graphite ambré",
    "Forest Slate": "Ardoise forestière",
    "Solar Black & Gold": "Or solaire sur noir",
    "Vibrant Pink": "Rose vif",
    "Crimson Red": "Rouge cramoisi",
    "Tangerine Orange": "Orange mandarine",
    "Solar Gold": "Or solaire",

    # ---- Boost page / profile copy (v2.0) ------------------------------- #
    "Comprehensive FPS/latency profile: seven sections - scheduler, core "
    "parking, I/O priority, MMCSS/timer, Ultimate power + USB/PCIe, "
    "fullscreen/MPO, hardware GPU scheduling, Game DVR, visuals, "
    "telemetry services, indexing/UWP, tips off, RAM/shader cleanup, "
    "hibernation/SysMain off, streaming headroom and the network anti-lag "
    "stack.":
        "Profil FPS/latence complet : sept sections - ordonnanceur, "
        "parking des cœurs, priorité d'E/S, MMCSS/minuteur, alimentation "
        "Ultimate + USB/PCIe, plein écran/MPO, ordonnancement matériel du "
        "GPU, Game DVR, effets visuels, services de télémétrie, "
        "indexation/UWP, conseils désactivés, nettoyage RAM/shaders, "
        "hibernation/SysMain désactivés, marge de streaming et pile réseau "
        "anti-lag.",
    "Leaves RAM/background apps untouched; focuses on input/USB polling "
    "responsiveness, MMCSS timer precision, unparked cores, a one-frame "
    "flip queue (display latency) and the low-jitter network stack - six "
    "sections, no background service changes.":
        "Laisse RAM et applications en arrière-plan intactes ; mise sur la "
        "réactivité des entrées/USB, la précision du minuteur MMCSS, les "
        "cœurs actifs, une file d'affichage d'une image (latence "
        "d'affichage) et la pile réseau à faible gigue - six sections, "
        "aucun changement de service.",
    "Balanced power plan, calmer visuals, no Game DVR hooks, a gentle "
    "thermal cap and quiet background activity - six sections, minimal "
    "intervention.":
        "Plan d'alimentation équilibré, visuels plus calmes, aucun hook "
        "Game DVR, un plafond thermique doux et un arrière-plan "
        "silencieux - six sections, intervention minimale.",

    # ---- Games tab ------------------------------------------------------ #
    "Games": "Jeux",
    "Your Steam / Epic / GOG library, a live session log and per-game "
    "auto-boost. Scanning is read-only.":
        "Vos bibliothèques Steam / Epic / GOG, un journal de sessions en "
        "direct et le boost automatique par jeu. L'analyse est en lecture "
        "seule.",
    "INSTALLED GAMES": "JEUX INSTALLÉS",
    "Installed games": "Jeux installés",
    "Reads the Steam, Epic and GOG manifests plus any folder you added in "
    "config.local.json, then watches for running game processes. Turn on "
    "auto-boost for a title and CloudPulse applies the gaming network "
    "boost the moment it starts. Locked in --preview.":
        "Lit les manifestes Steam, Epic et GOG ainsi que tout dossier "
        "ajouté dans config.local.json, puis surveille les processus de "
        "jeu en cours. Activez le boost automatique pour un titre et "
        "CloudPulse applique le boost réseau de jeu dès son démarrage. "
        "Verrouillé en --preview.",
    "SESSION LOG": "JOURNAL DES SESSIONS",
    "Session log": "Journal des sessions",
    "Every detected play session: when it started, how long it lasted and "
    "whether auto-boost applied the gaming network boost. The history is "
    "stored in config.local.json and capped at the newest 40 entries. "
    "Read-only data.":
        "Chaque session de jeu détectée : quand elle a commencé, sa durée "
        "et si le boost automatique a appliqué le boost réseau de jeu. "
        "L'historique est stocké dans config.local.json et limité aux 40 "
        "entrées les plus récentes. Données en lecture seule.",
    "Rescan library": "Relancer l'analyse des bibliothèques",
    "Scanning libraries…": "Analyse des bibliothèques…",
    "scanning…": "analyse…",
    "No games found yet - install Steam / Epic / GOG games, or add a "
    "folder to games.extra_dirs in config.local.json.":
        "Aucun jeu trouvé pour l'instant - installez des jeux Steam / "
        "Epic / GOG ou ajoutez un dossier à games.extra_dirs dans "
        "config.local.json.",
    "No titles in the Steam / Epic / GOG libraries.":
        "Aucun titre dans les bibliothèques Steam / Epic / GOG.",
    "No sessions yet - start a game and it appears here.":
        "Aucune session pour l'instant - lancez un jeu et elle apparaîtra "
        "ici.",
    "played {m} min": "{m} min de jeu",
    "never played": "jamais joué",
    "in session": "en session",
    "{m} min": "{m} min",
    "{n} title(s) found · {r} running right now.":
        "{n} titre(s) trouvé(s) · {r} en cours maintenant",
    "Auto-boost is locked in --preview: {name} would get the gaming "
    "network boost now.":
        "Le boost automatique est verrouillé en --preview : {name} "
        "recevrait maintenant le boost réseau de jeu.",
    "Auto-boost saved for {name} - locked in --preview.":
        "Boost automatique enregistré pour {name} - verrouillé en "
        "--preview.",
    "Boosting {name}…": "Accélération de {name}…",
    "Boost applied with notes - run as administrator for the full stack.":
        "Boost appliqué avec réserves - exécutez en tant qu'administrateur "
        "pour la pile complète.",
    "{n} step(s) done - Restore Defaults puts it back.":
        "{n} étape(s) terminée(s) - Rétablir les valeurs par défaut remet "
        "tout.",

    # ---- Health & Benchmark tab ----------------------------------------- #
    "Health": "Santé",
    "Health & Benchmark": "Santé et mesure",
    "Disk health, a pre-game readiness checklist and a short benchmark "
    "that produces your CloudPulse Score. Read-only.":
        "État des disques, liste de préparation avant de jouer et courte "
        "mesure qui produit votre score CloudPulse. Lecture seule.",
    "CLOUDPULSE SCORE": "SCORE CLOUDPULSE",
    "CloudPulse Score": "Score CloudPulse",
    "A 30-second benchmark hashes data on every core and measures memory "
    "bandwidth, then combines the result with the readiness checklist "
    "into one 0-100 score. It runs no installers, writes no files and "
    "changes no settings - pure computation.":
        "Une mesure de 30 secondes hache des données sur chaque cœur et "
        "analyse la bande passante mémoire, puis combine le résultat avec "
        "la liste de préparation en un score de 0 à 100. Elle n'exécute "
        "aucun installateur, n'écrit aucun fichier et ne change aucun "
        "réglage - du calcul pur.",
    "Run 30-Second Benchmark": "Lancer la mesure de 30 secondes",
    "Idle - press run to measure this PC.":
        "Inactif - lancez la mesure pour évaluer ce PC.",
    "Benchmark running for {s} seconds - keep using the PC normally.":
        "Mesure en cours pendant {s} secondes - utilisez normalement le "
        "PC.",
    "CPU {cpu} ops/s per core · memory {mem} GB/s · readiness {ready}% · "
    "{threads} threads":
        "CPU {cpu} ops/s par cœur · mémoire {mem} Go/s · préparation "
        "{ready}% · {threads} fils",
    "Done in {s}s - nothing was changed on this PC.":
        "Terminé en {s} s - rien n'a été modifié sur ce PC.",
    "not run": "non lancé",
    "READINESS CHECKLIST": "LISTE DE PRÉPARATION",
    "Readiness": "Préparation",
    "Six quick, non-mutating checks - free RAM, system drive space, "
    "pagefile, the active power plan, the Windows Time service and a "
    "pending reboot. Fix hints tell you where to go; the checklist itself "
    "never changes anything.":
        "Six contrôles rapides sans modification - RAM libre, espace du "
        "disque système, fichier d'échange, plan d'alimentation actif, "
        "service Windows Time et redémarrage en attente. Les indications "
        "disent où aller ; la liste elle-même ne change rien.",
    "Re-check": "Revérifier",
    "Checking…": "Vérification…",
    "{p}% ready": "{p}% prêt",
    "ready": "prêt",
    "check": "à vérifier",
    "unknown": "inconnu",
    "STORAGE HEALTH (SMART)": "ÉTAT DES DISQUES (SMART)",
    "Disk health": "État des disques",
    "Asks Windows for every physical disk's SMART health status with "
    "Get-PhysicalDisk. A healthy drive reports \"Healthy\"; anything "
    "else deserves a backup before the next long session. Purely a query "
    "- nothing on the drive is touched.":
        "Interroge Windows sur l'état SMART de chaque disque physique via "
        "Get-PhysicalDisk. Un disque en bonne santé renvoie \"Healthy\" ; "
        "tout autre état mérite une sauvegarde avant la prochaine longue "
        "session. Une simple requête - le disque n'est pas touché.",
    "Refresh SMART": "Actualiser SMART",
    "Querying disks…": "Interrogation des disques…",
    "No SMART data available - Windows did not return any physical disk "
    "(virtual machines sometimes report none).":
        "Aucune donnée SMART disponible - Windows n'a renvoyé aucun disque "
        "physique (les machines virtuelles n'en signalent parfois aucun).",
    "no disks reported": "aucun disque signalé",
    "{n} disk(s) · {h} healthy": "{n} disque(s) · {h} sain(s)",

    # ---- Toolbox (v2.0) -------------------------------------------------- #
    "Resync System Clock (Windows Time)":
        "Resynchroniser l'horloge système (Windows Time)",
    "Quick fixes for common Windows annoyances: restart Explorer "
    "(taskbar/desktop glitches), clear the Windows Update download cache, "
    "flush DNS + reset Winsock, clear shader caches, restart the audio "
    "service, rebuild the icon/thumbnail cache, run a read-only DISM/SFC "
    "health check and open the Network control panel. The actions change "
    "the system, so they are locked in --preview; the health check is "
    "read-only.":
        "Correctifs rapides pour les désagréments Windows courants : "
        "redémarrer l'Explorateur (problèmes de barre des tâches/bureau), "
        "vider le cache de téléchargement Windows Update, purger DNS et "
        "réinitialiser Winsock, vider les caches de shaders, redémarrer le "
        "service audio, reconstruire le cache d'icônes/vignettes, lancer "
        "une vérification DISM/SFC en lecture seule et ouvrir le panneau "
        "Réseau. Ces actions modifient le système, elles sont donc "
        "verrouillées en --preview ; la vérification est en lecture seule.",

    # ---- v2.0.0 changelog ------------------------------------------------ #
    "MAJOR RELEASE - Games, Health & Benchmark and the v2.0 refresh":
        "VERSION MAJEURE - Jeux, Santé et mesure et le rafraîchissement "
        "v2.0",
    "Added the Games tab: it scans your Steam, Epic and GOG libraries, "
    "watches running game processes, keeps a session log and applies a "
    "per-game auto-boost the moment a title starts.":
        "Ajout de l'onglet Jeux : il analyse vos bibliothèques Steam, "
        "Epic et GOG, surveille les processus de jeu en cours, tient un "
        "journal des sessions et applique un boost automatique par jeu "
        "dès qu'il démarre.",
    "Added the Health & Benchmark tab: SMART disk health, a six-point "
    "pre-game readiness checklist and a 30-second benchmark that produces "
    "the CloudPulse Score out of 100.":
        "Ajout de l'onglet Santé et mesure : état SMART des disques, "
        "liste de préparation en six points avant de jouer et une mesure "
        "de 30 secondes qui produit le score CloudPulse sur 100.",
    "Added six Boost libraries - Streaming & Recording Headroom and "
    "Texture & Asset Streaming Speed for Max FPS, Display & VSync Latency "
    "Cut and Network Jitter & Packet Priority for Low Latency, Thermal & "
    "Fan Comfort and Focus & Distraction Silence for Chill.":
        "Six nouvelles bibliothèques de boost : Marge pour diffusion et "
        "enregistrement et Vitesse de streaming des textures et assets "
        "pour Max FPS, Réduction de la latence d'affichage et VSync et "
        "Gigue réseau et priorité des paquets pour Low Latency, Confort "
        "thermique et ventilateurs et Concentration sans distraction pour "
        "Chill.",
    "Added Fast TCP Recovery and a Wide Ephemeral Port Pool to the "
    "Network Optimizer; the accelerator now runs nine optimizations end "
    "to end, joined by a DNS flush row.":
        "L'optimiseur réseau a gagné la reprise TCP rapide et un large "
        "pool de ports éphémères ; l'accélérateur exécute désormais neuf "
        "optimisations de bout en bout, complétées par une ligne de purge "
        "DNS.",
    "Added the Solar Black & Gold and Amber Graphite themes plus four new "
    "accent colours (Vibrant Pink, Crimson Red, Tangerine Orange, Solar "
    "Gold) in a tight 2x4 picker.":
        "Ajout des thèmes Or solaire sur noir et Graphite ambré ainsi "
        "que de quatre nouvelles couleurs d'accent (rose vif, rouge "
        "cramoisi, orange mandarine, or solaire) dans un sélecteur "
        "compact 2x4.",
    "The interface was refreshed for v2.0: seven pill tabs, new glyphs for "
    "Boost, Monitor, Toolbox, Games and Health, and a cleaner titlebar.":
        "L'interface a été rafraîchie pour v2.0 : sept onglets pastilles, "
        "de nouveaux glyphes pour Boost, Monitor, Toolbox, Games et "
        "Health et une barre de titre plus épurée.",
    "Settings gained a Window & Closing section - close (X) can minimize "
    "to the tray and a Comfortable/Compact density switch tightens every "
    "card and control.":
        "Les Réglages ont gagné une section Fenêtre et fermeture - X "
        "peut minimiser dans le plateau, et un sélecteur de densité "
        "Confort/Compact resserre chaque carte et chaque contrôle.",
    "The Network stress test picks its packet count with compact 10 | 20 "
    "| 30 | 50 | 100 pills, the server radar added Nizhny Novgorod and "
    "Minsk alongside Khabarovsk and Samara, and Smart DNS swapped the "
    "retired Level3 resolvers for NextDNS 45.90.28.0.":
        "Le test de charge réseau choisit son nombre de paquets avec des "
        "pastilles compactes 10 | 20 | 30 | 50 | 100, le radar des "
        "serveurs a ajouté Nijni Novgorod et Minsk à côté de Khabarovsk "
        "et Samara, et Smart DNS a remplacé les résolveurs Level3 "
        "retirés par NextDNS 45.90.28.0.",
    "Toolbox gained an NVIDIA / DirectX crash dumps & telemetry logs "
    "cleanup target and a Resync System Clock (Windows Time) repair "
    "action.":
        "La Boîte à outils a gagné une cible de nettoyage des vidages de "
        "crash NVIDIA / DirectX et journaux de télémétrie, ainsi qu'une "
        "action de réparation Resynchroniser l'horloge système (Windows "
        "Time).",
    "Toolbox content can no longer run wider than its viewport - rows "
    "shrink or wrap instead of clipping off the right edge.":
        "Le contenu de la Boîte à outils ne peut plus dépasser la largeur "
        "de son viewport - les lignes se réduisent ou se replient au lieu "
        "d'être coupées à droite.",
    "Opening Settings clears the tab highlight, so no pill stays lit "
    "behind the Settings page, and every hover tooltip was removed in "
    "favour of the click info buttons.":
        "L'ouverture des Réglages efface la surbrillance d'onglet, aucune "
        "pastille ne reste allumée derrière la page Réglages, et toutes "
        "les infobulles au survol ont été supprimées au profit des "
        "boutons d'information ⓘ.",
    "Removed the Pure White & Black and Crimson Obsidian themes and the "
    "standalone Configuration Backup card from Settings (export/import "
    "moved out of the release).":
        "Les thèmes Pure White & Black et Crimson Obsidian ainsi que la "
        "carte de sauvegarde de configuration autonome ont été retirés "
        "des Réglages (export/import retirés de la version).",
}

# --------------------------------------------------------------------------- #
# Spanish
# --------------------------------------------------------------------------- #
ES: dict[str, str] = {
    # ---- Boost libraries (v2.0) ---------------------------------------- #
    "Streaming & Recording Headroom": "Margen para emisión y grabación",
    "Keeps the encoder fed while you play: Xbox Game Bar capture hooks off "
    "(OBS/ShadowPlay do the work instead), MMCSS gives the game the High "
    "scheduling category, the texture streaming buffer is raised for smooth "
    "asset loads and the desktop composition stays light under load.":
        "Mantiene el codificador alimentado mientras juegas: los enganches "
        "de captura de Xbox Game Bar quedan off (OBS y ShadowPlay hacen el "
        "trabajo), MMCSS da al juego la categoría High, el búfer de "
        "streaming de texturas sube para cargas fluidas y la composición "
        "del escritorio se mantiene ligera bajo carga.",
    "Texture & Asset Streaming Speed": "Velocidad de streaming de texturas y assets",
    "Feeds the game from disk faster: critical I/O of the active app gets "
    "high priority, the paging file/streaming buffer is tuned for large "
    "textures, SysMain prefetch noise is off and hibernation is disabled so "
    "nothing competes for the drive.":
        "Alimenta el juego desde el disco más rápido: la E/S crítica de la "
        "app activa recibe prioridad alta, el archivo de intercambio y el "
        "búfer de streaming se ajustan a texturas grandes, la precarga de "
        "SysMain queda off y la hibernación se desactiva para que nada "
        "compita por el disco.",
    "Display & VSync Latency Cut": "Reducción de latencia de pantalla y VSync",
    "Shortens the road from pixel to panel: the flip queue is kept at one "
    "frame, multi-plane overlays and fullscreen optimizations are off and "
    "hardware GPU scheduling is on, so frames are presented as soon as the "
    "GPU finishes them.":
        "Acorta el camino del píxel al panel: la cola de volteo se mantiene "
        "en un fotograma, las superposiciones multiplano y las "
        "optimizaciones de pantalla completa quedan off y la programación "
        "por hardware de la GPU está on, para presentar los fotogramas en "
        "cuando la GPU los termina.",
    "Network Jitter & Packet Priority": "Jitter de red y prioridad de paquetes",
    "Lowers ping and jitter: TCP NoDelay and fast ACKs, network throttling "
    "off, QoS DSCP priority for game traffic and UDP packets marked ahead "
    "of downloads and video streams.":
        "Reduce el ping y el jitter: TCP NoDelay y ACK rápidos, "
        "limitación de red desactivada, prioridad QoS DSCP para el tráfico "
        "de juego y paquetes UDP marcados por delante de descargas y "
        "vídeos.",
    "Thermal & Fan Comfort": "Confort térmico y ventiladores",
    "Stays cool and quiet: caps the CPU clock a little below the maximum "
    "so heat and fan noise drop noticeably, trims idle standby memory "
    "gently and lets the PCIe/USB link sleep between bursts of work.":
        "Permite fresco y silencioso: limita un poco el reloj de la CPU por "
        "debajo del máximo para que bajen el calor y el ruido de los "
        "ventiladores, recorta con suavidad la memoria en reposo y deja que "
        "el enlace PCIe/USB duerma entre ráfagas de trabajo.",
    "Focus & Distraction Silence": "Concentración sin distracciones",
    "A calmer desktop: tips, suggested apps and Start promotions are off, "
    "search indexing and background UWP apps pause, and Windows Update "
    "download bandwidth is throttled so nothing pops up or hogs the line "
    "while you work.":
        "Un escritorio más tranquilo: sugerencias, aplicaciones "
        "recomendadas y promociones del menú Inicio desactivadas, la "
        "indexación de búsqueda y las apps UWP en segundo plano en pausa, y "
        "el ancho de banda de descarga de Windows Update limitado para que "
        "nada aparezca ni acapare la línea mientras trabajas.",

    # ---- older libraries the v2.0 audit found untranslated -------------- #
    "Disable Multi-Plane Overlay (MPO)": "Desactivar superposiciones multiplano (MPO)",
    "Turns off MPO so games bypass an extra desktop composition plane - "
    "fewer flicker and frame-pacing issues, especially on multi-monitor "
    "setups.":
        "Desactiva el MPO para que los juegos elidan un plano de "
        "composición adicional del escritorio: menos parpadeos y problemas "
        "de cadencia, sobre todo con varios monitores.",
    "MSI Mode for GPU & USB": "Modo MSI para GPU y USB",
    "Enables message-signaled interrupts for the GPU and USB controllers - "
    "lower interrupt latency and fewer DPC spikes.":
        "Activa interrupciones señaladas por mensaje para la GPU y los "
        "controladores USB: menor latencia de interrupción y menos picos "
        "de DPC.",
    "Gentle PCIe/USB Power Saving": "Ahorro PCIe/USB suave",
    "Sets PCIe ASPM to moderate power savings so the link idles cooler and "
    "quieter while browsing.":
        "Pone PCIe ASPM en ahorro moderado para que el enlace funcione más "
        "fresco y callado mientras navegas.",
    "Kernel & Interrupt Latency Tuning": "Ajuste de latencia de núcleo e interrupciones",
    "Keeps interrupts and the kernel timer predictable: MSI interrupts for "
    "the GPU/USB controllers, a stable timer tick and every CPU core "
    "responsive.":
        "Mantiene predecibles las interrupciones y el temporizador del "
        "núcleo: interrupciones MSI para los controladores GPU/USB, un tic "
        "de temporizador estable y cada núcleo de la CPU receptivo.",
    "Quiet Background & Thermal Comfort": "Confort térmico en segundo plano",
    "Quiet while you work: search indexing and telemetry pause in the "
    "background, Windows Update downloads are throttled and the PCIe/USB "
    "link uses gentle power saving.":
        "Silencio mientras trabajas: la indexación de búsqueda y la "
        "telemetría se pausan en segundo plano, las descargas de Windows "
        "Update se limitan y el enlace PCIe/USB usa ahorro de energía "
        "suave.",
    "Selected": "Seleccionado",
    "Rebuild Icon & Thumbnail Cache": "Reconstruir la caché de iconos y miniaturas",
    "Rebuild Icon & Thumbnail Cache + Shell Refresh":
        "Reconstruir la caché de iconos y miniaturas + refrescar el shell",

    # ---- Network Optimizer (v2.0) --------------------------------------- #
    "Fast TCP Recovery After Loss": "Recuperación TCP rápida tras pérdidas",
    "Retransmits a lost packet after 3 tries instead of 5 "
    "(TcpMaxDataRetransmissions=3), so one dropped packet costs well under "
    "a second instead of the full back-off.":
        "Reenvía un paquete perdido tras 3 intentos en lugar de 5 "
        "(TcpMaxDataRetransmissions=3), así un solo paquete perdido cuesta "
        "mucho menos de un segundo en lugar de la espera completa.",
    "Wide Ephemeral Port Pool + Short TIME-WAIT":
        "Pool amplio de puertos efímeros + TIME-WAIT corto",
    "Opens the full 65534-port user range and cuts TIME-WAIT to 30 s "
    "(MaxUserPort / TcpTimedWaitDelay), so a busy game, launcher and voice "
    "chat never run out of connections.":
        "Abre el rango completo de 65534 puertos de usuario y recorta "
        "TIME-WAIT a 30 s (MaxUserPort / TcpTimedWaitDelay), para que un "
        "juego cargado, su lanzador y el chat de voz nunca se queden sin "
        "conexiones.",

    # ---- Settings (v2.0) ------------------------------------------------- #
    "WINDOW & CLOSING": "VENTANA Y CIERRE",
    "Window and closing": "Ventana y cierre",
    "Decides what the X button does - keep CloudPulse running in the "
    "system tray, or close it completely - and how tight the interface "
    "feels. Both apply instantly and are saved to config.local.json.":
        "Decide qué hace el botón X: mantener CloudPulse en la bandeja del "
        "sistema o cerrarlo por completo, y qué tan densa se siente la "
        "interfaz. Ambos se aplican al instante y se guardan en "
        "config.local.json.",
    "Close button (X) minimizes to tray": "El botón Cerrar (X) minimiza a la bandeja",
    "CloudPulse keeps running quietly in the notification area; use the "
    "tray menu to quit for real.":
        "CloudPulse sigue funcionando discretamente en el área de "
        "notificaciones; usa el menú de la bandeja para salir de verdad.",
    "Interface density": "Densidad de la interfaz",
    "Comfortable keeps generous card padding; Compact tightens buttons, "
    "inputs and page margins so more fits on screen.":
        "Cómodo mantiene márgenes generosos en las tarjetas; Compacto "
        "aprieta botones, campos y márgenes de página para que quepa más "
        "en pantalla.",
    "Startup tab, tray icon, the Alt+G hotkey, autostart and the "
    "confirmation prompt before system tweaks. Start with Windows writes "
    "a single HKCU Run entry, so it is locked in --preview.":
        "Pestaña de inicio, icono de bandeja, atajo Alt+G, inicio "
        "automático y confirmación antes de los ajustes de sistema. "
        "«Iniciar con Windows» escribe una única entrada HKCU Run, por lo "
        "que está bloqueado en --preview.",
    "Amber Graphite": "Grafito ámbar",
    "Forest Slate": "Pizarra forestal",
    "Solar Black & Gold": "Oro solar sobre negro",
    "Vibrant Pink": "Rosa vivo",
    "Crimson Red": "Rojo carmesí",
    "Tangerine Orange": "Naranja mandarina",
    "Solar Gold": "Oro solar",

    # ---- Boost page / profile copy (v2.0) ------------------------------- #
    "Comprehensive FPS/latency profile: seven sections - scheduler, core "
    "parking, I/O priority, MMCSS/timer, Ultimate power + USB/PCIe, "
    "fullscreen/MPO, hardware GPU scheduling, Game DVR, visuals, "
    "telemetry services, indexing/UWP, tips off, RAM/shader cleanup, "
    "hibernation/SysMain off, streaming headroom and the network anti-lag "
    "stack.":
        "Perfil completo de FPS y latencia: siete secciones: "
        "planificador, aparcamiento de núcleos, prioridad de E/S, "
        "MMCSS/contador, energía Ultimate + USB/PCIe, pantalla "
        "completa/MPO, programación por hardware de la GPU, Game DVR, "
        "efectos visuales, servicios de telemetría, indexación/UWP, "
        "sugerencias desactivadas, limpieza de RAM/shaders, "
        "hibernación/SysMain desactivadas, margen de streaming y pila de "
        "red anti-lag.",
    "Leaves RAM/background apps untouched; focuses on input/USB polling "
    "responsiveness, MMCSS timer precision, unparked cores, a one-frame "
    "flip queue (display latency) and the low-jitter network stack - six "
    "sections, no background service changes.":
        "Deja intactas la RAM y las apps en segundo plano; se centra en la "
        "respuesta de entrada/USB, la precisión del temporizador MMCSS, los "
        "núcleos activos, una cola de volteo de un fotograma (latencia de "
        "pantalla) y la pila de red de bajo jitter: seis secciones, sin "
        "cambios en servicios.",
    "Balanced power plan, calmer visuals, no Game DVR hooks, a gentle "
    "thermal cap and quiet background activity - six sections, minimal "
    "intervention.":
        "Plan de energía equilibrado, efectos más discretos, sin "
        "enganches de Game DVR, un límite térmico suave y actividad en "
        "segundo plano silenciosa: seis secciones, intervención mínima.",

    # ---- Games tab ------------------------------------------------------ #
    "Games": "Juegos",
    "Your Steam / Epic / GOG library, a live session log and per-game "
    "auto-boost. Scanning is read-only.":
        "Tus bibliotecas de Steam / Epic / GOG, un registro de sesiones "
        "en vivo y boost automático por juego. El escaneo es de solo "
        "lectura.",
    "INSTALLED GAMES": "JUEGOS INSTALADOS",
    "Installed games": "Juegos instalados",
    "Reads the Steam, Epic and GOG manifests plus any folder you added in "
    "config.local.json, then watches for running game processes. Turn on "
    "auto-boost for a title and CloudPulse applies the gaming network "
    "boost the moment it starts. Locked in --preview.":
        "Lee los manifiestos de Steam, Epic y GOG y cualquier carpeta "
        "añadida en config.local.json, y vigila los procesos de juego en "
        "ejecución. Activa el boost automático para un título y CloudPulse "
        "aplicará el boost de red en cuanto arranque. Bloqueado en "
        "--preview.",
    "SESSION LOG": "REGISTRO DE SESIONES",
    "Session log": "Registro de sesiones",
    "Every detected play session: when it started, how long it lasted and "
    "whether auto-boost applied the gaming network boost. The history is "
    "stored in config.local.json and capped at the newest 40 entries. "
    "Read-only data.":
        "Cada sesión de juego detectada: cuándo empezó, cuánto duró y si "
        "el boost automático aplicó el boost de red. El historial se guarda "
        "en config.local.json y se limita a las 40 entradas más recientes. "
        "Datos de solo lectura.",
    "Rescan library": "Reescanear bibliotecas",
    "Scanning libraries…": "Escaneando bibliotecas…",
    "scanning…": "escaneando…",
    "No games found yet - install Steam / Epic / GOG games, or add a "
    "folder to games.extra_dirs in config.local.json.":
        "Aún no se encontraron juegos: instala juegos de Steam / Epic / "
        "GOG o añade una carpeta a games.extra_dirs en config.local.json.",
    "No titles in the Steam / Epic / GOG libraries.":
        "No hay títulos en las bibliotecas de Steam / Epic / GOG.",
    "No sessions yet - start a game and it appears here.":
        "Aún no hay sesiones: inicia un juego y aparecerá aquí.",
    "played {m} min": "{m} min jugado",
    "never played": "nunca jugado",
    "in session": "en sesión",
    "{m} min": "{m} min",
    "{n} title(s) found · {r} running right now.":
        "{n} título(s) encontrado(s) · {r} en ejecución ahora mismo",
    "Auto-boost is locked in --preview: {name} would get the gaming "
    "network boost now.":
        "El boost automático está bloqueado en --preview: {name} "
        "recibiría ahora el boost de red para juegos.",
    "Auto-boost saved for {name} - locked in --preview.":
        "Boost automático guardado para {name}: bloqueado en --preview.",
    "Boosting {name}…": "Acelerando {name}…",
    "Boost applied with notes - run as administrator for the full stack.":
        "Boost aplicado con notas: ejecútalo como administrador para el "
        "conjunto completo.",
    "{n} step(s) done - Restore Defaults puts it back.":
        "{n} paso(s) hecho(s): Restaurar valores predeterminados lo "
        "devuelve todo.",

    # ---- Health & Benchmark tab ----------------------------------------- #
    "Health": "Salud",
    "Health & Benchmark": "Salud y pruebas",
    "Disk health, a pre-game readiness checklist and a short benchmark "
    "that produces your CloudPulse Score. Read-only.":
        "Estado de los discos, una lista de preparación antes de jugar y "
        "una prueba corta que produce tu puntuación CloudPulse. Solo "
        "lectura.",
    "CLOUDPULSE SCORE": "PUNTUACIÓN CLOUDPULSE",
    "CloudPulse Score": "Puntuación CloudPulse",
    "A 30-second benchmark hashes data on every core and measures memory "
    "bandwidth, then combines the result with the readiness checklist "
    "into one 0-100 score. It runs no installers, writes no files and "
    "changes no settings - pure computation.":
        "Una prueba de 30 segundos hashea datos en cada núcleo y mide el "
        "ancho de banda de memoria, y luego combina el resultado con la "
        "lista de preparación en una puntuación de 0 a 100. No ejecuta "
        "instaladores, no escribe archivos y no cambia ajustes: cálculo "
        "puro.",
    "Run 30-Second Benchmark": "Ejecutar la prueba de 30 segundos",
    "Idle - press run to measure this PC.":
        "En reposo: pulsa ejecutar para medir este PC.",
    "Benchmark running for {s} seconds - keep using the PC normally.":
        "La prueba corre {s} segundos: sigue usando el PC con normalidad.",
    "CPU {cpu} ops/s per core · memory {mem} GB/s · readiness {ready}% · "
    "{threads} threads":
        "CPU {cpu} ops/s por núcleo · memoria {mem} GB/s · preparación "
        "{ready}% · {threads} subprocesos",
    "Done in {s}s - nothing was changed on this PC.":
        "Hecho en {s} s: no se cambió nada en este PC.",
    "not run": "sin ejecutar",
    "READINESS CHECKLIST": "LISTA DE PREPARACIÓN",
    "Readiness": "Preparación",
    "Six quick, non-mutating checks - free RAM, system drive space, "
    "pagefile, the active power plan, the Windows Time service and a "
    "pending reboot. Fix hints tell you where to go; the checklist itself "
    "never changes anything.":
        "Seis comprobaciones rápidas sin cambios: RAM libre, espacio del "
        "disco de sistema, archivo de intercambio, plan de energía "
        "activo, servicio de Windows Time y reinicio pendiente. Las "
        "pistas te dicen dónde ir; la lista en sí no cambia nada.",
    "Re-check": "Volver a comprobar",
    "Checking…": "Comprobando…",
    "{p}% ready": "{p}% listo",
    "ready": "listo",
    "check": "revisar",
    "unknown": "desconocido",
    "STORAGE HEALTH (SMART)": "ESTADO DE LOS DISCOS (SMART)",
    "Disk health": "Estado de los discos",
    "Asks Windows for every physical disk's SMART health status with "
    "Get-PhysicalDisk. A healthy drive reports \"Healthy\"; anything "
    "else deserves a backup before the next long session. Purely a query "
    "- nothing on the drive is touched.":
        "Consulta a Windows el estado SMART de cada disco físico con "
        "Get-PhysicalDisk. Un disco sano informa \"Healthy\"; cualquier "
        "otro estado merece una copia de seguridad antes de la próxima "
        "sesión larga. Solo una consulta: el disco no se toca.",
    "Refresh SMART": "Actualizar SMART",
    "Querying disks…": "Consultando discos…",
    "No SMART data available - Windows did not return any physical disk "
    "(virtual machines sometimes report none).":
        "No hay datos SMART disponibles: Windows no devolvió ningún "
        "disco físico (las máquinas virtuales a veces no reportan ninguno).",
    "no disks reported": "sin discos reportados",
    "{n} disk(s) · {h} healthy": "{n} disco(s) · {h} sano(s)",

    # ---- Toolbox (v2.0) -------------------------------------------------- #
    "Resync System Clock (Windows Time)":
        "Resincronizar el reloj del sistema (Windows Time)",
    "Quick fixes for common Windows annoyances: restart Explorer "
    "(taskbar/desktop glitches), clear the Windows Update download cache, "
    "flush DNS + reset Winsock, clear shader caches, restart the audio "
    "service, rebuild the icon/thumbnail cache, run a read-only DISM/SFC "
    "health check and open the Network control panel. The actions change "
    "the system, so they are locked in --preview; the health check is "
    "read-only.":
        "Arreglos rápidos para molestias comunes de Windows: reiniciar el "
        "Explorador (fallos de la barra de tareas o el escritorio), "
        "limpiar la caché de descargas de Windows Update, purgar DNS y "
        "reiniciar Winsock, limpiar cachés de shaders, reiniciar el "
        "servicio de audio, reconstruir la caché de iconos y miniaturas, "
        "ejecutar una comprobación DISM/SFC de solo lectura y abrir el "
        "panel de red. Las acciones cambian el sistema, así que están "
        "bloqueadas en --preview; la comprobación es de solo lectura.",

    # ---- v2.0.0 changelog ------------------------------------------------ #
    "MAJOR RELEASE - Games, Health & Benchmark and the v2.0 refresh":
        "VERSIÓN MAYOR: Juegos, Salud y pruebas y la renovación v2.0",
    "Added the Games tab: it scans your Steam, Epic and GOG libraries, "
    "watches running game processes, keeps a session log and applies a "
    "per-game auto-boost the moment a title starts.":
        "Nueva pestaña Juegos: escanea tus bibliotecas de Steam, Epic y "
        "GOG, vigila los procesos de juego en ejecución, lleva un registro "
        "de sesiones y aplica un boost automático por juego en cuanto este "
        "arranca.",
    "Added the Health & Benchmark tab: SMART disk health, a six-point "
    "pre-game readiness checklist and a 30-second benchmark that produces "
    "the CloudPulse Score out of 100.":
        "Nueva pestaña Salud y pruebas: estado SMART de los discos, una "
        "lista de preparación de seis puntos antes de jugar y una prueba "
        "de 30 segundos que produce la puntuación CloudPulse sobre 100.",
    "Added six Boost libraries - Streaming & Recording Headroom and "
    "Texture & Asset Streaming Speed for Max FPS, Display & VSync Latency "
    "Cut and Network Jitter & Packet Priority for Low Latency, Thermal & "
    "Fan Comfort and Focus & Distraction Silence for Chill.":
        "Seis nuevas bibliotecas de boost: Margen para emisión y grabación "
        "y Velocidad de streaming de texturas y assets para Max FPS, "
        "Reducción de latencia de pantalla y VSync y Jitter de red y "
        "prioridad de paquetes para Low Latency, Confort térmico y "
        "ventiladores y Concentración sin distracciones para Chill.",
    "Added Fast TCP Recovery and a Wide Ephemeral Port Pool to the "
    "Network Optimizer; the accelerator now runs nine optimizations end "
    "to end, joined by a DNS flush row.":
        "El optimizador de red ganó la recuperación TCP rápida y un pool "
        "amplio de puertos efímeros; el acelerador ya ejecuta nueve "
        "optimizaciones de principio a fin, con una fila de purga DNS.",
    "Added the Solar Black & Gold and Amber Graphite themes plus four new "
    "accent colours (Vibrant Pink, Crimson Red, Tangerine Orange, Solar "
    "Gold) in a tight 2x4 picker.":
        "Nuevos temas Oro solar sobre negro y Grafito ámbar más cuatro "
        "nuevos colores de acento (rosa vivo, rojo carmesí, naranja "
        "mandarina y oro solar) en un selector compacto 2x4.",
    "The interface was refreshed for v2.0: seven pill tabs, new glyphs for "
    "Boost, Monitor, Toolbox, Games and Health, and a cleaner titlebar.":
        "La interfaz se renovó para v2.0: siete pestañas tipo píldora, "
        "nuevos glifos para Boost, Monitor, Toolbox, Games y Health y una "
        "barra de título más limpia.",
    "Settings gained a Window & Closing section - close (X) can minimize "
    "to the tray and a Comfortable/Compact density switch tightens every "
    "card and control.":
        "Ajustes ganó la sección Ventana y cierre: X puede minimizar a la "
        "bandeja y un interruptor de densidad Cómodo/Compacto aprieta cada "
        "tarjeta y control.",
    "The Network stress test picks its packet count with compact 10 | 20 "
    "| 30 | 50 | 100 pills, the server radar added Nizhny Novgorod and "
    "Minsk alongside Khabarovsk and Samara, and Smart DNS swapped the "
    "retired Level3 resolvers for NextDNS 45.90.28.0.":
        "La prueba de estrés de red elige su número de paquetes con "
        "píldoras compactas 10 | 20 | 30 | 50 | 100, el radar de "
        "servidores añadió Nizhni Nóvgorod y Minsk junto a Jabárovsk y "
        "Samara, y Smart DNS sustituyó los retirados resolutores Level3 "
        "por NextDNS 45.90.28.0.",
    "Toolbox gained an NVIDIA / DirectX crash dumps & telemetry logs "
    "cleanup target and a Resync System Clock (Windows Time) repair "
    "action.":
        "La Caja de herramientas ganó un objetivo de limpieza de "
        "volcados de errores de NVIDIA / DirectX y registros de telemetría "
        "y la acción de reparación Resincronizar el reloj del sistema "
        "(Windows Time).",
    "Toolbox content can no longer run wider than its viewport - rows "
    "shrink or wrap instead of clipping off the right edge.":
        "El contenido de la Caja de herramientas ya no puede ser más ancho "
        "que su viewport: las filas se reducen o se parten en lugar de "
        "cortarse por la derecha.",
    "Opening Settings clears the tab highlight, so no pill stays lit "
    "behind the Settings page, and every hover tooltip was removed in "
    "favour of the click info buttons.":
        "Al abrir Ajustes se limpia el resaltado de la pestaña, así que "
        "ninguna píldora queda encendida detrás de la página de Ajustes, y "
        "se eliminaron todas las descripciones emergentes al pasar el "
        "ratón: solo quedan los botones de información ⓘ.",
    "Removed the Pure White & Black and Crimson Obsidian themes and the "
    "standalone Configuration Backup card from Settings (export/import "
    "moved out of the release).":
        "Se eliminaron los temas Pure White & Black y Crimson Obsidian y "
        "la tarjeta independiente de copia de seguridad de configuración "
        "de Ajustes (exportación/importación fuera de la versión).",
}

# --------------------------------------------------------------------------- #
# Chinese (simplified)
# --------------------------------------------------------------------------- #
ZH: dict[str, str] = {
    # ---- Boost libraries (v2.0) ---------------------------------------- #
    "Streaming & Recording Headroom": "直播与录制余量",
    "Keeps the encoder fed while you play: Xbox Game Bar capture hooks off "
    "(OBS/ShadowPlay do the work instead), MMCSS gives the game the High "
    "scheduling category, the texture streaming buffer is raised for smooth "
    "asset loads and the desktop composition stays light under load.":
        "在你游戏时喂饱编码器：关闭 Xbox Game Bar 捕获钩子（交给 "
        "OBS/ShadowPlay），MMCSS 给游戏 High 调度类别，提高纹理流式缓冲"
        "以平滑加载资源，并让桌面合成在高负载下保持轻量。",
    "Texture & Asset Streaming Speed": "纹理与资源流式加载速度",
    "Feeds the game from disk faster: critical I/O of the active app gets "
    "high priority, the paging file/streaming buffer is tuned for large "
    "textures, SysMain prefetch noise is off and hibernation is disabled so "
    "nothing competes for the drive.":
        "更快地从磁盘供给游戏：前台应用的关键 I/O 获得高优先级，页面文件"
        "与流式缓冲按大纹理调优，关闭 SysMain 预取噪音并禁用休眠，让磁盘"
        "不再被争抢。",
    "Display & VSync Latency Cut": "显示与 VSync 延迟削减",
    "Shortens the road from pixel to panel: the flip queue is kept at one "
    "frame, multi-plane overlays and fullscreen optimizations are off and "
    "hardware GPU scheduling is on, so frames are presented as soon as the "
    "GPU finishes them.":
        "缩短从像素到面板的路径：翻转队列保持一帧，关闭多平面叠加与全屏"
        "优化，开启 GPU 硬件调度，让 GPU 一完成就立刻出帧。",
    "Network Jitter & Packet Priority": "网络抖动与包优先级",
    "Lowers ping and jitter: TCP NoDelay and fast ACKs, network throttling "
    "off, QoS DSCP priority for game traffic and UDP packets marked ahead "
    "of downloads and video streams.":
        "降低 ping 和抖动：TCP NoDelay 与快速 ACK、关闭网络节流、为游戏"
        "流量提供 QoS DSCP 优先级，并把 UDP 包标记在下载与视频流之前。",
    "Thermal & Fan Comfort": "散热与风扇舒适",
    "Stays cool and quiet: caps the CPU clock a little below the maximum "
    "so heat and fan noise drop noticeably, trims idle standby memory "
    "gently and lets the PCIe/USB link sleep between bursts of work.":
        "保持凉爽安静：把 CPU 时钟略低于上限，明显降低发热与风扇噪音，"
        "温和修剪空闲待机内存，并让 PCIe/USB 链路在工作间隙休眠。",
    "Focus & Distraction Silence": "专注与免打扰",
    "A calmer desktop: tips, suggested apps and Start promotions are off, "
    "search indexing and background UWP apps pause, and Windows Update "
    "download bandwidth is throttled so nothing pops up or hogs the line "
    "while you work.":
        "更安静的桌面：关闭提示、推荐应用和“开始”菜单推广，搜索索引与后台 "
        "UWP 应用暂停，并限制 Windows 更新的下载带宽，工作时不会弹出内容"
        "或抢占网络。",

    # ---- older libraries the v2.0 audit found untranslated -------------- #
    "Disable Multi-Plane Overlay (MPO)": "关闭多平面叠加 (MPO)",
    "Turns off MPO so games bypass an extra desktop composition plane - "
    "fewer flicker and frame-pacing issues, especially on multi-monitor "
    "setups.":
        "关闭 MPO，让游戏绕过额外的桌面合成层——减少闪烁与帧节奏问题，"
        "多显示器下尤其明显。",
    "MSI Mode for GPU & USB": "GPU 与 USB 的 MSI 模式",
    "Enables message-signaled interrupts for the GPU and USB controllers - "
    "lower interrupt latency and fewer DPC spikes.":
        "为 GPU 和 USB 控制器启用基于消息信号的中断——中断延迟更低、DPC "
        "尖峰更少。",
    "Gentle PCIe/USB Power Saving": "温和的 PCIe/USB 省电",
    "Sets PCIe ASPM to moderate power savings so the link idles cooler and "
    "quieter while browsing.":
        "把 PCIe ASPM 设为适度省电，让链路在浏览时更凉爽安静地待机。",
    "Kernel & Interrupt Latency Tuning": "内核与中断延迟调优",
    "Keeps interrupts and the kernel timer predictable: MSI interrupts for "
    "the GPU/USB controllers, a stable timer tick and every CPU core "
    "responsive.":
        "保持中断和内核计时器可预测：GPU/USB 控制器的 MSI 中断、稳定的"
        "计时器滴答以及每个 CPU 核心的响应能力。",
    "Quiet Background & Thermal Comfort": "安静后台与热舒适",
    "Quiet while you work: search indexing and telemetry pause in the "
    "background, Windows Update downloads are throttled and the PCIe/USB "
    "link uses gentle power saving.":
        "工作时保持安静：后台搜索索引与遥测暂停，Windows 更新下载被限速，"
        "PCIe/USB 链路使用温和省电。",
    "Selected": "已选择",
    "Rebuild Icon & Thumbnail Cache": "重建图标与缩略图缓存",
    "Rebuild Icon & Thumbnail Cache + Shell Refresh":
        "重建图标与缩略图缓存 + 刷新资源管理器",

    # ---- Network Optimizer (v2.0) --------------------------------------- #
    "Fast TCP Recovery After Loss": "丢包后快速 TCP 恢复",
    "Retransmits a lost packet after 3 tries instead of 5 "
    "(TcpMaxDataRetransmissions=3), so one dropped packet costs well under "
    "a second instead of the full back-off.":
        "丢包后只重传 3 次而不是 5 次（TcpMaxDataRetransmissions=3），"
        "一个丢包的代价远小于一秒，而不是完整退避。",
    "Wide Ephemeral Port Pool + Short TIME-WAIT":
        "宽泛的临时端口池 + 更短的 TIME-WAIT",
    "Opens the full 65534-port user range and cuts TIME-WAIT to 30 s "
    "(MaxUserPort / TcpTimedWaitDelay), so a busy game, launcher and voice "
    "chat never run out of connections.":
        "开放完整的 65534 端口用户范围并把 TIME-WAIT 缩短到 30 秒"
        "（MaxUserPort / TcpTimedWaitDelay），让忙碌的游戏、启动器和语音"
        "聊天永不缺连接。",

    # ---- Settings (v2.0) ------------------------------------------------- #
    "WINDOW & CLOSING": "窗口与关闭",
    "Window and closing": "窗口与关闭",
    "Decides what the X button does - keep CloudPulse running in the "
    "system tray, or close it completely - and how tight the interface "
    "feels. Both apply instantly and are saved to config.local.json.":
        "决定 X 按钮的行为——让 CloudPulse 留在系统托盘或完全关闭——以及"
        "界面的紧凑程度。两者都会立即生效并保存到 config.local.json。",
    "Close button (X) minimizes to tray": "关闭按钮 (X) 最小化到托盘",
    "CloudPulse keeps running quietly in the notification area; use the "
    "tray menu to quit for real.":
        "CloudPulse 会在通知区域安静地继续运行；用托盘菜单才能真正退出。",
    "Interface density": "界面密度",
    "Comfortable keeps generous card padding; Compact tightens buttons, "
    "inputs and page margins so more fits on screen.":
        "“舒适”保留宽裕的卡片间距；“紧凑”收紧按钮、输入框和页面边距，"
        "让屏幕容纳更多内容。",
    "Startup tab, tray icon, the Alt+G hotkey, autostart and the "
    "confirmation prompt before system tweaks. Start with Windows writes "
    "a single HKCU Run entry, so it is locked in --preview.":
        "启动标签、托盘图标、Alt+G 全局热键、开机自启，以及系统调整前的"
        "确认提示。“随 Windows 启动”只写一条 HKCU Run 项，因此在 "
        "--preview 中锁定。",
    "Amber Graphite": "琥珀石墨",
    "Forest Slate": "森林板岩",
    "Solar Black & Gold": "黑底太阳金",
    "Vibrant Pink": "亮粉",
    "Crimson Red": "绯红",
    "Tangerine Orange": "橘橙",
    "Solar Gold": "太阳金",

    # ---- Boost page / profile copy (v2.0) ------------------------------- #
    "Comprehensive FPS/latency profile: seven sections - scheduler, core "
    "parking, I/O priority, MMCSS/timer, Ultimate power + USB/PCIe, "
    "fullscreen/MPO, hardware GPU scheduling, Game DVR, visuals, "
    "telemetry services, indexing/UWP, tips off, RAM/shader cleanup, "
    "hibernation/SysMain off, streaming headroom and the network anti-lag "
    "stack.":
        "全面的 FPS/延迟配置：七个部分——调度器、核心停放、I/O 优先级、"
        "MMCSS/计时器、Ultimate 电源 + USB/PCIe、全屏/MPO、GPU 硬件调度、"
        "Game DVR、视觉效果、遥测服务、索引/UWP、关闭提示、RAM/着色器清理、"
        "关闭休眠与 SysMain、串流余量以及网络抗延迟套件。",
    "Leaves RAM/background apps untouched; focuses on input/USB polling "
    "responsiveness, MMCSS timer precision, unparked cores, a one-frame "
    "flip queue (display latency) and the low-jitter network stack - six "
    "sections, no background service changes.":
        "不触碰内存与后台应用；专注于输入/USB 轮询响应、MMCSS 计时精度、"
        "未停放的核心、单帧翻转队列（显示延迟）与低抖动网络栈——六个部分，"
        "不改动后台服务。",
    "Balanced power plan, calmer visuals, no Game DVR hooks, a gentle "
    "thermal cap and quiet background activity - six sections, minimal "
    "intervention.":
        "均衡电源计划、更安静的画面、无 Game DVR 钩子、温和的温度上限与"
        "安静的后台活动——六个部分，最小干预。",

    # ---- Games tab ------------------------------------------------------ #
    "Games": "游戏",
    "Your Steam / Epic / GOG library, a live session log and per-game "
    "auto-boost. Scanning is read-only.":
        "你的 Steam / Epic / GOG 游戏库、实时会话日志与逐游戏自动加速。"
        "扫描为只读。",
    "INSTALLED GAMES": "已安装的游戏",
    "Installed games": "已安装的游戏",
    "Reads the Steam, Epic and GOG manifests plus any folder you added in "
    "config.local.json, then watches for running game processes. Turn on "
    "auto-boost for a title and CloudPulse applies the gaming network "
    "boost the moment it starts. Locked in --preview.":
        "读取 Steam、Epic 和 GOG 的清单，以及你在 config.local.json 中"
        "添加的文件夹，然后监视正在运行的游戏进程。为某个游戏打开自动加速，"
        "CloudPulse 会在它启动的瞬间应用游戏网络加速。在 --preview 中锁定。",
    "SESSION LOG": "会话日志",
    "Session log": "会话日志",
    "Every detected play session: when it started, how long it lasted and "
    "whether auto-boost applied the gaming network boost. The history is "
    "stored in config.local.json and capped at the newest 40 entries. "
    "Read-only data.":
        "每个检测到的游戏会话：何时开始、持续多久，以及自动加速是否应用了"
        "游戏网络加速。历史保存在 config.local.json 中，最多保留最近 40 条。"
        "只读数据。",
    "Rescan library": "重新扫描游戏库",
    "Scanning libraries…": "正在扫描游戏库…",
    "scanning…": "扫描中…",
    "No games found yet - install Steam / Epic / GOG games, or add a "
    "folder to games.extra_dirs in config.local.json.":
        "尚未找到游戏——安装 Steam / Epic / GOG 游戏，或在 config.local.json"
        " 的 games.extra_dirs 中添加文件夹。",
    "No titles in the Steam / Epic / GOG libraries.":
        "Steam / Epic / GOG 库中没有游戏。",
    "No sessions yet - start a game and it appears here.":
        "还没有会话——启动游戏后它会出现在这里。",
    "played {m} min": "已玩 {m} 分钟",
    "never played": "从未游玩",
    "in session": "进行中",
    "{m} min": "{m} 分钟",
    "{n} title(s) found · {r} running right now.":
        "找到 {n} 款游戏 · 当前运行 {r} 款",
    "Auto-boost is locked in --preview: {name} would get the gaming "
    "network boost now.":
        "自动加速在 --preview 中被锁定：{name} 此刻本应获得游戏网络加速。",
    "Auto-boost saved for {name} - locked in --preview.":
        "已为 {name} 保存自动加速——在 --preview 中锁定。",
    "Boosting {name}…": "正在加速 {name}…",
    "Boost applied with notes - run as administrator for the full stack.":
        "已应用加速并附带说明——以管理员身份运行可获得完整套件。",
    "{n} step(s) done - Restore Defaults puts it back.":
        "已完成 {n} 个步骤——“恢复默认”会把一切还原。",

    # ---- Health & Benchmark tab ----------------------------------------- #
    "Health": "健康",
    "Health & Benchmark": "健康与基准测试",
    "Disk health, a pre-game readiness checklist and a short benchmark "
    "that produces your CloudPulse Score. Read-only.":
        "磁盘健康、游戏前就绪清单，以及生成你的 CloudPulse 分数的简短测试。"
        "只读。",
    "CLOUDPULSE SCORE": "CLOUDPULSE 分数",
    "CloudPulse Score": "CloudPulse 分数",
    "A 30-second benchmark hashes data on every core and measures memory "
    "bandwidth, then combines the result with the readiness checklist "
    "into one 0-100 score. It runs no installers, writes no files and "
    "changes no settings - pure computation.":
        "30 秒基准测试在每个核心上做哈希并测量内存带宽，再把结果与就绪"
        "清单合成为一个 0-100 的分数。它不运行安装程序、不写文件、不修改"
        "设置——纯计算。",
    "Run 30-Second Benchmark": "运行 30 秒基准测试",
    "Idle - press run to measure this PC.":
        "空闲——点击运行以测试这台电脑。",
    "Benchmark running for {s} seconds - keep using the PC normally.":
        "基准测试运行 {s} 秒——请照常使用电脑。",
    "CPU {cpu} ops/s per core · memory {mem} GB/s · readiness {ready}% · "
    "{threads} threads":
        "每核 CPU {cpu} 次/秒 · 内存 {mem} GB/秒 · 就绪度 {ready}% · "
        "{threads} 线程",
    "Done in {s}s - nothing was changed on this PC.":
        "{s} 秒完成——本机未做任何更改。",
    "not run": "未运行",
    "READINESS CHECKLIST": "就绪清单",
    "Readiness": "就绪度",
    "Six quick, non-mutating checks - free RAM, system drive space, "
    "pagefile, the active power plan, the Windows Time service and a "
    "pending reboot. Fix hints tell you where to go; the checklist itself "
    "never changes anything.":
        "六项快速且不改动系统的检查——空闲内存、系统盘空间、页面文件、"
        "当前电源计划、Windows Time 服务和待重启状态。提示告诉你去哪里；"
        "清单本身从不更改任何内容。",
    "Re-check": "重新检查",
    "Checking…": "正在检查…",
    "{p}% ready": "就绪度 {p}%",
    "ready": "就绪",
    "check": "待检查",
    "unknown": "未知",
    "STORAGE HEALTH (SMART)": "磁盘健康 (SMART)",
    "Disk health": "磁盘健康",
    "Asks Windows for every physical disk's SMART health status with "
    "Get-PhysicalDisk. A healthy drive reports \"Healthy\"; anything "
    "else deserves a backup before the next long session. Purely a query "
    "- nothing on the drive is touched.":
        "通过 Get-PhysicalDisk 向 Windows 查询每块物理磁盘的 SMART 健康"
        "状态。健康磁盘报告 \"Healthy\"，其他状态都值得在下次长时间会话"
        "前先备份。仅查询，不触碰磁盘。",
    "Refresh SMART": "刷新 SMART",
    "Querying disks…": "正在查询磁盘…",
    "No SMART data available - Windows did not return any physical disk "
    "(virtual machines sometimes report none).":
        "没有 SMART 数据——Windows 未返回任何物理磁盘（虚拟机有时不报告"
        "任何磁盘）。",
    "no disks reported": "未报告磁盘",
    "{n} disk(s) · {h} healthy": "{n} 块磁盘 · {h} 块健康",

    # ---- Toolbox (v2.0) -------------------------------------------------- #
    "Resync System Clock (Windows Time)":
        "重新同步系统时钟 (Windows Time)",
    "Quick fixes for common Windows annoyances: restart Explorer "
    "(taskbar/desktop glitches), clear the Windows Update download cache, "
    "flush DNS + reset Winsock, clear shader caches, restart the audio "
    "service, rebuild the icon/thumbnail cache, run a read-only DISM/SFC "
    "health check and open the Network control panel. The actions change "
    "the system, so they are locked in --preview; the health check is "
    "read-only.":
        "针对常见 Windows 热点的快速修复：重启资源管理器（任务栏/桌面故障）、"
        "清空 Windows 更新下载缓存、刷新 DNS 并重置 Winsock、清空着色器缓存、"
        "重启音频服务、重建图标/缩略图缓存、运行只读 DISM/SFC 健康检查，"
        "以及打开网络控制面板。这些操作会改变系统，因此在 --preview 中"
        "锁定；健康检查只读。",

    # ---- v2.0.0 changelog ------------------------------------------------ #
    "MAJOR RELEASE - Games, Health & Benchmark and the v2.0 refresh":
        "重大版本——游戏、健康与基准测试以及 v2.0 焕新",
    "Added the Games tab: it scans your Steam, Epic and GOG libraries, "
    "watches running game processes, keeps a session log and applies a "
    "per-game auto-boost the moment a title starts.":
        "新增“游戏”标签页：扫描你的 Steam、Epic 和 GOG 库，监视正在运行的"
        "游戏进程，记录会话日志，并在游戏启动的瞬间应用逐游戏自动加速。",
    "Added the Health & Benchmark tab: SMART disk health, a six-point "
    "pre-game readiness checklist and a 30-second benchmark that produces "
    "the CloudPulse Score out of 100.":
        "新增“健康与基准测试”标签页：SMART 磁盘健康、六项游戏前就绪清单，"
        "以及产出 CloudPulse 百分制分数的 30 秒基准测试。",
    "Added six Boost libraries - Streaming & Recording Headroom and "
    "Texture & Asset Streaming Speed for Max FPS, Display & VSync Latency "
    "Cut and Network Jitter & Packet Priority for Low Latency, Thermal & "
    "Fan Comfort and Focus & Distraction Silence for Chill.":
        "新增六个加速库：面向 Max FPS 的「直播与录制余量」和「纹理与资源"
        "流式加载速度」，面向 Low Latency 的「显示与 VSync 延迟削减」和"
        "「网络抖动与包优先级」，面向 Chill 的「散热与风扇舒适」和「专注与"
        "免打扰」。",
    "Added Fast TCP Recovery and a Wide Ephemeral Port Pool to the "
    "Network Optimizer; the accelerator now runs nine optimizations end "
    "to end, joined by a DNS flush row.":
        "网络优化器新增快速 TCP 恢复与宽泛的临时端口池；加速器现在一次"
        "执行九项优化，并附带一行 DNS 刷新。",
    "Added the Solar Black & Gold and Amber Graphite themes plus four new "
    "accent colours (Vibrant Pink, Crimson Red, Tangerine Orange, Solar "
    "Gold) in a tight 2x4 picker.":
        "新增“黑底太阳金”和“琥珀石墨”主题，以及四款新强调色（亮粉、绯红、"
        "橘橙、太阳金），采用紧凑的 2x4 选色器。",
    "The interface was refreshed for v2.0: seven pill tabs, new glyphs for "
    "Boost, Monitor, Toolbox, Games and Health, and a cleaner titlebar.":
        "界面为 v2.0 焕新：七个胶囊标签、为 Boost、Monitor、Toolbox、Games "
        "和 Health 提供的新图标，以及更干净的标题栏。",
    "Settings gained a Window & Closing section - close (X) can minimize "
    "to the tray and a Comfortable/Compact density switch tightens every "
    "card and control.":
        "设置新增“窗口与关闭”部分：X 键可以最小化到托盘，舒适/紧凑密度开关"
        "会收紧每张卡片和每个控件。",
    "The Network stress test picks its packet count with compact 10 | 20 "
    "| 30 | 50 | 100 pills, the server radar added Nizhny Novgorod and "
    "Minsk alongside Khabarovsk and Samara, and Smart DNS swapped the "
    "retired Level3 resolvers for NextDNS 45.90.28.0.":
        "网络压力测试用紧凑的 10 | 20 | 30 | 50 | 100 胶囊选择包数量，"
        "服务器雷达新增下诺夫哥罗德和明斯克，与哈巴罗夫斯克、萨马拉并列；"
        "Smart DNS 把退役的 Level3 解析器换成 NextDNS 45.90.28.0。",
    "Toolbox gained an NVIDIA / DirectX crash dumps & telemetry logs "
    "cleanup target and a Resync System Clock (Windows Time) repair "
    "action.":
        "工具箱新增“NVIDIA / DirectX 崩溃转储与遥测日志”清理目标，以及"
        "“重新同步系统时钟 (Windows Time)”修复操作。",
    "Toolbox content can no longer run wider than its viewport - rows "
    "shrink or wrap instead of clipping off the right edge.":
        "工具箱内容不再超出其可视区域宽度——行会缩小或换行，而不是被右边缘"
        "裁掉。",
    "Opening Settings clears the tab highlight, so no pill stays lit "
    "behind the Settings page, and every hover tooltip was removed in "
    "favour of the click info buttons.":
        "打开设置会清除标签高亮，设置页背后不会留下常亮的胶囊；所有悬停"
        "提示都已移除，只保留点击式信息按钮 ⓘ。",
    "Removed the Pure White & Black and Crimson Obsidian themes and the "
    "standalone Configuration Backup card from Settings (export/import "
    "moved out of the release).":
        "移除了 Pure White & Black 与 Crimson Obsidian 主题，以及设置中"
        "独立的配置备份卡片（导出/导入不在本版本中）。",
}

# --------------------------------------------------------------------------- #
# v2.0.0 - expanded changelog + new Games / Health strings
#
# The release notes are translated item by item: the English text stored in
# ``ui.pages.updates_page.RELEASE_NOTES`` is the lookup key, exactly like the
# rest of the i18n tables.  Keeping this block separate from the tables above
# makes the (long) changelog easy to review on its own.
# --------------------------------------------------------------------------- #
NOTES_RU: dict[str, str] = {
    # ---- v2.0.0 changelog (expanded) ------------------------------------ #
    "Added 1-click launch with boost: start a scanned game from the Games tab "
    "and the network boost is applied in the same click.":
        "Добавлен запуск игры одним кликом с ускорением: запустите найденную "
        "игру из вкладки «Игры», и сетевой буст применится тем же кликом.",
    "Added Fast TCP Recovery and a Wide Ephemeral Port Pool to the Network "
    "Optimizer.":
        "В оптимизатор сети добавлены быстрое восстановление TCP и "
        "расширенный пул эфемерных портов.",
    "Added Nizhny Novgorod and Minsk to the server radar.":
        "На радар серверов добавлены Нижний Новгород и Минск.",
    "Added Quad9 DNS and NextDNS one-click IP:Port presets to the latency "
    "checker.":
        "В проверку задержки добавлены пресеты IP:Port одним кликом: "
        "Quad9 DNS и NextDNS.",
    "Added a DNS cache flush row to the Network Optimizer card.":
        "В карточку оптимизатора сети добавлена строка сброса кэша DNS.",
    "Added a Resync System Clock (Windows Time) repair action to Toolbox.":
        "В Инструменты добавлено действие восстановления «Синхронизация "
        "системных часов (Windows Time)».",
    "Added a Window & Closing settings card: close (X) to the tray and a "
    "Comfortable / Compact density switch.":
        "Добавлена карточка настроек «Окно и закрытие»: закрытие (X) в трей "
        "и переключатель плотности «Комфорт / Компакт».",
    "Added a pre-game readiness checklist: free RAM, system-drive space, "
    "pagefile, power plan, Windows Time, pending reboot, Game Mode, hardware "
    "GPU scheduling and the GPU driver.":
        "Добавлен чек-лист готовности перед игрой: свободная ОЗУ, место на "
        "системном диске, файл подкачки, схема питания, служба времени "
        "Windows, ожидающая перезагрузка, игровой режим, аппаратное "
        "планирование GPU и драйвер GPU.",
    "Added a session log that records start time, duration and whether each "
    "play session was boosted, capped at the newest 40 entries.":
        "Добавлен журнал сессий: время запуска, длительность и было ли "
        "ускорение в каждой сессии; хранятся 40 последних записей.",
    "Added an NVIDIA / DirectX crash dumps & telemetry logs target to the "
    "Toolbox cache cleaner.":
        "В очистку кэша Инструментов добавлена цель «дампы сбоев NVIDIA / "
        "DirectX и журналы телеметрии».",
    "Added four accent colours - Vibrant Pink, Crimson Red, Tangerine Orange "
    "and Solar Gold - in a tight 2x4 picker.":
        "Добавлены четыре акцентных цвета — ярко-розовый, алый, мандариновый "
        "и солнечное золото — в компактной сетке 2x4.",
    "Added per-game auto-boost profiles: every title keeps its own switch and "
    "receives the gaming network boost the moment it starts.":
        "Добавлены автоускорения для каждой игры: у каждого тайтла свой "
        "переключатель, и при запуске он сразу получает игровой сетевой буст.",
    "Added the 30-second CPU/RAM benchmark that measures hash throughput and "
    "memory bandwidth and turns them into the CloudPulse Score out of 100.":
        "Добавлен 30-секундный тест CPU/ОЗУ: измеряет скорость хеширования и "
        "пропускную способность памяти и превращает их в балл CloudPulse от "
        "0 до 100.",
    "Added the Games tab with automatic scanning of the Steam, Epic and GOG "
    "libraries.":
        "Добавлена вкладка «Игры» с автоматическим сканированием библиотек "
        "Steam, Epic и GOG.",
    "Added the Health & Benchmark tab with S.M.A.R.T. health for every SSD, "
    "NVMe or HDD Windows reports.":
        "Добавлена вкладка «Здоровье и Бенчмарк» с состоянием S.M.A.R.T. "
        "каждого SSD, NVMe и HDD, который видит Windows.",
    "Added the Solar Black & Gold and Amber Graphite themes.":
        "Добавлены темы «Солнечное золото на чёрном» и «Янтарный графит».",
    "Added two Chill libraries: Thermal & Fan Comfort and Focus & "
    "Distraction Silence.":
        "Добавлены две библиотеки Chill: «Тепловой режим и тихие "
        "вентиляторы» и «Концентрация без отвлечений».",
    "Added two Low Latency libraries: Display & VSync Latency Cut and Network "
    "Jitter & Packet Priority.":
        "Добавлены две библиотеки Low Latency: «Сокращение задержки дисплея "
        "и VSync» и «Сетевой джиттер и приоритет пакетов».",
    "Added two Max FPS libraries: Streaming & Recording Headroom and Texture "
    "& Asset Streaming Speed.":
        "Добавлены две библиотеки Max FPS: «Запас для трансляций и записей» "
        "и «Скорость подгрузки текстур и ассетов».",
    "Completed the six-language translation of every new screen, library and "
    "action, including the Rebuild Icon & Thumbnail Cache repair.":
        "Завершён перевод на шесть языков всех новых экранов, библиотек и "
        "действий, включая восстановление «Пересборка кэша иконок и "
        "эскизов».",
    "Each new Boost library ships with a detailed description of the tweaks "
    "it groups.":
        "Каждая новая библиотека буста снабжена подробным описанием "
        "входящих в неё твиков.",
    "Fixed the packet-count pills being squeezed to 40px, which clipped the "
    "50 and 100 labels.":
        "Исправлено сжатие пилюль числа пакетов до 40 px, из-за которого "
        "обрезались подписи 50 и 100.",
    "Fixed the tab highlight staying lit after opening Settings.":
        "Исправлена подсветка вкладки, которая оставалась гореть после "
        "открытия Настроек.",
    "Removed every hover tooltip - only the clickable info buttons remain.":
        "Удалены все всплывающие подсказки при наведении — остались только "
        "кликабельные кнопки информации.",
    "Removed five redundant accents (Blue, Amber, Neon Emerald, Ice Cyan and "
    "Crimson Sunset) - the palette is now a curated 2x4 set.":
        "Удалены пять лишних акцентов (синий, янтарный, неоново-изумрудный, "
        "ледяной циан и багровый закат) — палитра стала выверенным набором "
        "2x4.",
    "Removed the Crimson Obsidian theme.":
        "Удалена тема «Багровый обсидиан».",
    "Removed the Pure White & Black theme.":
        "Удалена тема «Чистый чёрно-белый».",
    "Removed the standalone Configuration Backup card from Settings.":
        "Из Настроек удалена отдельная карточка резервного копирования "
        "конфигурации.",
    "Settings now offers seven start pages, so CloudPulse can open on any "
    "tab.":
        "В Настройках теперь семь стартовых страниц — CloudPulse может "
        "открываться на любой вкладке.",
    "Smart DNS swapped the retired Level3 resolvers for NextDNS.":
        "Smart DNS заменил выведенные из эксплуатации резолверы Level3 на "
        "NextDNS.",
    "Started {name} - applying the network boost…":
        "Запущено: {name} — применяю сетевой буст…",
    "The Cyber Emerald theme was renamed Forest Slate to match its new "
    "palette.":
        "Тема «Кибер-изумруд» переименована в «Лесной сланец» под новую "
        "палитру.",
    "The Games and Health tabs use the same scroll pinning as the other "
    "pages, so no page starts scrolled under the titlebar.":
        "Вкладки «Игры» и «Здоровье» используют то же закрепление прокрутки, "
        "что и остальные страницы, поэтому ни одна не открывается "
        "прокрученной под заголовком.",
    "The Network Optimizer card was reorganised into nine rows, each with "
    "its own toggle.":
        "Карточка оптимизатора сети перестроена в девять строк, у каждой "
        "свой переключатель.",
    "The Network stress test picks its packet count with compact 10 | 20 | "
    "30 | 50 | 100 pills instead of a fixed 20.":
        "Сетевой стресс-тест выбирает число пакетов компактными пилюлями "
        "10 | 20 | 30 | 50 | 100 вместо фиксированных 20.",
    "Theme polish: a deeper root gradient, softer 14px cards and a gradient "
    "accent pill on the active tab.":
        "Полировка тем: более глубокий градиент фона, мягкие карточки с "
        "радиусом 14 px и градиентная акцентная пилюля активной вкладки.",
    # ---- Games / Health (v2.0) ------------------------------------------ #
    "Free RAM": "Свободная ОЗУ",
    "System drive free space": "Свободное место на системном диске",
    "Pagefile present": "Файл подкачки",
    "Power plan": "Схема питания",
    "Windows Time service": "Служба времени Windows",
    "No pending reboot": "Нет ожидающей перезагрузки",
    "Game Mode": "Игровой режим",
    "Hardware GPU scheduling": "Аппаратное планирование GPU",
    "GPU driver": "Драйвер GPU",
    "Locked in --preview: the game was not started.":
        "Заблокировано в --preview: игра не была запущена.",
    "No executable found - rescan the library.":
        "Исполняемый файл не найден — пересканируйте библиотеку.",
    "Could not start the game.": "Не удалось запустить игру.",
}

NOTES_DE: dict[str, str] = {
    # ---- v2.0.0 changelog (expanded) ------------------------------------ #
    "Added 1-click launch with boost: start a scanned game from the Games tab "
    "and the network boost is applied in the same click.":
        "1-Klick-Start mit Boost hinzugefügt: Starte ein erkanntes Spiel im "
        "Spiele-Tab, und der Netzwerk-Boost wird mit demselben Klick "
        "angewendet.",
    "Added Fast TCP Recovery and a Wide Ephemeral Port Pool to the Network "
    "Optimizer.":
        "Schnelle TCP-Erholung und einen großen Pool ephemerer Ports zum "
        "Netzwerk-Optimierer hinzugefügt.",
    "Added Nizhny Novgorod and Minsk to the server radar.":
        "Nischni Nowgorod und Minsk zum Server-Radar hinzugefügt.",
    "Added Quad9 DNS and NextDNS one-click IP:Port presets to the latency "
    "checker.":
        "Quad9-DNS- und NextDNS-Ein-Klick-Presets für IP:Port im "
        "Latenz-Checker hinzugefügt.",
    "Added a DNS cache flush row to the Network Optimizer card.":
        "Eine Zeile zum Leeren des DNS-Cache zur Karte des "
        "Netzwerk-Optimierers hinzugefügt.",
    "Added a Resync System Clock (Windows Time) repair action to Toolbox.":
        "Eine Reparaturaktion „Systemuhr neu synchronisieren "
        "(Windows-Zeit)“ im Werkzeugkasten hinzugefügt.",
    "Added a Window & Closing settings card: close (X) to the tray and a "
    "Comfortable / Compact density switch.":
        "Eine Einstellungskarte „Fenster & Schließen“ hinzugefügt: "
        "Schließen (X) in den Infobereich und ein Dichte-Schalter "
        "„Komfortabel / Kompakt“.",
    "Added a pre-game readiness checklist: free RAM, system-drive space, "
    "pagefile, power plan, Windows Time, pending reboot, Game Mode, hardware "
    "GPU scheduling and the GPU driver.":
        "Eine Vor-dem-Spielen-Checkliste hinzugefügt: freier RAM, "
        "Speicherplatz auf dem Systemlaufwerk, Auslagerungsdatei, "
        "Energieschema, Windows-Zeit, ausstehender Neustart, Spielmodus, "
        "hardwarebeschleunigte GPU-Planung und GPU-Treiber.",
    "Added a session log that records start time, duration and whether each "
    "play session was boosted, capped at the newest 40 entries.":
        "Ein Sitzungsprotokoll hinzugefügt, das Startzeit, Dauer und ob die "
        "Sitzung geboostet wurde festhält - auf die neuesten 40 Einträge "
        "begrenzt.",
    "Added an NVIDIA / DirectX crash dumps & telemetry logs target to the "
    "Toolbox cache cleaner.":
        "Ein Ziel „NVIDIA-/DirectX-Absturzabbilder & Telemetrieprotokolle“ "
        "zum Cache-Reiniger im Werkzeugkasten hinzugefügt.",
    "Added four accent colours - Vibrant Pink, Crimson Red, Tangerine Orange "
    "and Solar Gold - in a tight 2x4 picker.":
        "Vier Akzentfarben hinzugefügt - leuchtendes Pink, Karminrot, "
        "Mandarinenorange und Sonnengold - in einer kompakten 2x4-Auswahl.",
    "Added per-game auto-boost profiles: every title keeps its own switch and "
    "receives the gaming network boost the moment it starts.":
        "Auto-Boost-Profile pro Spiel hinzugefügt: Jeder Titel behält seinen "
        "eigenen Schalter und erhält den Gaming-Netzwerk-Boost, sobald er "
        "startet.",
    "Added the 30-second CPU/RAM benchmark that measures hash throughput and "
    "memory bandwidth and turns them into the CloudPulse Score out of 100.":
        "Den 30-Sekunden-CPU/RAM-Benchmark hinzugefügt, der Hash-Durchsatz "
        "und Speicherbandbreite misst und daraus den CloudPulse-Score von 0 "
        "bis 100 bildet.",
    "Added the Games tab with automatic scanning of the Steam, Epic and GOG "
    "libraries.":
        "Den Spiele-Tab mit automatischem Scannen der Steam-, Epic- und "
        "GOG-Bibliotheken hinzugefügt.",
    "Added the Health & Benchmark tab with S.M.A.R.T. health for every SSD, "
    "NVMe or HDD Windows reports.":
        "Den Tab „Gesundheit & Benchmark“ mit S.M.A.R.T.-Status für jede "
        "SSD, NVMe oder HDD hinzugefügt, die Windows meldet.",
    "Added the Solar Black & Gold and Amber Graphite themes.":
        "Die Themes Solar Black & Gold und Amber Graphite hinzugefügt.",
    "Added two Chill libraries: Thermal & Fan Comfort and Focus & "
    "Distraction Silence.":
        "Zwei Chill-Bibliotheken hinzugefügt: Thermik & Lüfterkomfort und "
        "Fokus & Stille gegen Ablenkung.",
    "Added two Low Latency libraries: Display & VSync Latency Cut and Network "
    "Jitter & Packet Priority.":
        "Zwei Low-Latency-Bibliotheken hinzugefügt: Display- & "
        "VSync-Latenz reduzieren und Netzwerk-Jitter & Paketpriorität.",
    "Added two Max FPS libraries: Streaming & Recording Headroom and Texture "
    "& Asset Streaming Speed.":
        "Zwei Max-FPS-Bibliotheken hinzugefügt: Reserve für Streaming & "
        "Aufnahme und Textur- & Asset-Streaming-Geschwindigkeit.",
    "Completed the six-language translation of every new screen, library and "
    "action, including the Rebuild Icon & Thumbnail Cache repair.":
        "Die Übersetzung aller neuen Bildschirme, Bibliotheken und Aktionen "
        "in sechs Sprachen abgeschlossen, inklusive der Reparatur "
        "„Symbol- & Vorschaubild-Cache neu aufbauen“.",
    "Each new Boost library ships with a detailed description of the tweaks "
    "it groups.":
        "Jede neue Boost-Bibliothek enthält eine ausführliche Beschreibung "
        "der gebündelten Tweaks.",
    "Fixed the packet-count pills being squeezed to 40px, which clipped the "
    "50 and 100 labels.":
        "Die auf 40 px gequetschten Paket-Pillen korrigiert, die die "
        "Beschriftungen 50 und 100 abgeschnitten haben.",
    "Fixed the tab highlight staying lit after opening Settings.":
        "Die Tab-Hervorhebung korrigiert, die nach dem Öffnen der "
        "Einstellungen anblieb.",
    "Removed every hover tooltip - only the clickable info buttons remain.":
        "Alle Hover-Tooltips entfernt - nur die anklickbaren "
        "Info-Schaltflächen bleiben.",
    "Removed five redundant accents (Blue, Amber, Neon Emerald, Ice Cyan and "
    "Crimson Sunset) - the palette is now a curated 2x4 set.":
        "Fünf überflüssige Akzente entfernt (Blau, Amber, Neon-Smaragd, "
        "Eis-Cyan und Karminrot-Untergang) - die Palette ist jetzt ein "
        "kuratiertes 2x4-Set.",
    "Removed the Crimson Obsidian theme.":
        "Das Theme Crimson Obsidian entfernt.",
    "Removed the Pure White & Black theme.":
        "Das Theme Pure White & Black entfernt.",
    "Removed the standalone Configuration Backup card from Settings.":
        "Die eigenständige Karte „Konfigurations-Backup“ aus den "
        "Einstellungen entfernt.",
    "Settings now offers seven start pages, so CloudPulse can open on any "
    "tab.":
        "Die Einstellungen bieten jetzt sieben Startseiten, sodass CloudPulse "
        "auf jedem Tab öffnen kann.",
    "Smart DNS swapped the retired Level3 resolvers for NextDNS.":
        "Smart DNS hat die ausgemusterten Level3-Resolver durch NextDNS "
        "ersetzt.",
    "Started {name} - applying the network boost…":
        "Gestartet: {name} - Netzwerk-Boost wird angewendet…",
    "The Cyber Emerald theme was renamed Forest Slate to match its new "
    "palette.":
        "Das Theme Cyber Emerald wurde in Forest Slate umbenannt, passend "
        "zur neuen Palette.",
    "The Games and Health tabs use the same scroll pinning as the other "
    "pages, so no page starts scrolled under the titlebar.":
        "Die Tabs Spiele und Gesundheit nutzen dieselbe Scroll-Fixierung wie "
        "die anderen Seiten, sodass keine Seite unter der Titelleiste "
        "gescrollt startet.",
    "The Network Optimizer card was reorganised into nine rows, each with "
    "its own toggle.":
        "Die Karte des Netzwerk-Optimierers wurde in neun Zeilen mit je einem "
        "eigenen Schalter umorganisiert.",
    "The Network stress test picks its packet count with compact 10 | 20 | "
    "30 | 50 | 100 pills instead of a fixed 20.":
        "Der Netzwerk-Stresstest wählt die Paketanzahl mit kompakten "
        "10 | 20 | 30 | 50 | 100 Pillen statt fest 20.",
    "Theme polish: a deeper root gradient, softer 14px cards and a gradient "
    "accent pill on the active tab.":
        "Theme-Feinschliff: ein tieferer Wurzelverlauf, weichere 14-px-Karten "
        "und eine Verlaufs-Akzentpille auf dem aktiven Tab.",
    # ---- Games / Health (v2.0) ------------------------------------------ #
    "Free RAM": "Freier RAM",
    "System drive free space": "Freier Platz auf dem Systemlaufwerk",
    "Pagefile present": "Auslagerungsdatei vorhanden",
    "Power plan": "Energieschema",
    "Windows Time service": "Windows-Zeitdienst",
    "No pending reboot": "Kein ausstehender Neustart",
    "Game Mode": "Spielmodus",
    "Hardware GPU scheduling": "Hardware-GPU-Planung",
    "GPU driver": "GPU-Treiber",
    "Locked in --preview: the game was not started.":
        "In --preview gesperrt: Das Spiel wurde nicht gestartet.",
    "No executable found - rescan the library.":
        "Keine ausführbare Datei gefunden - Bibliothek neu scannen.",
    "Could not start the game.": "Das Spiel konnte nicht gestartet werden.",
}

NOTES_FR: dict[str, str] = {
    # ---- v2.0.0 changelog (expanded) ------------------------------------ #
    "Added 1-click launch with boost: start a scanned game from the Games tab "
    "and the network boost is applied in the same click.":
        "Ajout du lancement en 1 clic avec boost : démarrez un jeu détecté "
        "depuis l'onglet Jeux et le boost réseau est appliqué dans le même "
        "clic.",
    "Added Fast TCP Recovery and a Wide Ephemeral Port Pool to the Network "
    "Optimizer.":
        "Ajout de la récupération TCP rapide et d'un large pool de ports "
        "éphémères à l'optimiseur réseau.",
    "Added Nizhny Novgorod and Minsk to the server radar.":
        "Ajout de Nijni Novgorod et Minsk au radar de serveurs.",
    "Added Quad9 DNS and NextDNS one-click IP:Port presets to the latency "
    "checker.":
        "Ajout des préréglages IP:Port en 1 clic Quad9 DNS et NextDNS au "
        "testeur de latence.",
    "Added a DNS cache flush row to the Network Optimizer card.":
        "Ajout d'une ligne de vidage du cache DNS à la carte de "
        "l'optimiseur réseau.",
    "Added a Resync System Clock (Windows Time) repair action to Toolbox.":
        "Ajout d'une action de réparation « Resynchroniser l'horloge système "
        "(heure Windows) » dans la Boîte à outils.",
    "Added a Window & Closing settings card: close (X) to the tray and a "
    "Comfortable / Compact density switch.":
        "Ajout d'une carte de réglages « Fenêtre et fermeture » : fermer (X) "
        "vers la zone de notification et un commutateur de densité "
        "« Confortable / Compact ».",
    "Added a pre-game readiness checklist: free RAM, system-drive space, "
    "pagefile, power plan, Windows Time, pending reboot, Game Mode, hardware "
    "GPU scheduling and the GPU driver.":
        "Ajout d'une liste de préparation avant le jeu : RAM libre, espace "
        "du disque système, fichier d'échange, profil d'alimentation, heure "
        "Windows, redémarrage en attente, Mode Jeu, planification GPU "
        "matérielle et pilote GPU.",
    "Added a session log that records start time, duration and whether each "
    "play session was boosted, capped at the newest 40 entries.":
        "Ajout d'un journal de sessions : heure de début, durée et boost "
        "appliqué ou non, limité aux 40 dernières entrées.",
    "Added an NVIDIA / DirectX crash dumps & telemetry logs target to the "
    "Toolbox cache cleaner.":
        "Ajout d'une cible « vidages de plantage NVIDIA / DirectX et journaux "
        "de télémétrie » au nettoyeur de cache de la Boîte à outils.",
    "Added four accent colours - Vibrant Pink, Crimson Red, Tangerine Orange "
    "and Solar Gold - in a tight 2x4 picker.":
        "Ajout de quatre couleurs d'accent - rose vif, rouge carmin, orange "
        "mandarine et or solaire - dans un sélecteur 2x4 compact.",
    "Added per-game auto-boost profiles: every title keeps its own switch and "
    "receives the gaming network boost the moment it starts.":
        "Ajout de profils d'auto-boost par jeu : chaque titre garde son "
        "propre interrupteur et reçoit le boost réseau gaming dès son "
        "démarrage.",
    "Added the 30-second CPU/RAM benchmark that measures hash throughput and "
    "memory bandwidth and turns them into the CloudPulse Score out of 100.":
        "Ajout du benchmark CPU/RAM de 30 secondes qui mesure le débit de "
        "hachage et la bande passante mémoire pour produire le Score "
        "CloudPulse sur 100.",
    "Added the Games tab with automatic scanning of the Steam, Epic and GOG "
    "libraries.":
        "Ajout de l'onglet Jeux avec analyse automatique des bibliothèques "
        "Steam, Epic et GOG.",
    "Added the Health & Benchmark tab with S.M.A.R.T. health for every SSD, "
    "NVMe or HDD Windows reports.":
        "Ajout de l'onglet Santé et Benchmark avec l'état S.M.A.R.T. de "
        "chaque SSD, NVMe ou HDD signalé par Windows.",
    "Added the Solar Black & Gold and Amber Graphite themes.":
        "Ajout des thèmes Solar Black & Gold et Amber Graphite.",
    "Added two Chill libraries: Thermal & Fan Comfort and Focus & "
    "Distraction Silence.":
        "Ajout de deux bibliothèques Chill : Confort thermique et "
        "ventilation, et Concentration sans distraction.",
    "Added two Low Latency libraries: Display & VSync Latency Cut and Network "
    "Jitter & Packet Priority.":
        "Ajout de deux bibliothèques Low Latency : Réduction de la latence "
        "écran et VSync, et Gigue réseau et priorité des paquets.",
    "Added two Max FPS libraries: Streaming & Recording Headroom and Texture "
    "& Asset Streaming Speed.":
        "Ajout de deux bibliothèques Max FPS : Marge pour streaming et "
        "enregistrement, et Vitesse de streaming des textures et assets.",
    "Completed the six-language translation of every new screen, library and "
    "action, including the Rebuild Icon & Thumbnail Cache repair.":
        "Traduction en six langues terminée pour tous les nouveaux écrans, "
        "bibliothèques et actions, y compris la réparation « Reconstruire le "
        "cache d'icônes et de miniatures ».",
    "Each new Boost library ships with a detailed description of the tweaks "
    "it groups.":
        "Chaque nouvelle bibliothèque Boost est livrée avec une description "
        "détaillée des tweaks qu'elle regroupe.",
    "Fixed the packet-count pills being squeezed to 40px, which clipped the "
    "50 and 100 labels.":
        "Correction des pastilles de nombre de paquets écrasées à 40 px, qui "
        "rograient les libellés 50 et 100.",
    "Fixed the tab highlight staying lit after opening Settings.":
        "Correction de la surbrillance d'onglet qui restait allumée après "
        "l'ouverture des Réglages.",
    "Removed every hover tooltip - only the clickable info buttons remain.":
        "Suppression de toutes les infobulles au survol - seuls les boutons "
        "d'info cliquables restent.",
    "Removed five redundant accents (Blue, Amber, Neon Emerald, Ice Cyan and "
    "Crimson Sunset) - the palette is now a curated 2x4 set.":
        "Suppression de cinq accents redondants (bleu, ambre, émeraude néon, "
        "cyan glacé et coucher de soleil carmin) - la palette est désormais "
        "un ensemble 2x4 sélectionné.",
    "Removed the Crimson Obsidian theme.":
        "Suppression du thème Crimson Obsidian.",
    "Removed the Pure White & Black theme.":
        "Suppression du thème Pure White & Black.",
    "Removed the standalone Configuration Backup card from Settings.":
        "Suppression de la carte autonome de sauvegarde de la configuration "
        "dans les Réglages.",
    "Settings now offers seven start pages, so CloudPulse can open on any "
    "tab.":
        "Les Réglages proposent désormais sept pages de démarrage : "
        "CloudPulse peut s'ouvrir sur n'importe quel onglet.",
    "Smart DNS swapped the retired Level3 resolvers for NextDNS.":
        "Smart DNS a remplacé les résolveurs Level3 retirés par NextDNS.",
    "Started {name} - applying the network boost…":
        "Lancé : {name} - application du boost réseau…",
    "The Cyber Emerald theme was renamed Forest Slate to match its new "
    "palette.":
        "Le thème Cyber Emerald est renommé Forest Slate pour correspondre à "
        "sa nouvelle palette.",
    "The Games and Health tabs use the same scroll pinning as the other "
    "pages, so no page starts scrolled under the titlebar.":
        "Les onglets Jeux et Santé utilisent le même ancrage de défilement "
        "que les autres pages : aucune page ne s'ouvre défilée sous la barre "
        "de titre.",
    "The Network Optimizer card was reorganised into nine rows, each with "
    "its own toggle.":
        "La carte de l'optimiseur réseau est réorganisée en neuf lignes, "
        "chacune avec son propre interrupteur.",
    "The Network stress test picks its packet count with compact 10 | 20 | "
    "30 | 50 | 100 pills instead of a fixed 20.":
        "Le test de stress réseau choisit le nombre de paquets avec des "
        "pastilles compactes 10 | 20 | 30 | 50 | 100 au lieu d'un 20 fixe.",
    "Theme polish: a deeper root gradient, softer 14px cards and a gradient "
    "accent pill on the active tab.":
        "Peaufinage des thèmes : un dégradé de fond plus profond, des cartes "
        "adoucies à 14 px et une pastille d'accent dégradée sur l'onglet "
        "actif.",
    # ---- Games / Health (v2.0) ------------------------------------------ #
    "Free RAM": "RAM libre",
    "System drive free space": "Espace libre du disque système",
    "Pagefile present": "Fichier d'échange présent",
    "Power plan": "Profil d'alimentation",
    "Windows Time service": "Service d'heure Windows",
    "No pending reboot": "Aucun redémarrage en attente",
    "Game Mode": "Mode Jeu",
    "Hardware GPU scheduling": "Planification GPU matérielle",
    "GPU driver": "Pilote GPU",
    "Locked in --preview: the game was not started.":
        "Verrouillé en --preview : le jeu n'a pas été lancé.",
    "No executable found - rescan the library.":
        "Aucun exécutable trouvé - relancez l'analyse.",
    "Could not start the game.": "Impossible de démarrer le jeu.",
}

NOTES_ES: dict[str, str] = {
    # ---- v2.0.0 changelog (expanded) ------------------------------------ #
    "Added 1-click launch with boost: start a scanned game from the Games tab "
    "and the network boost is applied in the same click.":
        "Añadido el lanzamiento en 1 clic con boost: inicia un juego "
        "detectado desde la pestaña Juegos y el boost de red se aplica en "
        "el mismo clic.",
    "Added Fast TCP Recovery and a Wide Ephemeral Port Pool to the Network "
    "Optimizer.":
        "Añadidos la recuperación TCP rápida y un amplio grupo de puertos "
        "efímeros al optimizador de red.",
    "Added Nizhny Novgorod and Minsk to the server radar.":
        "Añadidos Nizhni Nóvgorod y Minsk al radar de servidores.",
    "Added Quad9 DNS and NextDNS one-click IP:Port presets to the latency "
    "checker.":
        "Añadidos preajustes IP:Puerto de 1 clic Quad9 DNS y NextDNS al "
        "comprobador de latencia.",
    "Added a DNS cache flush row to the Network Optimizer card.":
        "Añadida una fila de vaciado de caché DNS a la tarjeta del "
        "optimizador de red.",
    "Added a Resync System Clock (Windows Time) repair action to Toolbox.":
        "Añadida una acción de reparación «Resincronizar el reloj del "
        "sistema (hora de Windows)» a la Caja de herramientas.",
    "Added a Window & Closing settings card: close (X) to the tray and a "
    "Comfortable / Compact density switch.":
        "Añadida una tarjeta de ajustes «Ventana y cierre»: cerrar (X) a la "
        "bandeja y un conmutador de densidad «Cómodo / Compacto».",
    "Added a pre-game readiness checklist: free RAM, system-drive space, "
    "pagefile, power plan, Windows Time, pending reboot, Game Mode, hardware "
    "GPU scheduling and the GPU driver.":
        "Añadida una lista de preparación previa al juego: RAM libre, "
        "espacio del disco del sistema, archivo de paginación, plan de "
        "energía, hora de Windows, reinicio pendiente, Modo de juego, "
        "programación de GPU por hardware y controlador de GPU.",
    "Added a session log that records start time, duration and whether each "
    "play session was boosted, capped at the newest 40 entries.":
        "Añadido un registro de sesiones que guarda hora de inicio, duración "
        "y si hubo boost, limitado a las 40 entradas más recientes.",
    "Added an NVIDIA / DirectX crash dumps & telemetry logs target to the "
    "Toolbox cache cleaner.":
        "Añadido un objetivo «volcados de fallos de NVIDIA / DirectX y "
        "registros de telemetría» al limpiador de caché de la Caja de "
        "herramientas.",
    "Added four accent colours - Vibrant Pink, Crimson Red, Tangerine Orange "
    "and Solar Gold - in a tight 2x4 picker.":
        "Añadidos cuatro colores de acento - rosa vibrante, rojo carmesí, "
        "naranja mandarina y oro solar - en un selector 2x4 compacto.",
    "Added per-game auto-boost profiles: every title keeps its own switch and "
    "receives the gaming network boost the moment it starts.":
        "Añadidos perfiles de auto-boost por juego: cada título conserva su "
        "propio interruptor y recibe el boost de red gaming en cuanto "
        "arranca.",
    "Added the 30-second CPU/RAM benchmark that measures hash throughput and "
    "memory bandwidth and turns them into the CloudPulse Score out of 100.":
        "Añadido el benchmark de CPU/RAM de 30 segundos que mide el "
        "rendimiento de hash y el ancho de banda de memoria y los convierte "
        "en la Puntuación CloudPulse sobre 100.",
    "Added the Games tab with automatic scanning of the Steam, Epic and GOG "
    "libraries.":
        "Añadida la pestaña Juegos con escaneo automático de las bibliotecas "
        "Steam, Epic y GOG.",
    "Added the Health & Benchmark tab with S.M.A.R.T. health for every SSD, "
    "NVMe or HDD Windows reports.":
        "Añadida la pestaña Salud y Benchmark con el estado S.M.A.R.T. de "
        "cada SSD, NVMe o HDD que Windows informe.",
    "Added the Solar Black & Gold and Amber Graphite themes.":
        "Añadidos los temas Solar Black & Gold y Amber Graphite.",
    "Added two Chill libraries: Thermal & Fan Comfort and Focus & "
    "Distraction Silence.":
        "Añadidas dos bibliotecas Chill: Confort térmico y de ventiladores, "
        "y Concentración sin distracciones.",
    "Added two Low Latency libraries: Display & VSync Latency Cut and Network "
    "Jitter & Packet Priority.":
        "Añadidas dos bibliotecas Low Latency: Reducción de latencia de "
        "pantalla y VSync, y Jitter de red y prioridad de paquetes.",
    "Added two Max FPS libraries: Streaming & Recording Headroom and Texture "
    "& Asset Streaming Speed.":
        "Añadidas dos bibliotecas Max FPS: Margen para streaming y grabación, "
        "y Velocidad de streaming de texturas y recursos.",
    "Completed the six-language translation of every new screen, library and "
    "action, including the Rebuild Icon & Thumbnail Cache repair.":
        "Completada la traducción a seis idiomas de cada nueva pantalla, "
        "biblioteca y acción, incluida la reparación «Reconstruir caché de "
        "iconos y miniaturas».",
    "Each new Boost library ships with a detailed description of the tweaks "
    "it groups.":
        "Cada nueva biblioteca Boost incluye una descripción detallada de "
        "los tweaks que agrupa.",
    "Fixed the packet-count pills being squeezed to 40px, which clipped the "
    "50 and 100 labels.":
        "Corregidas las píldoras de número de paquetes aplastadas a 40 px, "
        "que recortaban las etiquetas 50 y 100.",
    "Fixed the tab highlight staying lit after opening Settings.":
        "Corregido el resaltado de pestaña que seguía encendido tras abrir "
        "Ajustes.",
    "Removed every hover tooltip - only the clickable info buttons remain.":
        "Eliminados todos los tooltips al pasar el ratón - solo quedan los "
        "botones de información clicables.",
    "Removed five redundant accents (Blue, Amber, Neon Emerald, Ice Cyan and "
    "Crimson Sunset) - the palette is now a curated 2x4 set.":
        "Eliminados cinco acentos redundantes (azul, ámbar, esmeralda neón, "
        "cian gélido y atardecer carmesí) - la paleta es ahora un conjunto "
        "2x4 seleccionado.",
    "Removed the Crimson Obsidian theme.":
        "Eliminado el tema Crimson Obsidian.",
    "Removed the Pure White & Black theme.":
        "Eliminado el tema Pure White & Black.",
    "Removed the standalone Configuration Backup card from Settings.":
        "Eliminada la tarjeta independiente de copia de seguridad de la "
        "configuración de Ajustes.",
    "Settings now offers seven start pages, so CloudPulse can open on any "
    "tab.":
        "Ajustes ofrece ahora siete páginas de inicio, así que CloudPulse "
        "puede abrirse en cualquier pestaña.",
    "Smart DNS swapped the retired Level3 resolvers for NextDNS.":
        "Smart DNS sustituyó los resolutores Level3 retirados por NextDNS.",
    "Started {name} - applying the network boost…":
        "Iniciado: {name} - aplicando el boost de red…",
    "The Cyber Emerald theme was renamed Forest Slate to match its new "
    "palette.":
        "El tema Cyber Emerald pasa a llamarse Forest Slate para coincidir "
        "con su nueva paleta.",
    "The Games and Health tabs use the same scroll pinning as the other "
    "pages, so no page starts scrolled under the titlebar.":
        "Las pestañas Juegos y Salud usan el mismo anclaje de desplazamiento "
        "que las demás páginas: ninguna empieza desplazada bajo la barra de "
        "título.",
    "The Network Optimizer card was reorganised into nine rows, each with "
    "its own toggle.":
        "La tarjeta del optimizador de red se reorganizó en nueve filas, "
        "cada una con su propio interruptor.",
    "The Network stress test picks its packet count with compact 10 | 20 | "
    "30 | 50 | 100 pills instead of a fixed 20.":
        "La prueba de estrés de red elige el número de paquetes con píldoras "
        "compactas 10 | 20 | 30 | 50 | 100 en lugar de un 20 fijo.",
    "Theme polish: a deeper root gradient, softer 14px cards and a gradient "
    "accent pill on the active tab.":
        "Pulido de temas: un degradado de fondo más profundo, tarjetas más "
        "suaves de 14 px y una píldora de acento degradada en la pestaña "
        "activa.",
    # ---- Games / Health (v2.0) ------------------------------------------ #
    "Free RAM": "RAM libre",
    "System drive free space": "Espacio libre del disco del sistema",
    "Pagefile present": "Archivo de paginación",
    "Power plan": "Plan de energía",
    "Windows Time service": "Servicio de hora de Windows",
    "No pending reboot": "Sin reinicio pendiente",
    "Game Mode": "Modo de juego",
    "Hardware GPU scheduling": "Programación de GPU por hardware",
    "GPU driver": "Controlador de GPU",
    "Locked in --preview: the game was not started.":
        "Bloqueado en --preview: el juego no se inició.",
    "No executable found - rescan the library.":
        "No se encontró ejecutable - vuelve a escanear.",
    "Could not start the game.": "No se pudo iniciar el juego.",
}

NOTES_ZH: dict[str, str] = {
    # ---- v2.0.0 changelog (expanded) ------------------------------------ #
    "Added 1-click launch with boost: start a scanned game from the Games tab "
    "and the network boost is applied in the same click.":
        "新增一键启动并加速：在「游戏」标签页启动已扫描的游戏，同一次点击"
        "即应用网络加速。",
    "Added Fast TCP Recovery and a Wide Ephemeral Port Pool to the Network "
    "Optimizer.":
        "网络优化器新增快速 TCP 恢复和宽泛的临时端口池。",
    "Added Nizhny Novgorod and Minsk to the server radar.":
        "服务器雷达新增下诺夫哥罗德和明斯克。",
    "Added Quad9 DNS and NextDNS one-click IP:Port presets to the latency "
    "checker.":
        "延迟检测器新增 Quad9 DNS 和 NextDNS 一键 IP:端口 预设。",
    "Added a DNS cache flush row to the Network Optimizer card.":
        "网络优化器卡片新增 DNS 缓存刷新行。",
    "Added a Resync System Clock (Windows Time) repair action to Toolbox.":
        "工具箱新增「重新同步系统时钟（Windows 时间）」修复操作。",
    "Added a Window & Closing settings card: close (X) to the tray and a "
    "Comfortable / Compact density switch.":
        "新增「窗口与关闭」设置卡片：关闭 (X) 最小化到托盘，以及"
        "「舒适 / 紧凑」密度切换。",
    "Added a pre-game readiness checklist: free RAM, system-drive space, "
    "pagefile, power plan, Windows Time, pending reboot, Game Mode, hardware "
    "GPU scheduling and the GPU driver.":
        "新增游戏前准备清单：可用内存、系统盘空间、页面文件、电源计划、"
        "Windows 时间、待重启、游戏模式、硬件 GPU 调度和 GPU 驱动。",
    "Added a session log that records start time, duration and whether each "
    "play session was boosted, capped at the newest 40 entries.":
        "新增会话日志，记录开始时间、时长以及是否加速，仅保留最新 40 条。",
    "Added an NVIDIA / DirectX crash dumps & telemetry logs target to the "
    "Toolbox cache cleaner.":
        "工具箱缓存清理新增「NVIDIA / DirectX 崩溃转储与遥测日志」目标。",
    "Added four accent colours - Vibrant Pink, Crimson Red, Tangerine Orange "
    "and Solar Gold - in a tight 2x4 picker.":
        "新增四种强调色：活力粉、绯红、橘橙和太阳金，采用紧凑的 2x4 "
        "选择器。",
    "Added per-game auto-boost profiles: every title keeps its own switch and "
    "receives the gaming network boost the moment it starts.":
        "新增逐游戏自动加速配置：每个游戏保留自己的开关，启动瞬间即获得"
        "游戏网络加速。",
    "Added the 30-second CPU/RAM benchmark that measures hash throughput and "
    "memory bandwidth and turns them into the CloudPulse Score out of 100.":
        "新增 30 秒 CPU/内存 基准测试：测量哈希吞吐和内存带宽，换算为"
        "满分 100 的 CloudPulse 分数。",
    "Added the Games tab with automatic scanning of the Steam, Epic and GOG "
    "libraries.":
        "新增「游戏」标签页，自动扫描 Steam、Epic 和 GOG 库。",
    "Added the Health & Benchmark tab with S.M.A.R.T. health for every SSD, "
    "NVMe or HDD Windows reports.":
        "新增「健康与基准」标签页，显示 Windows 报告的每块 SSD、NVMe 或 "
        "HDD 的 S.M.A.R.T. 健康状态。",
    "Added the Solar Black & Gold and Amber Graphite themes.":
        "新增 Solar Black & Gold 和 Amber Graphite 主题。",
    "Added two Chill libraries: Thermal & Fan Comfort and Focus & "
    "Distraction Silence.":
        "新增两个 Chill 优化库：散热与风扇舒适、专注与免打扰。",
    "Added two Low Latency libraries: Display & VSync Latency Cut and Network "
    "Jitter & Packet Priority.":
        "新增两个 Low Latency 优化库：显示与 VSync 延迟削减、网络抖动与"
        "数据包优先级。",
    "Added two Max FPS libraries: Streaming & Recording Headroom and Texture "
    "& Asset Streaming Speed.":
        "新增两个 Max FPS 优化库：串流与录制余量、纹理与资源流式加载"
        "速度。",
    "Completed the six-language translation of every new screen, library and "
    "action, including the Rebuild Icon & Thumbnail Cache repair.":
        "完成所有新界面、优化库和操作的六语翻译，包括「重建图标与缩略图"
        "缓存」修复。",
    "Each new Boost library ships with a detailed description of the tweaks "
    "it groups.":
        "每个新 Boost 优化库都附有其所含调整项的详细说明。",
    "Fixed the packet-count pills being squeezed to 40px, which clipped the "
    "50 and 100 labels.":
        "修复数据包数量按钮被压缩到 40px、导致 50 和 100 标签被裁切的"
        "问题。",
    "Fixed the tab highlight staying lit after opening Settings.":
        "修复打开设置后标签页高亮仍然亮着的问题。",
    "Removed every hover tooltip - only the clickable info buttons remain.":
        "移除所有悬停提示 - 仅保留可点击的信息按钮。",
    "Removed five redundant accents (Blue, Amber, Neon Emerald, Ice Cyan and "
    "Crimson Sunset) - the palette is now a curated 2x4 set.":
        "移除五个多余的强调色（蓝色、琥珀色、霓虹翠绿、冰青色和绯红日落）"
        " - 调色板现为精选的 2x4 组合。",
    "Removed the Crimson Obsidian theme.":
        "移除 Crimson Obsidian 主题。",
    "Removed the Pure White & Black theme.":
        "移除 Pure White & Black 主题。",
    "Removed the standalone Configuration Backup card from Settings.":
        "从设置中移除独立的配置备份卡片。",
    "Settings now offers seven start pages, so CloudPulse can open on any "
    "tab.":
        "设置现在提供七个起始页面，CloudPulse 可从任意标签页打开。",
    "Smart DNS swapped the retired Level3 resolvers for NextDNS.":
        "Smart DNS 用 NextDNS 替换了已停用的 Level3 解析器。",
    "Started {name} - applying the network boost…":
        "已启动：{name} - 正在应用网络加速…",
    "The Cyber Emerald theme was renamed Forest Slate to match its new "
    "palette.":
        "Cyber Emerald 主题更名为 Forest Slate，以匹配新配色。",
    "The Games and Health tabs use the same scroll pinning as the other "
    "pages, so no page starts scrolled under the titlebar.":
        "「游戏」和「健康」标签页与其它页面使用相同的滚动固定，页面不会"
        "在标题栏下呈滚动状态打开。",
    "The Network Optimizer card was reorganised into nine rows, each with "
    "its own toggle.":
        "网络优化器卡片重组为九行，每行都有独立开关。",
    "The Network stress test picks its packet count with compact 10 | 20 | "
    "30 | 50 | 100 pills instead of a fixed 20.":
        "网络压力测试用紧凑的 10 | 20 | 30 | 50 | 100 按钮选择数据包数，"
        "而不再固定为 20。",
    "Theme polish: a deeper root gradient, softer 14px cards and a gradient "
    "accent pill on the active tab.":
        "主题打磨：更深的背景渐变、更柔和的 14px 卡片，以及活动标签页上"
        "的渐变强调胶囊。",
    # ---- Games / Health (v2.0) ------------------------------------------ #
    "Free RAM": "可用内存",
    "System drive free space": "系统盘可用空间",
    "Pagefile present": "页面文件",
    "Power plan": "电源计划",
    "Windows Time service": "Windows 时间服务",
    "No pending reboot": "无待重启",
    "Game Mode": "游戏模式",
    "Hardware GPU scheduling": "硬件 GPU 调度",
    "GPU driver": "GPU 驱动",
    "Locked in --preview: the game was not started.":
        "在 --preview 中已锁定：游戏未启动。",
    "No executable found - rescan the library.":
        "未找到可执行文件 - 请重新扫描库。",
    "Could not start the game.": "无法启动游戏。",
}

_NOTES: dict[str, dict[str, str]] = {
    "ru": NOTES_RU,
    "de": NOTES_DE,
    "fr": NOTES_FR,
    "es": NOTES_ES,
    "zh": NOTES_ZH,
}

V2: dict[str, dict[str, str]] = {
    "ru": RU,
    "de": DE,
    "fr": FR,
    "es": ES,
    "zh": ZH,
}

for _code, _table in _NOTES.items():
    V2[_code].update(_table)
del _code, _table
