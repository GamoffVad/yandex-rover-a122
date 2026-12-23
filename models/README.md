# Геометрия A-122

В архиве [A122-Geometry.zip](A122-Geometry.zip) сохранены обе исходные сетки в покое с индексами четырёхугольников, UV и группами материалов. Внутри находятся 273 группы детальной модели и 67 групп облегчённой версии. В Blender после разделения по механизмам у детальной версии 350 объектов.

Файлы `index.json` и `lod/index.json` задают порядок деталей. Поле `src` указывает на соответствующую пару массивов NumPy в `mesh/` или `lod/mesh/`. Массив `v` имеет форму N × 3, `f` — M × 4 с нулевой индексацией, локальной для детали. UV хранятся на углах граней в `zb/uv.npy` и `lod/uv.npy` в порядке записей манифеста. Вторая размерность содержит четыре угла. Порядок обхода соответствует направленной наружу нормали. Все оболочки закрыты.

Для перевода исходных координат в миллиметры вычтите `units.json → bounds[0][2]` из Z, затем умножьте XYZ на `mm_per_unit`. Ось +X направлена вперёд, +Y влево, +Z вверх. Плоскость дороги лежит на отметке Z = 0. Пример чтения после распаковки архива в текущую папку приведён ниже.

```python
import json
from pathlib import Path
import numpy as np

units = json.loads(Path("units.json").read_text())
parts = json.loads(Path("index.json").read_text())
with np.load(Path("mesh") / parts[0]["src"]) as data:
    vertices = data["v"].astype(float)
    vertices[:, 2] -= units["bounds"][0][2]
    vertices *= units["mm_per_unit"]
    quads = data["f"]
    assert quads.shape[1] == 4
print(vertices.min(axis=0), vertices.max(axis=0))
```
