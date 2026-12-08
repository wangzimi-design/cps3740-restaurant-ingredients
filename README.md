
# FreshPantry

**Restaurant Ingredient Inventory and Procurement Management System**  
CPS3740 Database Management System Final Project

FreshPantry is a Python desktop application for kitchen staff and inventory managers who need to track incoming ingredients, remaining stock, and batches approaching their expiry dates. It brings purchasing, supplier information, and inventory into one MySQL database so staff can trace a batch back to its receipt and decide what to use or reorder.

## Kitchen workflow

| Task | What FreshPantry provides |
| --- | --- |
| Receive a delivery | Use **Wholesale Entry** to record a purchase manually or import multiple purchase rows from Excel or CSV. The application records receipts in MySQL and refreshes the inventory views. |
| Review stock on hand | Browse inventory by ingredient category, search by name, and sort batches by purchase date, remaining quantity, or expiry date. |
| Record ingredient usage | Select an inventory batch and use **Use / Deduct** to record a decrease in its remaining quantity. |
| Check expiry and restocking priorities | Use **Expired / Expiring** to review batches that need attention and **Low Stock Alerts** to identify batches at or below their threshold. The SQL views also support batch traceability and an ingredient-level stock report. |

## Database design

The `restaurant_inventory` schema models six entities in MySQL. Ingredient categories organize the catalog, and the supplier catalog links each supplier to the ingredients it offers. A purchase references a supplier offering. Its resulting inventory batch tracks remaining quantity as ingredients are used.

```mermaid
erDiagram
    CATEGORIES ||--o{ INGREDIENTS : groups
    INGREDIENTS ||--o{ SUPPLIER_INGREDIENTS : appears_in
    SUPPLIERS ||--o{ SUPPLIER_INGREDIENTS : offers
    SUPPLIER_INGREDIENTS ||--o{ PURCHASES : referenced_by
    PURCHASES ||--|| INVENTORY_BATCHES : creates
```

Primary and foreign keys preserve relationships. Unique constraints protect records such as supplier–ingredient pairs and purchase references. Check constraints enforce valid units, positive purchase quantities, nonnegative prices and balances, and valid expiry dates. The `trg_purchase_create_batch` trigger creates a linked inventory batch when MySQL inserts a new purchase. The batch starts with the purchased quantity. [Schema](database/schema.sql) · [Trigger](database/triggers.sql)

### SQL reporting and course exercises

- `v_inventory_batch_details` joins the six tables to expose each batch's ingredient, supplier, receipt, quantity, and expiry date. [Views](database/views.sql)
- `v_expired_or_expiring_batches` identifies batches with remaining stock that have expired or will expire within three days. `v_low_stock_ingredients` compares available stock against the ingredient's reorder threshold. [Views](database/views.sql)
- `sp_inventory_valuation_report` uses a cursor to calculate inventory valuation from positive batch balances and their recorded purchase prices. [Stored procedure](database/procedures.sql)
- The course query scripts cover [conditional filters](database/queries/operators.sql), [set operations](database/queries/set_operators.sql), [inner and outer joins](database/queries/joins.sql), [nested queries](database/queries/nested_queries.sql), and [grouped aggregation](database/queries/aggregation.sql). The set examples use MySQL's `EXCEPT` to express set difference.

## Run locally

Install Git, Python 3.13 with Tkinter, and MySQL Community Server 8.0.31 or newer in the 8.x series. MySQL Workbench is useful for exploring the schema and running the SQL examples.

```bash
git clone --branch feature/freshpantry-mysql https://github.com/wangzimi-design/cps3740-restaurant-ingredients.git
cd cps3740-restaurant-ingredients
```

Start MySQL before running the database initializer. Run the remaining commands from the repository root.

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

### macOS Terminal

```bash
python3.13 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt
if [ ! -f .env ]; then cp .env.example .env; fi
nano .env
```

In `.env`, set `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME` to match your MySQL server. The default configuration uses host `127.0.0.1`, port `3306`, and schema `restaurant_inventory`. Keep your credentials in your local `.env` file.

**Windows**

```powershell
.\.venv\Scripts\python.exe -m scripts.init_database
.\.venv\Scripts\python.exe -m scripts.check_environment --connect
.\.venv\Scripts\python.exe app.py
```

**macOS**

```bash
./.venv/bin/python -m scripts.init_database
./.venv/bin/python -m scripts.check_environment --connect
./.venv/bin/python app.py
```

The initializer creates and seeds a new schema or verifies an existing one. The application opens on **Wholesale Entry**. Use the same connection values in Workbench to inspect the data and run the SQL exercises.

### Try a receiving workflow

1. Enter a small delivery on **Wholesale Entry**, then open its inventory category and check the new batch.
2. For a batch import, choose **Download CSV Template** in the application and use its field order for your Excel or CSV file. Include a **Unit Price** for each purchase row. The supported units are `kg`, `g`, `L`, `ml`, and `pcs`.
3. Open **Expired / Expiring** and **Low Stock Alerts** to review the current inventory. You can also query the reporting views in MySQL Workbench.

The repository includes [test purchase data](test_ingredients_batch.xlsx) and an [opening inventory workbook](opening_inventory.xlsx) for demonstrations. Use the in-app template for the current MySQL import format. [SQL seed data](database/seed.sql)

## Repository guide

| Location | Purpose |
| --- | --- |
| [app.py](app.py) | Tkinter entry point for the MySQL application |
| [services/](services/) | Procurement, batch import, inventory, and reporting operations |
| [database/](database/) | Schema, constraints, seed data, views, trigger, stored procedure, and course queries |
| [scripts/](scripts/) | Database initialization and environment checks |
| [tests/](tests/) | Foundation tests and optional MySQL integration tests |

Run the tests with your virtual-environment interpreter. Set `RUN_MYSQL_TESTS=1` to include the integration tests with an account that can create and remove disposable test schemas.

```bash
python -m unittest discover -s tests -v
```

[Project specification](PROJECT_SPEC.md) · [Database contract](docs/DATABASE_CONTRACT.md) · [Course requirements checklist](docs/REQUIREMENTS_CHECKLIST.md)

