# -*- coding: utf-8 -*-
"""
Modelos de datos - Deudor
"""

from dataclasses import dataclass
from typing import Optional, List
from decimal import Decimal

from app.database import db


@dataclass
class Deudor:
    """Modelo de Deudor"""
    codigo_deudor: Optional[int] = None
    nombre: str = ''
    documento: str = ''
    telefono: str = ''
    direccion: str = ''
    estado: str = 'ACTIVO'
    
    # Campos calculados (no persistidos)
    deuda_actual: Decimal = Decimal('0.00')
    # número de créditos con estado VIGENTE o VENCIDO (no cancelados)
    count_creditos_activos: int = 0
    
    def to_dict(self) -> dict:
        return {
            'codigo_deudor': self.codigo_deudor,
            'nombre': self.nombre,
            'documento': self.documento,
            'telefono': self.telefono,
            'direccion': self.direccion,
            'estado': self.estado,
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'Deudor':
        return cls(
            codigo_deudor=data.get('codigo_deudor'),
            nombre=data.get('nombre', ''),
            documento=data.get('documento', ''),
            telefono=data.get('telefono', ''),
            direccion=data.get('direccion', ''),
            estado=data.get('estado', 'ACTIVO'),
            deuda_actual=Decimal(str(data.get('deuda_actual', 0))),
            count_creditos_activos=int(data.get('count_creditos_activos', 0) or 0),
        )


class DeudorRepository:
    """Repositorio para operaciones CRUD de Deudor"""
    
    @staticmethod
    def get_all(filtro_estado: str = None, busqueda: str = None) -> List[Deudor]:
        """
        Obtiene todos los deudores con su deuda actual
        
        Args:
            filtro_estado: 'ACTIVO', 'VENCIDO', 'CANCELADO' o None para todos
            busqueda: Texto para buscar por nombre, documento o teléfono
        """
        query = """
            SELECT 
                d.codigo_deudor,
                d.nombre,
                d.documento,
                d.telefono,
                d.direccion,
                d.estado,
                COALESCE(SUM(CASE WHEN c.estado IN ('VIGENTE','VENCIDO') THEN c.saldo ELSE 0 END), 0) as deuda_actual,
                MAX(CASE WHEN c.estado = 'VENCIDO' THEN 1 ELSE 0 END) as tiene_vencido,
                COUNT(CASE WHEN c.estado IN ('VIGENTE','VENCIDO') THEN 1 END) as count_creditos_activos
            FROM deudor d
            LEFT JOIN credito c ON d.codigo_deudor = c.codigo_deudor
            WHERE 1=1
        """
        params = []
        
        if busqueda:
            query += """ AND (
                d.nombre LIKE %s OR 
                d.documento LIKE %s OR 
                d.telefono LIKE %s
            )"""
            search_param = f"%{busqueda}%"
            params.extend([search_param, search_param, search_param])
        
        query += " GROUP BY d.codigo_deudor"
        
        # Filtro por estado de créditos según nuevo modelo:
        # ACTIVO -> tiene al menos un crédito VIGENTE o VENCIDO
        # VENCIDO -> tiene algún crédito vencido
        # INACTIVO -> no tiene créditos vigentes/vencidos (todos cancelados o sin créditos)
        if filtro_estado == 'ACTIVO':
            query += " HAVING count_creditos_activos > 0"
        elif filtro_estado == 'VENCIDO':
            query += " HAVING tiene_vencido = 1"
        elif filtro_estado == 'INACTIVO' or filtro_estado == 'CANCELADO':
            query += " HAVING count_creditos_activos = 0"
        
        query += " ORDER BY d.nombre"
        
        results = db.execute_query(query, tuple(params) if params else None)
        return [Deudor.from_dict(row) for row in results]
    
    @staticmethod
    def get_by_id(codigo_deudor: int) -> Optional[Deudor]:
        """Obtiene un deudor por su ID"""
        query = """
            SELECT 
                d.codigo_deudor,
                d.nombre,
                d.documento,
                d.telefono,
                d.direccion,
                d.estado,
                COALESCE(SUM(CASE WHEN c.estado IN ('VIGENTE','VENCIDO') THEN c.saldo ELSE 0 END), 0) as deuda_actual,
                COUNT(CASE WHEN c.estado IN ('VIGENTE','VENCIDO') THEN 1 END) as count_creditos_activos
            FROM deudor d
            LEFT JOIN credito c ON d.codigo_deudor = c.codigo_deudor
            WHERE d.codigo_deudor = %s
            GROUP BY d.codigo_deudor
        """
        result = db.execute_one(query, (codigo_deudor,))
        return Deudor.from_dict(result) if result else None
    
    @staticmethod
    def create(deudor: Deudor) -> int:
        """Crea un nuevo deudor"""
        query = """
            INSERT INTO deudor (nombre, documento, telefono, direccion, estado)
            VALUES (%s, %s, %s, %s, %s)
        """
        return db.execute_insert(query, (
            deudor.nombre,
            deudor.documento,
            deudor.telefono,
            deudor.direccion,
            deudor.estado,
        ))
    
    @staticmethod
    def update(deudor: Deudor) -> bool:
        """Actualiza un deudor existente"""
        query = """
            UPDATE deudor 
            SET nombre = %s, documento = %s, telefono = %s, 
                direccion = %s, estado = %s
            WHERE codigo_deudor = %s
        """
        rows = db.execute_update(query, (
            deudor.nombre,
            deudor.documento,
            deudor.telefono,
            deudor.direccion,
            deudor.estado,
            deudor.codigo_deudor,
        ))
        return rows > 0
    
    @staticmethod
    def delete(codigo_deudor: int) -> bool:
        """Elimina un deudor (solo si no tiene créditos)"""
        # Verificar si tiene créditos
        check_query = "SELECT COUNT(*) as count FROM credito WHERE codigo_deudor = %s"
        result = db.execute_one(check_query, (codigo_deudor,))
        
        if result and result['count'] > 0:
            raise ValueError("No se puede eliminar: el deudor tiene créditos asociados")
        
        query = "DELETE FROM deudor WHERE codigo_deudor = %s"
        rows = db.execute_update(query, (codigo_deudor,))
        return rows > 0
    
    @staticmethod
    def get_statistics() -> dict:
        """Obtiene estadísticas generales de deudores"""
        query = """
            SELECT 
                COUNT(DISTINCT d.codigo_deudor) as total_deudores,
                COUNT(DISTINCT CASE WHEN c.estado IN ('VIGENTE','VENCIDO') THEN c.codigo_credito END) as creditos_activos,
                COUNT(DISTINCT CASE WHEN c.estado = 'VENCIDO' THEN c.codigo_credito END) as creditos_vencidos,
                COALESCE(SUM(CASE WHEN c.estado IN ('VIGENTE', 'VENCIDO') THEN c.saldo ELSE 0 END), 0) as deuda_total
            FROM deudor d
            LEFT JOIN credito c ON d.codigo_deudor = c.codigo_deudor
        """
        result = db.execute_one(query)
        return {
            'total_deudores': result['total_deudores'] if result else 0,
            'creditos_activos': result['creditos_activos'] if result else 0,
            'creditos_vencidos': result['creditos_vencidos'] if result else 0,
            'deuda_total': Decimal(str(result['deuda_total'])) if result else Decimal('0.00'),
        }
