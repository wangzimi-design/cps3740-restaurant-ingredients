# Restaurant Ingredient Inventory and Procurement Management System

CPS3740 Database Management System Final Project: Restaurant Ingredients Management System (MySQL + Python)

CPS3740 Phase 1 provides a Tkinter desktop application backed by MySQL. Dashboard and Categories are functional. The other seven navigation routes are development entry points. See [project specification](PROJECT_SPEC.md), [requirements checklist](docs/REQUIREMENTS_CHECKLIST.md), and [handoff](docs/HANDOFF.md) for scope and current status.

## Windows setup

Run these commands in PowerShell from the repository root. Install Python 3 with Tcl/Tk, MySQL 8.4 or MySQL 8.0.16+, and the MySQL Workbench client. MySQL 8.0.31+ supports the native set operators planned for the final project. A MySQL server must be running and reachable at the configured address. For a Windows service named `MySQL80`, check `Get-Service MySQL80` and start it from Windows Services or an administrator PowerShell if stopped.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path .env)) { Copy-Item .env.example .env }
notepad .env
```

Set `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME` for this machine. `DB_NAME` defaults to `restaurant_inventory`. `.env` is a UTF-8 project-root file with one `NAME=value` setting per line. Use raw values without surrounding quotes or inline comments. Password text after `=` is taken literally. Existing environment variables override `.env` values. `.env` is ignored by Git.

```powershell
.\.venv\Scripts\python.exe -m scripts.check_environment
.\.venv\Scripts\python.exe -m scripts.init_database
.\.venv\Scripts\python.exe -m scripts.check_environment --connect
.\.venv\Scripts\python.exe app.py
```

Use an account with privileges to create the target schema, tables and trigger and to insert and verify seed rows. `init_database` creates a fresh schema, runs `schema.sql`, `triggers.sql`, and `seed.sql`, then processes any implemented views or procedures and verifies the result. The current view and procedure files contain planned work. Subsequent runs verify the existing schema without reseeding it. MySQL DDL may persist after initialization errors. Inspect a partial schema and choose a fresh schema name if needed. The GUI does not run initialization or reset data. The graphical runtime opens Dashboard before trying to load Categories data.

In Workbench, connect with the same settings and select the initialized schema. Run the read-only examples in [operators.sql](database/queries/operators.sql). When building a fresh schema manually, create and select it before running the scripts in initialization order. Use `seed.sql` once on the fresh schema after the trigger. The expiry scenarios use the MySQL server date at initialization and age normally. A fresh demo schema regenerates the date scenarios.

## Tests

```powershell
.\.venv\Scripts\python.exe -m compileall -q app.py config database repositories services ui scripts tests
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
$env:RUN_MYSQL_TESTS = '1'
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
Remove-Item Env:RUN_MYSQL_TESTS
```

The default suite checks settings, validation, and navigation, with MySQL tests explicitly skipped. With `RUN_MYSQL_TESTS=1`, the suite uses the configured server account to create and remove a uniquely named `restaurant_inventory_test_…` schema. The account needs privileges for that schema in addition to those for the application schema. GUI tests use real Tk widgets and skip if a graphical session is unavailable.

## Work on a module

Start with [AGENTS.md](AGENTS.md) and the [module contract](docs/MODULE_CONTRACT.md). Review proposed [business rules](docs/BUSINESS_RULES.md) and [module assignments](docs/TASK_ASSIGNMENT.md) before branching. Keep the professor's supplied Word template for final-phase evidence.
