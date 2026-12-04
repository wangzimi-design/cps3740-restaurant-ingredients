CREATE OR REPLACE VIEW v_inventory_batch_details AS
SELECT
    b.batch_id,
    i.ingredient_id,
    i.ingredient_name,
    c.category_id,
    c.category_name,
    i.unit,
    b.remaining_quantity,
    i.reorder_level,
    p.purchase_id,
    p.purchase_reference,
    p.purchase_date,
    p.expiry_date,
    DATEDIFF(p.expiry_date, p.purchase_date) AS shelf_life_days,
    p.actual_unit_price,
    s.supplier_id,
    s.supplier_name
FROM inventory_batches b
JOIN purchases p ON p.purchase_id = b.purchase_id
JOIN supplier_ingredients si ON si.supplier_ingredient_id = p.supplier_ingredient_id
JOIN ingredients i ON i.ingredient_id = si.ingredient_id
JOIN categories c ON c.category_id = i.category_id
JOIN suppliers s ON s.supplier_id = si.supplier_id;

CREATE OR REPLACE VIEW v_expired_or_expiring_batches AS
SELECT
    batch_id,
    ingredient_name,
    category_name,
    remaining_quantity,
    unit,
    purchase_date,
    expiry_date,
    DATEDIFF(expiry_date, CURRENT_DATE()) AS days_until_expiry,
    supplier_name
FROM v_inventory_batch_details
WHERE expiry_date IS NOT NULL
  AND expiry_date <= DATE_ADD(CURRENT_DATE(), INTERVAL 3 DAY)
  AND remaining_quantity > 0;

CREATE OR REPLACE VIEW v_low_stock_ingredients AS
SELECT
    i.ingredient_id,
    i.ingredient_name,
    c.category_name,
    i.unit,
    i.reorder_level,
    COALESCE(SUM(
        CASE
            WHEN p.expiry_date IS NULL OR p.expiry_date >= CURRENT_DATE() THEN b.remaining_quantity
            ELSE 0
        END
    ), 0) AS available_quantity
FROM ingredients i
JOIN categories c ON c.category_id = i.category_id
LEFT JOIN supplier_ingredients si ON si.ingredient_id = i.ingredient_id
LEFT JOIN purchases p ON p.supplier_ingredient_id = si.supplier_ingredient_id
LEFT JOIN inventory_batches b ON b.purchase_id = p.purchase_id
GROUP BY i.ingredient_id, i.ingredient_name, c.category_name, i.unit, i.reorder_level
HAVING available_quantity <= i.reorder_level;-- Pending: create two views, each combining two or three tables.
-- Suggested subjects: supplier catalog detail and batch expiry detail.
