# -*- coding: utf-8 -*-
"""
Ventana de Reportes
Muestra por crédito: DNI, Deudor, Inversión, IGV (sobre inversión), Ganancia por intereses, Cancelación total y Ganancia final.
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from app.config import COLORS, FONTS


IGV_RATE = 0.18  # 18% por defecto


class ReportesWindow(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=COLORS['background'])
        self.parent = parent
        self._create_widgets()
        self._load_reportes()

    def _create_widgets(self):
        header = tk.Frame(self, bg=COLORS['background'])
        header.pack(fill='x', pady=(0, 10))
        tk.Label(
            header,
            text='📈 Reportes y Análisis',
            font=FONTS['title'],
            bg=COLORS['background'],
            fg=COLORS['text_primary'],
        ).pack(anchor='w')

        # Export controls: fecha inicio / fin (DateEntry) y botones
        try:
            from tkcalendar import DateEntry
            has_dateentry = True
        except Exception:
            DateEntry = None
            has_dateentry = False

        btn_frame = tk.Frame(header, bg=COLORS['background'])
        btn_frame.pack(fill='x')

        controls_left = tk.Frame(btn_frame, bg=COLORS['background'])
        controls_left.pack(side='left')

        tk.Label(controls_left, text='Desde:', bg=COLORS['background']).pack(side='left', padx=(0,6))
        self.start_var = tk.StringVar()
        if has_dateentry:
            self.start_picker = DateEntry(controls_left, textvariable=self.start_var, date_pattern='yyyy-mm-dd', width=12)
            self.start_picker.pack(side='left')
        else:
            ttk.Entry(controls_left, textvariable=self.start_var, width=12).pack(side='left')

        tk.Label(controls_left, text='Hasta:', bg=COLORS['background']).pack(side='left', padx=(10,6))
        self.end_var = tk.StringVar()
        if has_dateentry:
            self.end_picker = DateEntry(controls_left, textvariable=self.end_var, date_pattern='yyyy-mm-dd', width=12)
            self.end_picker.pack(side='left')
        else:
            ttk.Entry(controls_left, textvariable=self.end_var, width=12).pack(side='left')

        controls_right = tk.Frame(btn_frame, bg=COLORS['background'])
        controls_right.pack(side='right')
        ttk.Button(controls_right, text='Exportar Ganancias (Excel)', command=self._export_gains_excel_dialog).pack(side='left')
        ttk.Button(controls_right, text='Exportar Detalle (Excel)', command=self._export_excel_dialog).pack(side='left', padx=(8,0))

        # Filtro por estado (Todos, Activos, Vencidos, Pagados)
        filter_frame = tk.Frame(header, bg=COLORS['background'])
        filter_frame.pack(fill='x', pady=(8,0))
        tk.Label(filter_frame, text='Filtrar créditos:', bg=COLORS['background']).pack(side='left', padx=(0,8))
        self.filter_var = tk.StringVar(value='TODOS')
        for key, label in [('TODOS', 'Todos'), ('VIGENTE', 'Activos'), ('VENCIDO', 'Vencidos'), ('CANCELADO', 'Cancelados')]:
            rb = ttk.Radiobutton(filter_frame, text=label, variable=self.filter_var, value=key, command=self._load_reportes)
            rb.pack(side='left', padx=6)

        # Estadísticas superiores (Inversión Total, Ganancia en Intereses, Ganancia Total)
        stats_top = tk.Frame(self, bg=COLORS['background'])
        stats_top.pack(fill='x', pady=(12, 0))
        stats_top.columnconfigure(0, weight=1)
        stats_top.columnconfigure(1, weight=1)
        stats_top.columnconfigure(2, weight=1)

        self.total_inversion_var = tk.StringVar(value='S/ 0.00')
        self.total_intereses_var = tk.StringVar(value='S/ 0.00')
        self.total_ganancia_var = tk.StringVar(value='S/ 0.00')

        def _make_stat(frame):
            f = tk.Frame(frame, bg=COLORS['white'], bd=1, relief='solid', padx=12, pady=10)
            return f

        s1 = _make_stat(stats_top)
        s1.grid(row=0, column=0, sticky='nsew', padx=6)
        tk.Label(s1, text='Inversión Total', bg='white', fg=COLORS['text_secondary']).pack(anchor='w')
        tk.Label(s1, textvariable=self.total_inversion_var, bg='white', fg=COLORS['primary'], font=FONTS.get('stats', ('Segoe UI', 14, 'bold'))).pack(anchor='w')

        s2 = _make_stat(stats_top)
        s2.grid(row=0, column=1, sticky='nsew', padx=6)
        tk.Label(s2, text='Ganancia en Intereses', bg='white', fg=COLORS['text_secondary']).pack(anchor='w')
        tk.Label(s2, textvariable=self.total_intereses_var, bg='white', fg='green', font=FONTS.get('stats', ('Segoe UI', 14, 'bold'))).pack(anchor='w')

        s3 = _make_stat(stats_top)
        s3.grid(row=0, column=2, sticky='nsew', padx=6)
        tk.Label(s3, text='Ganancia Total', bg='white', fg=COLORS['text_secondary']).pack(anchor='w')
        tk.Label(s3, textvariable=self.total_ganancia_var, bg='white', fg=COLORS['primary'], font=FONTS.get('stats', ('Segoe UI', 14, 'bold'))).pack(anchor='w')

        table_frame = tk.Frame(self, bg=COLORS['background'])
        table_frame.pack(fill='both', expand=True, pady=(10, 0))

        cols = [
            'dni',
            'deudor',
            'inversion',
            'igv_inversion',
            'intereses_ganados',
            'cancelacion_total',
            'ganancia_final',
        ]
        headings = [
            'DNI',
            'Deudor',
            'Inversión (S/)',
            'Interes Inversion (S/)',
            'Ganancia Intereses (S/)',
            'Cancelación Total (S/)',
            'Ganancia Final (S/)',
        ]

        self.tree = ttk.Treeview(table_frame, columns=cols, show='headings', height=15)
        for c, h in zip(cols, headings):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=140, minwidth=80)
        self.tree.pack(fill='both', expand=True)

        # Double click to editar inversión (col index 2 -> 'inversion')
        self.tree.bind('<Double-1>', self._on_double_click)

    def _load_reportes(self):
        try:
            from app.database import db
            # comprobar si las columnas 'inversion' e 'interes_inversion' existen
            try:
                col_q = (
                    "SELECT COUNT(*) as c FROM information_schema.columns "
                    "WHERE table_schema = DATABASE() AND table_name = 'credito' AND column_name = %s"
                )
                res_inv = db.execute_query(col_q, ('inversion',)) or []
                self.has_inversion = bool(res_inv and int(res_inv[0].get('c') or 0) > 0)
                res_iinv = db.execute_query(col_q, ('interes_inversion',)) or []
                self.has_interes_inversion = bool(res_iinv and int(res_iinv[0].get('c') or 0) > 0)
            except Exception:
                # Si falla la comprobación, asumir que las columnas no existen para no romper la carga
                self.has_inversion = False
                self.has_interes_inversion = False
            # Construir query con filtro por estado si corresponde
            where_clauses = []
            params = []
            estado_filter = getattr(self, 'filter_var', None).get() if getattr(self, 'filter_var', None) else 'TODOS'
            if estado_filter and estado_filter != 'TODOS':
                where_clauses.append('c.estado = %s')
                params.append(estado_filter)

            where_sql = ''
            if where_clauses:
                where_sql = 'WHERE ' + ' AND '.join(where_clauses)

            # Construir SELECT dinámicamente según existencia de columnas
            select_cols = [
                "c.codigo_credito",
                "d.documento as dni",
                "d.nombre as deudor",
                "c.monto as monto_inicial",
            ]
            if self.has_inversion:
                select_cols.append("c.inversion")
            else:
                # usar monto como valor por defecto de inversión cuando no hay columna
                select_cols.append("c.monto as inversion")

            if self.has_interes_inversion:
                select_cols.append("c.interes_inversion")
            else:
                select_cols.append("0.0 as interes_inversion")

            query = "SELECT " + ", ".join(select_cols) + " FROM credito c JOIN deudor d ON c.codigo_deudor=d.codigo_deudor " + where_sql
            rows = db.execute_query(query, tuple(params) if params else None) or []

            for item in self.tree.get_children():
                self.tree.delete(item)

            # Totales
            total_inversion = 0.0
            total_intereses = 0.0
            total_ganancia = 0.0

            for r in rows:
                cid = r.get('codigo_credito')
                dni = r.get('dni')
                deudor = r.get('deudor')
                monto_inicial = float(r.get('monto_inicial') or 0)

                # Intereses cobrados: sumar pagos con observacion que indiquen cuota
                q1 = "SELECT SUM(monto) as s FROM pago WHERE codigo_credito = %s AND observacion LIKE 'Cuota %'"
                res1 = db.execute_query(q1, (cid,)) or []
                intereses = float(res1[0].get('s') or 0) if res1 else 0.0

                # Cancelacion total: pagos cuya observacion contenga 'Cancel' o 'Cancelación'
                q2 = (
                    "SELECT SUM(monto) as s FROM pago WHERE codigo_credito = %s "
                    "AND (observacion LIKE '%Cancel%' OR observacion LIKE '%cancel%')"
                )
                res2 = db.execute_query(q2, (cid,)) or []
                cancel_total = float(res2[0].get('s') or 0) if res2 else 0.0


                # Inversión por defecto: usar campo persistente si existe
                inversion = float(r.get('inversion') or monto_inicial)

                # Interés sobre la inversión persistente
                interes_inversion = float(r.get('interes_inversion') or 0.0)

                # Ganancia por intereses (suma de cuotas cobradas)
                ganancia_intereses = intereses

                # Si hubo cancelación total registrada en pagos, usar ese monto, si no y el crédito está PAGADO, usar monto_inicial
                q_estado = "SELECT estado, monto FROM credito WHERE codigo_credito = %s"
                estado_row = db.execute_one(q_estado, (cid,)) or {}
                estado_credito = (estado_row.get('estado') if estado_row else None)
                cancel_total_effective = cancel_total
                if cancel_total_effective == 0 and estado_credito == 'CANCELADO':
                    cancel_total_effective = monto_inicial

                # Ganancia final: intereses + cancel_total - (inversion + interes_inversion)
                ganancia_final = ganancia_intereses + cancel_total_effective - (inversion + interes_inversion)

                self.tree.insert(
                    '',
                    'end',
                    values=(
                        dni,
                        deudor,
                        f"{inversion:,.2f}",
                        f"{interes_inversion:,.2f}",
                        f"{ganancia_intereses:,.2f}",
                        f"{cancel_total_effective:,.2f}",
                        f"{ganancia_final:,.2f}",
                    ),
                    tags=(str(cid),),
                )

                # Acumular totales
                total_inversion += inversion
                total_intereses += ganancia_intereses
                total_ganancia += ganancia_final

            # Actualizar tarjetas superiores
            self.total_inversion_var.set(f"S/ {total_inversion:,.2f}")
            self.total_intereses_var.set(f"S/ {total_intereses:,.2f}")
            self.total_ganancia_var.set(f"S/ {total_ganancia:,.2f}")

            # Si faltan columnas en la BD, avisar al usuario una vez
            if (not self.has_inversion or not self.has_interes_inversion) and not getattr(self, '_schema_warned', False):
                missing = []
                if not self.has_inversion:
                    missing.append('inversion')
                if not self.has_interes_inversion:
                    missing.append('interes_inversion')
                messagebox.showwarning(
                    'Advertencia',
                    'La tabla `credito` no contiene las columnas: ' + ', '.join(missing)
                    + '.\nEjecute la migración SQL ' +
                    '`migrations\\002_add_inversion_fields.sql` contra su base de datos para habilitar campos persistentes.'
                )
                self._schema_warned = True

        except Exception as e:
            messagebox.showerror('Error', f'No se pudo cargar reportes: {str(e)}')

    def _on_double_click(self, event):
        # Editar Inversión o Interés Inversión (col index 2 o 3)
        item = self.tree.identify_row(event.y)
        col = self.tree.identify_column(event.x)
        if not item or not col:
            return
        col_index = int(col.replace('#', '')) - 1
        # columns order: 0:dni,1:deudor,2:inversion,3:interes_inversion,4:intereses,5:cancel,6:ganancia
        if col_index not in (2, 3):
            return

        # Si la columna no existe en la BD, informar al usuario y no permitir edición
        if not getattr(self, 'has_inversion', False) and col_index == 2:
            messagebox.showinfo('Info', 'La columna "inversion" no está presente en la base de datos. Ejecute la migración para habilitar edición.')
            return
        if not getattr(self, 'has_interes_inversion', False) and col_index == 3:
            messagebox.showinfo('Info', 'La columna "interes_inversion" no está presente en la base de datos. Ejecute la migración para habilitar edición.')
            return

        values = list(self.tree.item(item, 'values'))
        current_inversion = values[2]
        current_interes_inv = values[3]

        # Abrir diálogo para editar inversión e interés inversión
        dialog = tk.Toplevel(self)
        dialog.title('Editar Inversión e Interés')
        dialog.geometry('360x200')
        dialog.transient(self)
        dialog.grab_set()

        tk.Label(dialog, text='Inversión (S/):', font=FONTS['body_bold']).pack(anchor='w', padx=12, pady=(12, 4))
        inv_var = tk.StringVar(value=current_inversion.replace(',', ''))
        ttk.Entry(dialog, textvariable=inv_var).pack(fill='x', padx=12)

        tk.Label(dialog, text='Interes Inversion (S/):', font=FONTS['body_bold']).pack(anchor='w', padx=12, pady=(12, 4))
        ii_var = tk.StringVar(value=current_interes_inv.replace(',', ''))
        ttk.Entry(dialog, textvariable=ii_var).pack(fill='x', padx=12)

        def _save():
            try:
                inversion = float(inv_var.get().replace(',', '').strip())
                interes_inversion = float(ii_var.get().replace(',', '').strip())
                intereses = float(values[4].replace(',', ''))
                cancel_total = float(values[5].replace(',', ''))
                ganancia_final = intereses + cancel_total - (inversion + interes_inversion)

                # Persistir en la base de datos
                try:
                    tags = self.tree.item(item, 'tags') or []
                    cid = tags[0] if tags else None
                    if cid:
                        from app.database import db
                        db.execute_update(
                            "UPDATE credito SET inversion = %s, interes_inversion = %s WHERE codigo_credito = %s",
                            (float(inversion), float(interes_inversion), cid)
                        )
                except Exception as e:
                    # No bloquear la UI si falla el guardado, pero informar con detalle
                    messagebox.showwarning('Advertencia', f'No se pudo guardar inversión en la base de datos:\n{str(e)}')

                values[2] = f"{inversion:,.2f}"
                values[3] = f"{interes_inversion:,.2f}"
                values[6] = f"{ganancia_final:,.2f}"

                self.tree.item(item, values=values)
                dialog.destroy()
            except Exception:
                messagebox.showerror('Error', 'Valor inválido')

        tk.Button(dialog, text='Guardar', command=_save, bg=COLORS['primary'], fg='white').pack(side='right', padx=12, pady=12)
        tk.Button(dialog, text='Cancelar', command=dialog.destroy).pack(side='right', pady=12)

    def _export_csv(self):
        try:
            import csv
            from tkinter import filedialog

            path = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV', '*.csv')])
            if not path:
                return
            with open(path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # headers
                writer.writerow([h for h in ['DNI', 'Deudor', 'Inversión', 'Interes Inversion', 'Ganancia Intereses', 'Cancelación Total', 'Ganancia Final']])
                for iid in self.tree.get_children():
                    writer.writerow(self.tree.item(iid, 'values'))
            messagebox.showinfo('Exportar', 'Reporte exportado correctamente')
        except Exception as e:
            messagebox.showerror('Error', f'No se pudo exportar: {str(e)}')

    def _export_excel_dialog(self):
        # Parsear fechas del formulario y lanzar export
        start = self.start_var.get().strip() or None
        end = self.end_var.get().strip() or None
        # Validate simple format YYYY-MM-DD or empty
        def _ok_date(s):
            if not s:
                return True
            try:
                datetime.strptime(s, '%Y-%m-%d')
                return True
            except Exception:
                return False

        if not _ok_date(start) or not _ok_date(end):
            messagebox.showerror('Error', 'Fechas inválidas. Use formato YYYY-MM-DD')
            return

        self._export_excel(start, end)

    def _export_excel(self, start_date: str = None, end_date: str = None):
        try:
            try:
                import pandas as pd
            except Exception:
                messagebox.showerror('Error', 'Para exportar a Excel instale las dependencias: pip install pandas openpyxl')
                return

            from tkinter import filedialog

            path = filedialog.asksaveasfilename(defaultextension='.xlsx', filetypes=[('Excel', '*.xlsx')])
            if not path:
                return

            # Preparar rango de fechas para consultas
            date_clause = ''
            params_base = []
            if start_date and end_date:
                date_clause = ' AND fecha_pago BETWEEN %s AND %s '
                params_base = [start_date + ' 00:00:00', end_date + ' 23:59:59']

            rows_out = []
            from app.database import db

            for iid in self.tree.get_children():
                tags = self.tree.item(iid, 'tags') or []
                if not tags:
                    continue
                cid = tags[0]
                values = list(self.tree.item(iid, 'values'))
                dni = values[0]
                deudor = values[1]
                inversion = float(values[2].replace(',', '')) if values[2] else 0.0
                interes_inversion = float(values[3].replace(',', '')) if values[3] else 0.0

                # Intereses en rango
                q_int = "SELECT SUM(monto) as s FROM pago WHERE codigo_credito = %s AND observacion LIKE 'Cuota %'"
                params = [cid]
                if date_clause:
                    q_int = q_int + date_clause
                    params = [cid] + params_base
                res_int = db.execute_query(q_int, tuple(params)) or []
                intereses_period = float(res_int[0].get('s') or 0) if res_int else 0.0

                # Cancelaciones en rango
                q_can = (
                    "SELECT SUM(monto) as s FROM pago WHERE codigo_credito = %s "
                    "AND (observacion LIKE '%Cancel%' OR observacion LIKE '%cancel%')"
                )
                params = [cid]
                if date_clause:
                    q_can = q_can + date_clause
                    params = [cid] + params_base
                res_can = db.execute_query(q_can, tuple(params)) or []
                cancel_period = float(res_can[0].get('s') or 0) if res_can else 0.0

                # Ganancia neta en periodo: intereses_period + cancel_period - (inversion + interes_inversion)
                ganancia_neta = intereses_period + cancel_period - (inversion + interes_inversion)

                rows_out.append({
                    'DNI': dni,
                    'Deudor': deudor,
                    'Inversión': inversion,
                    'Interes Inversion': interes_inversion,
                    'Ganancia Intereses (Periodo)': intereses_period,
                    'Cancelación Total (Periodo)': cancel_period,
                    'Ganancia Neta (Periodo)': ganancia_neta,
                })

            df = pd.DataFrame(rows_out)
            # Mejorar formato Excel usando openpyxl via pandas
            with pd.ExcelWriter(path, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Reportes')
                # Ajustar anchos y formatos
                workbook = writer.book
                worksheet = writer.sheets['Reportes']
                for idx, col in enumerate(df.columns, 1):
                    # ajustar ancho según longitud de contenido
                    max_len = max(df[col].astype(str).map(len).max(), len(col)) + 2
                    worksheet.column_dimensions[worksheet.cell(row=1, column=idx).column_letter].width = max_len
                # Formato numérico para columnas numéricas
                for r in range(2, len(df) + 2):
                    for c_idx, col in enumerate(df.columns, 1):
                        if col in ('Inversión', 'Interes Inversion', 'Ganancia Intereses (Periodo)', 'Cancelación Total (Periodo)', 'Ganancia Neta (Periodo)'):
                            cell = worksheet.cell(row=r, column=c_idx)
                            cell.number_format = '#,##0.00'

            messagebox.showinfo('Exportar', f'Reporte exportado correctamente a {path}')

        except Exception as e:
            messagebox.showerror('Error', f'No se pudo exportar a Excel: {str(e)}')

    def _export_gains_excel_dialog(self):
        start = self.start_var.get().strip() or None
        end = self.end_var.get().strip() or None
        # basic validation
        def _ok_date(s):
            if not s:
                return True
            try:
                datetime.strptime(s, '%Y-%m-%d')
                return True
            except Exception:
                return False
        if not _ok_date(start) or not _ok_date(end):
            messagebox.showerror('Error', 'Fechas inválidas. Use formato YYYY-MM-DD')
            return
        self._export_gains_excel(start, end)

    def _export_gains_excel(self, start_date: str = None, end_date: str = None):
        try:
            import pandas as pd
            from tkinter import filedialog

            path = filedialog.asksaveasfilename(defaultextension='.xlsx', filetypes=[('Excel', '*.xlsx')])
            if not path:
                return

            date_clause = ''
            params_base = []
            if start_date and end_date:
                date_clause = ' AND fecha_pago BETWEEN %s AND %s '
                params_base = [start_date + ' 00:00:00', end_date + ' 23:59:59']

            rows_out = []
            from app.database import db

            for iid in self.tree.get_children():
                tags = self.tree.item(iid, 'tags') or []
                if not tags:
                    continue
                cid = tags[0]
                values = list(self.tree.item(iid, 'values'))
                dni = values[0]
                deudor = values[1]
                inversion = float(values[2].replace(',', '')) if values[2] else 0.0
                interes_inversion = float(values[3].replace(',', '')) if values[3] else 0.0

                q_int = "SELECT SUM(monto) as s FROM pago WHERE codigo_credito = %s AND observacion LIKE 'Cuota %'"
                params = [cid]
                if date_clause:
                    q_int = q_int + date_clause
                    params = [cid] + params_base
                res_int = db.execute_query(q_int, tuple(params)) or []
                intereses_period = float(res_int[0].get('s') or 0) if res_int else 0.0

                q_can = (
                    "SELECT SUM(monto) as s FROM pago WHERE codigo_credito = %s "
                    "AND (observacion LIKE '%Cancel%' OR observacion LIKE '%cancel%')"
                )
                params = [cid]
                if date_clause:
                    q_can = q_can + date_clause
                    params = [cid] + params_base
                res_can = db.execute_query(q_can, tuple(params)) or []
                cancel_period = float(res_can[0].get('s') or 0) if res_can else 0.0

                ganancia_neta = intereses_period + cancel_period - (inversion + interes_inversion)

                rows_out.append({
                    'DNI': dni,
                    'Deudor': deudor,
                    'Ganancia Neta (Periodo)': ganancia_neta,
                })

            df = pd.DataFrame(rows_out)
            with pd.ExcelWriter(path, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Ganancias')
                worksheet = writer.sheets['Ganancias']
                for idx, col in enumerate(df.columns, 1):
                    max_len = max(df[col].astype(str).map(len).max(), len(col)) + 2
                    worksheet.column_dimensions[worksheet.cell(row=1, column=idx).column_letter].width = max_len
                # formato numérico
                for r in range(2, len(df) + 2):
                    cell = worksheet.cell(row=r, column=3)
                    cell.number_format = '#,##0.00'

            messagebox.showinfo('Exportar', f'Reporte de ganancias exportado correctamente a {path}')

        except Exception as e:
            messagebox.showerror('Error', f'No se pudo exportar ganancias a Excel: {str(e)}')
