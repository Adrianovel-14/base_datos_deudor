# Copilot Instructions for "Gestión de Deudores"

## Project Overview
"Gestión de Deudores" is a desktop application for managing debtors, credits, and payments. It is built using Python, Tkinter, and MySQL. The application features a modern UI, efficient database connection handling, and tools for managing debtor information.

## Architecture
The project is organized into the following major components:

- **`app/config`**: Contains global settings and constants.
- **`app/database`**: Handles MySQL database connections.
- **`app/models`**: Defines models and repositories for `Deudor`, `Credito`, and `Pago`.
- **`app/ui`**: Provides reusable UI components.
- **`app/views`**: Implements application windows and dialogs.

## Developer Workflows
### Setting Up the Environment
1. Create a virtual environment:
   ```cmd
   python -m venv venv
   venv\Scripts\activate
   ```
2. Install dependencies:
   ```cmd
   pip install -r requirements.txt
   ```
3. Set up the database:
   ```cmd
   mysql -u root -p < deudores.sql
   ```

### Running the Application
Start the application:
```cmd
python main.py
```

### Testing
Insert test data into the database:
```cmd
python insert_test_data.py
```

## Project-Specific Conventions
- **UI Components**: Use `app/ui/components.py` for reusable elements like buttons and search bars.
- **Database Queries**: Centralized in `app/database/connection.py`.
- **Error Handling**: Use `try-except` blocks for database operations.

## Integration Points
- **Database**: MySQL connection settings are configured in `app/config/settings.py`.
- **Cross-Component Communication**: UI components interact with models via repositories in `app/models`.

## Examples
### Adding a New Debtor
Use the `DeudorRepository.create` method:
```python
from app.models.deudor import DeudorRepository, Deudor
new_deudor = Deudor(nombre="Juan Pérez", documento="12345678", telefono="+34 612 345 678", correo="juan.perez@email.com", direccion="Calle Mayor 123", estado="ACTIVO")
DeudorRepository.create(new_deudor)
```

### Creating a Custom Filter Button
Use the `FilterButton` class from `app/ui/components.py`:
```python
from app.ui.components import FilterButton
filter_button = FilterButton(parent, text="Activos", command=filter_active_debtors)
```

## Notes
- Ensure MySQL is running before starting the application.
- Use the `README.md` for additional setup instructions.

---
For further assistance, refer to the `README.md` file or explore the codebase.