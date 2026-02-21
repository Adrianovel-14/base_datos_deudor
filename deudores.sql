-- ------------------------------------------------------
-- BASE DE DATOS: gestion_deudores
-- ------------------------------------------------------

CREATE DATABASE IF NOT EXISTS gestion_deudores;
USE gestion_deudores;

-- ------------------------------------------------------
-- 1. DEUDOR
-- ------------------------------------------------------
CREATE TABLE deudor (
    codigo_deudor INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    documento VARCHAR(20),
    telefono VARCHAR(20),
    correo VARCHAR(100),
    direccion VARCHAR(200),
    estado ENUM('ACTIVO','INACTIVO') DEFAULT 'ACTIVO'
);

-- Índices solicitados
CREATE INDEX idx_deudor_nombre ON deudor(nombre);
CREATE INDEX idx_deudor_documento ON deudor(documento);

-- Otros índices recomendados
CREATE INDEX idx_deudor_estado ON deudor(estado);

-- ------------------------------------------------------
-- 2. CREDITO
-- ------------------------------------------------------
CREATE TABLE credito (
    codigo_credito INT AUTO_INCREMENT PRIMARY KEY,
    codigo_deudor INT NOT NULL,
    monto DECIMAL(10,2) NOT NULL,
    saldo DECIMAL(10,2) NOT NULL,
    descripcion TEXT,
    fecha_registro DATE NOT NULL,
    fecha_vencimiento DATE NOT NULL,
    estado ENUM('PENDIENTE','VENCIDO','PAGADO') DEFAULT 'PENDIENTE',
    FOREIGN KEY (codigo_deudor) REFERENCES deudor(codigo_deudor)
);

-- Índices recomendados
CREATE INDEX idx_credito_codigo_deudor ON credito(codigo_deudor);
CREATE INDEX idx_credito_estado ON credito(estado);
CREATE INDEX idx_credito_fecha_venc ON credito(fecha_vencimiento);
CREATE INDEX idx_credito_fecha_registro ON credito(fecha_registro);

-- ------------------------------------------------------
-- 3. PAGO
-- ------------------------------------------------------
CREATE TABLE pago (
    codigo_pago INT AUTO_INCREMENT PRIMARY KEY,
    codigo_credito INT NOT NULL,
    monto DECIMAL(10,2) NOT NULL,
    fecha_pago DATETIME DEFAULT CURRENT_TIMESTAMP,
    metodo_pago ENUM('EFECTIVO','TRANSFERENCIA','OTRO') DEFAULT 'EFECTIVO',
    observacion TEXT,
    FOREIGN KEY (codigo_credito) REFERENCES credito(codigo_credito)
);

-- Índices recomendados
CREATE INDEX idx_pago_credito ON pago(codigo_credito);
CREATE INDEX idx_pago_fecha ON pago(fecha_pago);
CREATE INDEX idx_pago_metodo ON pago(metodo_pago);

-- ------------------------------------------------------
-- 4. HISTORIAL ESTADO
-- ------------------------------------------------------
CREATE TABLE historial_estado (
    codigo_historial INT AUTO_INCREMENT PRIMARY KEY,
    codigo_credito INT NOT NULL,
    estado_anterior ENUM('PENDIENTE','VENCIDO','PAGADO'),
    estado_nuevo ENUM('PENDIENTE','VENCIDO','PAGADO'),
    fecha_cambio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (codigo_credito) REFERENCES credito(codigo_credito)
);

-- Índices recomendados
CREATE INDEX idx_historial_credito ON historial_estado(codigo_credito);
CREATE INDEX idx_historial_fecha ON historial_estado(fecha_cambio);
CREATE INDEX idx_historial_estado_nuevo ON historial_estado(estado_nuevo);
