-- NESTED-01: Catalog quotes more expensive than the overall average quoted price
SELECT
    si.supplier_ingredient_id,
    s.supplier_name,
    i.ingredient_name,
    si.quoted_unit_price
FROM supplier_ingredients si
JOIN suppliers s ON s.supplier_id = si.supplier_id
JOIN ingredients i ON i.ingredient_id = si.ingredient_id
WHERE si.quoted_unit_price > (
    SELECT AVG(quoted_unit_price) FROM supplier_ingredients
)
ORDER BY si.quoted_unit_price DESC;

-- NESTED-02: Suppliers that have no completed purchase receipts
SELECT supplier_id, supplier_name, phone, email
FROM suppliers
WHERE supplier_id NOT IN (
    SELECT DISTINCT si.supplier_id
    FROM supplier_ingredients si
    JOIN purchases p ON p.supplier_ingredient_id = si.supplier_ingredient_id
)
ORDER BY supplier_id;

-- NESTED-03: Purchase receipts with purchased quantity above the average receipt quantity
SELECT purchase_id, purchase_reference, purchase_date, purchased_quantity, actual_unit_price
FROM purchases
WHERE purchased_quantity > (
    SELECT AVG(purchased_quantity) FROM purchases
)
ORDER BY purchased_quantity DESC;-- Pending: add three independent nested queries with labeled inner and outer queries.
-- Use catalog coverage, stock availability, or purchase cost as subjects.
