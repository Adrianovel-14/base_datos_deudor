# -*- coding: utf-8 -*-
"""
Configuración de la aplicación
Gestión de Deudores
"""

import json
import os
from dataclasses import dataclass, asdict
from typing import Optional

# Colores de la aplicación (basados en la imagen de referencia)
COLORS = {
    'primary': '#2563EB',        # Azul principal (botones)
    'secondary': '#6B7280',      # Gris para botones secundarios
    'accent': '#EC4899',         # Rosa para acentos
    'primary_hover': '#1D4ED8',  # Azul oscuro (hover)
    'background': '#F8FAFC',     # Fondo gris claro
    'white': '#FFFFFF',          # Blanco
    'text_primary': '#1E293B',   # Texto oscuro
    'text_secondary': '#64748B', # Texto gris
    'border': '#E2E8F0',         # Bordes
    'success': '#22C55E',        # Verde (activo)
    'success_bg': '#DCFCE7',     # Fondo verde claro
    'warning': '#EAB308',        # Amarillo
    'danger': '#EF4444',         # Rojo (vencido/eliminar)
    'danger_bg': '#FEE2E2',      # Fondo rojo claro
    'light_gray': '#f0f0f0',     # Gris claro para fondos
    'stats': ('Segoe UI', 16, 'bold'),
    'small_bold': ('Segoe UI', 9, 'bold'),
}

# Fuentes
FONTS = {
    'title': ('Segoe UI', 18, 'bold'),
    'subtitle': ('Segoe UI', 12),
    'heading': ('Segoe UI', 14, 'bold'),
    'body': ('Segoe UI', 11),
    'body_bold': ('Segoe UI', 11, 'bold'),
    'small': ('Segoe UI', 10),
    'button': ('Segoe UI', 11, 'bold'),
    'stat_number': ('Segoe UI', 24, 'bold'),
    'stat_label': ('Segoe UI', 11),
}

# Dimensiones de la ventana
WINDOW_SIZE = {
    'width': 1200,
    'height': 700,
    'min_width': 1000,
    'min_height': 600,
}


@dataclass
class DatabaseConfig:
    """Configuración de conexión a la base de datos"""
    host: str = 'localhost'
    port: int = 3306
    user: str = 'root'
    password: str = ''
    database: str = 'gestion_deudores'

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> 'DatabaseConfig':
        return cls(**data)


class ConfigManager:
    """Gestor de configuración persistente"""
    
    CONFIG_DIR = os.path.join(os.path.expanduser('~'), '.gestion_deudores')
    CONFIG_FILE = os.path.join(CONFIG_DIR, 'config.json')

    @classmethod
    def save_db_config(cls, config: DatabaseConfig) -> None:
        """Guarda la configuración de BD en un archivo"""
        os.makedirs(cls.CONFIG_DIR, exist_ok=True)
        
        data = {
            'database': config.to_dict()
        }
        # No guardar la contraseña por seguridad
        data['database']['password'] = ''
        
        with open(cls.CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)

    @classmethod
    def load_db_config(cls) -> Optional[DatabaseConfig]:
        """Carga la configuración de BD desde el archivo"""
        if not os.path.exists(cls.CONFIG_FILE):
            return DatabaseConfig()
        
        try:
            with open(cls.CONFIG_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return DatabaseConfig.from_dict(data.get('database', {}))
        except (json.JSONDecodeError, KeyError):
            return DatabaseConfig()