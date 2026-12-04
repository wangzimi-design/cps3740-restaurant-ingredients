# Database contract

Default schema `restaurant_inventory`. The current contract is implemented by `database/schema.sql` and is provisional pending team review. All six tables use InnoDB with `utf8mb4_0900_ai_ci`. Name and reference uniqueness are case- and accent-insensitive. The `unit` column uses `utf8mb4_0900_as_cs` to preserve the exact allowed spelling of `L`. PK values are unique and implicitly NOT NULL. In the Default column, `—` means no declared default, and AUTO_INCREMENT indicates generated identity.

## categories

| Column | Type | PK | FK | NOT NULL | UNIQUE | CHECK | Default | Meaning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| category_id | INT UNSIGNED | Yes | — | Yes | PK | — | AUTO_INCREMENT | Category identifier |
| category_name | VARCHAR(80) | — | — | Yes | Yes | Trimmed length > 0 | — | Display name |
| description | VARCHAR(255) | — | — | No | — | — | NULL | Optional description |

## ingredients

| Column | Type | PK | FK | NOT NULL | UNIQUE | CHECK | Default | Meaning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ingredient_id | INT UNSIGNED | Yes | — | Yes | PK | — | AUTO_INCREMENT | Ingredient identifier |
| category_id | INT UNSIGNED | — | categories.category_id | Yes | — | — | — | Required category |
| ingredient_name | VARCHAR(100) | — | — | Yes | Yes | Trimmed length > 0 | — | Ingredient display name |
| unit | VARCHAR(3) | — | — | Yes | — | kg, g, L, ml, pcs | — | Base quantity unit |
| reorder_level | DECIMAL(12,3) | — | — | Yes | — | >= 0 | 0 | Reorder threshold in base units |
| description | VARCHAR(255) | — | — | No | — | — | NULL | Optional description |

## suppliers

| Column | Type | PK | FK | NOT NULL | UNIQUE | CHECK | Default | Meaning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| supplier_id | INT UNSIGNED | Yes | — | Yes | PK | — | AUTO_INCREMENT | Supplier identifier |
| supplier_name | VARCHAR(120) | — | — | Yes | Yes | Trimmed length > 0 | — | Supplier display name |
| contact_person | VARCHAR(100) | — | — | No | — | — | NULL | Contact name |
| phone | VARCHAR(32) | — | — | No | — | — | NULL | Contact telephone |
| email | VARCHAR(254) | — | — | No | — | — | NULL | Contact email |
| address | VARCHAR(255) | — | — | No | — | — | NULL | Contact address |

## supplier_ingredients

| Column | Type | PK | FK | NOT NULL | UNIQUE | CHECK | Default | Meaning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| supplier_ingredient_id | INT UNSIGNED | Yes | — | Yes | PK | — | AUTO_INCREMENT | Catalog relationship identifier |
| supplier_id | INT UNSIGNED | — | suppliers.supplier_id | Yes | With ingredient_id | — | — | Offering supplier |
| ingredient_id | INT UNSIGNED | — | ingredients.ingredient_id | Yes | With supplier_id | — | — | Supplied ingredient |
| quoted_unit_price | DECIMAL(12,2) | — | — | Yes | — | >= 0 | — | Current CNY quote per base unit |

## purchases

| Column | Type | PK | FK | NOT NULL | UNIQUE | CHECK | Default | Meaning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| purchase_id | INT UNSIGNED | Yes | — | Yes | PK | — | AUTO_INCREMENT | Completed purchase identifier |
| purchase_reference | VARCHAR(40) | — | — | Yes | Yes | Trimmed length > 0 | — | Stable business reference |
| supplier_ingredient_id | INT UNSIGNED | — | supplier_ingredients.supplier_ingredient_id | Yes | — | — | — | Purchased catalog relationship |
| purchase_date | DATE | — | — | Yes | — | — | — | Receipt date |
| purchased_quantity | DECIMAL(12,3) | — | — | Yes | — | > 0 | — | Quantity received in the base unit |
| actual_unit_price | DECIMAL(12,2) | — | — | Yes | — | >= 0 | — | Historical CNY price per base unit |
| expiry_date | DATE | — | — | No | — | NULL or >= purchase_date | NULL | Optional last usable date |

## inventory_batches

| Column | Type | PK | FK | NOT NULL | UNIQUE | CHECK | Default | Meaning |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| batch_id | INT UNSIGNED | Yes | — | Yes | PK | — | AUTO_INCREMENT | Inventory batch identifier |
| purchase_id | INT UNSIGNED | — | purchases.purchase_id | Yes | Yes | — | — | Source receipt |
| remaining_quantity | DECIMAL(12,3) | — | — | Yes | — | >= 0 | — | Quantity remaining in the ingredient's base unit |

## Relationships and write rules

- Categories have zero or more ingredients. Suppliers and ingredients have zero or more catalog records each, expressing a many-to-many relationship. A catalog record has zero or more purchases.
- `uq_batch_purchase` allows at most one batch per purchase. `trg_purchase_create_batch` supplies one batch for every inserted purchase in the same transaction. The FK requires a purchase for every batch. Direct deletion of a batch could break the purchase-to-batch guarantee and is outside the application's available operations.
- Foreign keys restrict parent-key updates and parent deletes. Retrieve an inventory batch's ingredient via the purchase and the catalog, and its expiry directly from the purchase. Derive stock from quantities at query time.
- The provisional contract uses all suggested columns and adds no business fields or tables. The purchase reference is already in the preliminary design and supports unique receipt lookup. Price and quantity precision, expiry semantics, and referential restrictions are in the decision log and business rules.
