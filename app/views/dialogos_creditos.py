# -*- coding: utf-8 -*-
"""
Diálogos para gestión de créditos
Versión simplificada para créditos sin cuotas
"""
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
from app.config import COLORS, FONTS
from app.database import db

class NuevoCreditoDialog(tk.Toplevel):
    """Diálogo simplificado para crear nuevo crédito"""
    
    def __init__(self, parent, on_save=None):
        super().__init__(parent)
        
        self.parent = parent
        self.on_save = on_save
        self.deudores = []
        
        self.title("Nuevo Crédito")
        self.geometry("500x550")
        self.configure(bg=COLORS['background'])
        self.resizable(False, False)
        
        # Centrar ventana
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        self._load_deudores()
        
        # Centrar en pantalla
        self._center_window()
    
    def _center_window(self):
        """Centra la ventana en la pantalla"""
        self.update_idletasks()
        x = self.parent.winfo_x() + (self.parent.winfo_width() // 2) - (self.winfo_width() // 2)
        y = self.parent.winfo_y() + (self.parent.winfo_height() // 2) - (self.winfo_height() // 2)
        self.geometry(f"+{x}+{y}")
    
    def _create_widgets(self):
        """Crea los widgets del diálogo"""
        # Frame principal
        main_frame = tk.Frame(self, bg=COLORS['background'], padx=20, pady=20)
        main_frame.pack(fill='both', expand=True)
        
        # Título
        tk.Label(
            main_frame,
            text="➕ Nuevo Crédito",
            font=FONTS['title'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(0, 20))
        
        # Frame de formulario
        form_frame = tk.Frame(main_frame, bg=COLORS['background'])
        form_frame.pack(fill='both', expand=True)
        
        # Deudor
        tk.Label(
            form_frame,
            text="Deudor *",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(10, 5))
        
        self.deudor_var = tk.StringVar()
        self.deudor_combobox = ttk.Combobox(
            form_frame,
            textvariable=self.deudor_var,
            font=FONTS['body'],
            state='readonly',
            width=40
        )
        self.deudor_combobox.pack(fill='x', pady=(0, 15))
        
        # Monto del Crédito
        tk.Label(
            form_frame,
            text="Monto del Crédito (S/) *",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(10, 5))
        
        self.monto_var = tk.StringVar()
        self.monto_entry = ttk.Entry(
            form_frame,
            textvariable=self.monto_var,
            font=FONTS['body'],
            width=20
        )
        self.monto_entry.pack(fill='x', pady=(0, 15))
        
        # Tasa de Interés Mensual
        tk.Label(
            form_frame,
            text="Tasa de Interés Mensual (%) *",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(10, 5))
        
        self.interes_var = tk.StringVar(value="12.0")
        self.interes_entry = ttk.Entry(
            form_frame,
            textvariable=self.interes_var,
            font=FONTS['body'],
            width=20
        )
        self.interes_entry.pack(fill='x', pady=(0, 15))

        # Inversión (opcional) - por defecto igual al monto
        tk.Label(
            form_frame,
            text="Inversión (S/):",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(10, 5))

        self.inversion_var = tk.StringVar()
        self.inversion_entry = ttk.Entry(
            form_frame,
            textvariable=self.inversion_var,
            font=FONTS['body'],
            width=20
        )
        self.inversion_entry.pack(fill='x', pady=(0, 15))

        # Interés sobre la inversión (importe monetario) opcional
        tk.Label(
            form_frame,
            text="Interés Inversión (S/):",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(10, 5))

        self.interes_inversion_var = tk.StringVar(value='0.00')
        self.interes_inversion_entry = ttk.Entry(
            form_frame,
            textvariable=self.interes_inversion_var,
            font=FONTS['body'],
            width=20
        )
        self.interes_inversion_entry.pack(fill='x', pady=(0, 15))
        
        # Fecha de Vencimiento
        tk.Label(
            form_frame,
            text="Fecha de Vencimiento *",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(10, 5))
        
        # Por defecto, 30 días desde hoy
        fecha_vencimiento = datetime.now() + timedelta(days=30)
        self.fecha_vencimiento_var = tk.StringVar(value=fecha_vencimiento.strftime('%d/%m/%Y'))
        
        fecha_frame = tk.Frame(form_frame, bg=COLORS['background'])
        fecha_frame.pack(fill='x', pady=(0, 15))
        
        self.fecha_entry = ttk.Entry(
            fecha_frame,
            textvariable=self.fecha_vencimiento_var,
            font=FONTS['body'],
            width=20
        )
        self.fecha_entry.pack(side='left')
        
        tk.Label(
            fecha_frame,
            text="(Formato: DD/MM/AAAA)",
            font=FONTS['small'],
            fg=COLORS['text_secondary'],
            bg=COLORS['background']
        ).pack(side='left', padx=(10, 0))
        
        # Descripción / Garantía
        tk.Label(
            form_frame,
            text="Descripción / Garantía",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(10, 5))
        
        self.descripcion_text = tk.Text(
            form_frame,
            font=FONTS['body'],
            height=3,
            width=50,
            wrap='word'
        )
        self.descripcion_text.pack(fill='x', pady=(0, 20))
        
        # Insertar texto de ejemplo
        self.descripcion_text.insert('1.0', "Ej: Préstamo personal con garantía vehicular")
        
        # Botones
        buttons_frame = tk.Frame(form_frame, bg=COLORS['background'])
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
            command=self.destroy
        ).pack(side='left', padx=5)
        
        tk.Button(
            buttons_frame,
            text="Guardar Crédito",
            font=FONTS['button'],
            bg=COLORS['primary'],
            fg='white',
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            command=self._guardar_credito
        ).pack(side='right', padx=5)
    
    def _load_deudores(self):
        """Carga la lista de deudores"""
        try:
            query = """
            SELECT codigo_deudor, nombre, documento 
            FROM deudor 
            WHERE estado = 'ACTIVO'
            ORDER BY nombre
            """
            resultados = db.execute_query(query)
            
            self.deudores = resultados
            nombres = [f"{row[1]} - DNI: {row[2]}" for row in resultados]
            self.deudor_combobox['values'] = nombres
            
            if nombres:
                self.deudor_combobox.current(0)
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar deudores: {str(e)}")
    
    def _guardar_credito(self):
        """Guarda el nuevo crédito"""
        try:
            # Validaciones
            if not self.deudor_var.get():
                messagebox.showerror("Error", "Seleccione un deudor")
                return
            
            try:
                monto = float(self.monto_var.get().replace(',', ''))
                if monto <= 0:
                    raise ValueError
            except:
                messagebox.showerror("Error", "Monto inválido. Debe ser un número mayor a 0")
                return
            
            try:
                interes = float(self.interes_var.get())
                if interes < 0:
                    raise ValueError
            except:
                messagebox.showerror("Error", "Interés inválido. Debe ser un número mayor o igual a 0")
                return
            
            # Validar fecha
            try:
                fecha_vencimiento = datetime.strptime(self.fecha_vencimiento_var.get(), '%d/%m/%Y')
            except:
                messagebox.showerror("Error", "Fecha inválida. Use formato DD/MM/AAAA")
                return
            
            # Obtener ID del deudor seleccionado
            deudor_index = self.deudor_combobox.current()
            if deudor_index < 0:
                messagebox.showerror("Error", "Seleccione un deudor válido")
                return
            
            deudor_id = self.deudores[deudor_index][0]
            descripcion = self.descripcion_text.get('1.0', 'end-1c').strip()

            # Inversión e Interés Inversión (persistentes) - leer desde los campos, con fallback
            try:
                inversion_val = float(self.inversion_var.get().replace(',', '')) if self.inversion_var.get().strip() else monto
            except:
                inversion_val = monto

            try:
                interes_inversion_val = float(self.interes_inversion_var.get().replace(',', '')) if self.interes_inversion_var.get().strip() else 0.0
            except:
                interes_inversion_val = 0.0
            
            # Insertar en base de datos
            query = """
            INSERT INTO credito (
                codigo_deudor, monto, saldo, inversion, interes_inversion, descripcion,
                fecha_registro, fecha_vencimiento, estado
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'VIGENTE')
            """
            
            fecha_registro = datetime.now().date()
            
            # Usar execute_insert para asegurar commit y obtener id
            db.execute_insert(
                query,
                (
                    deudor_id,
                    monto,
                    monto,  # Saldo inicial igual al monto
                    inversion_val,
                    interes_inversion_val,
                    f"Préstamo con {interes}% interés mensual. {descripcion}",
                    fecha_registro,
                    fecha_vencimiento.date()
                )
            )
            
            messagebox.showinfo("Éxito", "Crédito creado correctamente")
            
            if self.on_save:
                self.on_save()
            
            self.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo crear el crédito: {str(e)}")