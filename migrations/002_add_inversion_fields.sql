-- Migration: add persistent inversion and interes_inversion fields to credito
-- Añadir columna 'inversion' si no existe (compatible con MySQL < 8 que no soporta ADD COLUMN IF NOT EXISTS)
SET @exists := (
    SELECT COUNT(*) FROM information_schema.columns
    WHERE table_schema = DATABASE() AND table_name = 'credito' AND column_name = 'inversion'
);
SET @sql := IF(@exists = 0,
    'ALTER TABLE credito ADD COLUMN inversion DECIMAL(12,2) NOT NULL DEFAULT 0.00',
    'SELECT "column inversion already exists"'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- Añadir columna 'interes_inversion' si no existe
SET @exists := (
    SELECT COUNT(*) FROM information_schema.columns
    WHERE table_schema = DATABASE() AND table_name = 'credito' AND column_name = 'interes_inversion'
);
SET @sql := IF(@exists = 0,
    'ALTER TABLE credito ADD COLUMN interes_inversion DECIMAL(12,2) NOT NULL DEFAULT 0.00',
    'SELECT "column interes_inversion already exists"'
);
PREPARE stmt FROM @sql;
EXECUTE stmt;
DEALLOCATE PREPARE stmt;

-- Backfill existing rows: set inversion = monto when inversion is zero or null
UPDATE credito SET inversion = monto WHERE inversion = 0.00 OR inversion IS NULL;
