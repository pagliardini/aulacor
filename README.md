# AulaCor - Sistema de Gestión de Horarios Universitarios

Sistema web para gestionar y mostrar horarios de aulas universitarias en tiempo real.

## Características

- 📺 **Pantalla Pública**: Visualización de horarios en tiempo real para pantallas/dispositivos finales
- 🔧 **Panel de Administración**: Sistema completo de gestión para secretarias y administradores
- 📱 **Responsive**: Funciona en computadoras, tablets y pantallas grandes
- 🔄 **Actualización Automática**: Los horarios se actualizan automáticamente cada 5 minutos
- 🎨 **Diseño Moderno**: Interface basada en Bootstrap con diseño atractivo

## Funcionalidades

### Pantalla Pública (`/`)
- Muestra los horarios del día actual
- Información detallada: curso, materia, docente, aula, horarios
- Actualización automática de fecha/hora
- Diseño optimizado para pantallas grandes

### Panel de Administración (`/admin`)
- **Dashboard** con estadísticas del sistema
- **Gestión de Materias**: CRUD completo para materias y cursos
- **Gestión de Docentes**: Administración de profesores
- **Gestión de Aulas**: Control de aulas y edificios
- **Gestión de Horarios**: Programación completa de horarios
- **Sistema de Usuarios**: Control de acceso con login/logout

## Instalación

1. **Clonar/Descargar** el proyecto
2. **Instalar dependencias**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Poblar la base de datos** con datos de ejemplo:
   ```bash
   python poblar_db.py
   ```

4. **Ejecutar la aplicación**:
   ```bash
   python app.py
   ```

5. **Acceder al sistema**:
   - Pantalla pública: http://localhost:5000
   - Panel de administración: http://localhost:5000/admin

## Credenciales por Defecto

- **Usuario**: admin
- **Contraseña**: admin123

## Estructura del Proyecto

```
aulacor/
├── app.py                 # Aplicación principal Flask
├── poblar_db.py          # Script para poblar la base de datos
├── requirements.txt      # Dependencias de Python
├── aulacor.db           # Base de datos SQLite (se crea automáticamente)
├── templates/           # Plantillas HTML
│   ├── base.html
│   ├── horarios_publico.html
│   └── admin/
│       ├── base_admin.html
│       ├── dashboard.html
│       ├── login.html
│       ├── materias.html
│       ├── docentes.html
│       ├── aulas.html
│       └── horarios.html
└── static/
    ├── css/
    │   └── style.css
    └── js/
```

## Tecnologías Utilizadas

- **Backend**: Flask (Python)
- **Base de Datos**: SQLite
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Autenticación**: Flask-Login
- **ORM**: SQLAlchemy

## Base de Datos

### Tablas Principales:
- **users**: Usuarios administradores
- **edificio**: Edificios de la universidad
- **aula**: Aulas/espacios físicos
- **docente**: Profesores/docentes
- **materia**: Materias/asignaturas
- **horario**: Programación de horarios

## API Endpoints

- `GET /`: Pantalla pública de horarios
- `GET /api/horarios`: API JSON con horarios del día actual
- `GET /admin`: Dashboard de administración (requiere login)
- `POST /admin/login`: Inicio de sesión
- `GET /admin/logout`: Cerrar sesión

## Configuración de Producción

Para usar en producción:

1. Cambiar `SECRET_KEY` en `app.py`
2. Configurar base de datos PostgreSQL/MySQL si es necesario
3. Usar servidor WSGI como Gunicorn
4. Configurar servidor web (Nginx/Apache)

## Personalización

### Modificar Estilos
Editar `static/css/style.css` para cambiar colores, fuentes y diseño.

### Agregar Campos
Modificar los modelos en `app.py` y crear nuevas migraciones.

### Cambiar Datos por Defecto
Modificar `poblar_db.py` con los datos específicos de tu universidad.

## Soporte

Para problemas o consultas, revisar los logs de la aplicación o verificar:
- Permisos de archivos
- Conexión a la base de datos
- Dependencias de Python instaladas correctamente

## Licencia

Este proyecto es de código abierto y está disponible bajo la licencia MIT.
