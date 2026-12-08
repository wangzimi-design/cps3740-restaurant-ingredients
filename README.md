# FreshStock Restaurant Ingredient Inventory

FreshStock is a CPS3740 Database Management System course project built with Python, Tkinter, and MySQL. The repository includes a kitchen inventory preview and a separate MySQL application.

## Getting started

Install Git and Python 3.13 with Tkinter. Run these commands from a terminal.

~~~bash
git clone https://github.com/wangzimi-design/cps3740-restaurant-ingredients.git
cd cps3740-restaurant-ingredients
~~~

### Windows PowerShell

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt openpyxl
.\.venv\Scripts\python.exe -m tkinter
~~~

### macOS Terminal

~~~bash
python3.13 -m venv .venv
./.venv/bin/python -m pip install -r requirements.txt openpyxl
./.venv/bin/python -m tkinter
~~~

Close the Tkinter test window before continuing. Use the same virtual-environment interpreter for the remaining commands.

## Kitchen inventory preview

Launch the preview on Windows with:

~~~powershell
.\.venv\Scripts\python.exe ui_preview.py
~~~

On macOS, run:

~~~bash
./.venv/bin/python ui_preview.py
~~~

The preview runs without MySQL and stores its inventory in a local inventory_data.json file. To try the opening inventory, open **Wholesale Entry**, choose batch import, and select [opening_inventory.xlsx](opening_inventory.xlsx). The workbook contains synthetic demonstration data for 46 ingredients and 92 batches. Use a fresh demonstration inventory for this import, since importing the same workbook again adds its quantities to the current balances.

## MySQL application

Start MySQL Server and copy .env.example to .env. Set DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, and DB_NAME to match your local server. The default schema is restaurant_inventory. Keep .env local because it contains database credentials.

On Windows:

~~~powershell
if (!(Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
~~~

After saving .env, run:

~~~powershell
.\.venv\Scripts\python.exe -m scripts.check_environment
.\.venv\Scripts\python.exe -m scripts.init_database
.\.venv\Scripts\python.exe -m scripts.check_environment --connect
.\.venv\Scripts\python.exe app.py
~~~

On macOS:

~~~bash
if [ ! -f .env ]; then cp .env.example .env; fi
nano .env
~~~

After saving .env, run:

~~~bash
./.venv/bin/python -m scripts.check_environment
./.venv/bin/python -m scripts.init_database
./.venv/bin/python -m scripts.check_environment --connect
./.venv/bin/python app.py
~~~

The initializer creates and seeds a new schema or verifies an existing one. The application opens on **Dashboard**. In MySQL Workbench, select the configured schema and run the sample [operator queries](database/queries/operators.sql).

## Tests

On Windows, run:

~~~powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
~~~

On macOS, run:

~~~bash
./.venv/bin/python -m unittest discover -s tests -v
~~~

To include the MySQL integration tests, ensure the configured account can create and remove disposable test schemas, then set RUN_MYSQL_TESTS=1 for the test run.

## Project documentation

See the [project specification](PROJECT_SPEC.md), [database contract](docs/DATABASE_CONTRACT.md), and [course requirements checklist](docs/REQUIREMENTS_CHECKLIST.md). The [course report template](Final%20Project%20Document.docx) is included in the repository.
