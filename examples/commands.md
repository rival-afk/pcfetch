# Примеры команд pcfetch

## Поиск

```bash
pcfetch search cpu "Ryzen 7 7800X3D"
pcfetch search gpu "RTX 4090"
pcfetch search ram "DDR5-6000 32GB" --source=aliexpress
pcfetch search storage "NVMe 2TB" --source=onliner
```

## Фильтрация

```bash
pcfetch find cpu --max-price=30000 --min-cores=8 --socket=AM5
pcfetch find gpu --min-vram=16 --max-price=5000
pcfetch find cpu --socket=LGA1700 --min-cores=6
```

## Сравнение

```bash
pcfetch compare cpu "Ryzen 7 7800X3D" "Core i5-13600KF" "Core i7-14700K"
pcfetch compare gpu "RTX 4070" "RX 7800 XT" "RTX 4060 Ti"
pcfetch compare price cpu "Ryzen 7 7800X3D" "Core i5-13600KF"
```

## Бенчмарки

```bash
pcfetch bench cpu "Ryzen 7 7800X3D"
pcfetch bench gpu "RTX 4090"
pcfetch bench cpu "Ryzen 7 7800X3D" "Core i9-14900K"
pcfetch bench gpu "RTX 4070" "RTX 4070 Ti"
```

## Aliexpress

```bash
pcfetch aliexpress "RTX 5090"
pcfetch aliexpress "Ryzen 7" --max-price=30000
pcfetch aliexpress "DDR5 32GB" --min-price=5000 --max-price=15000
pcfetch aliexpress --url="https://aliexpress.ru/item/100500..." --detail
```

## Onliner.by

```bash
pcfetch onliner cpu --query="Ryzen 5 7600"
pcfetch onliner gpu --page=1
pcfetch onliner ram
pcfetch onliner motherboard --query="B650"
```

## Technical.city

```bash
pcfetch technical cpu "Ryzen-7-7800X3D"
pcfetch technical gpu "RTX-4070"
pcfetch technical cpu "Core-i5-13600KF"
pcfetch technical gpu "RX-7800-XT"
```

## DNS-shop.ru

```bash
pcfetch dns cpu --query="Ryzen 7"
pcfetch dns gpu --page=1
pcfetch dns motherboard --query="B650"
pcfetch dns --url="https://www.dns-shop.ru/product/..." --detail
```

## pc-builds.com (бенчмарки)

```bash
pcfetch pcb cpu "Ryzen-7-7800X3D"
pcfetch pcb gpu "RTX-4090"
pcfetch pcb cpu "Core-i5-13600KF"
```

## Bottleneck calculator

```bash
pcfetch bottleneck "Ryzen 5 7600" "RTX 4060"
pcfetch bottleneck "Ryzen 7 7800X3D" "RTX 4090"
pcfetch bottleneck "Core i5-13600KF" "RTX 4070"
```

## Сборки

```bash
pcfetch build --cpu="Ryzen 5 7600" --gpu="RTX 4060" --budget=100000
pcfetch build --cpu="Ryzen 9 7950X" --gpu="RTX 4090" --ram="DDR5-6000 64GB" --budget=300000
pcfetch build --purpose=gaming --budget=1500
pcfetch build --purpose=workstation --budget=3000
```

## Совместимость

```bash
pcfetch compatibility --cpu="Ryzen 7 7800X3D" --motherboard="B650"
pcfetch compatibility --cpu="Core i5-13600KF" --motherboard="Z790" --psu-wattage=750 --gpu="RTX 4070"
```

## Готовые наборы

```bash
pcfetch bundle --budget=1200 --purpose=gaming
pcfetch bundle --budget=500 --purpose=office
pcfetch bundle --budget=3000 --purpose=workstation
```

## Мониторинг цен

```bash
pcfetch watch --url="https://aliexpress.ru/item/100500..."
pcfetch watch --url="https://catalog.onliner.by/cpu/intelcorei5"
```

## Кэш

```bash
pcfetch cache clear
pcfetch cache size
```

## TUI-режим

```bash
pcfetch --tui
```
