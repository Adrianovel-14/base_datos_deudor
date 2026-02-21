-- Migration: drop correo column from deudor if it exists
-- Ejecutar con: mysql -u root -p -D gestion_deudores < migrations/003_drop_correo_deudor.sql

SET @stmt = (
  SELECT IF(
    COUNT(*) > 0,
    'ALTER TABLE deudor DROP COLUMN correo',
    'SELECT "no_column"'
  )
  FROM information_schema.COLUMNS
  WHERE TABLE_SCHEMA = 'gestion_deudores'
    AND TABLE_NAME = 'deudor'
    AND COLUMN_NAME = 'correo'
);

PREPARE s FROM @stmt;
EXECUTE s;
DEALLOCATE PREPARE s;
