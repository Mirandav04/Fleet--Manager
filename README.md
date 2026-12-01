# 🚚 Fleet Manager — API Multi-Tenant & Dashboard Web

Aplicación full-stack para la gestión, monitoreo de mantenimiento y trazabilidad de flotas de vehículos y maquinaria. Construida con **FastAPI** + **SQLAlchemy** en el backend y un panel web interactivo en **HTML + Tailwind CSS**.

> **Estado del proyecto:** Demo funcional full-stack lista para ejecución local. El sistema ya genera códigos QR por unidad en el navegador como base visual y conceptual para su evolución hacia etiquetado físico en maquinaria en campo.

---

## ✨ Funcionalidades principales

- **Arquitectura Multi-Tenant:** Aislamiento de datos por empresa mediante autenticación por headers (`x-company-id` y `x-api-key`).
- **Gestión de Empresas y Sesión:** Alta de nuevas organizaciones (`POST /companies/`), conexión, validación de credenciales, reinicio automático de métricas ante errores de autenticación y cierre de sesión desde el panel.
- **CRUD Completo de Unidades:** Registro (`POST /vehicles/`), listado con filtros (`GET /vehicles/`), consulta individual (`GET /vehicles/{vehicle_id}`), actualización (`PUT /vehicles/{vehicle_id}`) y eliminación (`DELETE /vehicles/{vehicle_id}`).
- **Cálculo Dinámico de Mantenimiento:** Clasificación automática del estado de cada unidad según su kilometraje actual y próximo servicio (`AL DÍA`, `PRÓXIMO` dentro de un margen de 2.000 km, y `VENCIDO`), con métricas agregadas en `GET /vehicles/summary`.
- **Búsqueda Flexible:** Filtrado por nombre y tipo de vehículo insensible a mayúsculas y tildes, combinado con filtro por estado.
- **Generación de QR en el Cliente:** Renderizado dinámico de códigos QR por unidad en cada tarjeta mediante `qrcode.js`.

---

## 🛠️ Stack Tecnológico

- **Backend:** Python 3.13, FastAPI, Uvicorn, SQLAlchemy, Pydantic
- **Base de datos:** SQLite (configurable vía SQLAlchemy)
- **Frontend:** HTML5, Tailwind CSS (CDN), JavaScript Vanilla, `qrcode.js`

---

## 🚀 Cómo ejecutar el proyecto en local

### 1. Clonar el repositorio e instalar dependencias

```bash
git clone [https://github.com/TU_USUARIO/TU_REPO.git](https://github.com/TU_USUARIO/TU_REPO.git)
cd TU_REPO

python -m venv .venv
# En Windows:
.venv\Scripts\activate
# En Linux / macOS:
source .venv/bin/activate

pip install -r requirements.txt