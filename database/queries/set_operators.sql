-- SET-01: UNION (Ingredients with multiple suppliers OR active stock)
SELECT i.ingredient_id, i.ingredient_name
FROM ingredients i
JOIN supplier_ingredients si ON si.ingredient_id = i.ingredient_id
GROUP BY i.ingredient_id, i.ingredient_name
HAVING COUNT(*) > 1
UNION
SELECT i.ingredient_id, i.ingredient_name
FROM ingredients i
JOIN supplier_ingredients si ON si.ingredient_id = i.ingredient_id
JOIN purchases p ON p.supplier_ingredient_id = si.supplier_ingredient_id
JOIN inventory_batches b ON b.purchase_id = p.purchase_id
WHERE b.remaining_quantity > 0
ORDER BY ingredient_id;

-- SET-02: INTERSECT (Ingredients that BOTH have a supplier quote AND remaining stock > 0)
SELECT i.ingredient_id, i.ingredient_name
FROM ingredients i
JOIN supplier_ingredients si ON si.ingredient_id = i.ingredient_id
INTERSECT
SELECT i.ingredient_id, i.ingredient_name
FROM ingredients i
JOIN supplier_ingredients si ON si.ingredient_id = i.ingredient_id
JOIN purchases p ON p.supplier_ingredient_id = si.supplier_ingredient_id
JOIN inventory_batches b ON b.purchase_id = p.purchase_id
WHERE b.remaining_quantity > 0
ORDER BY ingredient_id;

-- SET-03: EXCEPT (MySQL equivalent of MINUS: Ingredients with no inventory batch yet)
SELECT ingredient_id, ingredient_name
FROM ingredients
EXCEPT
SELECT DISTINCT i.ingredient_id, i.ingredient_name
FROM ingredients i
JOIN supplier_ingredients si ON si.ingredient_id = i.ingredient_id
JOIN purchases p ON p.supplier_ingredient_id = si.supplier_ingredient_id
JOIN inventory_batches b ON b.purchase_id = p.purchase_id
ORDER BY ingredient_id;-- Pending: SET-01 UNION, SET-02 INTERSECT, and SET-03 set difference.
-- MySQL 8.0.31 and later support INTERSECT and EXCEPT. Use EXCEPT for the MINUS requirement.
-- For older supported servers, use DISTINCT with EXISTS or NOT EXISTS on non-null IDs.
