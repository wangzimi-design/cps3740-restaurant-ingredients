# Module contract

## Data access

`Settings.load(path=ENV_FILE, environment=None) -> Settings` loads shared connection configuration. Environment values override `.env`. `Database(settings).cursor(write=False, use_database=True)` is a context manager yielding a buffered dictionary cursor. It commits successful write transactions, attempts rollback on write errors, and closes both cursor and connection. Set `use_database=False` only for administrative tasks. All repository data values use `%s` placeholders and a separate parameter tuple.

`BaseRepository(database).cursor(write=False, duplicate_message=..., referenced_message=...)` adapts connector errors to repository exceptions. GUI pages call repositories or services. Services own cross-record business rules and coordinate any writes that must share a transaction. Do not chain independent write contexts to implement one atomic workflow. Read-only lookups from different modules should use their public repository interfaces or a deliberately owned joined query.

## Categories reference API

| Method | Input | Return or effect |
| --- | --- | --- |
| `list(search='')` | Literal substring in name or description | Ordered list of row dictionaries |
| `get(category_id)` | Integer ID | Row dictionary or `None` |
| `create(name, description='')` | Text fields | New integer ID |
| `update(category_id, name, description='')` | ID and replacement fields | `None` after commit, including unchanged values |
| `delete(category_id)` | Integer ID | `None` after commit if unreferenced |

Rows contain `category_id`, `category_name`, and `description` (`str` or `None`). `ValidationError`, `DuplicateRecordError`, `ReferencedRecordError`, and `RecordNotFoundError` derive from `RepositoryError`. Required-name and size validation run before writes, while the database owns referential integrity and name uniqueness.

## Ownership and dependencies

| Boundary | Planned development |
| --- | --- |
| Categories and Ingredients | Maintain Categories. Implement Ingredients using category IDs from the Categories API. |
| Suppliers, Supplier Catalog, Purchases | Implement supplier data and look up ingredient IDs from Module A. A receipt accepts a supplier-ingredient ID. `procurement_service.py` is the development entry point. Insert only the purchase. |
| Inventory and Reports | Derive batch detail and totals by joining receipt and catalog data. `inventory_service.py` is the development entry point. Agree with Module B on purchase report fields. |
| SQL Queries | Assign query ownership separately. Keep query scripts under `database/queries` and route future UI reads through their repository or service. |

The service files are placeholders and expose no callable API yet. Confirm concrete contracts with the owning modules. Shared changes to schema, theme, components, signatures, and navigation require coordination. See [UI contract](UI_CONTRACT.md) for widget signatures.
