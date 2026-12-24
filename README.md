# Яндекс Ровер A-122

Неофициальная 3D-реконструкция робота-доставщика для анимации и предметной визуализации. Модель создана по [четырём референсным видам](reference/A122.png). Фотографии серийных роботов помогли уточнить детали конструкции.

[![Уличный рендер A-122 в Blender Cycles](renders/A122-City-HDRI.png)](renders/A122-City-HDRI.png)

## Готовые файлы

[Скачать весь набор по отдельным файлам в Releases](https://github.com/GamoffVad/yandex-rover-a122/releases/tag/v1.0.0). Для первого просмотра достаточно одного файла Blender. Откройте его и переключите сцену вверху окна.

| Что открыть | Файлы |
| --- | --- |
| Blender 4.5 LTS, обе модели и риги, шесть сцен | [Rover-A122-PBR.blend](https://github.com/GamoffVad/yandex-rover-a122/releases/download/v1.0.0/Rover-A122-PBR.blend) · [Руководство](docs/Blender-RU.txt) |
| ZBrush 2026.001, проект и инструменты | [Проект ZPR](https://github.com/GamoffVad/yandex-rover-a122/releases/download/v1.0.0/Yandex-A122.ZPR) · [High ZTL](https://github.com/GamoffVad/yandex-rover-a122/releases/download/v1.0.0/Yandex-A122.ZTL) · [Low ZTL](https://github.com/GamoffVad/yandex-rover-a122/releases/download/v1.0.0/Yandex-A122-Low.ZTL) |
| FBX с шарнирами и UV | [High](https://github.com/GamoffVad/yandex-rover-a122/releases/download/v1.0.0/A122-High.fbx) · [Low](https://github.com/GamoffVad/yandex-rover-a122/releases/download/v1.0.0/A122-Low.fbx) · [Low с движением](https://github.com/GamoffVad/yandex-rover-a122/releases/download/v1.0.0/A122-Low-Motion.fbx) |
| Карты PBR | [High 8K](https://github.com/GamoffVad/yandex-rover-a122/releases/download/v1.0.0/A122-Textures-8K.zip) · [Low 4K с NormalGL](https://github.com/GamoffVad/yandex-rover-a122/releases/download/v1.0.0/A122-Low-Textures-4K.zip) |
| Чертежи и оси | [PDF на 12 листах](drawings/A122-Drawings.pdf) · [DXF 1:1](https://github.com/GamoffVad/yandex-rover-a122/releases/download/v1.0.0/A122-Views.dxf) · [Детали](drawings/A122-Parts.csv) · [Шарниры](drawings/A122-Pivots.csv) |
| Сборка и проверка | [Параметрические исходники](source/README.md) · [Сетки High и Low](models/README.md) · [Отчёты](checks/) · [Контрольные суммы релиза](docs/SHA256SUMS.txt) |

**Анимация в Blender.** В сцене `04 MOTION` нажмите пробел. На 167-м кадре открыты обе створки. В `02 HIGH` или `03 LOW` выберите `HP_CTRL_A122` либо `LP_CTRL_A122` и откройте Object Properties → Custom Properties. В `05 QUADS` можно изучить сетку, в `06 HDRI` — посмотреть ровер в окружении Schadowplatz.

**Перенос материалов.** В Blender упакованы 13 изображений. У ZTool есть UV и PolyPaint. Для запечённой детализации используйте отдельные карты. Обратный импорт FBX проверен в Blender. В Cinema 4D и Maya файлы не тестировались. FBX хранит иерархию узлов, а ключи движения находятся в файле Low Motion.

Команда GitHub **Download ZIP** скачивает репозиторий с исходниками. Готовые BLEND, ZPR и High FBX скачиваются по ссылкам выше.

## Две версии одной модели

| Параметр | High Poly | Low Poly |
| --- | ---: | ---: |
| Четырёхугольники | 1 230 678 | 24 954 |
| Вершины | 1 235 708 | 25 110 |
| Треугольники и многоугольники с пятью и более сторонами | 0 | 0 |
| Разрешение атласа | 8192 × 8192 | 4096 × 4096 |
| Назначение | Крупные планы и ZBrush | Анимация и экспорт |

![Слева High Poly, справа Low Poly](renders/A122-Comparison.png)

Модели имеют общие оси колёс и шарниров. В сцене Blender предусмотрены шесть независимых ступиц, рычаги подвески, вращение лидара, крышка грузового отсека и задний сервисный люк. [Управление и параметры рига](docs/Blender-RU.txt).

### Масштаб

За базу взята длина **880 мм** из [описания робота Яндекса](https://autonomy.yandex.ru/products/robot). Другие поколения отличаются размерами. Расчётные габариты реконструкции A-122 с мачтой составляют **880 × 550,0 × 1168,2 мм**. Внутренние узлы и пределы хода подобраны для визуализации. Модель не предназначена для изготовления механизма.

### Чертежи

[Комплект A2 и пояснения к размерам](drawings/README.md) включает шесть основных видов, крупные планы колеса и лидара, габариты открытых створок и координаты осей. Файлы CSV содержат 340 групп геометрии и 26 узлов рига.

[![Чертёж с открытыми створками](drawings/A122-Sheet-Open.png)](drawings/A122-Drawings.pdf)

### Рендеры

| [Студия](renders/A122-Studio.png) | [Вид сзади](renders/A122-Rear.png) | [Открытые отсеки](renders/A122-Open.png) |
| :---: | :---: | :---: |
| [![Вид спереди](renders/A122-Studio.png)](renders/A122-Studio.png) | [![Вид сзади](renders/A122-Rear.png)](renders/A122-Rear.png) | [![Крышка и люк открыты](renders/A122-Open.png)](renders/A122-Open.png) |

[![Корпус и оптика лидара](renders/A122-LiDAR.png)](renders/A122-LiDAR.png)

### Источники и материалы

- [Яндекс Автономные Технологии](https://autonomy.yandex.ru/products/robot) и [каталог R3](https://auto.ru/catalog/cars/yandex_rover/r_3/specifications/) — масштаб и контекст поколений.
- [Описание грузового отсека командой Яндекса](https://habr.com/ru/companies/yandex/articles/590997/).
- [Schadowplatz](https://polyhaven.com/a/schadowplatz) и [Concrete Pavement](https://polyhaven.com/a/concrete_pavement) от Poly Haven, CC0.
- [ZBrush MCP](https://github.com/newsbubbles/zbrush-mcp) и [инструменты Scenario для ZBrush](https://github.com/scenario-labs/skills/tree/main/skills/dcc/zbrush).

Проект независимый. Название и логотип Яндекса использованы для идентификации изображённого робота. Изготовитель не подтверждал геометрию модели или чертежи.
