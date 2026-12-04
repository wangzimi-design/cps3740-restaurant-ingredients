-- JOIN-01: INNER JOIN (Purchase receipts with supplier, ingredient, category, and batch stock)
SELECT
    p.purchase_reference,
    p.purchase_date,
    s.supplier_name,
    c.category_name,
    i.ingredient_name,
    p.purchased_quantity,
    b.remaining_quantity,
    i.unit,
    p.actual_unit_price
FROM purchases p
INNER JOIN supplier_ingredients si ON si.supplier_ingredient_id = p.supplier_ingredient_id
INNER JOIN suppliers s ON s.supplier_id = si.supplier_id
INNER JOIN ingredients i ON i.ingredient_id = si.ingredient_id
INNER JOIN categories c ON c.category_id = i.category_id
INNER JOIN inventory_batches b ON b.purchase_id = p.purchase_id
ORDER BY p.purchase_date DESC, p.purchase_id DESC;

-- JOIN-02: LEFT OUTER JOIN (All ingredients, including those without any supplier quote)
SELECT
    i.ingredient_id,
    i.ingredient_name,
    c.category_name,
    s.supplier_name,
    si.quoted_unit_price
FROM ingredients i
INNER JOIN categories c ON c.category_id = i.category_id
LEFT OUTER JOIN supplier_ingredients si ON si.ingredient_id = i.ingredient_id
LEFT OUTER JOIN suppliers s ON s.supplier_id = si.supplier_id
ORDER BY i.ingredient_id;

-- JOIN-03: RIGHT OUTER JOIN (All suppliers, including those with zero purchase receipts)
SELECT
    s.supplier_id,
    s.supplier_name,
    p.purchase_reference,
    p.purchase_date,
    p.purchased_quantity
FROM purchases p
INNER JOIN supplier_ingredients si ON si.supplier_ingredient_id = p.supplier_ingredient_id
RIGHT OUTER JOIN suppliers s ON s.supplier_id = si.supplier_id
ORDER BY s.supplier_id, p.purchase_date;-- Pending Professor Confirmation: internal target is 13 independent JOIN queries,
-- including at least five OUTER JOIN queries. Label each final query JOIN-01 onward.
-- Seed scenarios include ingredients with no suppliers and a supplier with no purchases.
