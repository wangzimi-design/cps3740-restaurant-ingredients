CREATE TRIGGER trg_purchase_create_batch
AFTER INSERT ON purchases
FOR EACH ROW
    INSERT INTO inventory_batches (purchase_id, remaining_quantity)
    VALUES (NEW.purchase_id, NEW.purchased_quantity);
