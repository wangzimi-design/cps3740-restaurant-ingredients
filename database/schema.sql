-- Select a new database before running this file in Workbench.
-- The initializer selects the configured database automatically.

CREATE TABLE categories (
    category_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    category_name VARCHAR(80) NOT NULL,
    description VARCHAR(255) NULL DEFAULT NULL,
    CONSTRAINT uq_category_name UNIQUE (category_name),
    CONSTRAINT ck_category_name CHECK (CHAR_LENGTH(TRIM(category_name)) > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE ingredients (
    ingredient_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    category_id INT UNSIGNED NOT NULL,
    ingredient_name VARCHAR(100) NOT NULL,
    unit VARCHAR(3) COLLATE utf8mb4_0900_as_cs NOT NULL,
    reorder_level DECIMAL(12,3) NOT NULL DEFAULT 0,
    description VARCHAR(255) NULL DEFAULT NULL,
    CONSTRAINT uq_ingredient_name UNIQUE (ingredient_name),
    CONSTRAINT ck_ingredient_name CHECK (CHAR_LENGTH(TRIM(ingredient_name)) > 0),
    CONSTRAINT ck_ingredient_unit CHECK (unit IN ('kg', 'g', 'L', 'ml', 'pcs')),
    CONSTRAINT ck_ingredient_reorder CHECK (reorder_level >= 0),
    CONSTRAINT fk_ingredient_category FOREIGN KEY (category_id) REFERENCES categories(category_id)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE suppliers (
    supplier_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    supplier_name VARCHAR(120) NOT NULL,
    contact_person VARCHAR(100) NULL DEFAULT NULL,
    phone VARCHAR(32) NULL DEFAULT NULL,
    email VARCHAR(254) NULL DEFAULT NULL,
    address VARCHAR(255) NULL DEFAULT NULL,
    CONSTRAINT uq_supplier_name UNIQUE (supplier_name),
    CONSTRAINT ck_supplier_name CHECK (CHAR_LENGTH(TRIM(supplier_name)) > 0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE supplier_ingredients (
    supplier_ingredient_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    supplier_id INT UNSIGNED NOT NULL,
    ingredient_id INT UNSIGNED NOT NULL,
    quoted_unit_price DECIMAL(12,2) NOT NULL,
    CONSTRAINT uq_supplier_ingredient UNIQUE (supplier_id, ingredient_id),
    CONSTRAINT ck_quoted_price CHECK (quoted_unit_price >= 0),
    CONSTRAINT fk_catalog_supplier FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id)
        ON DELETE RESTRICT ON UPDATE RESTRICT,
    CONSTRAINT fk_catalog_ingredient FOREIGN KEY (ingredient_id) REFERENCES ingredients(ingredient_id)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE purchases (
    purchase_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    purchase_reference VARCHAR(40) NOT NULL,
    supplier_ingredient_id INT UNSIGNED NOT NULL,
    purchase_date DATE NOT NULL,
    purchased_quantity DECIMAL(12,3) NOT NULL,
    actual_unit_price DECIMAL(12,2) NOT NULL,
    expiry_date DATE NULL DEFAULT NULL,
    CONSTRAINT uq_purchase_reference UNIQUE (purchase_reference),
    CONSTRAINT ck_purchase_reference CHECK (CHAR_LENGTH(TRIM(purchase_reference)) > 0),
    CONSTRAINT ck_purchase_quantity CHECK (purchased_quantity > 0),
    CONSTRAINT ck_purchase_price CHECK (actual_unit_price >= 0),
    CONSTRAINT ck_purchase_expiry CHECK (expiry_date IS NULL OR expiry_date >= purchase_date),
    CONSTRAINT fk_purchase_catalog FOREIGN KEY (supplier_ingredient_id)
        REFERENCES supplier_ingredients(supplier_ingredient_id) ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

CREATE TABLE inventory_batches (
    batch_id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    purchase_id INT UNSIGNED NOT NULL,
    remaining_quantity DECIMAL(12,3) NOT NULL,
    CONSTRAINT uq_batch_purchase UNIQUE (purchase_id),
    CONSTRAINT ck_batch_remaining CHECK (remaining_quantity >= 0),
    CONSTRAINT fk_batch_purchase FOREIGN KEY (purchase_id) REFERENCES purchases(purchase_id)
        ON DELETE RESTRICT ON UPDATE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
