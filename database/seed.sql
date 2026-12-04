-- Run only for a freshly initialized schema with the procurement trigger installed.
INSERT INTO categories (category_id, category_name, description) VALUES
    (1, 'Produce', 'Fresh vegetables and herbs'),
    (2, 'Pantry', 'Dry and shelf-stable ingredients'),
    (3, 'Dairy', 'Chilled dairy products'),
    (4, 'Spices', 'Seasonings');

INSERT INTO ingredients (ingredient_id, category_id, ingredient_name, unit, reorder_level) VALUES
    (1, 1, 'Tomatoes', 'kg', 4),
    (2, 1, 'Basil', 'g', 100),
    (3, 2, 'Rice', 'kg', 12),
    (4, 3, 'Milk', 'L', 8),
    (5, 1, 'Mint', 'g', 80),
    (6, 4, 'White Pepper', 'g', 50);

INSERT INTO suppliers (supplier_id, supplier_name, contact_person, email) VALUES
    (1, 'Green Market', 'Jin Liu', 'green@example.test'),
    (2, 'River Farm', 'Mei Chen', 'river@example.test'),
    (3, 'City Dry Goods', 'Wei Wang', 'city@example.test'),
    (4, 'North Dairy', 'Lin Zhao', 'north@example.test');

INSERT INTO supplier_ingredients (supplier_ingredient_id, supplier_id, ingredient_id, quoted_unit_price) VALUES
    (1, 1, 1, 8.20), (2, 2, 1, 7.80), (3, 1, 2, 0.19), (4, 3, 3, 6.25), (5, 4, 4, 10.80);

-- The trigger creates these five batches. Relative dates are evaluated once per initialization.
INSERT INTO purchases (purchase_id, purchase_reference, supplier_ingredient_id, purchase_date,
                       purchased_quantity, actual_unit_price, expiry_date) VALUES
    (1, 'DEMO-001', 1, CURRENT_DATE() - INTERVAL 1 DAY, 12, 8.00, CURRENT_DATE() + INTERVAL 6 DAY),
    (2, 'DEMO-002', 2, CURRENT_DATE() - INTERVAL 3 DAY, 7, 7.60, CURRENT_DATE() + INTERVAL 2 DAY),
    (3, 'DEMO-003', 3, CURRENT_DATE() - INTERVAL 8 DAY, 200, 0.18, CURRENT_DATE() - INTERVAL 2 DAY),
    (4, 'DEMO-004', 4, CURRENT_DATE() - INTERVAL 12 DAY, 25, 6.10, NULL),
    (5, 'DEMO-005', 1, CURRENT_DATE() - INTERVAL 1 DAY, 3, 8.10, CURRENT_DATE() + INTERVAL 8 DAY);

UPDATE inventory_batches SET remaining_quantity = 0 WHERE purchase_id = 5;
