BEGIN;
DO $$
BEGIN
    BEGIN
        INSERT INTO lr44_lab.backup_test (description)
        VALUES (NULL);
        RAISE EXCEPTION 'NOT NULL verification: FAIL';
    EXCEPTION
        WHEN not_null_violation THEN
            RAISE NOTICE 'NOT NULL verification: PASS';
    END;
END
$$;
ROLLBACK;
