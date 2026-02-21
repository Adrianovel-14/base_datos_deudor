# -*- coding: utf-8 -*-
"""
Diálogos para gestión de deudores
"""

import tkinter as tk
from tkinter import ttk, messagebox
from app.config import COLORS, FONTS
from app.database import db
from app.models import Deudor, DeudorRepository

class DeudorDialog(tk.Toplevel):
    """Diálogo para agregar/editar deudor"""
    
    def __init__(self, parent, deudor=None, on_save=None):
        super().__init__(parent)
        
        self.parent = parent
        self.deudor = deudor
        self.on_save = on_save
        
        self.title("Nuevo Deudor" if not deudor else "Editar Deudor")
        self.geometry("450x600")
        self.configure(bg=COLORS['background'])
        # Permitir ajustar verticalmente si es necesario
        self.resizable(True, False)
        
        # Centrar ventana
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        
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
        # Añadir espacio inferior para el panel de botones
        main_frame = tk.Frame(self, bg=COLORS['background'], padx=20, pady=20)
        main_frame.pack(fill='both', expand=True, pady=(20, 80))
        
        # Título
        title = "➕ Nuevo Deudor" if not self.deudor else "✏️ Editar Deudor"
        tk.Label(
            main_frame,
            text=title,
            font=FONTS['title'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(0, 20))
        
        # Frame de formulario con scroll (para que el panel de botones quede fijo)
        canvas = tk.Canvas(main_frame, bg=COLORS['background'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_frame, orient='vertical', command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=COLORS['background'])

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        # Soporta scroll con rueda del ratón
        def _on_mousewheel(event):
            # delta en Windows es event.delta
            try:
                canvas.yview_scroll(int(-1*(event.delta/120)), 'units')
            except Exception:
                pass

        canvas.bind_all('<MouseWheel>', _on_mousewheel)

        # Contenido del formulario dentro de scrollable_frame
        # Nombre
        tk.Label(
            scrollable_frame,
            text="Nombre Completo *",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(10, 5))

        self.nombre_var = tk.StringVar(value=self.deudor.nombre if self.deudor else "")
        nombre_entry = ttk.Entry(
            scrollable_frame,
            textvariable=self.nombre_var,
            font=FONTS['body'],
            width=40
        )
        nombre_entry.pack(fill='x', pady=(0, 15))

        # Documento (DNI)
        tk.Label(
            scrollable_frame,
            text="Documento (DNI)",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(10, 5))

        self.documento_var = tk.StringVar(value=self.deudor.documento if self.deudor else "")
        documento_entry = ttk.Entry(
            scrollable_frame,
            textvariable=self.documento_var,
            font=FONTS['body'],
            width=40
        )
        documento_entry.pack(fill='x', pady=(0, 15))

        # Teléfono
        tk.Label(
            scrollable_frame,
            text="Teléfono",
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(10, 5))

        self.telefono_var = tk.StringVar(value=self.deudor.telefono if self.deudor else "")
        telefono_entry = ttk.Entry(
            scrollable_frame,
            textvariable=self.telefono_var,
            font=FONTS['body'],
            width=40
        )
        telefono_entry.pack(fill='x', pady=(0, 15))

        # Nota: el campo correo ha sido eliminado por requerimiento (no persistir correo)

        # En lugar del campo 'Dirección' colocamos aquí los botones
        # para que queden en la misma posición donde antes se ingresaba la dirección.
        btn_row = tk.Frame(scrollable_frame, bg=COLORS['background'])
        btn_row.pack(fill='x', pady=(20, 10))

        # Espaciadores para centrar los botones
        tk.Frame(btn_row, bg=COLORS['background']).pack(side='left', expand=True)

        btn_center = tk.Frame(btn_row, bg=COLORS['background'])
        btn_center.pack(side='left')

        tk.Button(
            btn_center,
            text="Cancelar",
            font=FONTS['button'],
            bg=COLORS['secondary'],
            fg='white',
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            command=self.destroy
        ).pack(side='left', padx=10)

        tk.Button(
            btn_center,
            text="Guardar",
            font=FONTS['button'],
            bg=COLORS['primary'],
            fg='white',
            relief='flat',
            padx=20,
            pady=8,
            cursor='hand2',
            command=self._guardar_deudor
        ).pack(side='left', padx=10)

        tk.Frame(btn_row, bg=COLORS['background']).pack(side='left', expand=True)
    
    def _guardar_deudor(self):
        """Guarda o actualiza el deudor"""
        try:
            # Validar nombre
            nombre = self.nombre_var.get().strip()
            if not nombre:
                messagebox.showerror("Error", "El nombre es requerido")
                return
            
            # Crear objeto deudor
            # Obtener dirección solo si el widget existe (hemos eliminado el campo).
            if hasattr(self, 'direccion_var'):
                direccion_val = self.direccion_var.get().strip() or None
            elif self.deudor:
                direccion_val = self.deudor.direccion
            else:
                direccion_val = None

            # Construir objeto Deudor y usar el repositorio (firma esperada)
            deudor_obj = Deudor(
                codigo_deudor=self.deudor.codigo_deudor if self.deudor else None,
                nombre=nombre,
                documento=self.documento_var.get().strip() or '',
                telefono=self.telefono_var.get().strip() or '',
                direccion=direccion_val or '',
                estado='ACTIVO'
            )

            if self.deudor:
                # Actualizar deudor existente
                ok = DeudorRepository.update(deudor_obj)
                if ok:
                    messagebox.showinfo("Éxito", "Deudor actualizado correctamente")
                else:
                    raise Exception("No se pudo actualizar el deudor")
            else:
                # Crear nuevo deudor
                new_id = DeudorRepository.create(deudor_obj)
                if new_id:
                    messagebox.showinfo("Éxito", "Deudor creado correctamente")
                else:
                    raise Exception("No se pudo crear el deudor")
            
            # Llamar callback para actualizar vista
            if self.on_save:
                self.on_save()
            
            # Cerrar diálogo
            self.destroy()
            
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar el deudor: {str(e)}")


class DeudorDetailDialog(tk.Toplevel):
    """Diálogo para ver detalles del deudor"""
    
    def __init__(self, parent, deudor: Deudor):
        super().__init__(parent)
        
        self.parent = parent
        self.deudor = deudor
        
        self.title(f"Detalles: {deudor.nombre}")
        self.geometry("500x600")
        self.configure(bg=COLORS['background'])
        
        # Centrar ventana
        self.transient(parent)
        self.grab_set()
        
        self._create_widgets()
        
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
        main_frame = tk.Frame(self, bg=COLORS['background'])
        main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Título
        tk.Label(
            main_frame,
            text=f"👤 {self.deudor.nombre}",
            font=FONTS['title'],
            fg=COLORS['text_primary'],
            bg=COLORS['background']
        ).pack(anchor='w', pady=(0, 20))
        
        # Frame de información
        info_frame = tk.Frame(main_frame, bg=COLORS['white'], relief='solid', bd=1)
        info_frame.pack(fill='both', expand=True, pady=(0, 20))
        
        # Información personal
        self._create_info_section(info_frame, "📋 Información Personal", [
            ("Documento:", self.deudor.documento or "No especificado"),
            ("Teléfono:", self.deudor.telefono or "No especificado"),
            ("Dirección:", self.deudor.direccion or "No especificado"),
            ("Estado:", self.deudor.estado)
        ])
        
        # Créditos del deudor
        self._create_creditos_section(main_frame)
        
        # Botón cerrar
        tk.Button(
            main_frame,
            text="Cerrar",
            font=FONTS['button'],
            bg=COLORS['primary'],
            fg='white',
            relief='flat',
            padx=30,
            pady=10,
            cursor='hand2',
            command=self.destroy
        ).pack(pady=10)
    
    def _create_info_section(self, parent, title, items):
        """Crea una sección de información"""
        # Título de sección
        tk.Label(
            parent,
            text=title,
            font=FONTS['body_bold'],
            fg=COLORS['text_primary'],
            bg=COLORS['white'],
            anchor='w'
        ).pack(fill='x', padx=15, pady=(15, 10))
        
        # Items
        for label, value in items:
            item_frame = tk.Frame(parent, bg=COLORS['white'])
            item_frame.pack(fill='x', padx=15, pady=5)
            
            tk.Label(
                item_frame,
                text=label,
                font=FONTS['body'],
                fg=COLORS['text_secondary'],
                bg=COLORS['white'],
                width=15,
                anchor='w'
            ).pack(side='left')
            
            tk.Label(
                item_frame,
                text=value,
                font=FONTS['body'],
                fg=COLORS['text_primary'],
                bg=COLORS['white'],
                anchor='w'
            ).pack(side='left', padx=(10, 0))
    
    def _create_creditos_section(self, parent):
        """Crea la sección de créditos del deudor"""
        try:
            # Obtener créditos del deudor
            query = """
            SELECT 
                monto, saldo, descripcion,
                fecha_registro, fecha_vencimiento, estado
            FROM credito
            WHERE codigo_deudor = %s
            ORDER BY fecha_vencimiento DESC
            """
            
            creditos = db.execute_query(query, (self.deudor.codigo_deudor,))
            
            if creditos:
                # Frame para créditos
                creditos_frame = tk.Frame(parent, bg=COLORS['white'], relief='solid', bd=1)
                creditos_frame.pack(fill='x', pady=(0, 15))
                
                tk.Label(
                    creditos_frame,
                    text="💰 Créditos Activos",
                    font=FONTS['body_bold'],
                    fg=COLORS['text_primary'],
                    bg=COLORS['white'],
                    anchor='w'
                ).pack(fill='x', padx=15, pady=(15, 10))
                
                for credito in creditos:
                    credito_frame = tk.Frame(creditos_frame, bg=COLORS['white'])
                    credito_frame.pack(fill='x', padx=15, pady=5)
                    
                    # Estado con color
                    estado = credito[5]
                    estado_color = COLORS['success'] if estado == 'VIGENTE' else COLORS['danger']
                    
                    tk.Label(
                        credito_frame,
                        text=f"• S/ {credito[0]:,.2f} - Saldo: S/ {credito[1]:,.2f}",
                        font=FONTS['small'],
                        fg=COLORS['text_primary'],
                        bg=COLORS['white'],
                        anchor='w'
                    ).pack(side='left')
                    
                    tk.Label(
                        credito_frame,
                        text=f"({estado})",
                        font=FONTS['small'],
                        fg=estado_color,
                        bg=COLORS['white']
                    ).pack(side='right')
        
        except Exception as e:
            # Si hay error, simplemente no mostrar la sección
            pass