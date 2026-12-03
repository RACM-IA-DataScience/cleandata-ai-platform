<p align="center">
  <img src="assets/banner.png" alt="RACM — CleanData.AI: SaaS de Limpieza y Analítica" width="100%" />
</p>

# 🧹 CleanData.AI — Plataforma SaaS de Limpieza y Visualización de Datos (`cleandata-ai-platform`)

**Autor:** Roberto Alejandro Chagra Martínez  
**Tecnologías:** FastAPI, Uvicorn, Pandas, NumPy, Scikit-Learn, Matplotlib, Seaborn, Plotly, React 19, Vite 8  
**Licencia:** MIT License (2026)

---

## 📋 Descripción General

**CleanData.AI (`cleandata-ai-platform`)** es una plataforma SaaS Full-Stack diseñada para automatizar el preprocesamiento, estandarización estadística y visualización exploratoria de archivos CSV. Combina un motor analítico de alto rendimiento en **Python (FastAPI + Pandas)** con una interfaz moderna tipo *Glassmorphism* en **React 19 + Vite 8**, operando bajo un esquema de niveles de servicio (**Free Tier** vs. **Pro Tier**).

---

## ✨ Funcionalidades por Nivel de Servicio (*Tiers*)

| Característica | Free Tier (`tier="free"`) | Pro Tier (`tier="pro"`) |
| :--- | :--- | :--- |
| **Tamaño Máximo de Archivo** | Hasta `5 MB` | Hasta `250 MB` |
| **Límite de Registros** | Hasta `10,000 filas` | Sin límite de filas |
| **Limpieza Básica (`basic_clean`)** | Recorte de espacios (`strip`), imputación de nulos (mediana en numéricos, moda en categóricos) y eliminación de duplicados | Incluida |
| **Limpieza Avanzada (`advanced_clean`)** | — | Detección y acotamiento (*capping*) de valores atípicos mediante rango intercuartílico ($IQR = Q_3 - Q_1$) y *Label Encoding* binario |
| **Visualización Automática** | Gráficas estáticas en PNG (`base64`) generadas con Matplotlib/Seaborn (Mapa de calor de correlación, histograma KDE y barras) | Gráficas interactivas dinámicas renderizadas con **Plotly.js** (`react-plotly.js`) |
| **Vista Previa y Exportación** | Vista previa de 100 filas con marca de agua | Vista limpia y habilitación de exportación completa |

---

## 🗂️ Estructura del Proyecto

```text
cleandata-ai-platform/
├── backend/                        # 🐍 API REST y Motor de Datos (Python / FastAPI)
│   ├── api/
│   │   └── main.py                 # Servidor FastAPI, validación de cuotas y endpoint /api/upload
│   ├── services/
│   │   ├── data_cleaner.py         # Pipelines basic_clean() y advanced_clean() con Pandas/NumPy
│   │   └── visualizer.py           # Generador de gráficas estáticas (Base64) e interactivas (Plotly JSON)
│   ├── requirements.txt            # Dependencias del backend Python
│   └── generate_test_csv.py        # Generador de datasets sintéticos con ruido y valores nulos
│
├── frontend/                       # 🎨 Interfaz de Usuario (React 19 + Vite 8)
│   ├── src/
│   │   ├── App.jsx                 # Drag & Drop CSV, selector Free/Pro, tabla preview y visor Plotly
│   │   ├── App.css                 # Estilos Glassmorphism y animaciones
│   │   └── main.jsx                # Punto de entrada React
│   ├── package.json
│   └── vite.config.js
│
├── DOCUMENTACION_TECNICA.md        # Arquitectura detallada, algoritmos de limpieza y API
├── requirements.txt                # Requerimientos unificados del proyecto
├── .gitignore                      # Exclusiones de control de versiones
└── LICENSE                         # Licencia MIT
```

---

## 🚀 Instalación y Ejecución

### 1. Iniciar el Backend (`backend/`)
```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
uvicorn api.main:app --reload --port 8000
```
La API y su documentación interactiva Swagger UI estarán disponibles en `http://localhost:8000/docs`.

### 2. Iniciar el Frontend (`frontend/`)
En una segunda terminal:
```bash
cd frontend
npm install
npm run dev
```
La aplicación web estará disponible en `http://localhost:5173`.

---

## 📄 Documentación Técnica

Consulta [`DOCUMENTACION_TECNICA.md`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/cleandata-ai-platform/DOCUMENTACION_TECNICA.md) para conocer el detalle matemático de los pipelines de imputación, winsorización por IQR, serialización de imágenes en memoria y contratos JSON.
