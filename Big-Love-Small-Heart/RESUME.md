# Возобновление эксперимента Brick & Timber

Ветка `hall/interior-v08-brick-timber` основана на основной V0.8 `5f516ca2d71b2dfd3abef2cd80df2de74a45c454`. Модель и девять кадров основной версии лежат в `output/v08/`. Архив `hall-v08-local-final.zip` сохранён там же.

Финальная экспериментальная модель, восемь интерьерных кадров, два кадра мебели, сравнительные листы и архив `hall-v08-brick-timber.zip` готовы в `output/v08-brick-timber/`. Стыки оконной рамы и деревянного распятия исправлены перед выдачей. Кадры C2–C5 пересчитаны из исправленной модели. [Параметры, камеры и журнал рендера](docs/brick-timber/)

Скрипт `tools/render_brick_timber.py` открывает унаследованную сцену, добавляет экспериментальную отделку, галерею и каркас столов. Материальные пробы и варианты входа сохраняются в `output/v08-brick-timber/preview/`; отдельная финальная модель и кадры идут в `output/v08-brick-timber/`.

Имена четырёх недоступных фотографий приведены в [корректировке](docs/Big_Love_Small_Heart_V0.8_Design_Correction.md). Для стульев и архитектуры использована сохранённая локальная библиотека прежнего пакета.

Из корня репозитория запустите Blender с нужным списком отсутствующих кадров. Готовые кадры и журнал сохраняются сразу после расчёта.

```powershell
$hall = '.\Big-Love-Small-Heart'
$scene = "$hall\output\v08-brick-timber\model.blend"
& $blender -b --python-exit-code 1 --python "$hall\tools\render_brick_timber.py" -- --model $scene --profile final --device cpu --views C1-day C1-evening
```

Переменная `$blender` указывает на локальный `blender.exe`. Если модель ещё не собрана, выполните ту же команду с `--base "$hall\output\v08\model.blend" --profile build`.
