# 📘 Documentación Técnica — CleanData.AI (`cleandata-ai-platform`)

**Autor:** Roberto Alejandro Chagra Martínez  
**Versión:** 1.0.0  
**Stack:** FastAPI · Pandas · NumPy · Seaborn/Matplotlib · Plotly · React 19 · Vite 8  

---

## 1. Arquitectura del Sistema

El sistema opera bajo una arquitectura cliente-servidor sin estado (*stateless*) en memoria (`io.BytesIO`), procesando lotes CSV al vuelo sin almacenar archivos sensibles de los usuarios en disco:

```mermaid
flowchart LR
    subgraph Frontend["Frontend SPA (frontend/src/App.jsx)"]
        Dropzone["Drag & Drop CSV Input"]
        TierSwitch["Selector de Plan (Free / Pro)"]
        PreviewTable["Tabla Preview (100 filas)"]
        ChartRenderer["Visor Híbrido (IMG Base64 / React-Plotly)"]
        Dropzone --> TierSwitch
    end

    subgraph Backend["Backend API (backend/api/main.py :8000)"]
        UploadEP["POST /api/upload?tier={free|pro}"]
        QuotaGuard["Validador de Cuota (5MB / 10,000 filas)"]
        UploadEP --> QuotaGuard
    end

    subgraph Services["Servicios Analíticos (backend/services/)"]
        BasicClean["data_cleaner.basic_clean()"]
        AdvClean["data_cleaner.advanced_clean()"]
        StaticViz["visualizer.generate_static_charts()"]
        InterViz["visualizer.generate_interactive_charts()"]
    end

    TierSwitch -->|"Multipart FormData (Axios)"| UploadEP
    QuotaGuard --> BasicClean
    BasicClean -->|"Si tier == pro"| AdvClean
    BasicClean -->|"Si tier == free"| StaticViz
    AdvClean --> InterViz
    StaticViz -->|"JSON (stats, preview, charts)"| PreviewTable
    InterViz -->|"JSON (stats, preview, charts)"| ChartRenderer
```

---

## 2. Motor de Limpieza de Datos ([`backend/services/data_cleaner.py`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/cleandata-ai-platform/backend/services/data_cleaner.py))

### 2.1 Pipeline Básico (`basic_clean(df)`) — Disponible en Free y Pro
1. **Sanitización de Cadenas**: Identifica todas las columnas tipo `object` y elimina espacios en blanco iniciales/finales (`str(x).strip()`) preservando valores nulos.
2. **Imputación Estadística de Valores Faltantes (`NaN`)**:
   - **Variables Numéricas (`np.number`)**: Imputación robusta mediante la **mediana** ($\tilde{x}$) de la columna para evitar sesgos por valores extremos.
   - **Variables Categóricas**: Imputación mediante la **moda** (`df[col].mode()[0]`), o la etiqueta `"Unknown"` si la columna carece de moda válida.
3. **Deduplicación Exacta**: Ejecuta `cleaned.drop_duplicates(inplace=True)` eliminando registros repetidos.

### 2.2 Pipeline Avanzado (`advanced_clean(df)`) — Exclusivo Pro Tier
1. **Tratamiento de Outliers por Rango Intercuartílico (IQR Capping / Winsorización)**:
   Para cada columna numérica se calculan los cuartiles $Q_1$ ($25\%$) y $Q_3$ ($75\%$):
   $$\text{IQR} = Q_3 - Q_1$$
   $$L_{\text{inf}} = Q_1 - 1.5 \times \text{IQR}, \quad L_{\text{sup}} = Q_3 + 1.5 \times \text{IQR}$$
   Los valores fuera del intervalo $[L_{\text{inf}}, L_{\text{sup}}]$ se acotan a los límites mediante `np.where`, conservando el tamaño muestral sin distorsionar la varianza.
2. **Codificación Categórica Binaria (*Label Encoding*)**:
   Detecta variables categóricas con cardinalidad exacta de 2 (`nunique() == 2`) y las transforma automáticamente a códigos numéricos (`0` y `1`) mediante `.astype('category').cat.codes`.

---

## 3. Motor de Visualización ([`backend/services/visualizer.py`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/cleandata-ai-platform/backend/services/visualizer.py))

- **Gráficas Estáticas (`generate_static_charts(df)`)**:
  Utiliza `matplotlib` con backend no interactivo `'Agg'` y `seaborn`. Renderiza hasta 3 gráficos clave en un buffer `io.BytesIO` con fondo transparente y los codifica en `data:image/png;base64,...`:
  1. **Mapa de Calor de Correlación (`sns.heatmap`)**: Matriz de correlación de Pearson de hasta las primeras 10 variables numéricas (`cmap='coolwarm'`).
  2. **Histograma con Densidad KDE (`sns.histplot`)**: Distribución de la variable numérica principal.
  3. **Gráfico de Barras de Frecuencia**: Top 10 categorías de la primera columna categórica.
- **Gráficas Interactivas (`generate_interactive_charts(df)`)**:
  Utiliza `plotly.express` con plantilla oscura (`template="plotly_dark"`) y serializa la especificación completa de la figura mediante `json.loads(fig.to_json())` para generar:
  1. Histograma interactivo con zoom y *tooltips*.
  2. Diagrama de dispersión bivariado (*Scatter Plot*) entre las dos primeras variables numéricas.
  3. Gráfico de barras interactivo de las 15 categorías más frecuentes.

---

## 4. API FastAPI ([`backend/api/main.py`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/cleandata-ai-platform/backend/api/main.py)) y Cliente React ([`frontend/src/App.jsx`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/cleandata-ai-platform/frontend/src/App.jsx))

- **Endpoint `POST /api/upload`**:
  - Recibe `file: UploadFile` y el query param `tier: str = "free"`.
  - Verifica límites del plan gratuito (`FREE_TIER_MAX_SIZE_MB = 5`, `FREE_TIER_MAX_ROWS = 10000`), arrojando `HTTPException(400)` en caso de exceso.
  - Retorna el objeto JSON `{ status, stats, preview, charts, tier }`.
- **Interfaz React ([`frontend/src/App.jsx`](file:///g:/Mi%20unidad/Drive.alumno.udg.mx/Proyectos/cleandata-ai-platform/frontend/src/App.jsx))**:
  - Implementa zona de arrastre (*Drag & Drop*) con validación de extensión `.csv`.
  - Renderiza tarjetas de métricas (`Original Rows`, `Cleaned Rows`, `Missing Values`), tabla paginada de vista previa y conmuta dinámicamente entre etiquetas `<img>` (para Base64) y el componente `<Plot />` de `react-plotly.js`.
