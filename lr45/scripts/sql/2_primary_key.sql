BEGIN;
DO $$
DECLARE
    existing_id INTEGER;
BEGIN
    SELECT MIN(id) INTO existing_id
    FROM lr44_lab.backup_test;

    IF existing_id IS NULL THEN
        RAISE EXCEPTION 'Primary key verification requires data';
    END IF;

    BEGIN
        INSERT INTO lr44_lab.backup_test (id, description)
        OVERRIDING SYSTEM VALUE
        VALUES (existing_id, 'Duplicate key test');
        RAISE EXCEPTION 'Primary key verification: FAIL';
    EXCEPTION
        WHEN unique_violation THEN
            RAISE NOTICE 'Primary key verification: PASS';
    END;
END
$$;
ROLLBACK;
