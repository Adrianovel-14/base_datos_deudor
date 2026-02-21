-- Migration 006: Safe ENUM replacement for estado fields
-- This script creates new enum columns, copies normalized values, then swaps columns.
-- Usage: mysql -u root -p -D gestion_deudores < migrations/006_safe_enum_replace.sql
-- WARNING: Backup your DB before running.

SELECT 'Starting safe enum replace for credito.estado and historial_estado.*' as info;

-- 1) credito: add temporary column
ALTER TABLE credito ADD COLUMN estado_new ENUM('VIGENTE','VENCIDO','CANCELADO') NULL DEFAULT 'VIGENTE';

-- 2) normalize and copy values into new column using safe CASE mapping
UPDATE credito SET estado_new = CASE
    WHEN estado IN ('PAGADO','CANCELADO') THEN 'CANCELADO'
    WHEN estado IN ('PENDIENTE','VIGENTE') THEN 'VIGENTE'
    WHEN estado = 'VENCIDO' THEN 'VENCIDO'
    ELSE 'VIGENTE' END;

-- 3) Verify distinct values after copy (safety check)
SELECT 'Distinct in estado_new' as info; SELECT DISTINCT estado_new FROM credito;

-- 4) Drop old column and rename new
ALTER TABLE credito DROP COLUMN estado, CHANGE COLUMN estado_new estado ENUM('VIGENTE','VENCIDO','CANCELADO') NOT NULL DEFAULT 'VIGENTE';

-- 5) historial_estado: handle estado_anterior
ALTER TABLE historial_estado ADD COLUMN estado_anterior_new ENUM('VIGENTE','VENCIDO','CANCELADO') NULL;
UPDATE historial_estado SET estado_anterior_new = CASE
    WHEN estado_anterior IN ('PAGADO','CANCELADO') THEN 'CANCELADO'
    WHEN estado_anterior IN ('PENDIENTE','VIGENTE') THEN 'VIGENTE'
    WHEN estado_anterior = 'VENCIDO' THEN 'VENCIDO'
    ELSE 'VIGENTE' END;
SELECT 'Distinct historial.estado_anterior_new' as info; SELECT DISTINCT estado_anterior_new FROM historial_estado;
ALTER TABLE historial_estado DROP COLUMN estado_anterior, CHANGE COLUMN estado_anterior_new estado_anterior ENUM('VIGENTE','VENCIDO','CANCELADO');

-- 6) historial_estado: handle estado_nuevo
ALTER TABLE historial_estado ADD COLUMN estado_nuevo_new ENUM('VIGENTE','VENCIDO','CANCELADO') NULL;
UPDATE historial_estado SET estado_nuevo_new = CASE
    WHEN estado_nuevo IN ('PAGADO','CANCELADO') THEN 'CANCELADO'
    WHEN estado_nuevo IN ('PENDIENTE','VIGENTE') THEN 'VIGENTE'
    WHEN estado_nuevo = 'VENCIDO' THEN 'VENCIDO'
    ELSE 'VIGENTE' END;
SELECT 'Distinct historial.estado_nuevo_new' as info; SELECT DISTINCT estado_nuevo_new FROM historial_estado;
ALTER TABLE historial_estado DROP COLUMN estado_nuevo, CHANGE COLUMN estado_nuevo_new estado_nuevo ENUM('VIGENTE','VENCIDO','CANCELADO');

SELECT 'Safe enum replace completed' as msg;
