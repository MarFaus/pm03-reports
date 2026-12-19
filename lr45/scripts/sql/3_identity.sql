BEGIN;
DO $$
DECLARE
    previous_max INTEGER;
    new_id INTEGER;
BEGIN
    SELECT COALESCE(MAX(id), 0) INTO previous_max
    FROM lr44_lab.backup_test;

    INSERT INTO lr44_lab.backup_test (description)
    VALUES ('LR45 identity verification')
    RETURNING id INTO new_id;

    IF new_id <= previous_max THEN
        RAISE EXCEPTION 'Identity verification: FAIL';
    END IF;

    RAISE NOTICE 'Identity verification: PASS, new id = %', new_id;
END
$$;
ROLLBACK;
