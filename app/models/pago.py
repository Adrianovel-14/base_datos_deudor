# -*- coding: utf-8 -*-
"""
Modelos de datos - Pago
"""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List
from decimal import Decimal

from app.database import db


@dataclass
class Pago:
    """Modelo de Pago"""
    codigo_pago: Optional[int] = None
    codigo_credito: int = 0
    monto: Decimal = Decimal('0.00')
    fecha_pago: Optional[datetime] = None
    metodo_pago: str = 'EFECTIVO'
    observacion: str = ''
    
    def to_dict(self) -> dict:
        return {
            'codigo_pago': self.codigo_pago,
            'codigo_credito': self.codigo_credito,
            'monto': float(self.monto),
            'fecha_pago': self.fecha_pago.isoformat() if self.fecha_pago else None,
            'metodo_pago': self.metodo_pago,
            'observacion': self.observacion,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Pago':
        fecha_pago = data.get('fecha_pago')
        if isinstance(fecha_pago, str):
            fecha_pago = datetime.fromisoformat(fecha_pago)
            
        return cls(
            codigo_pago=data.get('codigo_pago'),
            codigo_credito=data.get('codigo_credito', 0),
            monto=Decimal(str(data.get('monto', 0))),
            fecha_pago=fecha_pago,
            metodo_pago=data.get('metodo_pago', 'EFECTIVO'),
            observacion=data.get('observacion', ''),
        )


class PagoRepository:
    """Repositorio para operaciones CRUD de Pago"""
    
    @staticmethod
    def get_by_credito(codigo_credito: int) -> List[Pago]:
        """Obtiene todos los pagos de un crédito"""
        query = """
            SELECT * FROM pago 
            WHERE codigo_credito = %s
            ORDER BY fecha_pago DESC
        """
        results = db.execute_query(query, (codigo_credito,))
        return [Pago.from_dict(row) for row in results]
    
    @staticmethod
    def get_by_id(codigo_pago: int) -> Optional[Pago]:
        """Obtiene un pago por su ID"""
        query = "SELECT * FROM pago WHERE codigo_pago = %s"
        result = db.execute_one(query, (codigo_pago,))
        return Pago.from_dict(result) if result else None
    
    @staticmethod
    def create(pago: Pago) -> int:
        """Registra un nuevo pago y actualiza el saldo del crédito"""
        # Obtener saldo actual del crédito
        query_saldo = "SELECT saldo FROM credito WHERE codigo_credito = %s"
        result = db.execute_one(query_saldo, (pago.codigo_credito,))
        
        if not result:
            raise ValueError("Crédito no encontrado")
        
        saldo_actual = Decimal(str(result['saldo']))
        
        if pago.monto > saldo_actual:
            raise ValueError("El monto del pago excede el saldo pendiente")
        
        # Insertar pago
        query_pago = """
            INSERT INTO pago (codigo_credito, monto, fecha_pago, metodo_pago, observacion)
            VALUES (%s, %s, %s, %s, %s)
        """
        codigo_pago = db.execute_insert(query_pago, (
            pago.codigo_credito,
            float(pago.monto),
            pago.fecha_pago or datetime.now(),
            pago.metodo_pago,
            pago.observacion,
        ))
        
        # Actualizar saldo del crédito
        nuevo_saldo = saldo_actual - pago.monto
        estado = 'CANCELADO' if nuevo_saldo <= 0 else None
        
        if estado:
            query_update = "UPDATE credito SET saldo = %s, estado = %s WHERE codigo_credito = %s"
            db.execute_update(query_update, (float(nuevo_saldo), estado, pago.codigo_credito))
        else:
            query_update = "UPDATE credito SET saldo = %s WHERE codigo_credito = %s"
            db.execute_update(query_update, (float(nuevo_saldo), pago.codigo_credito))
        
        return codigo_pago
    
    @staticmethod
    def delete(codigo_pago: int) -> bool:
        """Elimina un pago y restaura el saldo del crédito"""
        # Obtener información del pago
        pago = PagoRepository.get_by_id(codigo_pago)
        if not pago:
            return False
        
        # Restaurar saldo del crédito
        query_saldo = "SELECT saldo, estado FROM credito WHERE codigo_credito = %s"
        result = db.execute_one(query_saldo, (pago.codigo_credito,))
        
        if result:
            nuevo_saldo = Decimal(str(result['saldo'])) + pago.monto
            # Si estaba pagado, volver a pendiente
            nuevo_estado = 'PENDIENTE' if result['estado'] == 'CANCELADO' else result['estado']
            
            query_update = "UPDATE credito SET saldo = %s, estado = %s WHERE codigo_credito = %s"
            db.execute_update(query_update, (float(nuevo_saldo), nuevo_estado, pago.codigo_credito))
        
        # Eliminar pago
        query = "DELETE FROM pago WHERE codigo_pago = %s"
        rows = db.execute_update(query, (codigo_pago,))
        return rows > 0
