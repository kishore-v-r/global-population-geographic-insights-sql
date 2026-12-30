-- ============================================================
-- 09_triggers_audit_log.sql — tracking data changes with triggers
-- MySQL version below; the SQLite version (identical logic) is
-- created by analysis.py in data/world.db and is tested there on a
-- throwaway copy (insert + update + delete -> 4 audit rows).
-- ============================================================
USE world;

-- Audit log table: every population change is recorded here
CREATE TABLE IF NOT EXISTS population_audit_log (
    audit_id   INT AUTO_INCREMENT PRIMARY KEY,
    table_name VARCHAR(30) NOT NULL,
    record_key VARCHAR(30) NOT NULL,
    action     ENUM('INSERT','UPDATE','DELETE') NOT NULL,
    old_value  VARCHAR(255),
    new_value  VARCHAR(255),
    changed_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

DELIMITER //

DROP TRIGGER IF EXISTS trg_country_population_update //
CREATE TRIGGER trg_country_population_update
AFTER UPDATE ON country
FOR EACH ROW
BEGIN
    IF OLD.Population <> NEW.Population THEN
        INSERT INTO population_audit_log
            (table_name, record_key, action, old_value, new_value)
        VALUES ('country', NEW.Code, 'UPDATE',
                CAST(OLD.Population AS CHAR), CAST(NEW.Population AS CHAR));
    END IF;
END //

DROP TRIGGER IF EXISTS trg_city_insert //
CREATE TRIGGER trg_city_insert
AFTER INSERT ON city
FOR EACH ROW
BEGIN
    INSERT INTO population_audit_log
        (table_name, record_key, action, old_value, new_value)
    VALUES ('city', CAST(NEW.ID AS CHAR), 'INSERT', NULL,
            CONCAT(NEW.Name, ' (', NEW.CountryCode, '): ', NEW.Population));
END //

DROP TRIGGER IF EXISTS trg_city_population_update //
CREATE TRIGGER trg_city_population_update
AFTER UPDATE ON city
FOR EACH ROW
BEGIN
    IF OLD.Population <> NEW.Population THEN
        INSERT INTO population_audit_log
            (table_name, record_key, action, old_value, new_value)
        VALUES ('city', CAST(NEW.ID AS CHAR), 'UPDATE',
                CAST(OLD.Population AS CHAR), CAST(NEW.Population AS CHAR));
    END IF;
END //

DROP TRIGGER IF EXISTS trg_city_delete //
CREATE TRIGGER trg_city_delete
AFTER DELETE ON city
FOR EACH ROW
BEGIN
    INSERT INTO population_audit_log
        (table_name, record_key, action, old_value, new_value)
    VALUES ('city', CAST(OLD.ID AS CHAR), 'DELETE',
            CONCAT(OLD.Name, ' (', OLD.CountryCode, '): ', OLD.Population),
            NULL);
END //

DELIMITER ;

-- Test the triggers (then clean up the test row)
INSERT INTO city (Name, CountryCode, District, Population)
VALUES ('Testville', 'IND', 'Test District', 123456);
UPDATE city SET Population = 130000 WHERE Name = 'Testville';
UPDATE country SET Population = Population + 1 WHERE Code = 'IND';
DELETE FROM city WHERE Name = 'Testville';

SELECT * FROM population_audit_log ORDER BY audit_id;
