# Warehouse Stock Tracker

A small program that knows what is in a warehouse, where every pallet stands, and what is running low.

I work as a forklift driver and use a warehouse system on every shift. I wanted to understand what happens behind the screen when a pallet is scanned, so this project is a simple version of one.

> Learning project, built with AI assistance. The warehouse and all of its data are invented. It is not connected to any employer's system.

## What it does

- Receives pallets, moves them and ships items out
- Shows the stock of every product
- Warns when a product is below its minimum
- Finds pallets nobody has scanned for a while, because they may be lost
- Keeps the full history of every pallet
- Saves an Excel report, with low stock in red

## Try it

You need Python 3.10 or newer.

```bash
pip install -r requirements.txt
python main.py demo      # load example data
python main.py stock
```

```
sku    name             in_stock  pallets  min_stock
BOX-L  Large boxes      150       1        200
BOX-S  Small boxes      650       2        500
LABEL  Shipping labels  1300      1        1000
TAPE   Packing tape     250       1        300
WRAP   Stretch wrap     80        1        100
```

| Command | What it does |
|---|---|
| `python main.py stock` | Stock of every product |
| `python main.py low` | Products below their minimum |
| `python main.py receive PAL-007 TAPE 200 DOCK` | A new pallet arrives |
| `python main.py move PAL-007 A-01-1` | Move a pallet |
| `python main.py ship PAL-007 50` | Send 50 items out |
| `python main.py history PAL-007` | Everything that happened to a pallet |
| `python main.py missing --days 30` | Pallets not scanned for 30 days |
| `python main.py report` | Save an Excel report |

To start again, delete `warehouse.db`.

## How it is built

```mermaid
erDiagram
    products  ||--o{ pallets   : "is on"
    locations ||--o{ pallets   : "holds"
    pallets   ||--o{ movements : "has history"
    locations ||--o{ movements : "happened at"
```

| File | Job |
|---|---|
| `schema.sql` | The four database tables |
| `tracker.py` | The warehouse rules and SQL queries |
| `main.py` | The commands you type |
| `report.py` | The Excel report |
| `demo_data.py` | The example warehouse |
| `tests/` | 13 automatic tests |

Two choices matter most:

- **Transactions.** Moving or shipping changes the pallet *and* writes its history. Both are saved together, or neither is.
- **The database protects itself.** Quantities can't go below zero, and labels can't repeat, even if the Python code has a mistake.

Run the tests with `pytest`.

## What it doesn't do yet

- One pallet holds only one product
- There are no users or passwords
- It works from the command line, without barcodes

## Tools

Python, SQL (SQLite), openpyxl, pytest, GitHub Actions
