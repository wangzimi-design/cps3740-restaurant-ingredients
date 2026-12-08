DROP PROCEDURE IF EXISTS sp_inventory_valuation_report;

CREATE PROCEDURE sp_inventory_valuation_report()
BEGIN
    DECLARE v_done INT DEFAULT 0;
    DECLARE v_qty DECIMAL(12,3);
    DECLARE v_price DECIMAL(12,2);
    DECLARE v_total_batches INT DEFAULT 0;
    DECLARE v_total_value DECIMAL(14,2) DEFAULT 0.00;

    DECLARE cur_batches CURSOR FOR
        SELECT b.remaining_quantity, p.actual_unit_price
        FROM inventory_batches b
        JOIN purchases p ON p.purchase_id = b.purchase_id
        WHERE b.remaining_quantity > 0;

    DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_done = 1;

    OPEN cur_batches;
    read_loop: LOOP
        FETCH cur_batches INTO v_qty, v_price;
        IF v_done = 1 THEN
            LEAVE read_loop;
        END IF;
        SET v_total_batches = v_total_batches + 1;
        SET v_total_value = v_total_value + (v_qty * v_price);
    END LOOP;
    CLOSE cur_batches;

    SELECT v_total_batches AS active_batches, v_total_value AS total_inventory_value_cny;
END;