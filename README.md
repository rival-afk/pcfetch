# pcfetch — TUI-скрипт для сбора данных о ПК комплектующих

Сбор данных о процессорах, видеокартах, ОЗУ, накопителях, материнских платах и БП с **Aliexpress** (RUB), **Onliner.by** (BYN), **DNS-shop.ru** (RUB), **Technical.city** (характеристики) и **pc-builds.com** (бенчмарки + bottleneck).

## Установка

```bash
git clone <repo> && cd pcfetch
pip install -e .
```

Или без установки:

```bash
pip install -r requirements.txt
python -m pcfetch search cpu "Ryzen 7"
```

## Использование

### Поиск и фильтрация

| Команда | Описание |
|---------|----------|
| `pcfetch search <категория> <запрос>` | Поиск по всем источникам |
| `pcfetch search cpu "Ryzen 5 7600" --source=aliexpress` | Поиск только на Aliexpress |
| `pcfetch find cpu --max-price=1000 --min-cores=8` | Фильтр по параметрам |
| `pcfetch find gpu --min-vram=12` | Фильтр по VRAM |

### Сравнение и бенчмарки

| Команда | Описание |
|---------|----------|
| `pcfetch compare cpu Ryzen-7-7800X3D Core-i5-13600KF` | Сравнение CPU (technical.city) |
| `pcfetch compare gpu RTX-4070 RX-7800-XT` | Сравнение GPU |
| `pcfetch bench cpu "Ryzen 7 7800X3D"` | Бенчмарки CPU |
| `pcfetch bench gpu "RTX 4090"` | Бенчмарки GPU |

### Источники

| Команда | Описание |
|---------|----------|
| `pcfetch aliexpress "RTX 5090" --max-price=5000` | Поиск на Aliexpress |
| `pcfetch aliexpress --url="https://..." --detail` | Детали продукта |
| `pcfetch onliner cpu --query="Ryzen"` | Поиск на Onliner.by |
| `pcfetch onliner gpu --page=2` | Категория GPU на Onliner |
| `pcfetch technical cpu "Ryzen 7 7800X3D"` | Характеристики с technical.city |
| `pcfetch technical gpu "RTX 4070"` | Характеристики GPU |
| `pcfetch dns cpu --query="Ryzen"` | Поиск на DNS-shop.ru |
| `pcfetch dns gpu --page=2` | Категория GPU на DNS |
| `pcfetch dns --url="https://..."` | Детали продукта DNS |
| `pcfetch pcb cpu "Ryzen-7-7800X3D"` | Бенчмарки с pc-builds.com |
| `pcfetch pcb gpu "RTX-4090"` | Бенчмарки GPU |
| `pcfetch bottleneck "Ryzen 5 7600" "RTX 4060"` | Bottleneck calculator |

### Сборки и совместимость

| Команда | Описание |
|---------|----------|
| `pcfetch build --cpu="Ryzen 5" --gpu="RTX 4060" --budget=2000` | Сборка ПК |
| `pcfetch compatibility --cpu="Ryzen 7 7800X3D" --motherboard="B650"` | Проверка совместимости |
| `pcfetch bundle --budget=1500 --purpose=gaming` | Готовый набор |

### Мониторинг

| Команда | Описание |
|---------|----------|
| `pcfetch watch --url="https://..."` | Отслеживание цены |
| `pcfetch cache clear` | Очистка кэша |
| `pcfetch cache size` | Размер кэша |

### TUI-режим

```bash
pcfetch --tui
```

Интерактивный режим с подсказками. Внутри работают все команды `pcfetch`.

### Режим наблюдения

```bash
pcfetch --watch "https://aliexpress.com/item/..." "https://catalog.onliner.by/..."
```

## Структура проекта

```
pcfetch/
├── README.md
├── pyproject.toml
├── requirements.txt
├── examples/
│   └── commands.md
├── pcfetch/
│   ├── __init__.py
│   ├── __main__.py          # python -m pcfetch
│   ├── cli.py               # CLI-парсер и команды
│   ├── tui.py               # TUI-интерфейс (Rich)
│   ├── cache/
│   │   └── __init__.py      # Файловый кэш (JSON)
│   ├── models/
│   │   └── components.py    # Data-классы компонентов
│   ├── scrapers/
│   │   ├── __init__.py
│   │   ├── base.py          # Базовый скрапер
│   │   ├── aliexpress.py    # Aliexpress (RUB)
│   │   ├── onliner.py       # Onliner.by (BYN)
│   │   ├── technical_city.py # Technical.city
│   │   ├── dns_shop.py      # DNS-shop.ru (RUB)
│   │   └── pc_builds.py     # pc-builds.com (бенчмарки)
│   └── utils/
│       └── formatting.py    # Rich-форматирование вывода
```

## Для нейросетей (AI/LLM)

- **Добавление источника**: создай `pcfetch/scrapers/new_site.py`, наследуй `Scraper`, реализуй `search()`, добавь команду в `cli.py`.
- **Новая модель**: добавь dataclass в `models/components.py`, зарегистрируй в `CATEGORY_MAP`.
- **Новая команда**: создай функцию `cmd_*` в `cli.py`, добавь подпарсер в `_build_parser()`.
- **Вывод**: используй функции из `utils/formatting.py` — `print_results()`, `print_price_table()`, `print_component()`.
- **Кэш**: `cache.get(key, ttl)` / `cache.set(key, data)` — автоматическое управление.
- Sources: `aliexpress` (RUB), `onliner` (BYN), `dns-shop` (RUB), `technical.city` (характеристики/бенчмарки), `pc-builds` (бенчмарки/bottleneck).
