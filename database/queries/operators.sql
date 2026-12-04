-- OP-01: Ingredients measured by weight units.
SELECT ingredient_id, ingredient_name, unit
FROM ingredients
WHERE unit IN ('kg', 'g')
ORDER BY ingredient_id;

-- OP-02: Purchases expiring in the proposed warning window.
SELECT purchase_reference, expiry_date
FROM purchases
WHERE expiry_date BETWEEN CURRENT_DATE() AND CURRENT_DATE() + INTERVAL 3 DAY
ORDER BY expiry_date, purchase_reference;

-- OP-03: Ingredients whose names begin with M.
SELECT ingredient_id, ingredient_name
FROM ingredients
WHERE ingredient_name LIKE 'M%'
ORDER BY ingredient_id;
