-- Run only in the local campusaid_dev Query Tool. Synthetic demonstration data only.
BEGIN READ ONLY;
SELECT current_database(), current_user, host(inet_server_addr()) AS server;
SELECT count(*) AS application_tables
FROM information_schema.tables
WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
  AND table_name <> 'alembic_version';
SELECT count(*) AS application_fields FROM information_schema.columns
WHERE table_schema = 'public' AND table_name <> 'alembic_version';
SELECT count(*) AS foreign_keys FROM information_schema.table_constraints
WHERE constraint_schema = 'public' AND constraint_type = 'FOREIGN KEY';
SELECT version_num FROM public.alembic_version;
SELECT table_name, column_name, data_type, is_nullable, column_default
FROM information_schema.columns
WHERE table_schema = 'public' AND table_name <> 'alembic_version'
ORDER BY table_name, ordinal_position;
-- Before/after a demonstration submission: row counts, without exposing private text.
SELECT schemaname, relname AS table_name, n_live_tup AS estimated_rows
FROM pg_stat_user_tables WHERE schemaname = 'public' ORDER BY relname;
-- n_live_tup is an estimate; use SELECT count(*) FROM public.<chosen_table>
-- for an exact count, using a table name inspected above.
COMMIT;
