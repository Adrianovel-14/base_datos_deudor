# -*- coding: utf-8 -*-
"""
Script para insertar datos de prueba en la base de datos
"""

import mysql.connector
from datetime import date, timedelta

# Configuración de conexión
config = {
    'host': 'localhost',
    'port': 3306,
    'user': 'root',
    'password': '1234',
    'database': 'gestion_deudores'
}

def insert_test_data():
    """Inserta datos de prueba"""
    
    try:
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        
        print("Conectado a la base de datos...")
        
        # Limpiar datos existentes (en orden por las FK)
        print("Limpiando datos existentes...")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 0")
        cursor.execute("TRUNCATE TABLE pago")
        cursor.execute("TRUNCATE TABLE historial_estado")
        cursor.execute("TRUNCATE TABLE credito")
        cursor.execute("TRUNCATE TABLE deudor")
        cursor.execute("SET FOREIGN_KEY_CHECKS = 1")
        conn.commit()
        
        # Insertar deudores
        print("Insertando deudores...")
        deudores = [
            ("Juan Pérez", "12345678", "+34 612 345 678", "Calle Mayor 123, Madrid", "ACTIVO"),
            ("María García", "87654321", "+34 623 456 789", "Avenida Principal 456, Barcelona", "ACTIVO"),
            ("Carlos López", "11223344", "+34 634 567 890", "Plaza Central 789, Valencia", "ACTIVO"),
            ("Ana Martínez", "44332211", "+34 645 678 901", "Calle Nueva 321, Sevilla", "ACTIVO"),
            ("Pedro Sánchez", "55667788", "+34 656 789 012", "Paseo del Prado 654, Madrid", "INACTIVO"),
        ]

        for deudor in deudores:
            cursor.execute("""
                INSERT INTO deudor (nombre, documento, telefono, direccion, estado)
                VALUES (%s, %s, %s, %s, %s)
            """, deudor)
        
        conn.commit()
        print(f"  ✓ {len(deudores)} deudores insertados")
        
        # Insertar créditos
        print("Insertando créditos...")
        hoy = date.today()
        
        creditos = [
            # (codigo_deudor, monto, saldo, descripcion, fecha_registro, fecha_vencimiento, estado)
            (1, 1500.00, 1500.00, "Préstamo personal", hoy - timedelta(days=30), hoy + timedelta(days=60), "PENDIENTE"),
            (1, 500.00, 0.00, "Compra de electrodomésticos", hoy - timedelta(days=90), hoy - timedelta(days=30), "CANCELADO"),
            (2, 2500.00, 2500.00, "Crédito de consumo", hoy - timedelta(days=45), hoy - timedelta(days=15), "VENCIDO"),
            (3, 700.00, 700.00, "Préstamo rápido", hoy - timedelta(days=10), hoy + timedelta(days=50), "PENDIENTE"),
            (4, 3000.00, 1800.00, "Financiación vehículo", hoy - timedelta(days=60), hoy + timedelta(days=120), "PENDIENTE"),
            (4, 800.00, 800.00, "Préstamo urgente", hoy - timedelta(days=20), hoy - timedelta(days=5), "VENCIDO"),
        ]
        
        for credito in creditos:
            cursor.execute("""
                INSERT INTO credito (codigo_deudor, monto, saldo, descripcion, fecha_registro, fecha_vencimiento, estado)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, credito)
        
        conn.commit()
        print(f"  ✓ {len(creditos)} créditos insertados")
        
        # Insertar algunos pagos
        print("Insertando pagos...")
        pagos = [
            # (codigo_credito, monto, metodo_pago, observacion)
            (2, 250.00, "EFECTIVO", "Primer pago"),
            (2, 250.00, "TRANSFERENCIA", "Segundo pago - completado"),
            (5, 600.00, "TRANSFERENCIA", "Pago parcial"),
            (5, 600.00, "EFECTIVO", "Segundo pago parcial"),
        ]
        
        for pago in pagos:
            cursor.execute("""
                INSERT INTO pago (codigo_credito, monto, metodo_pago, observacion)
                VALUES (%s, %s, %s, %s)
            """, pago)
        
        conn.commit()
        print(f"  ✓ {len(pagos)} pagos insertados")
        
        # Mostrar resumen
        print("\n" + "="*50)
        print("RESUMEN DE DATOS INSERTADOS")
        print("="*50)
        
        cursor.execute("SELECT COUNT(*) FROM deudor")
        print(f"Total Deudores: {cursor.fetchone()[0]}")
        
        cursor.execute("SELECT COUNT(*) FROM credito WHERE estado = 'PENDIENTE'")
        print(f"Créditos Activos: {cursor.fetchone()[0]}")
        
        cursor.execute("SELECT COUNT(*) FROM credito WHERE estado = 'VENCIDO'")
        print(f"Créditos Vencidos: {cursor.fetchone()[0]}")
        
        cursor.execute("SELECT COALESCE(SUM(saldo), 0) FROM credito WHERE estado IN ('PENDIENTE', 'VENCIDO')")
        print(f"Deuda Total: {cursor.fetchone()[0]:,.2f} €")
        
        print("="*50)
        print("\n✓ Datos de prueba insertados correctamente!")
        print("  Ahora puedes ejecutar: python main.py")
        
        cursor.close()
        conn.close()
        
    except mysql.connector.Error as e:
        print(f"✗ Error de MySQL: {e}")
        print("\nVerifica que:")
        print("  1. MySQL esté corriendo")
        print("  2. La base de datos 'deudor' exista")
        print("  3. Las credenciales sean correctas (root/1234)")
        return False
    
    return True


if __name__ == "__main__":
    insert_test_data()
