# -*- coding: utf-8 -*-
"""
Gestión de Deudores
Aplicación para administrar deudores, créditos y pagos

Ejecutar con: python main.py
"""

import sys
import os

# Añadir el directorio raíz al path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import tkinter as tk
from tkinter import ttk, messagebox

from app.config import COLORS, FONTS, WINDOW_SIZE
from app.database import db
from app.views import ConnectionWindow, MainWindow


class Application(tk.Tk):
    """Aplicación principal"""
    
    def __init__(self):
        super().__init__()
        
        self.title("Gestión de Deudores")
        self.geometry(f"{WINDOW_SIZE['width']}x{WINDOW_SIZE['height']}")
        self.minsize(WINDOW_SIZE['min_width'], WINDOW_SIZE['min_height'])
        self.configure(bg=COLORS['background'])
        
        # Centrar ventana
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (WINDOW_SIZE['width'] // 2)
        y = (self.winfo_screenheight() // 2) - (WINDOW_SIZE['height'] // 2)
        self.geometry(f"+{x}+{y}")
        
        # Icono (si existe)
        # Icono (si existe). Cuando PyInstaller empaqueta la app, los recursos
        # se extraen en _MEIPASS; en desarrollo usamos la ruta relativa 'assets/app_icon.ico'.
        try:
            base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
            icon_candidate = os.path.join(base_path, 'assets', 'app_icon.ico')
            if not os.path.exists(icon_candidate):
                # Fallback to root icon name for backwards compatibility
                icon_candidate = os.path.join(base_path, 'icon.ico')
            if os.path.exists(icon_candidate):
                self.iconbitmap(icon_candidate)
        except Exception:
            pass
        
        # Configurar estilos ttk
        self._configure_styles()
        
        # Contenedor principal
        self.main_container = tk.Frame(self, bg=COLORS['background'])
        self.main_container.pack(fill='both', expand=True)
        
        # Frame de carga inicial
        self._show_loading()
        
        # Mostrar ventana de conexión después de un pequeño delay
        self.after(500, self._show_connection_window)
    
    def _configure_styles(self):
        """Configura los estilos de ttk"""
        style = ttk.Style()
        
        # Intentar usar un tema moderno
        try:
            style.theme_use('clam')
        except:
            pass
        
        # Configurar estilos
        style.configure('TEntry', padding=10)
        style.configure('TButton', padding=10, font=FONTS['button'])
        style.configure('TRadiobutton', background=COLORS['background'])
        
        # Scrollbar
        style.configure(
            'TScrollbar',
            background=COLORS['background'],
            troughcolor=COLORS['white'],
            borderwidth=0,
            arrowsize=14
        )
    
    def _show_loading(self):
        """Muestra pantalla de carga"""
        self.loading_frame = tk.Frame(self.main_container, bg=COLORS['background'])
        self.loading_frame.pack(fill='both', expand=True)
        
        # Logo/Icono
        tk.Label(
            self.loading_frame,
            text="💰",
            font=('Segoe UI', 64),
            bg=COLORS['background']
        ).pack(expand=True, pady=(100, 20))
        
        tk.Label(
            self.loading_frame,
            text="Gestión de Deudores",
            font=FONTS['title'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack()
        
        tk.Label(
            self.loading_frame,
            text="Cargando...",
            font=FONTS['subtitle'],
            fg=COLORS['text_secondary'],
            bg=COLORS['background']
        ).pack(pady=10)
    
    def _show_connection_window(self):
        """Muestra la ventana de conexión"""
        ConnectionWindow(self, on_connect=self._on_connected)
    
    def _on_connected(self):
        """Callback cuando se establece la conexión"""
        # Destruir pantalla de carga
        self.loading_frame.destroy()
        
        # Mostrar ventana principal
        self.main_window = MainWindow(self.main_container)
        self.main_window.pack(fill='both', expand=True)
    
    def on_closing(self):
        """Maneja el cierre de la aplicación"""
        if db.is_connected:
            db.disconnect()
        self.destroy()


def main():
    """Punto de entrada de la aplicación"""
    app = Application()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()


if __name__ == "__main__":
    main()
