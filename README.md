#  Warehouse Management System (ERP Middleware)

---

## 🇺🇸 English Description

This business solution acts as a **Middleware** between operational staff and the **Microsip ERP**. It optimizes inventory control, reduces licensing costs, and automates financial auditing.

### ** Project Goal**
To eliminate direct ERP access for non-administrative staff, shielding the database from manual errors and speeding up material exit logs through a high-velocity interface.

### ** Technologies & Architecture**
* **Language:** Python 3.12 (Tkinter for GUI).
* **Databases:** Firebird SQL (ERP) and SQLite (Local Security) integration.
* **Architecture:** Modular and scalable structure that separates business logic from the user interface.

### ** System Preview & Technical Highlights**

**1. Secure Authentication Gate**
> **Technical Insight:** Access management via local database featuring user roles to restrict critical functions.
> ![Login](screenshots/login.png)

**2. Multifunctional Main Menu**
> **Technical Insight:** Central dashboard connecting registration modules, catalog editing, and advanced filtering tools.
> ![Menu](screenshots/menu.png)

**3. Predictive Search & Exit Interface**
> **Technical Insight:** Real-time search engine implementation (Google-like) to locate materials and projects instantly.
> ![Search](screenshots/busqueda.png)
> ![Exit](screenshots/salida_almacen.png)

**4. Automated PDF Financial Reporting**
> **Technical Insight:** Automatic generation of audit reports that detect stock inconsistencies and calculate monetary values using ReportLab.
> ![PDF Report](screenshots/pdf.png)

---
###  System Demo / Demostración en Video
Experience the full workflow of the system in the following video:
[▶️ Ver demostración del sistema](https://drive.google.com/file/d/1h0h3R6zgxq5jWDD43cQ5IveJqgqVTDPn/view?usp=sharing)
---

## 🇪🇸 Descripción en Español

Este proyecto es una solución empresarial que actúa como un puente (**Middleware**) entre el personal operativo y el **ERP Microsip**. Optimiza el control de inventarios, reduce costos de licenciamiento y automatiza la auditoría financiera.

### ** Objetivo**
Eliminar el uso directo del ERP por personal no administrativo, blindando la base de datos de errores manuales y agilizando la captura de salidas de material mediante una interfaz de alta velocidad.

### ** Tecnologías y Arquitectura**
* **Lenguaje:** Python 3.12 (Tkinter para GUI).
* **Bases de Datos:** Integración con Firebird SQL (ERP) y SQLite (Seguridad Local).
* **Arquitectura:** Estructura modular y escalable que separa la lógica de negocio de la interfaz.

### ** Vista Previa y Aspectos Técnicos**

**1. Portal de Autenticación Segura**
> **Análisis:** Gestión de acceso mediante base de datos local para restringir funciones críticas según el perfil del usuario.

**2. Menú Principal Multifuncional**
> **Análisis:** Panel central que conecta todos los módulos de registro, edición de catálogos y herramientas de filtrado.

**3. Interfaz de Salida y Búsqueda Predictiva**
> **Análisis:** Implementación de un motor de búsqueda en tiempo real para localizar materiales y proyectos instantáneamente.

**4. Reportes Financieros PDF**
> **Análisis:** Generación automática de auditorías que detectan inconsistencias en el stock y calculan valores monetarios.

---

##  Instalación / Installation
1. Clone the repository / Clonar el repositorio.
2. Install dependencies / Instalar dependencias: `pip install reportlab fdb`.
3. Run / Ejecutar: `launcher.py` or `bootstrapper.py`.

---
**Developed by Ares**
