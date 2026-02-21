# -*- coding: utf-8 -*-
"""
Módulo de conexión a la base de datos MySQL
Gestión de Deudores
"""

import mysql.connector
from mysql.connector import Error, pooling
from typing import Optional, List, Dict, Any, Tuple
from contextlib import contextmanager

from app.config import DatabaseConfig


class DatabaseConnection:
    """Gestiona la conexión a la base de datos MySQL"""
    
    _instance: Optional['DatabaseConnection'] = None
    _pool: Optional[pooling.MySQLConnectionPool] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        self._config: Optional[DatabaseConfig] = None
        self._connected: bool = False
    
    @property
    def is_connected(self) -> bool:
        return self._connected and self._pool is not None
    
    def connect(self, config: DatabaseConfig) -> Tuple[bool, str]:
        """
        Establece conexión con la base de datos
        
        Returns:
            Tuple[bool, str]: (éxito, mensaje)
        """
        try:
            # Crear pool de conexiones
            pool_config = {
                'pool_name': 'deudores_pool',
                'pool_size': 5,
                'pool_reset_session': True,
                'host': config.host,
                'port': config.port,
                'user': config.user,
                'password': config.password,
                'database': config.database,
                'charset': 'utf8mb4',
                'collation': 'utf8mb4_unicode_ci',
                'autocommit': True,
            }
            
            self._pool = pooling.MySQLConnectionPool(**pool_config)
            self._config = config
            self._connected = True
            
            return True, "Conexión exitosa"
            
        except Error as e:
            self._connected = False
            error_msg = self._parse_mysql_error(e)
            return False, error_msg
    
    def disconnect(self) -> None:
        """Cierra todas las conexiones del pool"""
        if self._pool:
            # El pool se limpiará automáticamente
            self._pool = None
        self._connected = False
    
    @contextmanager
    def get_connection(self):
        """Context manager para obtener una conexión del pool"""
        if not self.is_connected:
            raise ConnectionError("No hay conexión a la base de datos")
        
        conn = None
        try:
            conn = self._pool.get_connection()
            yield conn
        finally:
            if conn and conn.is_connected():
                conn.close()
    
    @contextmanager
    def get_cursor(self, dictionary: bool = True):
        """Context manager para obtener un cursor"""
        with self.get_connection() as conn:
            cursor = conn.cursor(dictionary=dictionary)
            try:
                yield cursor
                conn.commit()
            except Exception:
                conn.rollback()
                raise
            finally:
                cursor.close()
    
    def execute_query(self, query: str, params: tuple = None) -> List[Dict[str, Any]]:
        """
        Ejecuta una consulta SELECT
        
        Args:
            query: Consulta SQL
            params: Parámetros de la consulta
            
        Returns:
            Lista de diccionarios con los resultados
        """
        with self.get_cursor() as cursor:
            cursor.execute(query, params or ())
            return cursor.fetchall()

    def execute_update(self, query: str, params: tuple = None) -> int:
        """
        Ejecuta una consulta INSERT, UPDATE o DELETE
        
        Args:
            query: Consulta SQL
            params: Parámetros de la consulta
            
        Returns:
            Número de filas afectadas
        """
        with self.get_cursor() as cursor:
            cursor.execute(query, params or ())
            return cursor.rowcount
        
    def execute_one(self, query: str, params: tuple = None) -> Optional[Dict[str, Any]]:
        """Ejecuta una consulta y retorna un solo resultado"""
        with self.get_cursor() as cursor:
            cursor.execute(query, params or ())
            return cursor.fetchone()
    
    def execute_insert(self, query: str, params: tuple = None) -> int:
        """
        Ejecuta una consulta INSERT
        
        Returns:
            ID del registro insertado
        """
        with self.get_cursor() as cursor:
            cursor.execute(query, params or ())
            return cursor.lastrowid
    

    def test_connection(self, config: DatabaseConfig) -> Tuple[bool, str]:
        """
        Prueba la conexión sin establecerla permanentemente
        
        Returns:
            Tuple[bool, str]: (éxito, mensaje)
        """
        try:
            conn = mysql.connector.connect(
                host=config.host,
                port=config.port,
                user=config.user,
                password=config.password,
                database=config.database,
                connection_timeout=5
            )
            conn.close()
            return True, "Conexión exitosa"
        except Error as e:
            return False, self._parse_mysql_error(e)
    
    def _parse_mysql_error(self, error: Error) -> str:
        """Parsea errores de MySQL a mensajes amigables"""
        error_code = error.errno if hasattr(error, 'errno') else 0
        
        error_messages = {
            1045: "Usuario o contraseña incorrectos",
            1049: "La base de datos no existe",
            2003: "No se puede conectar al servidor. Verifique host y puerto",
            2005: "Host desconocido",
            2006: "El servidor MySQL se ha desconectado",
            2013: "Conexión perdida durante la consulta",
        }
        
        return error_messages.get(error_code, f"Error de conexión: {str(error)}")


# Instancia global
db = DatabaseConnection()
