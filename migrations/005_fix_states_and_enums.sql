-- Migration: normalize states and set ENUMs to ('VIGENTE','VENCIDO','CANCELADO')
-- Usage: mysql -u root -p -D gestion_deudores < migrations/005_fix_states_and_enums.sql
-- WARNING: Make a DB backup before running migrations.

-- 0) Safety: show current distinct estados
SELECT 'Before - distinct estados in credito' AS info;
SELECT DISTINCT estado FROM credito;

-- 1) Normalize textual values present in rows
UPDATE credito SET estado = 'CANCELADO' WHERE estado = 'PAGADO';
UPDATE credito SET estado = 'VIGENTE' WHERE estado = 'PENDIENTE';

UPDATE historial_estado SET estado_anterior = 'CANCELADO' WHERE estado_anterior = 'PAGADO';
UPDATE historial_estado SET estado_nuevo = 'CANCELADO' WHERE estado_nuevo = 'PAGADO';
UPDATE historial_estado SET estado_anterior = 'VIGENTE' WHERE estado_anterior = 'PENDIENTE';
UPDATE historial_estado SET estado_nuevo = 'VIGENTE' WHERE estado_nuevo = 'PENDIENTE';

-- 2) Ensure no unexpected values remain (inspect)
SELECT 'After normalization - distinct estados in credito' AS info;
SELECT DISTINCT estado FROM credito;
SELECT 'Distinct estados in historial_estado.estado_anterior' AS info;
SELECT DISTINCT estado_anterior FROM historial_estado;
SELECT 'Distinct estados in historial_estado.estado_nuevo' AS info;
SELECT DISTINCT estado_nuevo FROM historial_estado;

-- 3) Alter credito.estado to the new ENUM set (only if column exists)
SET @db = DATABASE();
SELECT COUNT(*) INTO @cnt FROM information_schema.columns
 WHERE table_schema = @db AND table_name = 'credito' AND column_name = 'estado';

SET @sql = IF(@cnt > 0,
    "ALTER TABLE credito MODIFY COLUMN estado ENUM('VIGENTE','VENCIDO','CANCELADO') NOT NULL DEFAULT 'VIGENTE'",
    "SELECT 'no_column'");
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 4) Alter historial_estado columns to the new ENUM set (if exist)
SELECT COUNT(*) INTO @cnt FROM information_schema.columns
 WHERE table_schema = @db AND table_name = 'historial_estado' AND column_name = 'estado_anterior';
SET @sql = IF(@cnt > 0,
    "ALTER TABLE historial_estado MODIFY COLUMN estado_anterior ENUM('VIGENTE','VENCIDO','CANCELADO')",
    "SELECT 'no_column'");
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

SELECT COUNT(*) INTO @cnt FROM information_schema.columns
 WHERE table_schema = @db AND table_name = 'historial_estado' AND column_name = 'estado_nuevo';
SET @sql = IF(@cnt > 0,
    "ALTER TABLE historial_estado MODIFY COLUMN estado_nuevo ENUM('VIGENTE','VENCIDO','CANCELADO')",
    "SELECT 'no_column'");
PREPARE stmt FROM @sql; EXECUTE stmt; DEALLOCATE PREPARE stmt;

-- 5) Final check
SELECT 'Final - distinct estados in credito' AS info;
SELECT DISTINCT estado FROM credito;
SELECT 'Final - distinct estados in historial_estado.estado_anterior' AS info;
SELECT DISTINCT estado_anterior FROM historial_estado;
SELECT 'Final - distinct estados in historial_estado.estado_nuevo' AS info;
SELECT DISTINCT estado_nuevo FROM historial_estado;

SELECT 'Migration 005 completed' as msg;
