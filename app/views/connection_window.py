# -*- coding: utf-8 -*-
"""
Ventana de conexión a la base de datos
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Callable, Optional

from app.config import COLORS, FONTS, DatabaseConfig, ConfigManager
from app.database import db
from app.ui import RoundedButton, ModernEntry


class ConnectionWindow(tk.Toplevel):
    """Ventana para configurar la conexión a la base de datos"""
    
    def __init__(self, parent, on_connect: Callable = None):
        super().__init__(parent)
        
        self.on_connect = on_connect
        self.result = False
        
        # Configuración de la ventana - MÁS HORIZONTAL y REDIMENSIONABLE
        self.title("Conexión a Base de Datos")
        self.geometry("650x520")
        self.minsize(550, 480)  # Tamaño mínimo
        self.resizable(True, True)  # Permitir redimensionar
        self.configure(bg=COLORS['background'])
        
        # Centrar ventana
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (650 // 2)
        y = (self.winfo_screenheight() // 2) - (420 // 2)
        self.geometry(f"+{x}+{y}")
        
        # Modal
        self.transient(parent)
        self.grab_set()
        
        # Cargar configuración guardada
        self.config = ConfigManager.load_db_config()
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Crea los widgets de la ventana"""
        
        # Header compacto
        header = tk.Frame(self, bg=COLORS['primary'], height=55)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="🗄️  Conexión MySQL",
            font=('Segoe UI', 16, 'bold'),
            fg=COLORS['white'],
            bg=COLORS['primary']
        ).pack(expand=True)
        
        # Contenido principal - márgenes profesionales (24px estándar)
        content = tk.Frame(self, bg=COLORS['background'])
        content.pack(fill='both', expand=False, padx=24, pady=24)
        
        # DISEÑO EN 2 COLUMNAS - Grid para mejor control
        # Fila 1: Host y Puerto
        row1 = tk.Frame(content, bg=COLORS['background'])
        row1.pack(fill='x', pady=(0, 16))
        
        # Host (70% del ancho)
        host_frame = tk.Frame(row1, bg=COLORS['background'])
        host_frame.pack(side='left', fill='x', expand=True, padx=(0, 12))
        
        tk.Label(
            host_frame,
            text="Host",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background'],
            anchor='w'
        ).pack(fill='x', pady=(0, 6))
        
        self.host_entry = ModernEntry(host_frame, placeholder="localhost")
        self.host_entry.pack(fill='x')
        if self.config.host:
            self.host_entry.set(self.config.host)
        
        # Puerto (30% del ancho, fijo)
        port_frame = tk.Frame(row1, bg=COLORS['background'], width=100)
        port_frame.pack(side='right')
        port_frame.pack_propagate(False)
        
        tk.Label(
            port_frame,
            text="Puerto",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background'],
            anchor='w'
        ).pack(fill='x', pady=(0, 6))
        
        self.port_entry = ModernEntry(port_frame, placeholder="3306")
        self.port_entry.pack(fill='x')
        if self.config.port:
            self.port_entry.set(str(self.config.port))
        
        # Fila 2: Usuario y Contraseña (50-50)
        row2 = tk.Frame(content, bg=COLORS['background'])
        row2.pack(fill='x', pady=(0, 16))
        
        # Usuario
        user_frame = tk.Frame(row2, bg=COLORS['background'])
        user_frame.pack(side='left', fill='x', expand=True, padx=(0, 12))
        
        tk.Label(
            user_frame,
            text="Usuario",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background'],
            anchor='w'
        ).pack(fill='x', pady=(0, 6))
        
        self.user_entry = ModernEntry(user_frame, placeholder="root")
        self.user_entry.pack(fill='x')
        if self.config.user:
            self.user_entry.set(self.config.user)
        
        # Contraseña
        pass_frame = tk.Frame(row2, bg=COLORS['background'])
        pass_frame.pack(side='right', fill='x', expand=True)
        
        tk.Label(
            pass_frame,
            text="Contraseña",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background'],
            anchor='w'
        ).pack(fill='x', pady=(0, 6))
        
        self.password_entry = ModernEntry(pass_frame, placeholder="••••••••", show="*")
        self.password_entry.pack(fill='x')
        
        # Fila 3: Base de datos (ancho completo)
        row3 = tk.Frame(content, bg=COLORS['background'])
        row3.pack(fill='x', pady=(0, 20))
        
        tk.Label(
            row3,
            text="Base de datos",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background'],
            anchor='w'
        ).pack(fill='x', pady=(0, 6))
        
        self.database_entry = ModernEntry(row3, placeholder="gestion_deudores")
        self.database_entry.pack(fill='x')
        if self.config.database:
            self.database_entry.set(self.config.database)
        
        # Separador visual para distinguir la zona de botones
        separator = tk.Frame(content, bg=COLORS['border'], height=2)
        separator.pack(fill='x', pady=(20, 10))

        # Fila de botones (forzado con pack al final de la ventana principal, no en content)
        button_frame = tk.Frame(self, bg=COLORS['background'], height=60)
        button_frame.pack(side='bottom', fill='x', padx=24, pady=12)
        button_frame.pack_propagate(False)

        # Estado a la izquierda
        self.status_label = tk.Label(
            button_frame,
            text="",
            font=FONTS['body'],
            fg=COLORS['text_secondary'],
            bg=COLORS['background'],
            anchor='w'
        )
        self.status_label.pack(side='left', fill='both', expand=True)

        # Botones a la derecha
        buttons_right = tk.Frame(button_frame, bg=COLORS['background'])
        buttons_right.pack(side='right', fill='both')

        # Botón Probar (Tkinter estándar)
        self.test_btn = tk.Button(
            buttons_right,
            text="Probar",
            command=self._test_connection,
            width=12,
            height=1,
            bg=COLORS['text_secondary'],
            fg=COLORS['white'],
            font=FONTS['button'],
            relief='raised',
            cursor='hand2'
        )
        self.test_btn.pack(side='left', padx=(0, 8))

        # Botón Conectar (Tkinter estándar)
        self.connect_btn = tk.Button(
            buttons_right,
            text="Conectar",
            command=self._connect,
            width=14,
            height=1,
            bg=COLORS['primary'],
            fg=COLORS['white'],
            font=FONTS['button'],
            relief='raised',
            cursor='hand2'
        )
        self.connect_btn.pack(side='left')
    
    def _get_config(self) -> Optional[DatabaseConfig]:
        """Obtiene la configuración de los campos"""
        try:
            port = int(self.port_entry.get() or '3306')
        except ValueError:
            messagebox.showerror("Error", "El puerto debe ser un número")
            return None
        
        return DatabaseConfig(
            host=self.host_entry.get() or 'localhost',
            port=port,
            user=self.user_entry.get() or 'root',
            password=self.password_entry.get(),
            database=self.database_entry.get() or 'gestion_deudores'
        )
    
    def _test_connection(self):
        """Prueba la conexión"""
        config = self._get_config()
        if not config:
            return
        
        self.status_label.config(text="Probando conexión...", fg=COLORS['text_secondary'])
        self.update()
        
        success, message = db.test_connection(config)
        
        if success:
            self.status_label.config(text="✓ " + message, fg=COLORS['success'])
        else:
            self.status_label.config(text="✗ " + message, fg=COLORS['danger'])
    
    def _connect(self):
        """Establece la conexión"""
        config = self._get_config()
        if not config:
            return
        
        self.status_label.config(text="Conectando...", fg=COLORS['text_secondary'])
        self.update()
        
        success, message = db.connect(config)
        
        if success:
            # Guardar configuración (sin contraseña)
            ConfigManager.save_db_config(config)
            
            self.result = True
            if self.on_connect:
                self.on_connect()
            self.destroy()
        else:
            self.status_label.config(text="✗ " + message, fg=COLORS['danger'])
            messagebox.showerror("Error de conexión", message)
