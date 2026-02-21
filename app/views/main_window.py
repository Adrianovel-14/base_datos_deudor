# -*- coding: utf-8 -*-
"""
Ventana principal - Gestión de Deudores
Con integración completa de vista de créditos
"""

import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional, List
from decimal import Decimal

from app.config import COLORS, FONTS, WINDOW_SIZE
from app.database import db
from app.models import Deudor, DeudorRepository, CreditoRepository
from app.ui import StatCard, FilterButton, SearchEntry, StatusBadge, IconButton, RoundedButton
from app.views.deudor_dialogs import DeudorDialog, DeudorDetailDialog


class MainWindow(tk.Frame):
    """Ventana principal de la aplicación"""
    
    def __init__(self, parent):
        super().__init__(parent, bg=COLORS['background'])
        
        self.parent = parent
        self.current_filter = 'TODOS'
        self.deudores: List[Deudor] = []
        self.creditos_window = None  # Referencia a ventana de créditos
        
        self._create_menu()
        self._create_content()
        
        # Actualizar créditos vencidos al iniciar
        self._update_vencidos()
        
        # Cargar datos
        self.refresh_data()
    
    def _create_menu(self):
        """Crea la barra de navegación superior"""
        navbar = tk.Frame(self, bg=COLORS['white'], height=50)
        navbar.pack(fill='x')
        navbar.pack_propagate(False)
        
        # Separador inferior
        tk.Frame(navbar, bg=COLORS['border'], height=1).pack(side='bottom', fill='x')
        
        # Links del menú
        menu_items = ["Deudor", "Créditos", "Reportes"]
        
        menu_frame = tk.Frame(navbar, bg=COLORS['white'])
        menu_frame.pack(side='left', padx=20)
        
        for item in menu_items:
            lbl = tk.Label(
                menu_frame,
                text=item,
                font=FONTS['body'],
                fg=COLORS['text_primary'],
                bg=COLORS['white'],
                padx=15,
                cursor='hand2'
            )
            lbl.pack(side='left')
            
            # Asignar comandos según el item
            if item == "Deudor":
                # Mostrar la vista principal de deudores/dashboard
                lbl.bind('<Button-1>', lambda e: self._show_dashboard())
            elif item == "Créditos":
                lbl.bind('<Button-1>', lambda e: self._open_creditos_window())
            elif item == "Reportes":
                lbl.bind('<Button-1>', lambda e: self._open_reportes())
            
            # Hover effect
            lbl.bind('<Enter>', lambda e, l=lbl: l.config(fg=COLORS['primary']))
            lbl.bind('<Leave>', lambda e, l=lbl: l.config(fg=COLORS['text_primary']))
    
    def _open_creditos_window(self):
        """Abre la ventana de gestión de créditos DENTRO del área principal"""
        try:
            # Importar aquí para evitar circular imports
            from app.views.creditos_window import CreditosWindow
            
            # 1. Limpiar el contenido actual (no la ventana completa)
            for widget in self.winfo_children():
                if isinstance(widget, tk.Frame) and widget != self._get_navbar():
                    widget.destroy()
            
            # 2. Ocultar elementos que no queremos en la vista de créditos
            self._hide_dashboard_elements()
            
            # 3. Crear área de contenido para créditos (manteniendo navbar)
            content_area = tk.Frame(self, bg=COLORS['background'])
            content_area.pack(fill='both', expand=True, padx=0, pady=0)
            
            # 4. Crear la vista de créditos DENTRO de nuestra ventana principal
            self.creditos_view = CreditosWindow(content_area)
            self.creditos_view.pack(fill='both', expand=True, padx=20, pady=20)
            
            # 5. Añadir botón para volver al dashboard
            self._add_back_button_to_creditos()
            
        except ImportError as e:
            messagebox.showerror("Error", f"No se pudo cargar el módulo de créditos: {str(e)}")
            self._show_dashboard()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir la gestión de créditos: {str(e)}")
            self._show_dashboard()

    def _get_navbar(self):
        """Obtiene la barra de navegación"""
        for child in self.winfo_children():
            if isinstance(child, tk.Frame) and child.winfo_height() == 50:
                return child
        return None

    def _hide_dashboard_elements(self):
        """Oculta elementos específicos del dashboard"""
        # Buscar y ocultar el contenido actual (excluyendo navbar)
        for child in self.winfo_children():
            if isinstance(child, tk.Frame) and child != self._get_navbar():
                child.pack_forget()

    def _add_back_button_to_creditos(self):
        """Añade botón para volver al dashboard en la vista de créditos"""
        if hasattr(self, 'creditos_view') and self.creditos_view:
            # Crear un frame superior para el botón de volver
            top_frame = tk.Frame(self.creditos_view, bg=COLORS['background'])
            top_frame.pack(fill='x', padx=0, pady=(0, 10))
            
            # Botón de volver al dashboard
            back_btn = tk.Button(
                top_frame,
                text="← Volver al Dashboard",
                font=FONTS['button'],
                bg=COLORS['secondary'],
                fg=COLORS['white'],
                relief='flat',
                padx=20,
                pady=8,
                cursor='hand2',
                command=self._show_dashboard
            )
            back_btn.pack(anchor='w')

    def _show_dashboard(self):
        """Vuelve a mostrar el dashboard principal"""
        # Destruir la vista de créditos si existe
        if hasattr(self, 'creditos_view'):
            try:
                self.creditos_view.destroy()
                self.creditos_view = None
            except:
                pass
        
        # Limpiar todo el contenido
        for widget in self.winfo_children():
            widget.destroy()
        
        # Recrear toda la interfaz desde cero
        self._create_menu()
        self._create_content()
        self.refresh_data()
    def _add_back_button(self):
        """Añade botón para volver al dashboard (legacy helper)."""
        # kept for compatibility but not used in current flow
        pass

    def _show_dashboard(self):
        """Muestra el dashboard principal.

        Destroys any content frames (keeping the navbar) and recreates the
        main content area so the 'Deudor' view is shown.
        """
        try:
            navbar = self._get_navbar()

            # Destroy all children except navbar
            for child in list(self.winfo_children()):
                if child is navbar:
                    continue
                try:
                    child.destroy()
                except Exception:
                    try:
                        child.pack_forget()
                    except Exception:
                        pass

            # Recreate content area
            self._create_content()
            self.refresh_data()
        except Exception as e:
            # Fallback: full rebuild
            for widget in list(self.winfo_children()):
                try:
                    widget.destroy()
                except:
                    pass
            self._create_menu()
            self._create_content()
            self.refresh_data()
    
    def _open_reportes(self):
        """Abre la vista de reportes dentro del área principal"""
        try:
            from app.views.reportes_window import ReportesWindow

            # Limpiar el contenido actual (no la barra de navegación)
            for widget in list(self.winfo_children()):
                if widget is self._get_navbar():
                    continue
                try:
                    widget.destroy()
                except Exception:
                    try:
                        widget.pack_forget()
                    except Exception:
                        pass

            # Crear área de contenido para reportes
            content_area = tk.Frame(self, bg=COLORS['background'])
            content_area.pack(fill='both', expand=True, padx=0, pady=0)

            # Instanciar la vista de reportes
            self.reportes_view = ReportesWindow(content_area)
            self.reportes_view.pack(fill='both', expand=True, padx=20, pady=20)

        except ImportError as e:
            messagebox.showerror("Error", f"No se pudo cargar el módulo de reportes: {str(e)}")
            self._show_dashboard()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo abrir reportes: {str(e)}")
            self._show_dashboard()
    
    def _create_content(self):
        """Crea el contenido principal"""
        content = tk.Frame(self, bg=COLORS['background'])
        content.pack(fill='both', expand=True, padx=30, pady=20)
        
        self._create_header(content)
        self._create_stats(content)
        self._create_filters(content)
        self._create_table(content)
    
    def _create_header(self, parent):
        """Crea el encabezado con título y botón nuevo"""
        header = tk.Frame(parent, bg=COLORS['background'])
        header.pack(fill='x', pady=(0, 20))
        
        # Icono y título
        title_frame = tk.Frame(header, bg=COLORS['background'])
        title_frame.pack(side='left')
        
        # Icono (círculo azul con icono de usuarios)
        icon_canvas = tk.Canvas(
            title_frame, 
            width=50, height=50, 
            bg=COLORS['background'],
            highlightthickness=0
        )
        icon_canvas.pack(side='left', padx=(0, 15))
        
        # Dibujar círculo azul
        icon_canvas.create_oval(5, 5, 45, 45, fill=COLORS['primary'], outline='')
        icon_canvas.create_text(25, 25, text="👥", font=('Segoe UI', 16), fill=COLORS['white'])
        
        # Títulos
        titles_frame = tk.Frame(title_frame, bg=COLORS['background'])
        titles_frame.pack(side='left')
        
        tk.Label(
            titles_frame,
            text="Gestión de Deudores",
            font=FONTS['title'],
            fg=COLORS['text_primary'],
            bg=COLORS['background'],
            anchor='w'
        ).pack(fill='x')
        
        tk.Label(
            titles_frame,
            text="Administra y da seguimiento a tus deudores",
            font=FONTS['subtitle'],
            fg=COLORS['text_secondary'],
            bg=COLORS['background'],
            anchor='w'
        ).pack(fill='x')
        
        # Botón Nuevo Deudor
        btn_frame = tk.Frame(header, bg=COLORS['background'])
        btn_frame.pack(side='right')
        
        self.new_btn = RoundedButton(
            btn_frame,
            text="+ Nuevo Deudor",
            command=self._new_deudor,
            width=160,
            height=42
        )
        self.new_btn.pack()
    
    def _create_stats(self, parent):
        """Crea las tarjetas de estadísticas"""
        stats_frame = tk.Frame(parent, bg=COLORS['background'])
        stats_frame.pack(fill='x', pady=(0, 20))
        
        # Configurar grid para 4 columnas iguales
        for i in range(4):
            stats_frame.columnconfigure(i, weight=1, uniform='stats')
        
        # Tarjetas de estadísticas
        self.stat_total = StatCard(stats_frame, "Total Deudores", "0")
        self.stat_total.grid(row=0, column=0, sticky='nsew', padx=(0, 10))
        
        self.stat_activos = StatCard(
            stats_frame, "Créditos Activos", "0",
            value_color=COLORS['primary']
        )
        self.stat_activos.grid(row=0, column=1, sticky='nsew', padx=10)
        
        self.stat_vencidos = StatCard(
            stats_frame, "Créditos Vencidos", "0",
            value_color=COLORS['danger']
        )
        self.stat_vencidos.grid(row=0, column=2, sticky='nsew', padx=10)
        
        self.stat_deuda = StatCard(stats_frame, "Deuda Total", "0.00 S/")
        self.stat_deuda.grid(row=0, column=3, sticky='nsew', padx=(10, 0))
    
    def _create_filters(self, parent):
        """Crea la barra de búsqueda y filtros"""
        filter_bar = tk.Frame(parent, bg=COLORS['white'])
        filter_bar.pack(fill='x', pady=(0, 0))
        filter_bar.configure(highlightbackground=COLORS['border'], highlightthickness=1)
        
        inner = tk.Frame(filter_bar, bg=COLORS['white'])
        inner.pack(fill='x', padx=15, pady=10)
        
        # Barra de búsqueda
        self.search_entry = SearchEntry(
            inner,
            placeholder="Buscar por nombre, documento o teléfono...",
            on_search=self._on_search,
            width=500
        )
        self.search_entry.pack(side='left', fill='x', expand=True)
        
        # Botones de filtro
        filter_frame = tk.Frame(inner, bg=COLORS['white'])
        filter_frame.pack(side='right')
        
        self.filter_buttons = {}
        filters = [
            ('TODOS', 'Todos'),
            ('ACTIVO', 'Activos'),
            ('INACTIVO', 'Inactivos'),
        ]
        
        for key, text in filters:
            btn = FilterButton(
                filter_frame,
                text=text,
                is_active=(key == 'TODOS'),
                command=lambda k=key: self._set_filter(k)
            )
            btn.pack(side='left', padx=2)
            self.filter_buttons[key] = btn
    
    def _create_table(self, parent):
        """Crea la tabla de deudores"""
        # Usar Treeview para alinear columnas como en la vista de créditos
        table_frame = tk.Frame(parent, bg=COLORS['background'])
        table_frame.pack(fill='both', expand=True)

        scrollbar = ttk.Scrollbar(table_frame)
        scrollbar.pack(side='right', fill='y')

        # Columnas: nombre, documento, telefono, estado, deuda_actual, acciones
        self._table_columns = ['nombre', 'documento', 'telefono', 'estado', 'deuda_actual', 'acciones']
        self.tree = ttk.Treeview(
            table_frame,
            columns=tuple(self._table_columns),
            show='headings',
            height=15,
            yscrollcommand=scrollbar.set
        )

        scrollbar.config(command=self.tree.yview)

        # Configurar columnas con anchos similares a la vista de créditos
        columns_cfg = [
            ('nombre', 'Nombre', 260),
            ('documento', 'Documento', 110),
            ('telefono', 'Teléfono', 120),
            ('estado', 'Estado', 100),
            ('deuda_actual', 'Deuda Actual', 140),
            ('acciones', 'Acciones', 120),
        ]

        for col_id, heading, width in columns_cfg:
            self.tree.heading(col_id, text=heading)
            self.tree.column(col_id, width=width, minwidth=60, anchor='w')

        style = ttk.Style()
        style.configure("Treeview",
            background=COLORS['white'],
            foreground=COLORS['text_primary'],
            fieldbackground=COLORS['white'],
            font=FONTS.get('small', ('Segoe UI', 10)),
            rowheight=36
        )
        style.configure("Treeview.Heading",
            font=FONTS.get('small_bold', ('Segoe UI', 9, 'bold')),
            background='#f0f0f0',
            foreground=COLORS['text_primary']
        )

        # Tags para color por estado (si se desea)
        self.tree.tag_configure('ACTIVO', foreground=COLORS['primary'])
        self.tree.tag_configure('INACTIVO', foreground=COLORS['text_secondary'])

        self.tree.pack(side='left', fill='both', expand=True)

        # Bindings básicos
        self.tree.bind('<<TreeviewSelect>>', lambda e: None)
        self.tree.bind('<Double-1>', self._on_tree_double_click)

    
    def _on_frame_configure(self, event):
        """Ajusta la región de scroll"""
        self.table_canvas.configure(scrollregion=self.table_canvas.bbox('all'))
    
    def _on_canvas_configure(self, event):
        """Ajusta el ancho del frame interior"""
        self.table_canvas.itemconfig(self.canvas_window, width=event.width)
    
    def _on_mousewheel(self, event):
        """Maneja el scroll con la rueda del mouse"""
        self.table_canvas.yview_scroll(int(-1 * (event.delta / 120)), 'units')
    
    def _create_row(self, deudor: Deudor) -> tk.Frame:
        """Crea una fila de la tabla"""
        row = tk.Frame(self.rows_frame, bg=COLORS['white'])
        row.pack(fill='x')

        # Configurar 6 columnas usando los pesos definidos en la creación de la tabla
        for i, w in enumerate(getattr(self, 'table_col_weights', [28, 18, 18, 10, 16, 10])):
            row.columnconfigure(i, weight=w)
        
        # Hover effect
        def on_enter(e):
            row.configure(bg=COLORS['background'])
            for child in row.winfo_children():
                if isinstance(child, tk.Frame):
                    child.configure(bg=COLORS['background'])
                    for grandchild in child.winfo_children():
                        if isinstance(grandchild, (tk.Label, tk.Frame)):
                            try:
                                grandchild.configure(bg=COLORS['background'])
                            except:
                                pass
        
        def on_leave(e):
            row.configure(bg=COLORS['white'])
            for child in row.winfo_children():
                if isinstance(child, tk.Frame):
                    child.configure(bg=COLORS['white'])
                    for grandchild in child.winfo_children():
                        if isinstance(grandchild, (tk.Label, tk.Frame)):
                            try:
                                grandchild.configure(bg=COLORS['white'])
                            except:
                                pass
        
        row.bind('<Enter>', on_enter)
        row.bind('<Leave>', on_leave)
        
        # Nombre
        tk.Label(
            row,
            text=deudor.nombre,
            font=FONTS['body'],
            fg=COLORS['text_primary'],
            bg=COLORS['white'],
            anchor='w'
        ).grid(row=0, column=0, sticky='w', padx=12, pady=14)

        # Documento
        tk.Label(
            row,
            text=deudor.documento or '-',
            font=FONTS['body'],
            fg=COLORS['primary'],
            bg=COLORS['white'],
            anchor='w'
        ).grid(row=0, column=1, sticky='w', padx=8, pady=14)

        # Teléfono
        tk.Label(
            row,
            text=deudor.telefono or '-',
            font=FONTS['body'],
            fg=COLORS['text_primary'],
            bg=COLORS['white'],
            anchor='w'
        ).grid(row=0, column=2, sticky='w', padx=8, pady=14)

        # Estado
        # Determinar estado visual: 'ACTIVO' si tiene al menos un crédito VIGENTE/VENCIDO, sino 'INACTIVO'
        if getattr(deudor, 'count_creditos_activos', 0) > 0:
            status = 'ACTIVO'
        else:
            status = 'INACTIVO'

        status_container = tk.Frame(row, bg=COLORS['white'])
        StatusBadge(status_container, status).pack(side='left', padx=0, pady=10)
        status_container.grid(row=0, column=3, sticky='w', padx=8)

        # Deuda
        tk.Label(
            row,
            text=f"S/ {deudor.deuda_actual:,.2f}",
            font=FONTS['body'],
            fg=COLORS['text_primary'],
            bg=COLORS['white'],
            anchor='w'
        ).grid(row=0, column=4, sticky='w', padx=12, pady=14)

        # Acciones
        actions_container = tk.Frame(row, bg=COLORS['white'])
        actions_container.grid(row=0, column=5, sticky='w', padx=8)

        actions_inner = tk.Frame(actions_container, bg=COLORS['white'])
        actions_inner.pack(side='left')
        
        IconButton(
            actions_inner,
            icon='view',
            command=lambda d=deudor: self._view_deudor(d)
        ).pack(side='left', padx=3)
        
        IconButton(
            actions_inner,
            icon='edit',
            command=lambda d=deudor: self._edit_deudor(d)
        ).pack(side='left', padx=3)
        
        IconButton(
            actions_inner,
            icon='delete',
            color=COLORS['danger'],
            hover_color='#DC2626',
            command=lambda d=deudor: self._delete_deudor(d)
        ).pack(side='left', padx=3)
        
        # Separador (usar grid para no mezclar pack/grid en el mismo contenedor)
        sep = tk.Frame(row, bg=COLORS['border'], height=1)
        sep.grid(row=1, column=0, columnspan=6, sticky='ew')
        # Asegurar que la segunda fila no ocupe demasiado espacio
        row.grid_rowconfigure(1, weight=0)
        
        return row
    
    def refresh_data(self):
        """Actualiza los datos de la tabla"""
        try:
            # Obtener estadísticas
            stats = DeudorRepository.get_statistics()
            
            self.stat_total.update_value(str(stats['total_deudores']))
            self.stat_activos.update_value(str(stats['creditos_activos']), COLORS['primary'])
            self.stat_vencidos.update_value(str(stats['creditos_vencidos']), COLORS['danger'])
            self.stat_deuda.update_value(f"{stats['deuda_total']:,.2f} S/")
            
            # Obtener deudores
            filtro = None if self.current_filter == 'TODOS' else self.current_filter
            busqueda = self.search_entry.get() if hasattr(self, 'search_entry') else None
            
            self.deudores = DeudorRepository.get_all(filtro_estado=filtro, busqueda=busqueda)
            
            # Limpiar tabla
            # Limpiar Treeview
            try:
                self.tree.delete(*self.tree.get_children())
            except Exception:
                pass

            # Insertar filas en el treeview
            for deudor in self.deudores:
                estado = 'ACTIVO' if getattr(deudor, 'count_creditos_activos', 0) > 0 else 'INACTIVO'
                deuda_text = f"S/ {deudor.deuda_actual:,.2f}"
                acciones = '👁️  ✏️  🗑️'
                tag = 'ACTIVO' if estado == 'ACTIVO' else 'INACTIVO'
                # Use codigo_deudor as the item iid so we can open details by double-click
                iid = str(getattr(deudor, 'codigo_deudor', ''))
                if iid:
                    self.tree.insert('', 'end', iid=iid, values=(deudor.nombre, deudor.documento or '-', deudor.telefono or '-', estado, deuda_text, acciones), tags=(tag,))
                else:
                    self.tree.insert('', 'end', values=(deudor.nombre, deudor.documento or '-', deudor.telefono or '-', estado, deuda_text, acciones), tags=(tag,))

            # Mensaje si no hay datos
            if not self.deudores:
                # Mostrar una fila vacía con mensaje
                self.tree.insert('', 'end', values=("No se encontraron deudores", '', '', '', '', ''), tags=('INACTIVO',))
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar datos: {str(e)}")
    
    def _update_vencidos(self):
        """Actualiza el estado de créditos vencidos"""
        try:
            CreditoRepository.actualizar_vencidos()
        except:
            pass  # Ignorar errores silenciosamente
    
    def _set_filter(self, filter_key: str):
        """Establece el filtro activo"""
        self.current_filter = filter_key
        
        # Actualizar botones
        for key, btn in self.filter_buttons.items():
            btn.set_active(key == filter_key)
        
        self.refresh_data()

    def _on_tree_double_click(self, event):
        """Abrir detalle del deudor al hacer doble click en la fila"""
        try:
            item = self.tree.identify_row(event.y)
            if not item:
                return
            # item is the iid we set when inserting (codigo_deudor)
            try:
                codigo = int(item)
            except Exception:
                # if iid is not numeric, try to get selected item's values and match by name
                vals = self.tree.item(item, 'values')
                nombre = vals[0] if vals else None
                # Buscar en la lista cargada
                for d in self.deudores:
                    if d.nombre == nombre:
                        codigo = d.codigo_deudor
                        break
                else:
                    return

            deudor_actual = DeudorRepository.get_by_id(codigo)
            if deudor_actual:
                DeudorDetailDialog(self, deudor_actual)
        except Exception:
            pass
    
    def _on_search(self, query: str):
        """Maneja la búsqueda"""
        self.refresh_data()
    
    def _new_deudor(self):
        """Abre el diálogo para nuevo deudor"""
        DeudorDialog(self, on_save=self.refresh_data)
    
    def _view_deudor(self, deudor: Deudor):
        """Muestra los detalles del deudor"""
        # Recargar datos actualizados
        deudor_actual = DeudorRepository.get_by_id(deudor.codigo_deudor)
        if deudor_actual:
            DeudorDetailDialog(self, deudor_actual)
    
    def _edit_deudor(self, deudor: Deudor):
        """Abre el diálogo para editar"""
        deudor_actual = DeudorRepository.get_by_id(deudor.codigo_deudor)
        if deudor_actual:
            DeudorDialog(self, deudor=deudor_actual, on_save=self.refresh_data)
    
    def _delete_deudor(self, deudor: Deudor):
        """Elimina un deudor"""
        if messagebox.askyesno(
            "Confirmar eliminación",
            f"¿Está seguro de eliminar a {deudor.nombre}?"
        ):
            try:
                DeudorRepository.delete(deudor.codigo_deudor)
                self.refresh_data()
                messagebox.showinfo("Éxito", "Deudor eliminado correctamente")
            except ValueError as e:
                messagebox.showerror("Error", str(e))
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar: {str(e)}")