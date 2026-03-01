# Gestión De Deudores

Pequeña aplicación para gestionar créditos, pagos y deudores.

Instrucciones rápidas:

- Crear entorno virtual: `python -m venv venv`
- Activar (Windows): `venv\Scripts\activate`
- Instalar dependencias: `pip install -r requirements.txt`
- Inicializar base de datos: `python setup_database.py`

Para subir a GitHub:

1. `git init`
2. `git add . && git commit -m "Initial commit"`
3. Usar `gh repo create` o crear el repo en la web y `git push -u origin main`
# Aplicativo para Gestion para Gestion de Sobretiempos

Aplicación de escritorio para la gestión de deudores, créditos y pagos (adaptada para gestión de sobretiempos) desarrollada con Python, Tkinter y MySQL.

## 📋 Requisitos

- Python 3.8 o superior
- MySQL Server 5.7 o superior
- Tkinter (incluido con Python en Windows)

## 🚀 Instalación

### 1. Clonar o descargar el proyecto

```bash
cd Base_datos_deudor
```

### 2. Crear entorno virtual (recomendado)

```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar la base de datos

Ejecuta el script SQL para crear la base de datos:

```bash
mysql -u root -p < deudores.sql
```

O desde MySQL Workbench, abre y ejecuta el archivo `deudores.sql`.

## ▶️ Ejecución

```bash
python main.py
```

## 📦 Crear un ejecutable (.exe)

Se incluye un script de ayuda para generar un ejecutable con PyInstaller.

1. Generar un icono (opcional):

```bat
python tools\convert_to_ico.py image.png assets\app_icon.ico
```

2. Ejecutar el script de build (Windows):

```bat
build_exe_fixed.bat
```

El ejecutable se genera en la carpeta `dist` como `Gestion De Deudores.exe`. Asegúrate de colocar `assets\app_icon.ico` si quieres que el ejecutable tenga icono.

## 🧹 Limpieza del repositorio

Para mantener el repositorio liviano se suelen excluir artefactos de build y entornos virtuales. Este repositorio contiene utilidades para generar builds (`build_exe_fixed.bat`) y herramientas (`tools/`). Evita commitear las carpetas `dist/`, `build/` y `venv/`.

Si quieres recrear el entorno en otra máquina:

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

## 📁 Estructura del Proyecto

```
Base_datos_deudor/
├── app/
│   ├── config/
│   │   ├── __init__.py
│   │   └── settings.py         # Configuración y constantes
│   ├── database/
│   │   ├── __init__.py
│   │   └── connection.py       # Conexión a MySQL
│   ├── models/
│   │   ├── __init__.py
│   │   ├── deudor.py          # Modelo y repositorio de Deudor
│   │   ├── credito.py         # Modelo y repositorio de Crédito
│   │   └── pago.py            # Modelo y repositorio de Pago
│   ├── ui/
│   │   ├── __init__.py
│   │   └── components.py       # Componentes UI reutilizables
│   ├── views/
│   │   ├── __init__.py
│   │   ├── connection_window.py  # Ventana de conexión
│   │   ├── main_window.py        # Ventana principal
│   │   └── deudor_dialogs.py     # Diálogos de deudores
│   └── __init__.py
├── deudores.sql                # Script de base de datos
├── main.py                     # Punto de entrada
├── requirements.txt            # Dependencias
└── README.md
```

## 🎨 Características

- **Interfaz moderna**: Diseño limpio y profesional similar a aplicaciones web
- **Dashboard**: Vista general con estadísticas de deudores
- **Gestión de Deudores**: 
  - Crear, ver, editar y eliminar deudores
  - Búsqueda por nombre, documento o teléfono
  - Filtros por estado (Activos, Vencidos, Pagados)
- **Conexión segura**: Panel de conexión a base de datos MySQL
- **Pool de conexiones**: Manejo eficiente de conexiones a la base de datos

## 🔧 Configuración de la Base de Datos

Al iniciar la aplicación, se mostrará una ventana para configurar la conexión:

| Campo | Valor por defecto |
|-------|-------------------|
| Host | localhost |
| Puerto | 3306 |
| Usuario | root |
| Contraseña | (vacío) |
| Base de datos | gestion_deudores |

## 📝 Uso

1. Ejecuta la aplicación con `python main.py`
2. Ingresa los datos de conexión a tu servidor MySQL
3. Haz clic en "Probar conexión" para verificar
4. Haz clic en "Conectar" para acceder al sistema
5. En el dashboard puedes:
   - Ver estadísticas generales
   - Buscar deudores
   - Filtrar por estado
   - Agregar nuevos deudores
   - Ver, editar o eliminar deudores existentes

## 🛡️ Buenas Prácticas Implementadas

- **Patrón Repository**: Separación de lógica de acceso a datos
- **Singleton**: Única instancia de conexión a base de datos
- **Pool de conexiones**: Reutilización eficiente de conexiones
- **Context Managers**: Manejo seguro de recursos
- **Dataclasses**: Modelos de datos tipados
- **Separación de responsabilidades**: MVC simplificado
- **Manejo de errores**: Mensajes amigables para el usuario

## 📄 Licencia

Este proyecto es de uso libre para fines educativos y comerciales.
