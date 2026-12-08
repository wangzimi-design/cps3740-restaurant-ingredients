-- AGG-01: Active stock summary by category (only categories with at least 1 batch)
SELECT
    c.category_name,
    COUNT(b.batch_id) AS batch_count,
    SUM(b.remaining_quantity) AS total_remaining_quantity
FROM categories c
JOIN ingredients i ON i.category_id = c.category_id
JOIN supplier_ingredients si ON si.ingredient_id = i.ingredient_id
JOIN purchases p ON p.supplier_ingredient_id = si.supplier_ingredient_id
JOIN inventory_batches b ON b.purchase_id = p.purchase_id
GROUP BY c.category_id, c.category_name
HAVING COUNT(b.batch_id) >= 1
ORDER BY total_remaining_quantity DESC;

-- AGG-02: Procurement spend by supplier (only suppliers with total spend >= 50 CNY)
SELECT
    s.supplier_name,
    COUNT(p.purchase_id) AS receipt_count,
    SUM(p.purchased_quantity * p.actual_unit_price) AS total_spend_cny
FROM suppliers s
JOIN supplier_ingredients si ON si.supplier_id = s.supplier_id
JOIN purchases p ON p.supplier_ingredient_id = si.supplier_ingredient_id
GROUP BY s.supplier_id, s.supplier_name
HAVING SUM(p.purchased_quantity * p.actual_unit_price) >= 50.00
ORDER BY total_spend_cny DESC;-- Pending: add two independent queries that each use GROUP BY and HAVING.
-- Suggested subjects: suppliers per ingredient and purchase totals per supplier.
