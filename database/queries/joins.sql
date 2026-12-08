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
ORDER BY s.supplier_id, p.purchase_date;

-- JOIN-04: LEFT OUTER JOIN (Find categories that currently have NO ingredients assigned)
SELECT 
    c.category_id, 
    c.category_name, 
    i.ingredient_name
FROM categories c
LEFT OUTER JOIN ingredients i ON c.category_id = i.category_id
WHERE i.ingredient_id IS NULL;

-- JOIN-05: LEFT OUTER JOIN (Find supplier ingredients that have NEVER been purchased)
SELECT 
    si.supplier_ingredient_id,
    s.supplier_name,
    i.ingredient_name,
    si.quoted_unit_price
FROM supplier_ingredients si
INNER JOIN suppliers s ON s.supplier_id = si.supplier_id
INNER JOIN ingredients i ON i.ingredient_id = si.ingredient_id
LEFT OUTER JOIN purchases p ON p.supplier_ingredient_id = si.supplier_ingredient_id
WHERE p.purchase_id IS NULL;

-- JOIN-06: FULL OUTER JOIN simulation using UNION (All suppliers and all ingredients catalog comparison)
SELECT 
    s.supplier_name, 
    i.ingredient_name, 
    si.quoted_unit_price
FROM suppliers s
LEFT OUTER JOIN supplier_ingredients si ON s.supplier_id = si.supplier_id
LEFT OUTER JOIN ingredients i ON si.ingredient_id = i.ingredient_id
UNION
SELECT 
    s.supplier_name, 
    i.ingredient_name, 
    si.quoted_unit_price
FROM ingredients i
LEFT OUTER JOIN supplier_ingredients si ON i.ingredient_id = si.ingredient_id
LEFT OUTER JOIN suppliers s ON si.supplier_id = s.supplier_id;