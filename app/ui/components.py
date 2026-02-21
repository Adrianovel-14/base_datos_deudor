# -*- coding: utf-8 -*-
"""
Componentes UI reutilizables
"""

import tkinter as tk
from tkinter import ttk
from typing import Callable, Optional, List, Tuple

from app.config import COLORS, FONTS


class RoundedButton(tk.Canvas):
    """Botón con esquinas redondeadas"""
    
    def __init__(
        self, 
        parent, 
        text: str, 
        command: Callable = None,
        width: int = 140,
        height: int = 40,
        bg_color: str = COLORS['primary'],
        fg_color: str = COLORS['white'],
        hover_color: str = COLORS['primary_hover'],
        corner_radius: int = 8,
        **kwargs
    ):
        super().__init__(
            parent, 
            width=width, 
            height=height, 
            bg=parent.cget('bg') if hasattr(parent, 'cget') else COLORS['background'],
            highlightthickness=0,
            **kwargs
        )
        
        self.command = command
        self.bg_color = bg_color
        self.fg_color = fg_color
        self.hover_color = hover_color
        self.corner_radius = corner_radius
        self.text = text
        self._width = width
        self._height = height
        
        self._draw_button(bg_color)
        
        # Eventos
        self.bind('<Enter>', self._on_enter)
        self.bind('<Leave>', self._on_leave)
        self.bind('<Button-1>', self._on_click)
    
    def _draw_button(self, color: str):
        self.delete('all')
        
        r = self.corner_radius
        w = self._width
        h = self._height

        # Esquinas redondeadas
        self.create_arc(0, 0, r*2, r*2, start=90, extent=90, fill=color, outline='')
        self.create_arc(w-r*2, 0, w, r*2, start=0, extent=90, fill=color, outline='')
        self.create_arc(0, h-r*2, r*2, h, start=180, extent=90, fill=color, outline='')
        self.create_arc(w-r*2, h-r*2, w, h, start=270, extent=90, fill=color, outline='')

        # Rectángulos del cuerpo
        self.create_rectangle(r, 0, w-r, h, fill=color, outline='')
        self.create_rectangle(0, r, w, h-r, fill=color, outline='')

        # Texto
        self.create_text(
            w/2, h/2,
            text=self.text,
            fill=self.fg_color,
            font=FONTS['button']
        )

    
    def _on_enter(self, event):
        self._draw_button(self.hover_color)
        self.config(cursor='hand2')
    
    def _on_leave(self, event):
        self._draw_button(self.bg_color)
    
    def _on_click(self, event):
        if self.command:
            self.command()


class ModernEntry(ttk.Frame):
    """Campo de entrada moderno con placeholder y bordes redondeados"""
    
    def __init__(
        self, 
        parent, 
        placeholder: str = '',
        show: str = None,
        width: int = 300,
        **kwargs
    ):
        super().__init__(parent, **kwargs)
        
        self.placeholder = placeholder
        self.show_char = show
        self._has_placeholder = True
        
        # Contenedor con borde visual
        self.container = tk.Frame(
            self,
            bg=COLORS['white'],
            highlightbackground=COLORS['border'],
            highlightthickness=1,
            highlightcolor=COLORS['primary']
        )
        self.container.pack(fill='x', expand=True, ipady=4)
        
        # Entry dentro del contenedor
        self.entry = tk.Entry(
            self.container, 
            font=FONTS['body'],
            relief='flat',
            bg=COLORS['white'],
            fg=COLORS['text_primary'],
            insertbackground=COLORS['text_primary']
        )
        self.entry.pack(fill='x', expand=True, padx=12, pady=8)
        
        # Placeholder
        if placeholder:
            self.entry.insert(0, placeholder)
            self.entry.config(foreground=COLORS['text_secondary'])
        
        # Eventos
        self.entry.bind('<FocusIn>', self._on_focus_in)
        self.entry.bind('<FocusOut>', self._on_focus_out)
    
    def _on_focus_in(self, event):
        if self._has_placeholder:
            self.entry.delete(0, 'end')
            self.entry.config(fg=COLORS['text_primary'])
            if self.show_char:
                self.entry.config(show=self.show_char)
            self._has_placeholder = False
        # Resaltar borde al enfocar
        self.container.config(highlightbackground=COLORS['primary'], highlightthickness=2)
    
    def _on_focus_out(self, event):
        # Restaurar borde normal
        self.container.config(highlightbackground=COLORS['border'], highlightthickness=1)
        if not self.entry.get():
            self.entry.insert(0, self.placeholder)
            self.entry.config(fg=COLORS['text_secondary'], show='')
            self._has_placeholder = True
    
    def get(self) -> str:
        if self._has_placeholder:
            return ''
        return self.entry.get()
    
    def set(self, value: str):
        self._has_placeholder = False
        self.entry.delete(0, 'end')
        self.entry.insert(0, value)
        self.entry.config(fg=COLORS['text_primary'])
        if self.show_char:
            self.entry.config(show=self.show_char)
    
    def clear(self):
        self.entry.delete(0, 'end')
        self.entry.insert(0, self.placeholder)
        self.entry.config(fg=COLORS['text_secondary'], show='')
        self._has_placeholder = True


class StatCard(tk.Frame):
    """Tarjeta de estadística"""
    
    def __init__(
        self, 
        parent, 
        title: str,
        value: str,
        value_color: str = COLORS['text_primary'],
        **kwargs
    ):
        super().__init__(
            parent, 
            bg=COLORS['white'],
            **kwargs
        )
        
        self.configure(
            highlightbackground=COLORS['border'],
            highlightthickness=1,
        )
        
        # Padding interno
        inner = tk.Frame(self, bg=COLORS['white'])
        inner.pack(fill='both', expand=True, padx=20, pady=15)
        
        # Título
        self.title_label = tk.Label(
            inner,
            text=title,
            font=FONTS['stat_label'],
            fg=COLORS['text_secondary'],
            bg=COLORS['white'],
            anchor='w'
        )
        self.title_label.pack(fill='x')
        
        # Valor
        self.value_label = tk.Label(
            inner,
            text=value,
            font=FONTS['stat_number'],
            fg=value_color,
            bg=COLORS['white'],
            anchor='w'
        )
        self.value_label.pack(fill='x', pady=(5, 0))
    
    def update_value(self, value: str, color: str = None):
        """Actualiza el valor mostrado"""
        self.value_label.config(text=value)
        if color:
            self.value_label.config(fg=color)


class FilterButton(tk.Frame):
    """Botón de filtro con estado activo/inactivo"""
    
    def __init__(
        self, 
        parent, 
        text: str,
        command: Callable = None,
        is_active: bool = False,
        **kwargs
    ):
        super().__init__(parent, bg=COLORS['white'], **kwargs)
        
        self.command = command
        self.text = text
        self._is_active = is_active
        
        self.label = tk.Label(
            self,
            text=text,
            font=FONTS['body'],
            cursor='hand2',
            padx=15,
            pady=8
        )
        self.label.pack()
        
        self._update_style()
        
        self.label.bind('<Button-1>', self._on_click)
        self.label.bind('<Enter>', self._on_enter)
        self.label.bind('<Leave>', self._on_leave)
    
    def _update_style(self):
        if self._is_active:
            self.label.config(
                bg=COLORS['text_primary'],
                fg=COLORS['white']
            )
        else:
            self.label.config(
                bg=COLORS['white'],
                fg=COLORS['text_primary']
            )
    
    def _on_click(self, event):
        if self.command:
            self.command()
    
    def _on_enter(self, event):
        if not self._is_active:
            self.label.config(bg=COLORS['background'])
    
    def _on_leave(self, event):
        self._update_style()
    
    def set_active(self, active: bool):
        self._is_active = active
        self._update_style()


class StatusBadge(tk.Label):
    """Badge de estado (Activo, Vencido, etc.)"""
    
    def __init__(self, parent, status: str, **kwargs):
        
        colors = {
            'ACTIVO': (COLORS['success'], COLORS['success_bg']),
            'VIGENTE': (COLORS['primary'], '#DBEAFE'),
            'VENCIDO': (COLORS['danger'], COLORS['danger_bg']),
            'CANCELADO': (COLORS['text_secondary'], COLORS['background']),
            'INACTIVO': (COLORS['text_secondary'], COLORS['background']),
        }
        
        fg, bg = colors.get(status.upper(), (COLORS['text_primary'], COLORS['background']))
        
        super().__init__(
            parent,
            text=status.capitalize(),
            font=FONTS['small'],
            fg=fg,
            bg=bg,
            padx=10,
            pady=3,
            **kwargs
        )


class IconButton(tk.Label):
    """Botón con icono (usando texto Unicode)"""
    
    ICONS = {
        'view': '👁',
        'edit': '✏',
        'delete': '🗑',
        'add': '+',
        'search': '🔍',
        'user': '👤',
        'refresh': '↻',
    }
    
    def __init__(
        self, 
        parent, 
        icon: str,
        command: Callable = None,
        color: str = COLORS['text_secondary'],
        hover_color: str = COLORS['primary'],
        **kwargs
    ):
        icon_char = self.ICONS.get(icon, icon)
        
        super().__init__(
            parent,
            text=icon_char,
            font=('Segoe UI', 14),
            fg=color,
            bg=parent.cget('bg') if hasattr(parent, 'cget') else COLORS['white'],
            cursor='hand2',
            padx=5,
            **kwargs
        )
        
        self.command = command
        self.color = color
        self.hover_color = hover_color
        
        self.bind('<Button-1>', self._on_click)
        self.bind('<Enter>', self._on_enter)
        self.bind('<Leave>', self._on_leave)
    
    def _on_click(self, event):
        if self.command:
            self.command()
    
    def _on_enter(self, event):
        self.config(fg=self.hover_color)
    
    def _on_leave(self, event):
        self.config(fg=self.color)


class SearchEntry(tk.Frame):
    """Campo de búsqueda con icono"""
    
    def __init__(
        self, 
        parent, 
        placeholder: str = 'Buscar...',
        on_search: Callable = None,
        width: int = 400,
        **kwargs
    ):
        super().__init__(parent, bg=COLORS['white'], **kwargs)
        
        self.on_search = on_search
        
        self.configure(
            highlightbackground=COLORS['border'],
            highlightthickness=1,
        )
        
        # Icono
        self.icon_label = tk.Label(
            self,
            text='🔍',
            font=('Segoe UI', 12),
            bg=COLORS['white'],
            fg=COLORS['text_secondary']
        )
        self.icon_label.pack(side='left', padx=(10, 5))
        
        # Entry
        self.entry = tk.Entry(
            self,
            font=FONTS['body'],
            fg=COLORS['text_secondary'],
            bg=COLORS['white'],
            relief='flat',
            width=width // 10
        )
        self.entry.pack(side='left', fill='x', expand=True, pady=10, padx=(0, 10))
        self.entry.insert(0, placeholder)
        
        self.placeholder = placeholder
        self._has_placeholder = True
        
        # Eventos
        self.entry.bind('<FocusIn>', self._on_focus_in)
        self.entry.bind('<FocusOut>', self._on_focus_out)
        self.entry.bind('<Return>', self._on_search)
        self.entry.bind('<KeyRelease>', self._on_key_release)
    
    def _on_focus_in(self, event):
        if self._has_placeholder:
            self.entry.delete(0, 'end')
            self.entry.config(fg=COLORS['text_primary'])
            self._has_placeholder = False
    
    def _on_focus_out(self, event):
        if not self.entry.get():
            self.entry.insert(0, self.placeholder)
            self.entry.config(fg=COLORS['text_secondary'])
            self._has_placeholder = True
    
    def _on_search(self, event):
        if self.on_search and not self._has_placeholder:
            self.on_search(self.entry.get())
    
    def _on_key_release(self, event):
        if self.on_search and not self._has_placeholder:
            self.after(300, lambda: self.on_search(self.entry.get()))
    
    def get(self) -> str:
        if self._has_placeholder:
            return ''
        return self.entry.get()
    
    def clear(self):
        self.entry.delete(0, 'end')
        self.entry.insert(0, self.placeholder)
        self.entry.config(fg=COLORS['text_secondary'])
        self._has_placeholder = True
