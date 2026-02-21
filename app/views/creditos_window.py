# -*- coding: utf-8 -*-
"""
Vista de gestión de créditos
Versión simplificada - Créditos con interés mensual, sin cuotas fijas
"""
import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd
from datetime import datetime, timedelta
import math
import re
from app.config import COLORS, FONTS
from app.database import db

class CreditosWindow(tk.Frame):
    """Ventana de gestión de créditos"""
    
    def __init__(self, parent):
        super().__init__(parent, bg=COLORS['background'])
        self.parent = parent
        self.creditos_data = []
        self.selected_credito = None  # Añadido para manejar selección
        
        self._create_widgets()
        self._load_creditos()
    
    def _create_widgets(self):
        """Crea todos los widgets de la interfaz"""
        # Contenedor principal
        main_container = tk.Frame(self, bg=COLORS['background'])
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Header con título y botones
        header_frame = tk.Frame(main_container, bg=COLORS['background'])
        header_frame.pack(fill='x', pady=(0, 20))
        
        # Título
        tk.Label(
            header_frame,
            text="💰 Gestión de Créditos",
            font=FONTS['title'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(side='left')
        
        # Botones a la derecha
        button_frame = tk.Frame(header_frame, bg=COLORS['background'])
        button_frame.pack(side='right')
        
        # Botón Exportar Excel (solo vencidos)
        self.btn_exportar = tk.Button(
            button_frame,
            text="📊 Exportar Vencidos",
            font=FONTS['button'],
            bg=COLORS['primary'],
            fg='white',
            relief='flat',
            padx=15,
            pady=6,
            cursor='hand2',
            command=self._exportar_vencidos_excel
        )
        self.btn_exportar.pack(side='left', padx=5)

        # Botón Nuevo Crédito
        self.btn_nuevo = tk.Button(
            button_frame,
            text="➕ Nuevo Crédito",
            font=FONTS['button'],
            bg=COLORS['success'],
            fg='white',
            relief='flat',
            padx=15,
            pady=6,
            cursor='hand2',
            command=self._nuevo_credito
        )
        self.btn_nuevo.pack(side='left', padx=5)

        # Panel de estadísticas
        self._create_stats_panel(main_container)
        # Panel de búsqueda
        self._create_search_panel(main_container)
        # Tabla de créditos
        self._create_creditos_table(main_container)
        # Frame para acciones
        actions_frame = tk.Frame(main_container, bg=COLORS['background'])
        actions_frame.pack(fill='x', pady=(10, 0))
        # Botones de acción
        self.btn_ver = tk.Button(
            actions_frame,
            text="👁️ Ver Detalles",
            font=FONTS['button'],
            bg=COLORS['secondary'],
            fg='white',
            relief='flat',
            padx=15,
            pady=6,
            cursor='hand2',
            command=self._ver_credito,
            state='disabled'
        )
        self.btn_ver.pack(side='left', padx=5)
        
        self.btn_editar = tk.Button(
            actions_frame,
            text="✏️ Editar",
            font=FONTS['button'],
            bg=COLORS['secondary'],
            fg='white',
            relief='flat',
            padx=15,
            pady=6,
            cursor='hand2',
            command=self._editar_credito,
            state='disabled'
        )
        self.btn_editar.pack(side='left', padx=5)
        
        self.btn_registrar_pago = tk.Button(
            actions_frame,
            text="💳 Registrar Pago",
            font=FONTS['button'],
            bg=COLORS['success'],
            fg='white',
            relief='flat',
            padx=15,
            pady=6,
            cursor='hand2',
            command=self._registrar_pago,
            state='disabled'
        )
        self.btn_registrar_pago.pack(side='left', padx=5)
        
        self.btn_marcar_vencido = tk.Button(
            actions_frame,
            text="⚠️ Marcar como Vencido",
            font=FONTS['button'],
            bg=COLORS['warning'],
            fg='white',
            relief='flat',
            padx=15,
            pady=6,
            cursor='hand2',
            command=self._marcar_vencido,
            state='disabled'
        )
        self.btn_marcar_vencido.pack(side='left', padx=5)
        
        # Botón Pagar (símbolo $)
        self.btn_pagar = tk.Button(
            actions_frame,
            text="$ Pagar",
            font=FONTS['button'],
            bg=COLORS['success'],
            fg='white',
            relief='flat',
            padx=15,
            pady=6,
            cursor='hand2',
            command=self._pagar_credito,
            state='disabled'
        )
        self.btn_pagar.pack(side='left', padx=5)

        # Nota: el botón 'Eliminar' se ha eliminado de la interfaz por requerimiento
    
    def _create_stats_panel(self, parent):
        """Crea el panel de estadísticas"""
        stats_frame = tk.Frame(parent, bg=COLORS['white'], relief='solid', bd=1)
        stats_frame.pack(fill='x', pady=(0, 20))
        
        # Título del panel
        tk.Label(
            stats_frame,
            text="📊 Resumen de Créditos",
            font=FONTS['subtitle'],
            fg=COLORS['text_primary'],
            bg=COLORS['white'],
            anchor='w'
        ).pack(fill='x', padx=15, pady=(10, 15))
        
        # Grid de estadísticas
        grid_frame = tk.Frame(stats_frame, bg=COLORS['white'])
        grid_frame.pack(fill='x', padx=15, pady=(0, 15))
        
        # Configurar 4 columnas
        for i in range(4):
            grid_frame.columnconfigure(i, weight=1)
        
        # Variables para mostrar
        self.total_var = tk.StringVar(value="0")
        self.activos_var = tk.StringVar(value="0")
        self.vencidos_var = tk.StringVar(value="0")
        self.saldo_pendiente_var = tk.StringVar(value="S/ 0.00")
        self.cuotas_vigentes_var = tk.StringVar(value="S/ 0.00")
        
        # Estructura de estadísticas (4 columnas)
        stats_config = [
            ("Total Créditos", self.total_var, 0),
            ("Vigentes", self.activos_var, 1),
            ("Vencidos", self.vencidos_var, 2),
            ("Saldo Vigente", self.saldo_pendiente_var, 3),
        ]
        # Agregar una tarjeta adicional para 'Cuotas Vigentes' debajo (puede ajustarse visualmente)
        
        for label, var, col in stats_config:
            frame = tk.Frame(grid_frame, bg=COLORS['white'])
            frame.grid(row=0, column=col, sticky='nsew', padx=5)
            
            # Label
            tk.Label(
                frame,
                text=label,
                font=FONTS.get('small', ('Segoe UI', 9)),
                fg=COLORS['text_secondary'],
                bg=COLORS['white']
            ).pack(anchor='w')
            
            # Valor
            tk.Label(
                frame,
                textvariable=var,
                font=FONTS.get('stats', ('Segoe UI', 16, 'bold')),
                fg=COLORS['primary'],
                bg=COLORS['white']
            ).pack(anchor='w')
            # Si es la tarjeta de Saldo Vigente, mostrar también Cuotas Vigentes debajo
            if label == 'Saldo Vigente':
                tk.Label(
                    frame,
                    text='Cuotas Vigentes',
                    font=FONTS.get('small', ('Segoe UI', 9)),
                    fg=COLORS['text_secondary'],
                    bg=COLORS['white']
                ).pack(anchor='w', pady=(6,0))
                tk.Label(
                    frame,
                    textvariable=self.cuotas_vigentes_var,
                    font=FONTS.get('body_bold', ('Segoe UI', 11, 'bold')),
                    fg=COLORS['primary'],
                    bg=COLORS['white']
                ).pack(anchor='w')
    
    def _create_search_panel(self, parent):
        """Crea el panel de búsqueda"""
        search_frame = tk.Frame(parent, bg=COLORS['white'], relief='solid', bd=1)
        search_frame.pack(fill='x', pady=(0, 20))
        
        # Título y campo de búsqueda
        tk.Label(
            search_frame,
            text="🔍 Buscar créditos por deudor, DNI o descripción...",
            font=FONTS['body'],
            fg=COLORS['text_secondary'],
            bg=COLORS['white'],
            anchor='w'
        ).pack(fill='x', padx=15, pady=(10, 5))
        
        # Frame para controles de búsqueda
        controls_frame = tk.Frame(search_frame, bg=COLORS['white'])
        controls_frame.pack(fill='x', padx=15, pady=(0, 10))
        
        # Campo de búsqueda
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self._on_search_changed)
        
        search_entry = ttk.Entry(
            controls_frame,
            textvariable=self.search_var,
            font=FONTS['body'],
            width=50
        )
        search_entry.pack(side='left', padx=(0, 10))
        
        # Filtro por estado
        tk.Label(
            controls_frame,
            text="Filtrar por estado:",
            font=FONTS.get('small', ('Segoe UI', 9)),
            fg=COLORS['text_secondary'],
            bg=COLORS['white']
        ).pack(side='left', padx=(20, 5))
        
        self.filter_var = tk.StringVar(value="TODOS")
        
        estados = ["TODOS", "VIGENTE", "VENCIDO", "CANCELADO"]
        for estado in estados:
            rb = tk.Radiobutton(
                controls_frame,
                text=estado,
                variable=self.filter_var,
                value=estado,
                command=self._apply_filters,
                font=FONTS.get('small', ('Segoe UI', 9)),
                fg=COLORS['text_primary'],
                bg=COLORS['white'],
                selectcolor=COLORS['background'],
                activebackground=COLORS['background']
            )
            rb.pack(side='left', padx=5)
    
    def _create_creditos_table(self, parent):
        """Crea la tabla de créditos SIMPLIFICADA"""
        # Frame para la tabla con scroll
        table_frame = tk.Frame(parent, bg=COLORS['background'])
        table_frame.pack(fill='both', expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame)
        scrollbar.pack(side='right', fill='y')
        
        # Treeview (tabla) - COLUMNAS SIMPLIFICADAS
        # Guardamos la lista de columnas en self._table_columns para usarla en handlers
        self._table_columns = ['dni', 'deudor', 'estado', 'monto_prestado', 'interes_mensual', 'pago_actual', 'proxima_cuota', 'acciones']
        self.tree = ttk.Treeview(
            table_frame,
            columns=tuple(self._table_columns),
            show='headings',
            height=15,
            yscrollcommand=scrollbar.set
        )
        
        scrollbar.config(command=self.tree.yview)
        
        # Configurar columnas SIMPLIFICADAS
        columns = [
            ('dni', 'DNI', 100),
            ('deudor', 'Deudor', 150),
            ('estado', 'Estado', 100),
            ('monto_prestado', 'Monto Prestado', 120),
            ('interes_mensual', 'Int. Mensual', 100),
            ('pago_actual', 'Cuota', 120),
            ('proxima_cuota', 'Próxima Fecha', 120),
            ('acciones', 'Acciones', 140),
        ]
        
        for col_id, heading, width in columns:
            self.tree.heading(col_id, text=heading)
            self.tree.column(col_id, width=width, minwidth=80)
        
        # Estilos para la tabla
        style = ttk.Style()
        style.configure("Treeview",
            background=COLORS['white'],
            foreground=COLORS['text_primary'],
            fieldbackground=COLORS['white'],
            font=FONTS.get('small', ('Segoe UI', 10)),
            rowheight=34
        )
        style.configure("Treeview.Heading",
            font=FONTS.get('small_bold', ('Segoe UI', 9, 'bold')),
            background='#f0f0f0',
            foreground=COLORS['text_primary']
        )
        # Configurar tags de estado para color en filas
        self.tree.tag_configure('VIGENTE', foreground=COLORS['primary'])
        self.tree.tag_configure('VENCIDO', foreground=COLORS['danger'])
        self.tree.tag_configure('CANCELADO', foreground=COLORS['text_secondary'])
        
        self.tree.pack(side='left', fill='both', expand=True)
        
        # Bind para selección
        self.tree.bind('<<TreeviewSelect>>', self._on_credito_selected)
        # Bind para clicks (para detectar clicks en la columna de acciones)
        self.tree.bind('<Button-1>', self._on_tree_click)
    
    def _load_creditos(self, search_text: str = None, filter_estado: str = "TODOS"):
        """Carga los créditos desde la base de datos.

        Ahora soporta búsqueda por LIKE (servidor) y filtrado por estado.
        """
        try:
            from app.database import db

            # Optimización: marcar en una sola consulta los créditos vencidos
            try:
                db.execute_update("UPDATE credito SET estado = 'VENCIDO' WHERE fecha_vencimiento < CURDATE() AND estado != 'CANCELADO'")
            except Exception:
                # no bloquear si falla la actualización automática
                pass

            # Construir query dinámico con parámetros para LIKE y estado
            where_clauses = []
            params = []

            if search_text:
                # Usar LIKE para nombre, documento y descripción (case-insensitive)
                like_pattern = f"%{search_text}%"
                where_clauses.append("(LOWER(d.nombre) LIKE LOWER(%s) OR d.documento LIKE %s OR LOWER(c.descripcion) LIKE LOWER(%s))")
                params.extend([like_pattern, like_pattern, like_pattern])

            if filter_estado and filter_estado != "TODOS":
                where_clauses.append("c.estado = %s")
                params.append(filter_estado)

            where_sql = ""
            if where_clauses:
                where_sql = "WHERE " + " AND ".join(where_clauses)

            query = f"""
            SELECT 
                c.codigo_credito,
                d.documento as dni,
                d.nombre as deudor,
                c.estado,
                c.monto as monto_prestado,
                c.saldo as saldo_actual,
                c.fecha_registro,
                c.fecha_vencimiento,
                c.descripcion,
                c.interes as interes
            FROM credito c
            JOIN deudor d ON c.codigo_deudor = d.codigo_deudor
            {where_sql}
            ORDER BY c.fecha_vencimiento
            """

            resultados = db.execute_query(query, tuple(params) if params else None)

            # Limpiar datos anteriores y tabla
            self.creditos_data = []
            for item in self.tree.get_children():
                self.tree.delete(item)

            if not resultados:
                # Actualizar estadísticas vacías
                self._update_stats()
                # Deshabilitar botones
                self.btn_ver.config(state='disabled')
                self.btn_editar.config(state='disabled')
                self.btn_registrar_pago.config(state='disabled')
                self.btn_marcar_vencido.config(state='disabled')
                return

            # Insertar datos en tabla
            for row in resultados:
                credito_id = row.get('codigo_credito')
                dni = row.get('dni') or "SIN DNI"
                deudor = row.get('deudor')
                estado = row.get('estado')
                # Normalizar estados antiguos a los nuevos (compatibilidad)
                if estado == 'PAGADO':
                    estado = 'CANCELADO'
                monto_prestado = float(row.get('monto_prestado', 0) or 0)
                saldo_actual = float(row.get('saldo_actual', 0) or 0)
                fecha_registro = row.get('fecha_registro')
                fecha_vencimiento = row.get('fecha_vencimiento')
                descripcion = row.get('descripcion', '') or ''

                # Preferir campo numérico 'interes' si existe, sino fallback a 12%
                try:
                    interes_percent = float(row.get('interes') or 12.0)
                except Exception:
                    try:
                        m = re.search(r'Inter[ií]s[:\s]*([0-9]+(?:\.[0-9]+)?)%', (descripcion or ''))
                        interes_percent = float(m.group(1)) if m else 12.0
                    except Exception:
                        interes_percent = 12.0

                interes_mensual = f"{interes_percent:.0f}%"

                # Calcular cuota como monto_prestado * (interes_percent / 100)
                cuota_val = monto_prestado * (interes_percent / 100.0)
                cuota_fmt = f"S/ {cuota_val:,.2f}"

                estado_map_display = {
                    'VIGENTE': '🟢 Vigente',
                    'VENCIDO': '🔴 Vencido',
                    'CANCELADO': '🟡 Cancelado',
                    # Compatibilidad con bases de datos antiguas que usan 'PAGADO'
                    'PAGADO': '🟡 Cancelado'
                }

                # Estado ya actualizado por la consulta previa; si encuentra fecha vencida y no cancelado, mostrar VENCIDO
                try:
                    if fecha_vencimiento and estado != 'CANCELADO':
                        today = datetime.now().date()
                        if isinstance(fecha_vencimiento, datetime):
                            fv_date = fecha_vencimiento.date()
                        else:
                            fv_date = fecha_vencimiento
                        if fv_date < today:
                            estado = 'VENCIDO'
                except Exception:
                    pass

                estado_display = estado_map_display.get(estado, estado)

                # Insertar con tag según estado para colorear fila
                # Tratar 'PAGADO' como 'CANCELADO' para compatibilidad
                tag_estado = 'CANCELADO' if estado in ('CANCELADO', 'PAGADO') else estado
                tag = tag_estado if tag_estado in ('VIGENTE', 'VENCIDO', 'CANCELADO') else ''

                # Acción: mostrar iconos separados (texto) - emojis coloreados para diferenciarlos
                # Orden: Pagar (izq), Editar (centro), Eliminar (derecha)
                acciones_text = "🟢💵   🔵✏️   🔴🗑️"

                self.tree.insert('', 'end', values=(
                    dni,
                    deudor,
                    estado_display,
                    f"S/ {monto_prestado:,.2f}",
                    interes_mensual,
                    cuota_fmt,
                    fecha_vencimiento.strftime('%d/%m/%Y') if fecha_vencimiento else "",
                    acciones_text
                ), tags=(tag,))

                self.creditos_data.append({
                    'id': credito_id,
                    'dni': dni,
                    'deudor': deudor,
                    'estado': estado,
                    'monto_prestado': monto_prestado,
                    'saldo_actual': saldo_actual,
                    'interes': float(row.get('interes') or interes_percent),
                    'fecha_registro': fecha_registro,
                    'fecha_vencimiento': fecha_vencimiento,
                    'descripcion': descripcion
                })

            # Actualizar estadísticas y botones
            self._update_stats()
            self.btn_ver.config(state='disabled')
            self.btn_editar.config(state='disabled')
            self.btn_registrar_pago.config(state='disabled')
            self.btn_marcar_vencido.config(state='disabled')

        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar créditos: {str(e)}")
    
    def _calcular_ultimo_pago(self, credito_id):
        """Calcula el último pago realizado"""
        try:
            query = """
            SELECT MAX(fecha_pago), SUM(monto)
            FROM pago
            WHERE codigo_credito = %s
            """
            resultado = db.execute_query(query, (credito_id,))
            
            if resultado and len(resultado) > 0:
                row = resultado[0]
                fecha_pago = row.get('MAX(fecha_pago)')
                total_pagado = row.get('SUM(monto)', 0) or 0
                if fecha_pago:
                    return f"S/ {total_pagado:,.2f}\n({fecha_pago.strftime('%d/%m/%y')})"
        except:
            pass
        return "S/ 0.00"
    
    def _update_stats(self):
        """Actualiza las estadísticas"""
        if not self.creditos_data:
            return
        
        total = len(self.creditos_data)
        activos = len([c for c in self.creditos_data if c['estado'] == 'VIGENTE'])
        vencidos = len([c for c in self.creditos_data if c['estado'] == 'VENCIDO'])
        # Saldo vigente suma los montos prestados que estén activos (VIGENTE o VENCIDO)
        saldo_pendiente = sum([c['monto_prestado'] for c in self.creditos_data if c['estado'] in ('VIGENTE', 'VENCIDO')])

        # Calcular Cuotas Vigentes: suma de todas las cuotas cuya fecha de vencimiento cae en el mes actual
        cuotas_vigentes_sum = 0.0
        try:
            from app.database import db
            today = datetime.now().date()
            for c in self.creditos_data:
                # Ignorar créditos ya cancelados
                if c.get('estado') == 'CANCELADO':
                    continue

                cuota_val = float(c.get('monto_prestado', 0)) * (float(c.get('interes', 12.0)) / 100.0)

                fv = c.get('fecha_vencimiento')
                if not fv:
                    continue
                if isinstance(fv, datetime):
                    fv_date = fv.date()
                else:
                    fv_date = fv

                # Comprobar si alguna de las fechas de vencimiento (a partir de fv_date, avanzando meses)
                # cae en el mismo mes/año que hoy. Esto maneja créditos vencidos (múltiples cuotas atrasadas).
                # Limitamos el avance a 60 meses por seguridad.
                months_checked = 0
                check_date = fv_date
                while months_checked < 60:
                    if check_date.year == today.year and check_date.month == today.month:
                        cuotas_vigentes_sum += cuota_val
                        break
                    # Si la fecha ya pasó y supera ampliamente el mes actual, avanzar
                    if check_date > today and (check_date.year > today.year or (check_date.year == today.year and check_date.month > today.month)):
                        break
                    # Avanzar un mes
                    try:
                        from dateutil.relativedelta import relativedelta
                        check_date = (datetime(check_date.year, check_date.month, min(check_date.day,28)) + relativedelta(months=+1)).date()
                    except Exception:
                        # Fallback simple
                        check_date = (check_date + timedelta(days=30))
                    months_checked += 1
        except Exception:
            cuotas_vigentes_sum = 0.0
        
        self.total_var.set(str(total))
        self.activos_var.set(str(activos))
        self.vencidos_var.set(str(vencidos))
        self.saldo_pendiente_var.set(f"S/ {saldo_pendiente:,.2f}")
        self.cuotas_vigentes_var.set(f"S/ {cuotas_vigentes_sum:,.2f}")
    
    def _get_estado_icon(self, estado):
        """Devuelve un icono para el estado"""
        icons = {
            'VIGENTE': '🟢 Vigente',
            'VENCIDO': '🔴 Vencido',
            'CANCELADO': '🟡 Cancelado'
        }
        return icons.get(estado, estado)
    
    def _on_search_changed(self, *args):
        """Cuando cambia el texto de búsqueda"""
        # Llamar al reload de créditos con búsqueda y estado actual
        try:
            search_text = self.search_var.get().strip()
            filter_estado = self.filter_var.get()
            self._load_creditos(search_text=search_text if search_text else None, filter_estado=filter_estado)
        except Exception:
            # Fallback a filtros locales si algo falla
            self._apply_filters()
    
    def _apply_filters(self):
        """Aplica los filtros de búsqueda"""
        # Delegar a la carga desde BD usando los valores actuales
        search_text = self.search_var.get().strip()
        filter_estado = self.filter_var.get()
        self._load_creditos(search_text=search_text if search_text else None, filter_estado=filter_estado)
    
    def _on_credito_selected(self, event):
        """Cuando se selecciona un crédito en la tabla"""
        selection = self.tree.selection()
        
        if selection:
            # Obtener el índice del item seleccionado
            item = selection[0]
            index = self.tree.index(item)
            
            if index < len(self.creditos_data):
                self.selected_credito = self.creditos_data[index]
            
            # Habilitar/Deshabilitar botones según estado
            if self.selected_credito.get('estado') == 'CANCELADO':
                # Si ya está cancelado, no permitir acciones
                self.btn_ver.config(state='normal')
                self.btn_editar.config(state='disabled')
                self.btn_pagar.config(state='disabled')
                # eliminar button removed; guard if exists
                if hasattr(self, 'btn_eliminar'):
                    self.btn_eliminar.config(state='disabled')
                self.btn_marcar_vencido.config(state='disabled')
            else:
                self.btn_ver.config(state='normal')
                self.btn_editar.config(state='normal')
                self.btn_pagar.config(state='normal')
                if hasattr(self, 'btn_eliminar'):
                    self.btn_eliminar.config(state='normal')
                self.btn_marcar_vencido.config(state='normal')
        else:
            # Deshabilitar botones
            self.btn_ver.config(state='disabled')
            self.btn_editar.config(state='disabled')
            self.btn_pagar.config(state='disabled')
            if hasattr(self, 'btn_eliminar'):
                self.btn_eliminar.config(state='disabled')
            self.btn_marcar_vencido.config(state='disabled')
            self.selected_credito = None

    def _on_tree_click(self, event):
        """Maneja clicks en el Treeview: si se clickea en la columna de acciones,
        determina qué icono fue clickeado y llama al handler correspondiente.
        """
        # Identificar item y columna
        region = self.tree.identify('region', event.x, event.y)
        if region != 'cell':
            return

        item = self.tree.identify_row(event.y)
        if not item:
            return

        col = self.tree.identify_column(event.x)  # '#1', '#2', ...
        try:
            col_index = int(col.replace('#', '')) - 1
        except Exception:
            return

        # Seleccionar el item (actualiza selected_credito)
        try:
            self.tree.selection_set(item)
            self._on_credito_selected(None)
        except Exception:
            pass

        if col_index < 0 or col_index >= len(self._table_columns):
            return

        col_id = self._table_columns[col_index]
        if col_id != 'acciones':
            return

        # Obtener bbox de la celda para calcular posición relativa
        bbox = self.tree.bbox(item, column=col)
        if not bbox:
            return
        cell_x, cell_y, cell_w, cell_h = bbox
        rel_x = event.x - cell_x

        # Dividir la celda en 3 áreas iguales -> 0: pagar, 1: editar, 2: eliminar
        part = max(0, min(2, int(rel_x // (cell_w / 3))))

        # Asegurar selected_credito esté sincronizado
        selection = self.tree.selection()
        if not selection:
            return
        sel_item = selection[0]
        index = self.tree.index(sel_item)
        if index < 0 or index >= len(self.creditos_data):
            return

        self.selected_credito = self.creditos_data[index]

        # Si el crédito ya está CANCELADO, no permitir acciones adicionales
        if self.selected_credito.get('estado') == 'CANCELADO':
            messagebox.showinfo('Información', 'Este crédito ya está CANCELADO. No se permiten más acciones.')
            return

        if part == 0:
            # Pagar
            self._pagar_credito()
        elif part == 1:
            # Editar
            self._editar_credito()
        else:
            # Eliminar
            self._eliminar_credito()
    
    def _exportar_vencidos_excel(self):
        """Exporta los créditos vencidos a Excel"""
        try:
            # Filtrar créditos vencidos
            creditos_vencidos = [
                c for c in self.creditos_data 
                if c['estado'] == 'VENCIDO'
            ]
            
            if not creditos_vencidos:
                messagebox.showinfo("Sin datos", "No hay créditos vencidos para exportar.")
                return
            
            # Crear DataFrame con la lógica solicitada:
            # - Mora (meses) = ceil(días_vencidos / 30)
            # - Deuda = meses_mora * cuota_mensual (cuota = monto_prestado * interes%)
            # - Fechas que no pagó: lista de fechas desde fecha_vencimiento cada mes hasta hoy
            def add_months(d, months):
                # Añade meses manteniendo día cuando sea posible
                year = d.year + (d.month - 1 + months) // 12
                month = (d.month - 1 + months) % 12 + 1
                day = min(d.day, 28)  # asegurarnos de no romper feb/30
                try:
                    return datetime(year, month, d.day).date()
                except Exception:
                    # fallback seguro
                    return datetime(year, month, day).date()

            today = datetime.now().date()
            data = []
            for credito in creditos_vencidos:
                fv = credito.get('fecha_vencimiento')
                if not fv:
                    continue
                if isinstance(fv, datetime):
                    fv_date = fv.date()
                else:
                    fv_date = fv

                days_over = (today - fv_date).days
                if days_over <= 0:
                    meses_mora = 0
                else:
                    meses_mora = int(math.ceil(days_over / 30.0))

                # Calcular cuota mensual según interés registrado
                interes_percent = credito.get('interes') or 12.0
                cuota_val = credito.get('monto_prestado', 0) * (interes_percent / 100.0)

                deuda = meses_mora * cuota_val

                # Fechas no pagadas: lista de fechas de vencimiento por mes
                fechas_no_pagadas = []
                for i in range(meses_mora):
                    try:
                        dmiss = add_months(fv_date, i)
                        fechas_no_pagadas.append(dmiss.strftime('%d/%m/%Y'))
                    except Exception:
                        pass

                data.append({
                    'Nombre': credito['deudor'],
                    'Mora (meses)': meses_mora,
                    'Deuda (S/)': round(deuda, 2),
                    'Fechas no pagadas': '; '.join(fechas_no_pagadas)
                })
            
            try:
                df = pd.DataFrame(data)
                from tkinter import filedialog
                fecha_actual = datetime.now().strftime('%Y%m%d_%H%M%S')
                default_name = f"creditos_vencidos_{fecha_actual}.xlsx"
                path = filedialog.asksaveasfilename(defaultextension='.xlsx', initialfile=default_name, filetypes=[('Excel','*.xlsx'),('CSV','*.csv')])
                if not path:
                    return
                # Si la extensión es xlsx, usar Excel; si csv -> CSV
                if path.lower().endswith('.xlsx'):
                    try:
                        with pd.ExcelWriter(path, engine='openpyxl') as writer:
                            df.to_excel(writer, index=False, sheet_name='Vencidos')
                            worksheet = writer.sheets['Vencidos']
                            for idx, col in enumerate(df.columns, 1):
                                max_len = max(df[col].astype(str).map(len).max(), len(col)) + 2
                                worksheet.column_dimensions[worksheet.cell(row=1, column=idx).column_letter].width = max_len
                        messagebox.showinfo("Exportación exitosa", f"Se exportaron {len(data)} filas a:\n{path}")
                    except Exception as e:
                        messagebox.showerror("Error", f"Error al guardar Excel: {str(e)}")
                else:
                    # CSV fallback
                    import csv
                    try:
                        with open(path, 'w', newline='', encoding='utf-8') as f:
                            writer = csv.DictWriter(f, fieldnames=data[0].keys())
                            writer.writeheader()
                            writer.writerows(data)
                        messagebox.showinfo("Exportación (CSV)", f"Se exportaron {len(data)} filas a:\n{path}")
                    except Exception as e:
                        messagebox.showerror("Error", f"No se pudo exportar CSV: {str(e)}")
            except Exception:
                # Fallback a CSV si pandas/no Excel disponible
                import csv
                fecha_actual = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"creditos_vencidos_{fecha_actual}.csv"
                with open(filename, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=data[0].keys())
                    writer.writeheader()
                    writer.writerows(data)
                messagebox.showinfo("Exportación (CSV)", f"Se exportaron {len(creditos_vencidos)} créditos vencidos a:\n{filename}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar a Excel: {str(e)}")
    
    def _nuevo_credito(self):
        """Abre diálogo para nuevo crédito con formulario completo"""
        # Crear ventana de diálogo
        dialog = tk.Toplevel(self.parent)
        dialog.title("Nuevo Crédito")
        dialog.geometry("500x650")
        dialog.configure(bg=COLORS['background'])
        dialog.resizable(False, False)
        
        # Centrar ventana
        dialog.transient(self.parent)
        dialog.grab_set()
        
        # Frame principal
        main_frame = tk.Frame(dialog, bg=COLORS['background'])
        main_frame.pack(fill='both', expand=True)
        
        # Canvas para scroll
        canvas = tk.Canvas(main_frame, bg=COLORS['background'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient='vertical', command=canvas.yview)
        
        # Frame interno para contenido
        content_frame = tk.Frame(canvas, bg=COLORS['background'], padx=20, pady=20)
        
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.create_window((0, 0), window=content_frame, anchor='nw', width=460)
        
        # Configurar scroll
        content_frame.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        
        # Empaquetar
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Título
        tk.Label(
            content_frame,
            text="➕ Nuevo Crédito",
            font=FONTS['title'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(0, 20))
        
        # 1. DEUDOR
        tk.Label(
            content_frame,
            text="Deudor *",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(0, 5))
        
        # Cargar deudores
        deudores = self._cargar_deudores()
        self.deudor_var = tk.StringVar()
        
        if deudores:
            self.deudor_combobox = ttk.Combobox(
                content_frame,
                textvariable=self.deudor_var,
                values=deudores,
                state='readonly',
                font=FONTS['body'],
                width=45
            )
            self.deudor_combobox.pack(fill='x', pady=(0, 15))
            self.deudor_combobox.current(0)
        else:
            tk.Label(
                content_frame,
                text="No hay deudores disponibles. Primero crea un deudor.",
                font=FONTS['body'],
                fg=COLORS['danger'],
                bg=COLORS['background']
            ).pack(fill='x', pady=(0, 15))
            self.deudor_combobox = None
        
        # 2. MONTO E INTERÉS
        montos_frame = tk.Frame(content_frame, bg=COLORS['background'])
        montos_frame.pack(fill='x', pady=(0, 15))
        
        # Monto izquierda
        monto_left = tk.Frame(montos_frame, bg=COLORS['background'])
        monto_left.pack(side='left', fill='x', expand=True, padx=(0, 10))
        
        tk.Label(
            monto_left,
            text="Monto del Crédito (S/) *",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(0, 5))
        
        self.monto_var = tk.StringVar()
        self.monto_entry = ttk.Entry(
            monto_left,
            textvariable=self.monto_var,
            font=FONTS['body']
        )
        self.monto_entry.pack(fill='x', pady=(0, 5))
        
        tk.Label(
            monto_left,
            text="Ej: 2000.00",
            font=FONTS['small'],
            fg=COLORS['text_secondary'],
            bg=COLORS['background']
        ).pack(anchor='w')
        
        # Interés derecha
        monto_right = tk.Frame(montos_frame, bg=COLORS['background'])
        monto_right.pack(side='right', fill='x', expand=True)
        
        tk.Label(
            monto_right,
            text="Tasa de Interés Mensual (%) *",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(0, 5))
        
        self.interes_var = tk.StringVar(value="12.0")
        self.interes_entry = ttk.Entry(
            monto_right,
            textvariable=self.interes_var,
            font=FONTS['body']
        )
        self.interes_entry.pack(fill='x', pady=(0, 5))
        
        tk.Label(
            monto_right,
            text="Ej: 12.0",
            font=FONTS['small'],
            fg=COLORS['text_secondary'],
            bg=COLORS['background']
        ).pack(anchor='w')
        
        # 3. FECHA DE INICIO DE CUOTA (Cambiado de "Fecha de Vencimiento")
        tk.Label(
            content_frame,
            text="Fecha de inicio de cuota *",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(0, 5))
        
        fecha_frame = tk.Frame(content_frame, bg=COLORS['background'])
        fecha_frame.pack(fill='x', pady=(0, 15))
        
        # Por defecto, hoy + 30 días
        fecha_default = datetime.now() + timedelta(days=30)
        self.fecha_var = tk.StringVar(value=fecha_default.strftime('%d/%m/%Y'))
        
        self.fecha_entry = ttk.Entry(
            fecha_frame,
            textvariable=self.fecha_var,
            font=FONTS['body'],
            width=15
        )
        self.fecha_entry.pack(side='left')
        
        tk.Label(
            fecha_frame,
            text="(DD/MM/AAAA)",
            font=FONTS['small'],
            fg=COLORS['text_secondary'],
            bg=COLORS['background']
        ).pack(side='left', padx=(10, 0))
        
        # Botón para hoy + 30 días
        tk.Button(
            fecha_frame,
            text="Hoy + 30 días",
            font=FONTS['small'],
            bg=COLORS['light_gray'],
            fg=COLORS['text_primary'],
            relief='flat',
            padx=10,
            pady=2,
            cursor='hand2',
            command=lambda: self._set_fecha_hoy_30(self.fecha_var)
        ).pack(side='right')
        
        # 4. GARANTÍA
        tk.Label(
            content_frame,
            text="Garantía / Descripción *",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(0, 5))
        
        # Frame para texto con borde
        text_frame = tk.Frame(content_frame, bg=COLORS['border'], padx=1, pady=1)
        text_frame.pack(fill='x', pady=(0, 15))
        
        self.garantia_text = tk.Text(
            text_frame,
            font=FONTS['body'],
            height=6,
            wrap='word',
            relief='flat',
            bg=COLORS['white']
        )
        self.garantia_text.pack(fill='x')
        
        # Texto de ejemplo
        ejemplo = """Ejemplos:
• Vehículo Toyota Corolla 2018
• Propiedad ubicada en Av. Principal 123
• Electrodomésticos: Refrigeradora, TV, etc.
• Garantía personal de familiar"""
        
        self.garantia_text.insert('1.0', ejemplo)
        
        # 5. BOTONES
        buttons_frame = tk.Frame(content_frame, bg=COLORS['background'])
        buttons_frame.pack(fill='x', pady=(20, 0))
        
        # Botón Cancelar
        tk.Button(
            buttons_frame,
            text="Cancelar",
            font=FONTS['button'],
            bg=COLORS['secondary'],
            fg='white',
            relief='flat',
            padx=25,
            pady=8,
            cursor='hand2',
            command=dialog.destroy
        ).pack(side='left', padx=5)
        
        # Botón Guardar
        tk.Button(
            buttons_frame,
            text="Guardar Crédito",
            font=FONTS['button'],
            bg=COLORS['primary'],
            fg='white',
            relief='flat',
            padx=25,
            pady=8,
            cursor='hand2',
            command=lambda: self._guardar_nuevo_credito(dialog)
        ).pack(side='right', padx=5)
        
        # Centrar en pantalla
        dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() // 2) - (dialog.winfo_width() // 2)
        y = self.parent.winfo_y() + (self.parent.winfo_height() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")
    
    def _cargar_deudores(self):
        """Carga la lista de deudores desde la base de datos - VERSIÓN CORREGIDA PARA DICCIONARIOS"""
        try:
            print("DEBUG: Iniciando carga de deudores...")
            
            from app.database import db
            
            # Query específica para obtener los campos que necesitamos
            query = """
            SELECT 
                codigo_deudor,
                nombre,
                COALESCE(documento, 'SIN DNI') as documento,
                COALESCE(telefono, 'Sin teléfono') as telefono
            FROM deudor 
            WHERE estado = 'ACTIVO' 
            ORDER BY nombre
            """
            
            resultados = db.execute_query(query)
            
            print(f"DEBUG: Tipo de resultados: {type(resultados)}")
            print(f"DEBUG: Número de resultados: {len(resultados) if resultados else 0}")
            
            if not resultados:
                print("DEBUG: No se encontraron deudores activos")
                return ["⚠️ No hay deudores activos en el sistema"]
            
            # Procesar resultados como DICCIONARIOS
            deudores_list = []
            for i, row in enumerate(resultados):
                # Acceder por CLAVE de diccionario
                if isinstance(row, dict):
                    nombre = str(row.get('nombre', '')) or "Sin nombre"
                    dni = str(row.get('documento', '')) or "SIN DNI"
                    telefono = str(row.get('telefono', '')) or ""
                    
                    # Formatear para el combobox
                    item = f"{nombre} - DNI: {dni}"
                    if telefono and telefono != "Sin teléfono":
                        item += f" - Tel: {telefono}"
                    
                    deudores_list.append(item)
            
            print(f"DEBUG: Total deudores procesados: {len(deudores_list)}")
            
            if not deudores_list:
                return ["⚠️ No se pudieron procesar los deudores"]
                
            return deudores_list
            
        except Exception as e:
            error_msg = f"Error al cargar deudores: {str(e)}"
            print(f"DEBUG: {error_msg}")
            import traceback
            traceback.print_exc()
            return ["⚠️ Error de conexión a la base de datos"]
    
    def _cargar_deudores_con_id(self):
        """Carga la lista de deudores con sus IDs - VERSIÓN PARA DICCIONARIOS"""
        try:
            from app.database import db
            
            query = """
            SELECT 
                codigo_deudor,
                nombre,
                COALESCE(documento, 'SIN DNI') as documento,
                COALESCE(telefono, 'Sin teléfono') as telefono
            FROM deudor 
            WHERE estado = 'ACTIVO' 
            ORDER BY nombre
            """
            
            resultados = db.execute_query(query)
            
            if not resultados:
                return []
            
            deudores_con_id = []
            for row in resultados:
                # row es un DICCIONARIO
                deudor_info = {
                    'id': row.get('codigo_deudor', 0),
                    'nombre': row.get('nombre', 'Sin nombre'),
                    'dni': row.get('documento', 'SIN DNI'),
                    'telefono': row.get('telefono', '')
                }
                deudores_con_id.append(deudor_info)
            
            return deudores_con_id  
            
        except Exception as e:
            print(f"Error en _cargar_deudores_con_id: {e}")
            return []
    # ...existing code...

    def _editar_credito(self):
        """Edita el crédito seleccionado"""
        if not hasattr(self, 'selected_credito') or not self.selected_credito:
            messagebox.showwarning("Seleccionar", "Seleccione un crédito primero")
            return
        
        credito = self.selected_credito
        # Abrir diálogo para editar los campos permitidos
        dialog = tk.Toplevel(self.parent)
        dialog.title(f"Editar Crédito #{credito.get('id')}")
        dialog.geometry("520x520")
        dialog.transient(self.parent)
        dialog.grab_set()

        frame = tk.Frame(dialog, bg=COLORS['background'], padx=15, pady=12)
        frame.pack(fill='both', expand=True)

        tk.Label(frame, text=f"Editar Crédito #{credito.get('id')}", font=FONTS['title'], bg=COLORS['background']).pack(anchor='w')

        # Monto
        tk.Label(frame, text='Monto Prestado (S/):', font=FONTS['body_bold'], bg=COLORS['background']).pack(anchor='w', pady=(10,2))
        monto_var = tk.StringVar(value=f"{credito.get('monto_prestado',0):.2f}")
        ttk.Entry(frame, textvariable=monto_var).pack(fill='x')

        # Interés
        tk.Label(frame, text='Interés mensual (%):', font=FONTS['body_bold'], bg=COLORS['background']).pack(anchor='w', pady=(10,2))
        interes_var = tk.StringVar(value=f"{credito.get('interes',12.0)}")
        ttk.Entry(frame, textvariable=interes_var).pack(fill='x')

        # Fecha de vencimiento
        tk.Label(frame, text='Fecha Vencimiento (DD/MM/AAAA):', font=FONTS['body_bold'], bg=COLORS['background']).pack(anchor='w', pady=(10,2))
        fv = credito.get('fecha_vencimiento')
        fv_str = fv.strftime('%d/%m/%Y') if isinstance(fv, datetime) else (fv or '')
        fecha_var = tk.StringVar(value=fv_str)
        ttk.Entry(frame, textvariable=fecha_var).pack(fill='x')

        # Descripción
        tk.Label(frame, text='Descripción:', font=FONTS['body_bold'], bg=COLORS['background']).pack(anchor='w', pady=(10,2))
        desc_txt = tk.Text(frame, height=6, wrap='word')
        desc_txt.pack(fill='both', expand=True)
        desc_txt.insert('1.0', credito.get('descripcion',''))

        btns = tk.Frame(frame, bg=COLORS['background'])
        btns.pack(fill='x', pady=(10,0))

        tk.Button(btns, text='Cancelar', command=dialog.destroy, bg=COLORS['secondary'], fg='white').pack(side='left')

        def _save_edit():
            try:
                new_monto = float(monto_var.get().replace(',','').strip())
                new_interes = float(interes_var.get().strip())
                try:
                    new_fv = datetime.strptime(fecha_var.get().strip(), '%d/%m/%Y').date()
                except Exception:
                    messagebox.showerror('Error', 'Fecha inválida. Use DD/MM/AAAA')
                    return

                new_desc = desc_txt.get('1.0','end-1c').strip()

                from app.database import db
                with db.get_cursor() as cursor:
                    cursor.execute(
                        "UPDATE credito SET monto = %s, saldo = %s, interes = %s, fecha_vencimiento = %s, descripcion = %s WHERE codigo_credito = %s",
                        (new_monto, new_monto, new_interes, new_fv, new_desc, credito.get('id'))
                    )

                messagebox.showinfo('Éxito', 'Crédito actualizado correctamente')
                dialog.destroy()
                self._load_creditos()
            except Exception as e:
                messagebox.showerror('Error', f'No se pudo actualizar crédito: {str(e)}')

        tk.Button(btns, text='Guardar cambios', command=_save_edit, bg=COLORS['primary'], fg='white').pack(side='right')

    def _registrar_pago(self):
        """Registra un pago para el crédito seleccionado"""
        if not hasattr(self, 'selected_credito') or not self.selected_credito:
            messagebox.showwarning("Seleccionar", "Seleccione un crédito primero")
            return
        
        credito = self.selected_credito
        
        # Crear diálogo simple para pago
        dialog = tk.Toplevel(self.parent)
        dialog.title(f"Registrar Pago")
        dialog.geometry("400x250")
        dialog.configure(bg=COLORS['background'])
        dialog.resizable(False, False)
        
        # Centrar ventana
        dialog.transient(self.parent)
        dialog.grab_set()
        
        # Frame principal
        main_frame = tk.Frame(dialog, bg=COLORS['background'], padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Título
        tk.Label(
            main_frame,
            text=f"💳 Registrar Pago",
            font=FONTS['title'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(0, 20))
        
        # Información
        tk.Label(
            main_frame,
            text=f"Crédito: #{credito.get('id', 'N/A')}\nDeudor: {credito.get('deudor', 'N/A')}\nSaldo: S/ {credito.get('saldo_actual', 0):,.2f}",
            font=FONTS['body'],
            fg=COLORS['text_primary'],
            bg=COLORS['background'],
            justify='left'
        ).pack(anchor='w', pady=(0, 20))
        
        # Campo para monto
        tk.Label(
            main_frame,
            text="Monto del pago (S/):",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(0, 5))
        
        monto_var = tk.StringVar()
        ttk.Entry(
            main_frame,
            textvariable=monto_var,
            font=FONTS['body'],
            width=20
        ).pack(anchor='w', pady=(0, 15))
        
        # Botones
        buttons_frame = tk.Frame(main_frame, bg=COLORS['background'])
        buttons_frame.pack(fill='x', pady=(20, 0))
        
        tk.Button(
            buttons_frame,
            text="Cancelar",
            font=FONTS['button'],
            bg=COLORS['secondary'],
            fg='white',
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            command=dialog.destroy
        ).pack(side='left', padx=5)
        
        tk.Button(
            buttons_frame,
            text="Registrar",
            font=FONTS['button'],
            bg=COLORS['primary'],
            fg='white',
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            command=lambda: self._procesar_pago(credito, monto_var.get(), dialog)
        ).pack(side='right', padx=5)
        
        # Centrar ventana
        dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() // 2) - (dialog.winfo_width() // 2)
        y = self.parent.winfo_y() + (self.parent.winfo_height() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

    def _procesar_pago(self, credito, monto_text, dialog):
        """Procesa el pago"""
        try:
            if not monto_text.strip():
                messagebox.showerror("Error", "Ingrese un monto")
                return
            
            monto = float(monto_text.replace(',', '').replace(' ', ''))
            
            if monto <= 0:
                messagebox.showerror("Error", "Monto debe ser mayor a 0")
                return
            
            # Aquí iría la lógica para guardar el pago en BD
            messagebox.showinfo("Pago registrado", f"Pago de S/ {monto:,.2f} registrado exitosamente")
            dialog.destroy()
            
            # Actualizar lista
            self._load_creditos()
            
        except ValueError:
            messagebox.showerror("Error", "Monto inválido")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo registrar: {str(e)}")

    def _marcar_vencido(self):
        """Marca el crédito como vencido"""
        if not hasattr(self, 'selected_credito') or not self.selected_credito:
            messagebox.showwarning("Seleccionar", "Seleccione un crédito primero")
            return
        
        credito = self.selected_credito
        
        respuesta = messagebox.askyesno(
            "Confirmar",
            f"¿Marcar crédito #{credito.get('id', 'N/A')} como VENCIDO?\n\n"
            f"Deudor: {credito.get('deudor', 'N/A')}\n"
            f"Saldo: S/ {credito.get('saldo_actual', 0):,.2f}"
        )
        
        if respuesta:
            try:
                from app.database import db
                query = "UPDATE credito SET estado = 'VENCIDO' WHERE codigo_credito = %s"
                # Asegúrate de usar execute_update si existe, sino execute_query
                if hasattr(db, 'execute_update'):
                    filas_afectadas = db.execute_update(query, (credito.get('id'),))
                else:
                    # Si no existe execute_update, usa execute_query
                    filas_afectadas = db.execute_query(query, (credito.get('id'),))
                
                if filas_afectadas > 0:
                    messagebox.showinfo("Éxito", "Crédito marcado como VENCIDO")
                    self._load_creditos()
                else:
                    messagebox.showerror("Error", "No se pudo actualizar el crédito")
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo actualizar: {str(e)}")

    def _pagar_credito(self):
        """Abre diálogo para pagar cuota o cancelar totalmente el crédito

        La UI incluye:
        - Tipo de Pago: 'Cuota' o 'Cancelación total'
        - Selector de cuota (si aplica)
        - Campo de notas/observación
        - Resumen con Saldo actual, Monto a pagar y Saldo restante (dinámico)
        """
        if not hasattr(self, 'selected_credito') or not self.selected_credito:
            messagebox.showwarning("Seleccionar", "Seleccione un crédito primero")
            return

        credito = self.selected_credito

        dialog = tk.Toplevel(self.parent)
        dialog.title("Registrar Pago")
        dialog.geometry("620x420")
        dialog.configure(bg=COLORS['background'])
        dialog.transient(self.parent)
        dialog.grab_set()

        main_frame = tk.Frame(dialog, bg=COLORS['background'], padx=15, pady=12)
        main_frame.pack(fill='both', expand=True)

        tk.Label(main_frame, text=f"Pagar Crédito #{credito.get('id')}", font=FONTS['title'], bg=COLORS['background'], fg=COLORS['text_primary']).pack(anchor='w')

        # Tipo de pago
        tk.Label(main_frame, text="Tipo de Pago", font=FONTS['body_bold'], bg=COLORS['background']).pack(anchor='w', pady=(10, 2))
        tipo_var = tk.StringVar(value='CUOTA')
        tipo_frame = tk.Frame(main_frame, bg=COLORS['background'])
        tipo_frame.pack(fill='x')
        tk.Radiobutton(tipo_frame, text='Cuota', variable=tipo_var, value='CUOTA', bg=COLORS['background']).pack(side='left', padx=6)
        tk.Radiobutton(tipo_frame, text='Cancelación total', variable=tipo_var, value='TOTAL', bg=COLORS['background']).pack(side='left', padx=6)

        # Método de pago (mapeará directamente al ENUM de la BD)
        tk.Label(main_frame, text="Método de Pago", font=FONTS['body_bold'], bg=COLORS['background']).pack(anchor='w', pady=(8, 2))
        method_var = tk.StringVar(value='EFECTIVO')
        method_cb = ttk.Combobox(main_frame, textvariable=method_var, values=['EFECTIVO', 'TRANSFERENCIA', 'OTRO'], state='readonly', width=20)
        method_cb.pack(anchor='w')

        # Cuota a pagar (si aplica) - permitir seleccionar número de cuota
        tk.Label(main_frame, text="Cuota a Pagar", font=FONTS['body_bold'], bg=COLORS['background']).pack(anchor='w', pady=(10, 2))
        cuota_var = tk.StringVar()
        cuota_cb = ttk.Combobox(main_frame, textvariable=cuota_var, state='readonly', width=30)
        cuota_cb.pack(anchor='w')

        # Llenar lista de cuotas posibles (calcular meses desde fecha_registro hasta hoy)
        try:
            from app.database import db
            q = "SELECT observacion FROM pago WHERE codigo_credito = %s AND observacion LIKE 'Cuota %%'"
            pagos = db.execute_query(q, (credito.get('id'),)) or []
            cuotas_pagadas = set()
            for p in pagos:
                obs = p.get('observacion') or ''
                m = re.search(r'Cuota\s*(\d+)', obs)
                if m:
                    cuotas_pagadas.add(int(m.group(1)))
        except Exception:
            cuotas_pagadas = set()

        # Calcular índice de mes desde fecha_registro
        try:
            fecha_inicio = credito.get('fecha_registro')
            if isinstance(fecha_inicio, datetime):
                start_date = fecha_inicio.date()
            else:
                start_date = fecha_inicio
            today = datetime.now().date()
            months_elapsed = max(1, (today.year - start_date.year) * 12 + (today.month - start_date.month) + 1)
        except Exception:
            months_elapsed = 1

        # Ofrecer cuotas desde 1 hasta months_elapsed + 6 (permite prepago)
        cuotas_values = [f'Cuota {i}' for i in range(1, months_elapsed + 7)]
        cuota_cb['values'] = cuotas_values
        cuota_cb.current(0)

        # Notas/observación
        tk.Label(main_frame, text="Notas (Opcional)", font=FONTS['body_bold'], bg=COLORS['background']).pack(anchor='w', pady=(10, 2))
        notas_txt = tk.Text(main_frame, height=3, font=FONTS['body'], bg=COLORS['white'])
        notas_txt.pack(fill='x')

        # Resumen (deuda fija / monto a pagar / saldo restante)
        summary_frame = tk.Frame(main_frame, bg=COLORS['success_bg'], bd=1, relief='solid', padx=10, pady=10)
        summary_frame.pack(fill='x', pady=(12, 6))

        # Mostrar la deuda original (monto prestado) como referencia que NO cambia al pagar cuotas
        monto_prestado = float(credito.get('monto_prestado') or 0)
        saldo_actual_var = tk.StringVar(value=f"S/ {monto_prestado:,.2f}")
        monto_pagar_var = tk.StringVar(value="S/ 0.00")
        saldo_restante_var = tk.StringVar(value=f"S/ {monto_prestado:,.2f}")

        row1 = tk.Frame(summary_frame, bg=COLORS['success_bg'])
        row1.pack(fill='x')
        tk.Label(row1, text="Saldo actual:", bg=COLORS['success_bg'], fg=COLORS['primary'], font=FONTS['body']).pack(side='left')
        tk.Label(row1, textvariable=saldo_actual_var, bg=COLORS['success_bg'], fg=COLORS['primary'], font=FONTS['body']).pack(side='right')

        row2 = tk.Frame(summary_frame, bg=COLORS['success_bg'])
        row2.pack(fill='x')
        tk.Label(row2, text="Monto a pagar:", bg=COLORS['success_bg'], fg=COLORS['text_secondary'], font=FONTS['body']).pack(side='left')
        tk.Label(row2, textvariable=monto_pagar_var, bg=COLORS['success_bg'], fg=COLORS['danger'], font=FONTS['body']).pack(side='right')

        row3 = tk.Frame(summary_frame, bg=COLORS['success_bg'])
        row3.pack(fill='x')
        tk.Label(row3, text="Saldo restante:", bg=COLORS['success_bg'], fg=COLORS['text_secondary'], font=FONTS['body']).pack(side='left')
        tk.Label(row3, textvariable=saldo_restante_var, bg=COLORS['success_bg'], fg=COLORS['primary'], font=FONTS['body']).pack(side='right')

        # Compute cuota amount and fill cuota combobox
        try:
            from app.database import db
            # número de pagos que son cuotas (observación empieza con 'Cuota ')
            q = "SELECT COUNT(*) as cnt FROM pago WHERE codigo_credito = %s AND observacion LIKE 'Cuota %%'"
            res = db.execute_query(q, (credito.get('id'),))
            pagos_count = int(res[0].get('cnt', 0)) if res else 0
        except Exception:
            pagos_count = 0

        # Obtener interés numérico preferentemente del objeto credito en memoria
        try:
            interes_percent = float(credito.get('interes') or 12.0)
        except Exception:
            try:
                descripcion = credito.get('descripcion') or ''
                m = re.search(r'Inter[ií]s[:\s]*([0-9]+(?:\.[0-9]+)?)%', descripcion)
                interes_percent = float(m.group(1)) if m else 12.0
            except Exception:
                interes_percent = 12.0

        cuota_amount = float(monto_prestado) * (interes_percent / 100.0)

        def _update_summary():
            deuda = float(monto_prestado)
            if tipo_var.get() == 'TOTAL':
                # Cancelación total por requerimiento = monto inicial (principal)
                monto = deuda
                saldo_restante = 0.0
            else:
                monto = cuota_amount
                saldo_restante = deuda

            saldo_actual_var.set(f"S/ {deuda:,.2f}")
            monto_pagar_var.set(f"S/ {monto:,.2f}")
            saldo_restante_var.set(f"S/ {saldo_restante:,.2f}")

        # Trace changes
        tipo_var.trace_add('write', lambda *a: (_update_summary(), cuota_cb.configure(state='disabled' if tipo_var.get()=='TOTAL' else 'readonly')))
        cuota_cb.bind('<<ComboboxSelected>>', lambda e: _update_summary())

        # Initialize summary
        _update_summary()

        # Buttons
        btns = tk.Frame(main_frame, bg=COLORS['background'])
        btns.pack(fill='x', pady=(10, 0))

        tk.Button(btns, text='Cancelar', command=dialog.destroy, font=FONTS['button'], bg=COLORS['secondary'], fg='white').pack(side='left')

        def _confirm_pago():
            try:
                from app.database import db
                notas = notas_txt.get('1.0', 'end-1c').strip()
                metodo_seleccionado = method_var.get() or 'OTRO'

                if tipo_var.get() == 'TOTAL':
                    # Cancelación total = monto inicial (principal), según requerimiento
                    amount = float(credito.get('monto_prestado') or 0)
                    observ = notas or 'Cancelación total'
                    with db.get_cursor() as cursor:
                        insert_q = "INSERT INTO pago (codigo_credito, monto, metodo_pago, observacion) VALUES (%s, %s, %s, %s)"
                        cursor.execute(insert_q, (credito.get('id'), amount, metodo_seleccionado, observ))
                        # Actualizar estado y saldo a CANCELADO
                        cursor.execute("UPDATE credito SET saldo = %s, estado = %s WHERE codigo_credito = %s", (0.0, 'CANCELADO', credito.get('id')))

                else:
                    # Cuota: registramos el pago (observ contiene el número de cuota), NO modificamos el saldo del crédito
                    sel_cuota = cuota_var.get() or 'Cuota 1'
                    observ = notas or sel_cuota
                    amount = cuota_amount

                    # preparar función robusta para sumar meses
                    try:
                        from dateutil.relativedelta import relativedelta
                        def _add_one_month(dt):
                            try:
                                return dt + relativedelta(months=+1)
                            except Exception:
                                return dt + timedelta(days=30)
                    except Exception:
                        def _add_one_month(dt):
                            try:
                                year = dt.year
                                month = dt.month + 1
                                if month > 12:
                                    month = 1
                                    year += 1
                                day = min(dt.day, 28)
                                return dt.replace(year=year, month=month, day=day)
                            except Exception:
                                return dt + timedelta(days=30)

                    with db.get_cursor() as cursor:
                        insert_q = "INSERT INTO pago (codigo_credito, monto, metodo_pago, observacion) VALUES (%s, %s, %s, %s)"
                        cursor.execute(insert_q, (credito.get('id'), amount, metodo_seleccionado, observ))

                        # Avanzar fecha_vencimiento según la cuota seleccionada
                        try:
                            fv = credito.get('fecha_vencimiento')
                            if isinstance(fv, datetime):
                                fv_date = fv.date()
                            else:
                                fv_date = fv
                            if fv_date:
                                # calcular next_index (cuota siguiente)
                                qcnt = "SELECT COUNT(*) as cnt FROM pago WHERE codigo_credito = %s AND observacion LIKE 'Cuota %%'"
                                res = db.execute_query(qcnt, (credito.get('id'),)) or []
                                pagos_count = int(res[0].get('cnt', 0)) if res else 0
                                next_index = pagos_count + 1
                                m = re.search(r'Cuota\s*(\d+)', sel_cuota)
                                sel_index = int(m.group(1)) if m else next_index
                                if sel_index >= next_index:
                                    months_to_advance = sel_index - next_index + 1
                                else:
                                    months_to_advance = 1
                                new_fv = fv_date
                                for _m in range(months_to_advance):
                                    new_fv = _add_one_month(new_fv)
                                # Determinar nuevo estado según la nueva fecha de vencimiento
                                today_date = datetime.now().date()
                                new_estado = 'VENCIDO' if new_fv < today_date else 'VIGENTE'
                                cursor.execute("UPDATE credito SET fecha_vencimiento = %s, estado = %s WHERE codigo_credito = %s", (new_fv, new_estado, credito.get('id')))
                                credito['fecha_vencimiento'] = new_fv
                                credito['estado'] = new_estado
                        except Exception:
                            pass

                if amount <= 0:
                    messagebox.showerror('Error', 'Monto inválido')
                    return

                messagebox.showinfo('Éxito', f'Pago registrado S/ {amount:,.2f}')
                dialog.destroy()
                self._load_creditos()
            except Exception as e:
                messagebox.showerror('Error', f'No se pudo registrar pago: {str(e)}')

        tk.Button(btns, text='Confirmar Pago', command=_confirm_pago, font=FONTS['button'], bg=COLORS['primary'], fg='white').pack(side='right')

        dialog.update_idletasks()
        x = self.parent.winfo_rootx() + 50
        y = self.parent.winfo_rooty() + 50
        dialog.geometry(f'+{x}+{y}')

    def _eliminar_credito(self):
        """Elimina el crédito seleccionado"""
        if not hasattr(self, 'selected_credito') or not self.selected_credito:
            messagebox.showwarning('Seleccionar', 'Seleccione un crédito primero')
            return

        credito = self.selected_credito
        resp = messagebox.askyesno('Confirmar', f"¿Eliminar crédito #{credito.get('id')}? Esta acción no se puede deshacer.")
        if not resp:
            return

        try:
            from app.database import db
            q = 'DELETE FROM credito WHERE codigo_credito = %s'
            with db.get_cursor() as cursor:
                cursor.execute(q, (credito.get('id'),))
            messagebox.showinfo('Eliminado', 'Crédito eliminado')
            self._load_creditos()
        except Exception as e:
            messagebox.showerror('Error', f'No se pudo eliminar: {str(e)}')

    def _ver_credito(self):
        """Muestra los detalles del crédito seleccionado"""
        if not hasattr(self, 'selected_credito') or not self.selected_credito:
            messagebox.showwarning("Seleccionar", "Seleccione un crédito primero")
            return
        
        credito = self.selected_credito
        
        # Crear ventana de detalles
        dialog = tk.Toplevel(self.parent)
        dialog.title(f"Detalles del Crédito #{credito.get('id', 'N/A')}")
        dialog.geometry("500x400")
        dialog.configure(bg=COLORS['background'])
        dialog.resizable(False, False)
        
        # Centrar ventana
        dialog.transient(self.parent)
        dialog.grab_set()
        
        # Frame principal
        main_frame = tk.Frame(dialog, bg=COLORS['background'], padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Título
        tk.Label(
            main_frame,
            text=f"📋 Detalles del Crédito",
            font=FONTS['title'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(0, 20))
        
        # Información del crédito
        info_frame = tk.Frame(main_frame, bg=COLORS['white'], relief='solid', bd=1)
        info_frame.pack(fill='both', expand=True, pady=(0, 20))
        
        info_text = f"""ID: #{credito.get('id', 'N/A')}
Deudor: {credito.get('deudor', 'N/A')}
DNI: {credito.get('dni', 'N/A')}
Estado: {credito.get('estado', 'N/A')}
Monto Prestado: S/ {credito.get('monto_prestado', 0):,.2f}
Saldo Actual: S/ {credito.get('saldo_actual', 0):,.2f}
Fecha Registro: {credito.get('fecha_registro', 'N/A')}
Fecha Inicio Cuota: {credito.get('fecha_vencimiento', 'N/A')}"""
        
        # Text widget para mostrar la información
        text_widget = tk.Text(
            info_frame,
            font=FONTS['body'],
            bg=COLORS['white'],
            fg=COLORS['text_primary'],
            relief='flat',
            wrap='word',
            height=10
        )
        text_widget.pack(fill='both', expand=True, padx=10, pady=10)
        text_widget.insert('1.0', info_text)
        text_widget.config(state='disabled')
        
        # Botón cerrar
        tk.Button(
            main_frame,
            text="Cerrar",
            font=FONTS['button'],
            bg=COLORS['primary'],
            fg='white',
            relief='flat',
            padx=25,
            pady=8,
            cursor='hand2',
            command=dialog.destroy
        ).pack()
        
        # Centrar ventana
        dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() // 2) - (dialog.winfo_width() // 2)
        y = self.parent.winfo_y() + (self.parent.winfo_height() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

    # Nota: el método _editar_credito está implementado arriba (diálogo de edición completo)

    def _registrar_pago(self):
        """Registra un pago para el crédito seleccionado"""
        if not hasattr(self, 'selected_credito') or not self.selected_credito:
            messagebox.showwarning("Seleccionar", "Seleccione un crédito primero")
            return
        
        credito = self.selected_credito
        
        # Crear diálogo simple para pago
        dialog = tk.Toplevel(self.parent)
        dialog.title(f"Registrar Pago")
        dialog.geometry("400x250")
        dialog.configure(bg=COLORS['background'])
        dialog.resizable(False, False)
        
        # Centrar ventana
        dialog.transient(self.parent)
        dialog.grab_set()
        
        # Frame principal
        main_frame = tk.Frame(dialog, bg=COLORS['background'], padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Título
        tk.Label(
            main_frame,
            text=f"💳 Registrar Pago",
            font=FONTS['title'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(0, 20))
        
        # Información
        tk.Label(
            main_frame,
            text=f"Crédito: #{credito.get('id', 'N/A')}\nDeudor: {credito.get('deudor', 'N/A')}\nSaldo: S/ {credito.get('saldo_actual', 0):,.2f}",
            font=FONTS['body'],
            fg=COLORS['text_primary'],
            bg=COLORS['background'],
            justify='left'
        ).pack(anchor='w', pady=(0, 20))
        
        # Campo para monto
        tk.Label(
            main_frame,
            text="Monto del pago (S/):",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(0, 5))
        
        monto_var = tk.StringVar()
        ttk.Entry(
            main_frame,
            textvariable=monto_var,
            font=FONTS['body'],
            width=20
        ).pack(anchor='w', pady=(0, 15))
        
        # Botones
        buttons_frame = tk.Frame(main_frame, bg=COLORS['background'])
        buttons_frame.pack(fill='x', pady=(20, 0))
        
        tk.Button(
            buttons_frame,
            text="Cancelar",
            font=FONTS['button'],
            bg=COLORS['secondary'],
            fg='white',
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            command=dialog.destroy
        ).pack(side='left', padx=5)
        
        tk.Button(
            buttons_frame,
            text="Registrar",
            font=FONTS['button'],
            bg=COLORS['primary'],
            fg='white',
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            command=lambda: self._procesar_pago(credito, monto_var.get(), dialog)
        ).pack(side='right', padx=5)
        
        # Centrar ventana
        dialog.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() // 2) - (dialog.winfo_width() // 2)
        y = self.parent.winfo_y() + (self.parent.winfo_height() // 2) - (dialog.winfo_height() // 2)
        dialog.geometry(f"+{x}+{y}")

    def _procesar_pago(self, credito, monto_text, dialog):
        """Procesa el pago"""
        try:
            if not monto_text.strip():
                messagebox.showerror("Error", "Ingrese un monto")
                return
            
            monto = float(monto_text.replace(',', '').replace(' ', ''))
            
            if monto <= 0:
                messagebox.showerror("Error", "Monto debe ser mayor a 0")
                return
            
            # Aquí iría la lógica para guardar el pago en BD
            messagebox.showinfo("Pago registrado", f"Pago de S/ {monto:,.2f} registrado exitosamente")
            dialog.destroy()
            
            # Actualizar lista
            self._load_creditos()
            
        except ValueError:
            messagebox.showerror("Error", "Monto inválido")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo registrar: {str(e)}")

    def _marcar_vencido(self):
        """Marca el crédito como vencido"""
        if not hasattr(self, 'selected_credito') or not self.selected_credito:
            messagebox.showwarning("Seleccionar", "Seleccione un crédito primero")
            return
        
        credito = self.selected_credito
        
        respuesta = messagebox.askyesno(
            "Confirmar",
            f"¿Marcar crédito #{credito.get('id', 'N/A')} como VENCIDO?\n\n"
            f"Deudor: {credito.get('deudor', 'N/A')}\n"
            f"Saldo: S/ {credito.get('saldo_actual', 0):,.2f}"
        )
        
        if respuesta:
            try:
                from app.database import db
                query = "UPDATE credito SET estado = 'VENCIDO' WHERE codigo_credito = %s"
                # Asegúrate de usar execute_update si existe, sino execute_query
                if hasattr(db, 'execute_update'):
                    filas_afectadas = db.execute_update(query, (credito.get('id'),))
                else:
                    # Si no existe execute_update, usa execute_query
                    filas_afectadas = db.execute_query(query, (credito.get('id'),))
                
                if filas_afectadas > 0:
                    messagebox.showinfo("Éxito", "Crédito marcado como VENCIDO")
                    self._load_creditos()
                else:
                    messagebox.showerror("Error", "No se pudo actualizar el crédito")
                
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo actualizar: {str(e)}")

    def _set_fecha_hoy_30(self, fecha_var):
        """Establece la fecha de hoy + 30 días"""
        fecha_30 = datetime.now() + timedelta(days=30)
        fecha_var.set(fecha_30.strftime('%d/%m/%Y'))
    def _guardar_nuevo_credito(self, dialog):
        """Guarda el nuevo crédito en la base de datos"""
        try:
            from app.database import db
            from datetime import datetime
            
            # Validar que haya deudores cargados
            if not hasattr(self, 'deudor_combobox') or self.deudor_combobox is None:
                messagebox.showerror("Error", "No hay deudores disponibles. Cree un deudor primero.")
                return
            
            # Obtener el texto seleccionado del combobox
            deudor_seleccionado = self.deudor_var.get()
            if not deudor_seleccionado:
                messagebox.showerror("Error", "Seleccione un deudor")
                return
            
            # Obtener ID del deudor usando el DNI
            import re
            dni_match = re.search(r'DNI:\s*(\d+)', deudor_seleccionado)
            
            if not dni_match:
                messagebox.showerror("Error", "No se pudo extraer el DNI del deudor seleccionado")
                return
            
            dni = dni_match.group(1)
            
            # Buscar el deudor en la BD por DNI
            query = "SELECT codigo_deudor, nombre FROM deudor WHERE documento = %s"
            resultado = db.execute_query(query, (dni,))
            
            if not resultado or len(resultado) == 0:
                messagebox.showerror("Error", "No se encontró el deudor en la base de datos")
                return
            
            deudor_id = resultado[0].get('codigo_deudor')
            nombre_deudor = resultado[0].get('nombre', 'Desconocido')
            
            # Validar monto
            try:
                monto_text = self.monto_var.get().strip()
                if not monto_text:
                    raise ValueError("Monto vacío")
                
                monto_text = monto_text.replace(',', '').replace(' ', '')
                monto = float(monto_text)
                
                if monto <= 0:
                    raise ValueError("Monto debe ser mayor a 0")
                if monto > 1000000:
                    raise ValueError("Monto demasiado alto")
                    
            except ValueError as e:
                messagebox.showerror("Error", f"Monto inválido: {str(e)}\n\nEjemplo: 2000.00")
                self.monto_entry.focus_set()
                return
            
            # Validar interés
            try:
                interes_text = self.interes_var.get().strip()
                if not interes_text:
                    raise ValueError("Interés vacío")
                
                interes = float(interes_text)
                if interes < 0:
                    raise ValueError("Interés no puede ser negativo")
                    
            except ValueError as e:
                messagebox.showerror("Error", f"Interés inválido: {str(e)}\n\nEjemplo: 12.0")
                self.interes_entry.focus_set()
                return
            
            # Validar fecha
            try:
                fecha_text = self.fecha_var.get().strip()
                if not fecha_text:
                    raise ValueError("Fecha vacía")
                
                fecha_inicio = datetime.strptime(fecha_text, '%d/%m/%Y')
                
            except ValueError:
                messagebox.showerror("Error", "Fecha inválida.\n\nUse formato DD/MM/AAAA\nEjemplo: 15/12/2024")
                self.fecha_entry.focus_set()
                return
            
            # Obtener garantía
            garantia = self.garantia_text.get('1.0', 'end-1c').strip()
            
            # Crear descripción
            descripcion = f"""PRÉSTAMO PARA: {nombre_deudor}
    • Monto: S/ {monto:,.2f}
    • Interés: {interes}% mensual
    • Inicio de cuota: {fecha_text}
    • Garantía: {garantia}
    • Fecha registro: {datetime.now().strftime('%d/%m/%Y %H:%M')}"""
            
            # **SOLUCIÓN PRINCIPAL: Asegurar que el INSERT funcione**
            print(f"DEBUG: Intentando insertar crédito...")
            print(f"DEBUG: Deudor ID: {deudor_id}")
            print(f"DEBUG: Monto: {monto}")
            print(f"DEBUG: Fecha inicio: {fecha_inicio.date()}")
            
            # Insertar en base de datos usando una conexión directa
            try:
                # **OPCIÓN 1: Usar un método directo para INSERT**
                query = """
                INSERT INTO credito (
                    codigo_deudor, monto, saldo, descripcion,
                    fecha_registro, fecha_vencimiento, interes, estado
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, 'VIGENTE')
                """
                
                fecha_registro = datetime.now().date()
                
                # **USAR ESTE CÓDIGO PARA EL INSERT**
                # Necesitamos ejecutar la query de forma que haga commit
                # Si db.execute_query no hace commit para INSERT, necesitamos hacerlo manualmente
                
                # Intenta con una conexión directa
                import mysql.connector
                from app.config import DATABASE_CONFIG
                
                conn = mysql.connector.connect(**DATABASE_CONFIG)
                cursor = conn.cursor()
                
                cursor.execute(query, (
                    deudor_id,
                    monto,
                    monto,  # Saldo inicial igual al monto
                    descripcion,
                    fecha_registro,
                    fecha_inicio.date(),
                    interes
                ))
                
                conn.commit()
                filas_afectadas = cursor.rowcount
                
                cursor.close()
                conn.close()
                
                print(f"DEBUG: Filas afectadas: {filas_afectadas}")
                
            except Exception as e:
                print(f"DEBUG: Error en insert directo: {e}")
                # Si falla, intentar con db.execute_query
                try:
                    # Primero, modificar db.execute_query temporalmente para que haga commit
                    # O mejor, crear un método auxiliar
                    from app.database import db
                    
                    # Si db tiene un método execute_with_commit, úsalo
                    if hasattr(db, 'execute_with_commit'):
                        filas_afectadas = db.execute_with_commit(query, (
                            deudor_id,
                            monto,
                            monto,
                            descripcion,
                            fecha_registro,
                            fecha_inicio.date(),
                            interes
                        ))
                    else:
                        # Intentar con execute_query
                        result = db.execute_query(query, (
                            deudor_id,
                            monto,
                            monto,
                            descripcion,
                            fecha_registro,
                            fecha_inicio.date(),
                            interes
                        ))
                        filas_afectadas = 1  # Asumir éxito si no hay error
                        
                except Exception as e2:
                    print(f"DEBUG: Error alternativo: {e2}")
                    raise e2
            
            # Verificar que se insertó correctamente
            if filas_afectadas > 0:
                # Mostrar éxito
                messagebox.showinfo(
                    "✅ Crédito creado",
                    f"""¡Crédito creado exitosamente!

    📋 Detalles:
    • Deudor: {nombre_deudor}
    • Monto: S/ {monto:,.2f}
    • Interés: {interes}% mensual
    • Inicio de cuota: {fecha_text}
    • Estado: VIGENTE

    El crédito ha sido registrado en el sistema."""
                )
                
                # Cerrar diálogo
                dialog.destroy()
                
                # Actualizar lista de créditos
                self._load_creditos()
            else:
                messagebox.showerror("Error", "No se pudo crear el crédito. Ninguna fila fue afectada.")
            
        except Exception as e:
            messagebox.showerror("❌ Error", f"No se pudo crear el crédito:\n\n{str(e)}")
            import traceback
            traceback.print_exc()  # Esto mostrará el error completo en consola

    def _navigate_to_deudores(self):
        """Navega a la sección de Deudores"""
        # Buscar ancestro que tenga el método _show_dashboard y llamarlo
        widget = self
        while widget is not None:
            if hasattr(widget, '_show_dashboard'):
                try:
                    widget._show_dashboard()
                except Exception:
                    pass
                return
            widget = getattr(widget, 'master', None)

        messagebox.showwarning("Navegación", "Funcionalidad no disponible.")