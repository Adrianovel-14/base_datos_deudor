# -*- coding: utf-8 -*-
"""
Modelos de datos - Crédito
"""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Optional, List
from decimal import Decimal

from app.database import db


@dataclass
class Credito:
    """Modelo de Crédito"""
    codigo_credito: Optional[int] = None
    codigo_deudor: int = 0
    monto: Decimal = Decimal('0.00')
    saldo: Decimal = Decimal('0.00')
    inversion: Decimal = Decimal('0.00')
    interes_inversion: Decimal = Decimal('0.00')
    descripcion: str = ''
    fecha_registro: Optional[date] = None
    fecha_vencimiento: Optional[date] = None
    estado: str = 'PENDIENTE'
    
    # Campos de relación
    nombre_deudor: str = ''
    
    def to_dict(self) -> dict:
        return {
            'codigo_credito': self.codigo_credito,
            'codigo_deudor': self.codigo_deudor,
            'monto': float(self.monto),
            'saldo': float(self.saldo),
            'inversion': float(self.inversion),
            'interes_inversion': float(self.interes_inversion),
            'descripcion': self.descripcion,
            'fecha_registro': self.fecha_registro.isoformat() if self.fecha_registro else None,
            'fecha_vencimiento': self.fecha_vencimiento.isoformat() if self.fecha_vencimiento else None,
            'estado': self.estado,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Credito':
        fecha_registro = data.get('fecha_registro')
        fecha_vencimiento = data.get('fecha_vencimiento')
        
        if isinstance(fecha_registro, str):
            fecha_registro = date.fromisoformat(fecha_registro)
        if isinstance(fecha_vencimiento, str):
            fecha_vencimiento = date.fromisoformat(fecha_vencimiento)
            
        return cls(
            codigo_credito=data.get('codigo_credito'),
            codigo_deudor=data.get('codigo_deudor', 0),
            monto=Decimal(str(data.get('monto', 0))),
            saldo=Decimal(str(data.get('saldo', 0))),
            inversion=Decimal(str(data.get('inversion', data.get('monto', 0)))),
            interes_inversion=Decimal(str(data.get('interes_inversion', 0))),
            descripcion=data.get('descripcion', ''),
            fecha_registro=fecha_registro,
            fecha_vencimiento=fecha_vencimiento,
            estado=data.get('estado', 'PENDIENTE'),
            nombre_deudor=data.get('nombre', ''),
        )


class CreditoRepository:
    """Repositorio para operaciones CRUD de Crédito"""
    
    @staticmethod
    def get_by_deudor(codigo_deudor: int) -> List[Credito]:
        """Obtiene todos los créditos de un deudor"""
        query = """
            SELECT c.*, d.nombre
            FROM credito c
            JOIN deudor d ON c.codigo_deudor = d.codigo_deudor
            WHERE c.codigo_deudor = %s
            ORDER BY c.fecha_registro DESC
        """
        results = db.execute_query(query, (codigo_deudor,))
        return [Credito.from_dict(row) for row in results]
    
    @staticmethod
    def get_by_id(codigo_credito: int) -> Optional[Credito]:
        """Obtiene un crédito por su ID"""
        query = """
            SELECT c.*, d.nombre
            FROM credito c
            JOIN deudor d ON c.codigo_deudor = d.codigo_deudor
            WHERE c.codigo_credito = %s
        """
        result = db.execute_one(query, (codigo_credito,))
        return Credito.from_dict(result) if result else None
    
    @staticmethod
    def get_all(filtro_estado: str = None) -> List[Credito]:
        """Obtiene todos los créditos"""
        query = """
            SELECT c.*, d.nombre
            FROM credito c
            JOIN deudor d ON c.codigo_deudor = d.codigo_deudor
            WHERE 1=1
        """
        params = []
        
        if filtro_estado:
            query += " AND c.estado = %s"
            params.append(filtro_estado)
        
        query += " ORDER BY c.fecha_vencimiento"
        
        results = db.execute_query(query, tuple(params) if params else None)
        return [Credito.from_dict(row) for row in results]
    
    @staticmethod
    def create(credito: Credito) -> int:
        """Crea un nuevo crédito"""
        query = """
            INSERT INTO credito 
            (codigo_deudor, monto, saldo, inversion, interes_inversion, descripcion, fecha_registro, fecha_vencimiento, estado)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        return db.execute_insert(query, (
            credito.codigo_deudor,
            float(credito.monto),
            float(credito.saldo),
            float(credito.inversion),
            float(credito.interes_inversion),
            credito.descripcion,
            credito.fecha_registro or date.today(),
            credito.fecha_vencimiento,
            credito.estado,
        ))
    
    @staticmethod
    def update(credito: Credito) -> bool:
        """Actualiza un crédito"""
        query = """
            UPDATE credito 
            SET monto = %s, saldo = %s, inversion = %s, interes_inversion = %s, descripcion = %s, 
                fecha_vencimiento = %s, estado = %s
            WHERE codigo_credito = %s
        """
        rows = db.execute_update(query, (
            float(credito.monto),
            float(credito.saldo),
            float(credito.inversion),
            float(credito.interes_inversion),
            credito.descripcion,
            credito.fecha_vencimiento,
            credito.estado,
            credito.codigo_credito,
        ))
        return rows > 0
    
    @staticmethod
    def update_saldo(codigo_credito: int, nuevo_saldo: Decimal) -> bool:
        """Actualiza el saldo de un crédito"""
        estado = 'CANCELADO' if nuevo_saldo <= 0 else None
        
        if estado:
            query = "UPDATE credito SET saldo = %s, estado = %s WHERE codigo_credito = %s"
            rows = db.execute_update(query, (float(nuevo_saldo), estado, codigo_credito))
        else:
            query = "UPDATE credito SET saldo = %s WHERE codigo_credito = %s"
            rows = db.execute_update(query, (float(nuevo_saldo), codigo_credito))
        
        return rows > 0
    
    @staticmethod
    def delete(codigo_credito: int) -> bool:
        """Elimina un crédito (solo si no tiene pagos)"""
        # Verificar si tiene pagos
        check_query = "SELECT COUNT(*) as count FROM pago WHERE codigo_credito = %s"
        result = db.execute_one(check_query, (codigo_credito,))
        
        if result and result['count'] > 0:
            raise ValueError("No se puede eliminar: el crédito tiene pagos asociados")
        
        query = "DELETE FROM credito WHERE codigo_credito = %s"
        rows = db.execute_update(query, (codigo_credito,))
        return rows > 0
    
    @staticmethod
    def actualizar_vencidos() -> int:
        """Actualiza el estado de créditos vencidos"""
        query = """
            UPDATE credito 
            SET estado = 'VENCIDO'
            WHERE estado = 'PENDIENTE' 
            AND fecha_vencimiento < CURDATE()
            AND saldo > 0
        """
        return db.execute_update(query)
