-- Migration: rename PAGADO -> CANCELADO
-- 1) Update existing rows
UPDATE credito SET estado = 'CANCELADO' WHERE estado = 'PAGADO';
UPDATE historial_estado SET estado_anterior = 'CANCELADO' WHERE estado_anterior = 'PAGADO';
UPDATE historial_estado SET estado_nuevo = 'CANCELADO' WHERE estado_nuevo = 'PAGADO';

-- 2) Alter ENUM definition for credito (if column exists and contains PAGADO enum)
SET @db = DATABASE();
SELECT COUNT(*) INTO @cnt FROM information_schema.columns
 WHERE table_schema = @db AND table_name = 'credito' AND column_name = 'estado';

-- If column exists, modify enum to include CANCELADO and remove PAGADO
-- We will attempt to set the ENUM to ('PENDIENTE','VENCIDO','CANCELADO')
SET @sql = NULL;
SELECT IF(@cnt > 0, CONCAT('ALTER TABLE credito MODIFY COLUMN estado ENUM(', "'PENDIENTE','VENCIDO','CANCELADO'",') DEFAULT \'PENDIENTE\''), 'SELECT 1') INTO @sql;
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- 3) Alter ENUM definition for historial_estado
SELECT COUNT(*) INTO @cnt FROM information_schema.columns
 WHERE table_schema = @db AND table_name = 'historial_estado' AND column_name = 'estado_anterior';

SET @sql = NULL;
SELECT IF(@cnt > 0, CONCAT('ALTER TABLE historial_estado MODIFY COLUMN estado_anterior ENUM(', "'PENDIENTE','VENCIDO','CANCELADO'",')'), 'SELECT 1') INTO @sql;
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

SELECT COUNT(*) INTO @cnt FROM information_schema.columns
 WHERE table_schema = @db AND table_name = 'historial_estado' AND column_name = 'estado_nuevo';

SET @sql = NULL;
SELECT IF(@cnt > 0, CONCAT('ALTER TABLE historial_estado MODIFY COLUMN estado_nuevo ENUM(', "'PENDIENTE','VENCIDO','CANCELADO'",')'), 'SELECT 1') INTO @sql;
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- Done
SELECT 'Migration 004 completed' as msg;
