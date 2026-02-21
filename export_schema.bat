@echo off
REM Export only database schema (no data) using mysqldump
REM Usage: run this script and provide DB host, user and database name when prompted.


















pause)    echo Esquema exportado correctamente a migrations\schema_only.sql    echo.) else (    echo Si no puedes usar mysqldump, usa el script Python: python tools\export_schema.py    echo Ocurrió un error ejecutando mysqldump. Asegúrate de que el cliente MySQL (mysqldump) está instalado y en el PATH.    echo.mysqldump -h %HOST% -u %USER% -p --no-data --skip-comments %DB% > migrations\schema_only.sql
n
nif %errorlevel% neq 0 (
n:: Run mysqldump (will prompt for password)if not exist migrations mkdir migrations
n:: Ensure migrations folder exists
necho Se exportará el esquema de %DB% en %HOST% como usuario %USER%.
necho Si tu contraseña contiene caracteres especiales, introducela cuando se solicite.
necho.
necho Iniciando mysqldump...set /p DB=Nombre de la base de datos: set /p USER=Usuario (ej: root): set /p HOST=Host (ej: localhost): necho Exportación de esquema (sin datos) - mysqldump
necho.