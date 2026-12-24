# Как пересобрать A-122

Готовые файлы Blender, ZBrush и FBX можно скачать в [выпуске 1.0.0](https://github.com/GamoffVad/yandex-rover-a122/releases/tag/v1.0.0). Для работы с ними исходники не требуются.

## Сцена Blender из исходной геометрии

Подготовка проверена на Python 3.12 и Blender 4.5.18 LTS. В командах ниже текущая папка — корень репозитория, а `blender` доступен через PATH. Если команда завершилась ошибкой, устраните её перед следующим шагом. Графический интерфейс и открытые проекты можно оставить как есть.

```
python source/prepare.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python build/engine/assemble.py -- check
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python build/engine/assemble.py
```

Подготовка использует стандартную библиотеку Python 3.11 или новее. Она сверяет SHA-256 по `source/inputs.json`, разворачивает геометрию в `build/engine` и копирует туда карты, освещение и скрипты. Подключение к сети не требуется. Повторный запуск подготовки останавливается, если рабочая папка уже существует.

Вторая команда создаёт все сцены в памяти, проверяет габариты, UV, число четырёхугольников, драйверы и угол открывания на кадре 167. Признак успешной проверки — `CHECK OK`. Третья команда сохраняет `build/Rover-A122-PBR.blend`. Существующий файл не перезаписывается. Проверить его после сохранения можно так.

```
blender -b --factory-startup --disable-autoexec build/Rover-A122-PBR.blend --python-exit-code 1 --python build/engine/verify122.py
```

### Экспорт FBX

```
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python build/engine/assemble.py -- fbx
```

Команда создаёт в папке `build` статичные `A122-High.fbx`, `A122-Low.fbx` и анимированный `A122-Low-Motion.fbx`. Ключи `high` и `low` ограничивают экспорт одной детализацией. Настройки осей экспортёра Blender — Y вверх, −Z вперёд. За вращение отвечают именованные узлы иерархии. Вариант Motion содержит покадровые трансформации за 240 кадров при 24 кадрах/с. Контроллеры Blender работают в исходной сцене.

В High Poly FBX встроены BaseColor и Emission. В Low Poly также встроена NormalGL. Для полноценного материала подключите оставшиеся карты из `textures/high` или `textures/low`. Упаковка каналов описана в [руководстве](../docs/Blender-RU.txt).

Проверка экспорта обратным импортом в Blender в PowerShell

```powershell
foreach ($variant in 'high','low','demo') {
    $env:KIND = $variant
    blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python build/engine/fbxproof.py
    if ($LASTEXITCODE) { throw "FBX failed $variant" }
}
Remove-Item Env:KIND
```

## Изменение формы и повторное запекание

Эти шаги нужны при редактировании исходной сетки. Перед изменениями сделайте отдельную рабочую копию. Сборка в `build/engine` обновляет промежуточные сетки, UV и карты. Скрипты ожидают сохранения нумерации групп в двух манифестах. После изменения групп согласуйте `low.py`, `rig122.py` и таблицы переноса.

Для модели использовались NumPy 2.4.6, Triangle 20250106 и Shapely 2.1.2. Установите зависимости в отдельной среде Python. Для запекания дополнительно нужны OpenCV и embreex 4.4.0.post1. В Blender используется его собственный Python.

```powershell
Set-Location build/engine
python rover.py
python low.py
python units.py
```

`forms.py` задаёт профили и сетки с четырёхугольными торцами. `body.py` описывает панели и грузовой отсек, `head.py` — лидар и его посадку, `rover.py` — ходовую часть, мачту и общую сборку. `lettering.json` содержит кривые только для нанесённых обозначений. Фотографии и файлы шрифтов для генерации не требуются.

Для проверки версии 1.0.0 геометрию собрали с нуля и сравнили массивы `v` и `f` у всех 340 групп с архивом `models/A122-Geometry.zip`. Они совпали поэлементно. После изменения геометрии повторите развёртку и перенос деталей. Для временных массивов оставьте несколько гигабайт свободного места.

```powershell
python look.py
python bake.py
python surface.py
python uv.py
python loduv.py
blender -b --factory-startup --disable-autoexec --python-exit-code 1 --python tangents.py
$csc = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
& $csc /nologo /optimize+ /out:zb\raster.exe zb\raster.cs
& .\zb\raster.exe
& $csc /nologo /optimize+ /out:lod\raster.exe lod\raster.cs
& .\lod\raster.exe
python atlas.py
python lodpaint.py
python motioncheck.py
python motionlow.py
```

Временные треугольники нужны для пересечения лучей и расчёта касательного пространства. Исходные и экспортные сетки остаются четырёхугольными. `motioncheck.py` и `motionlow.py` проверяют выборку поз. Это не расчёт нагрузок и не гарантия отсутствия пересечений при произвольной одновременной анимации всех узлов.

## ZBrush

`python split_zbrush.py` записывает 18 отдельных OBJ с UV, названиями полигрупп и цветом MRGB в `zb`. По группам их можно собрать в один Tool. В `zb/parts.json` описаны распределение и базовые материалы. Нормализация координат записана в `zb/origin.json`. Значения в геометрическом архиве переводятся в миллиметры по [описанию модели](../models/README.md).

Для дополнительных проверок `audit.py` и `auditlow.py` используют модуль `zb_audit` из набора [Scenario ZBrush](https://github.com/scenario-labs/skills/tree/208936255772598e9e64f83a5f6873ea882c474f/skills/dcc/zbrush). Для экспорта через GoZ в `transfer.py` и `lodtransfer.py` требуется `zb_goz` оттуда же. Добавьте папки scripts нужных модулей в PYTHONPATH. Эти модули не нужны для готовых файлов, сборки Blender или генерации OBJ.

Файлы ZPR и ZTL сохранены в ZBrush 2026.001. В них есть UV и PolyPaint. Для полной детализации Low Poly подключите внешние карты 4K. В проекте Blender карты уже встроены.

## Проверка движения и сборка демонстрации

В качестве входных данных подойдёт [опубликованная сцена](https://github.com/GamoffVad/yandex-rover-a122/releases/download/v1.0.0/Rover-A122-PBR.blend) или пересобранный файл той же версии. После подготовки проекта из корня репозитория запустите в PowerShell следующие команды. В примере файл сцены находится в build.

```powershell
Set-Location build/engine
blender -b --factory-startup --disable-autoexec ../Rover-A122-PBR.blend --python-exit-code 1 --python compare_motion.py -- ../../models/A122-Low-Motion.fbx ../motion-compare.json
```

Проверка сопоставляет положение и ориентацию 26 физических узлов на всех 240 кадрах. Файл FBX читается после сброса фоновой сцены к пустому состоянию с частотой 24 кадра/с и смещением импорта 0. [Отчёт о проверке](../checks/motion-compare.json).

Для видео дополнительно нужны ReportLab, embreex, OpenCV, NumPy, Poppler с утилитой pdftoppm, FFmpeg с libx264 и ffprobe. Для подписей используются Segoe UI и Consolas либо DejaVu Sans и DejaVu Sans Mono. Рендер EEVEE требует совместимого графического устройства.

```powershell
python motion_layers.py
blender -b --factory-startup --disable-autoexec ../Rover-A122-PBR.blend --python-exit-code 1 --python motion_render.py -- preview/frames 1-240 20
python motion_encode.py
```

В каталоге preview появятся A122-Motion.mp4 и A122-Motion.csv. Время во втором столбце отсчитывается в секундах от первого кадра. Ролик показывает облегчённую сетку, крупные планы ходовой части и лидара, открывание верхней крышки и задней створки. Положение колёс и шарниров на схеме синхронизировано с параметрами из Blender. Дополнительные камеры и контактное затемнение пола создаются в памяти фонового процесса. В исходный файл сцены они не записываются.

Значения графика основаны на свойствах Lid_deg и Hatch_deg, оба показаны как положительные углы открытия. При пересчёте в мировые координаты учитывайте противоположные направления вращения створок. Roll_mm задаёт вращение колёс на месте. Во время проверки корпус не перемещается по земле.
