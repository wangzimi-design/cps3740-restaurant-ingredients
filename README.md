# FreshPantry Restaurant Ingredient Inventory

FreshPantry is a CPS3740 course project built with Python, Tkinter, and MySQL. The desktop application supports manual receiving, Excel and CSV purchase imports, inventory browsing by category, and stock and expiry alerts.

## Setup

Install Git, Python 3.13 with Tkinter, and MySQL Community Server 8.x. MySQL Workbench can be used to inspect the database and run the course SQL exercises.

```bash
git clone --branch feature/freshpantry-mysql https://github.com/wangzimi-design/cps3740-restaurant-ingredients.git
cd cps3740-restaurant-ingredients
```

Start your MySQL server. Copy `.env.example` to `.env` and set `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME` to match your server. The defaults use host `127.0.0.1`, port `3306`, and schema `restaurant_inventory`. Keep your credentials in the local `.env` file.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

After saving your configuration, run:

```powershell
.\.venv\Scripts\python.exe -m scripts.init_database
.\.venv\Scripts\python.exe -m scripts.check_environment --connect
.\.venv\Scripts\python.exe app.py
```

### macOS Terminal

```bash
python3.13 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
if [ ! -f .env ]; then cp .env.example .env; fi
nano .env
```

After saving your configuration, run:

```bash
./.venv/bin/python -m scripts.init_database
./.venv/bin/python -m scripts.check_environment --connect
./.venv/bin/python app.py
```

The initializer creates and seeds a new schema or verifies an existing one. Use the same connection settings in MySQL Workbench.

## Demonstration and tests

Use the single-entry form to record a receipt or the batch import option to load an Excel or CSV purchase file. The repository includes a [sample purchase workbook](test_ingredients_batch.xlsx) and an [opening inventory workbook](opening_inventory.xlsx) with synthetic demonstration data.

Run `python -m unittest discover -s tests -v` with the virtual-environment interpreter. Set `RUN_MYSQL_TESTS=1` to include integration tests against a configured account with permission to create and remove disposable test schemas.

For course materials, see the [sample SQL queries](database/queries/operators.sql), [database contract](docs/DATABASE_CONTRACT.md), [project specification](PROJECT_SPEC.md), and [course requirements checklist](docs/REQUIREMENTS_CHECKLIST.md).
