# 📘 Guía de Funcionamiento - Programa_Agente v2.0

## Sistema Inteligente de Comparación de PDFs con Análisis Semántico

**Versión:** 2.0  
**Fecha:** 30 de Abril, 2026  
**Estado:** ✅ Operativo y Validado

---

## 📋 RESUMEN EJECUTIVO

Programa_Agente es un sistema inteligente que compara dos documentos PDF utilizando:
1. **Embeddings locales** (sentence-transformers) para similitud vectorial
2. **Análisis semántico con IA** (Gemini API - opcional) para conclusiones en lenguaje natural
3. **Diagramas de Venn** para visualización gráfica de similitud

El sistema funciona **100% offline** por defecto, con opción de habilitar Gemini API para análisis más sofisticado.

---

## 🏗️ ARQUITECTURA DEL SISTEMA

```
┌─────────────────────────────────────────────────────────────────┐
│                     ENTRADA: 2 PDFs                             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  1. VALIDACIÓN DE PDFs                                          │
│     - Verificar extensión .pdf                                  │
│     - Validar tipo MIME                                         │
│     - Controlar tamaño máximo                                   │
│     - Prevenir path traversal                                   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  2. CONVERSIÓN A MARKDOWN (MarkItDown)                          │
│     - Extraer texto de PDFs                                     │
│     - Guardar como .md en PDFs_Salida/                          │
│     - Limpiar y normalizar texto                                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  3. GENERACIÓN DE EMBEDDINGS (SentenceTransformers)             │
│     - Cargar modelo multilingüe                                 │
│     - Codificar textos a vectores                               │
│     - Calcular similitud por coseno                             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  4. EXTRACCIÓN DE CONJUNTOS                                     │
│     - Tokenizar palabras significativas                         │
│     - Filtrar stop words                                        │
│     - Calcular: únicos A, únicos B, comunes                     │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  5. ANÁLISIS SEMÁNTICO                                          │
│     ┌─────────────────┐         ┌─────────────────┐             │
│     │  MODO OFFLINE   │         │  MODO GEMINI    │             │
│     │  (por defecto)  │         │  (opcional)     │             │
│     ├─────────────────┤         ├─────────────────┤             │
│     │ Reglas basadas  │         │ LLM con prompt  │             │
│     │ en métricas     │         │ especializado   │             │
│     └─────────────────┘         └─────────────────┘             │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  6. GENERACIÓN DE DIAGRAMA DE VENN (matplotlib-venn)            │
│     - Crear visualización con 3 conjuntos                       │
│     - Mostrar porcentaje de similitud                           │
│     - Guardar como PNG (300 DPI)                                │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│  7. REPORTE JSON                                                │
│     - Incluir todas las métricas                                │
│     - Agregar análisis semántico                                │
│     - Guardar en PDFs_Salida/reporte.json                       │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 ESTRUCTURA DE ARCHIVOS

```
Programa_Agente/
├── .env                          # Configuración (API Keys, rutas)
├── .env.example                  # Template seguro
├── requirements.txt              # Dependencias Python
├── README.md                     # Documentación principal
├── src/
│   ├── main.py                   # Orquestador principal
│   ├── pdf_comparator.py         # Lógica de comparación
│   ├── gemini_analyzer.py        # Análisis con Gemini API
│   ├── security_validator.py     # Validaciones de seguridad
│   └── verify_dependencies.py    # Verificador de dependencias
├── tests/
│   ├── test_integration.py       # Tests de integración
│   └── test_e2e.py               # Tests end-to-end
├── PDFs/                         # ENTRADA: Colocar 2 PDFs aquí
└── PDFs_Salida/                  # SALIDA: Resultados generados
    ├── documento1.md             # Markdown del primer PDF
    ├── documento2.md             # Markdown del segundo PDF
    ├── venn_diagram.png          # Diagrama de Venn
    └── reporte.json              # Reporte completo
```

---

## ⚙️ CONFIGURACIÓN

### Archivo .env

```env
# Configuración de Embeddings (modo offline)
EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2

# Rutas de archivos
PDF_INPUT_PATH=./PDFs
PDF_OUTPUT_PATH=./PDFs_Salida

# Límites y timeouts
MAX_FILE_SIZE_MB=50
REQUEST_TIMEOUT_SECONDS=30
MAX_RETRIES=3

# Configuración de Gemini API (OPCIONAL)
GEMINI_API_KEY=AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
GEMINI_MODEL=gemini-2.0-flash
GEMINI_ENABLED=true
```

### Variables de Configuración

| Variable | Valor por Defecto | Descripción |
|----------|------------------|-------------|
| `EMBEDDING_MODEL` | sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 | Modelo para embeddings |
| `PDF_INPUT_PATH` | ./PDFs | Carpeta de entrada |
| `PDF_OUTPUT_PATH` | ./PDFs_Salida | Carpeta de salida |
| `MAX_FILE_SIZE_MB` | 50 | Tamaño máximo de PDF |
| `GEMINI_API_KEY` | (vacío) | API Key de Gemini |
| `GEMINI_ENABLED` | false | Habilitar Gemini API |

---

## 🚀 USO DEL PROGRAMA

### Paso 1: Preparar el Entorno

```bash
# Activar entorno virtual
cd /ruta/al/Programa_Agente
source .venv/bin/activate

# Verificar dependencias
python src/verify_dependencies.py
```

### Paso 2: Colocar los PDFs

```bash
# Copiar exactamente 2 PDFs en la carpeta PDFs/
cp /ruta/a/documento1.pdf PDFs/
cp /ruta/a/documento2.pdf PDFs/
```

### Paso 3: Ejecutar el Programa

```bash
python src/main.py
```

### Paso 4: Revisar Resultados

```bash
# Ver archivos generados
ls -lh PDFs_Salida/

# Ver reporte JSON
cat PDFs_Salida/reporte.json

# Abrir diagrama de Venn
xdg-open PDFs_Salida/venn_diagram.png  # Linux
open PDFs_Salida/venn_diagram.png      # macOS
```

---

## 📊 SALIDAS GENERADAS

### 1. Archivos Markdown

| Archivo | Descripción |
|---------|-------------|
| `documento1.md` | Contenido extraído del primer PDF |
| `documento2.md` | Contenido extraído del segundo PDF |

### 2. Diagrama de Venn (venn_diagram.png)

Visualización gráfica que muestra:
- **Círculo izquierdo:** Elementos únicos del PDF A
- **Círculo derecho:** Elementos únicos del PDF B
- **Intersección:** Elementos comunes a ambos documentos
- **Título:** Porcentaje de similitud

### 3. Reporte JSON (reporte.json)

```json
{
    "timestamp": "2026-04-30T19:43:07.611031Z",
    "pdf_a_path": "PDFs/EBSCO-FullText-04_30_2026.pdf",
    "pdf_b_path": "PDFs/EBSCO-Metadata-04_30_2026.pdf",
    "similarity_percentage": 47.85,
    "similarity_score": 0.4785,
    "jaccard_index": 0.0535,
    "unique_to_a_count": 1008,
    "unique_to_b_count": 107,
    "common_count": 63,
    "total_elements_a": 1071,
    "total_elements_b": 170,
    "venn_diagram_path": "PDFs_Salida/venn_diagram.png",
    "gemini_analysis": {
        "conclusion": "Los documentos tienen similitud media...",
        "similarity_assessment": "Media",
        "key_differences": ["...", "..."],
        "key_similarities": ["...", "..."],
        "recommendations": ["...", "..."],
        "confidence_score": 0.58,
        "reasoning": "..."
    }
}
```

---

## 🧠 MODOS DE ANÁLISIS

### Modo Offline (Por Defecto)

**Características:**
- No requiere conexión a internet
- No tiene costos
- Funciona inmediatamente

**Análisis generado:**
- Basado en reglas estadísticas
- Usa umbrales de similitud:
  - **Alta:** ≥ 70%
  - **Media:** 40-70%
  - **Baja:** < 40%

**Ejemplo de conclusión:**
```
"Los documentos tienen similitud media. Comparten temas 
principales pero con diferencias significativas en el contenido."
```

### Modo Gemini API (Opcional)

**Requisitos:**
- API Key válida de Google AI Studio
- Conexión a internet
- `GEMINI_ENABLED=true` en .env

**Análisis generado:**
- Comprensión semántica profunda
- Identificación de temas principales
- Diferencias y similitudes conceptuales
- Recomendaciones accionables

**Prompt interno utilizado:**
```markdown
# SYSTEM PROMPT - Analista de Documentos Comparativos

## ROL
Eres un analista experto en comparación de documentos.

## TAREA
1. Analiza semánticamente ambos documentos
2. Identifica temas principales de cada documento
3. Compara el contenido sustantivo
4. Genera una conclusión lógica
5. Proporciona recomendaciones accionables

## FORMATO DE SALIDA (JSON ESTRICTO)
{
    "conclusion": "...",
    "similarity_assessment": "Alta|Media|Baja",
    "key_differences": [...],
    "key_similarities": [...],
    "recommendations": [...],
    "confidence_score": 0.0-1.0,
    "reasoning": "..."
}
```

---

## 🔒 SEGURIDAD

El sistema incluye las siguientes validaciones de seguridad:

### 1. Validación de Path Traversal
```python
# Previene acceso a archivos fuera del directorio permitido
validate_path(file_path, allowed_base)
```

### 2. Sanitización de Nombres de Archivo
```python
# Elimina caracteres peligrosos y normaliza unicode
sanitize_filename(filename)
```

### 3. Validación de API Key
```python
# Verifica formato y presencia de API Key
validate_api_key(api_key)
```

### 4. Verificación de Permisos .env
```python
# Asegura que .env no sea legible por otros usuarios
check_env_permissions(env_path)
```

### 5. Validación de Tipo MIME
```python
# Verifica que el archivo sea realmente un PDF
mime = magic.from_file(file_path, mime=True)
```

---

## 🧪 PRUEBAS Y VALIDACIÓN

### Ejecutar Tests de Integración

```bash
python tests/test_integration.py
```

**Tests incluidos:**
- `sanitize_filename` (básico, path traversal, unicode)
- `is_within_directory` (válido, inválido)
- `validate_api_key` (válido, vacío)
- `GeminiAnalyzer` (inicialización, carga de API Key)
- `build_analysis_prompt`
- `parse_response`
- `generate_fallback_analysis`

### Ejecutar Tests End-to-End

```bash
python tests/test_e2e.py
```

**Verifica:**
- Ejecución completa del programa
- Generación de todos los archivos de salida
- Validez del JSON generado
- Presencia de campos requeridos

---

## 📈 MÉTRICAS DE SIMILITUD

### 1. Similitud por Coseno

**Fórmula:**
```
similarity = cos(θ) = (A · B) / (||A|| × ||B||)
```

**Rango:** 0 a 1 (0% a 100%)

**Interpretación:**
- **1.0 (100%):** Vectores idénticos
- **0.5 (50%):** Similitud media
- **0.0 (0%):** Sin similitud

### 2. Índice de Jaccard

**Fórmula:**
```
J(A,B) = |A ∩ B| / |A ∪ B|
```

**Rango:** 0 a 1

**Interpretación:**
- **1.0:** Conjuntos idénticos
- **0.0:** Conjuntos disjuntos

### 3. Conteo de Conjuntos

| Métrica | Descripción |
|---------|-------------|
| `unique_to_a_count` | Palabras solo en PDF A |
| `unique_to_b_count` | Palabras solo en PDF B |
| `common_count` | Palabras en ambos PDFs |

---

## 🔧 SOLUCIÓN DE PROBLEMAS

### Error: "Se requieren exactamente 2 PDFs"

**Causa:** Hay 0, 1 o más de 2 PDFs en la carpeta.

**Solución:**
```bash
ls PDFs/
# Dejar exactamente 2 archivos .pdf
```

### Error: "API Key formato invalido"

**Causa:** La API Key de Gemini no tiene el formato correcto.

**Solución:**
1. Verificar que la key comienza con `AIzaSy`
2. Asegurar que no hay espacios en blanco
3. Confirmar `GEMINI_ENABLED=true`

### Error: "Archivo muy grande"

**Causa:** El PDF excede `MAX_FILE_SIZE_MB`.

**Solución:**
- Reducir tamaño del PDF, o
- Aumentar `MAX_FILE_SIZE_MB` en .env

### Advertencia: "Modo offline"

**Causa:** Gemini API no está habilitada o no hay conexión.

**Solución:**
- Verificar `GEMINI_ENABLED=true` en .env
- Confirmar que `GEMINI_API_KEY` es válida
- Verificar conexión a internet

---

## 📚 DEPENDENCIAS

| Paquete | Versión | Propósito |
|---------|---------|-----------|
| markitdown[pdf] | 0.1.6 | Conversión PDF→Markdown |
| sentence-transformers | 5.4.1 | Embeddings locales |
| scikit-learn | ≥1.5.0 | Similitud por coseno |
| matplotlib-venn | 1.1.2 | Diagrama de Venn |
| matplotlib | ≥3.8.0 | Renderizado gráfico |
| numpy | ≥1.24.0 | Operaciones numéricas |
| python-dotenv | 1.2.2 | Carga de .env |
| python-magic | 0.4.27 | Validación MIME |
| google-generativeai | 0.8.4 | Gemini API (opcional) |

---

## 🎯 CASOS DE USO

### 1. Comparar Versiones de un Documento

```bash
# Copiar versiones
cp contrato_v1.pdf PDFs/
cp contrato_v2.pdf PDFs/

# Ejecutar
python src/main.py

# Revisar diferencias en reporte.json
```

### 2. Detectar Similitud entre Papers Académicos

```bash
# Copiar papers
cp paper_autor_a.pdf PDFs/
cp paper_autor_b.pdf PDFs/

# Ejecutar con Gemini habilitado para análisis profundo
python src/main.py
```

### 3. Verificar Originalidad de un Documento

```bash
# Comparar con documento de referencia
cp documento_sospechoso.pdf PDFs/
cp referencia_original.pdf PDFs/

# Ejecutar
python src/main.py

# Si similitud > 90%, posible plagio
```

---

## 📊 EJEMPLO DE RESULTADOS

### Entrada
- **PDF A:** EBSCO-FullText-04_30_2026.pdf (1.6 MB, 15 páginas)
- **PDF B:** EBSCO-Metadata-04_30_2026.pdf (8 KB, 2 páginas)

### Salida

```
=== Sistema Inteligente de Comparacion de PDFs ===

Descubriendo PDFs en carpeta de entrada...
  PDF A: PDFs/EBSCO-FullText-04_30_2026.pdf
  PDF B: PDFs/EBSCO-Metadata-04_30_2026.pdf

Convirtiendo PDFs a Markdown...
  Markdown A: PDFs_Salida/EBSCO-FullText-04_30_2026.md
  Markdown B: PDFs_Salida/EBSCO-Metadata-04_30_2026.md

Comparando documentos...
  Similitud: 47.85%
  Indice Jaccard: 0.0535

Generando analisis semantico...
  Modo offline: Analisis con reglas estadisticas
  Conclusion: Los documentos tienen similitud media...
  Evaluacion: Media

Generando diagrama de Venn...
  Imagen: PDFs_Salida/venn_diagram.png

Generando reporte JSON...
  Reporte: PDFs_Salida/reporte.json

=== Proceso Completado Exitosamente ===
```

### Interpretación del Diagrama de Venn

```
        ┌─────────────┐
        │   PDF A     │
        │  (1008)     │
        │      ┌──────┼──────┐
        │      │  63  │      │
        │      └──────┼──────┘
        │             │ PDF B│
        │             │ (107)│
        └─────────────┘
```

- **1008 elementos únicos** en el documento completo (FullText)
- **107 elementos únicos** en el metadata
- **63 elementos comunes** entre ambos
- **47.85% similitud** indica que comparten temática pero con contenido diferente

---

## ✅ CRITERIOS DE VALIDACIÓN DEL DIAGRAMA DE VENN

El diagrama de Venn generado es **CORRECTO** si cumple:

1. **Consistencia numérica:**
   - La suma de los tres conjuntos = total de elementos
   - `unique_a + unique_b + common = total_union`

2. **Consistencia visual:**
   - El tamaño de las intersecciones refleja proporcionalmente los valores
   - Las etiquetas son legibles
   - El título muestra el porcentaje de similitud

3. **Consistencia con el reporte:**
   - Los valores en el diagrama coinciden con `reporte.json`
   - El porcentaje de similitud es el mismo

4. **Calidad de imagen:**
   - Resolución ≥ 300 DPI
   - Formato PNG válido
   - Sin bordes cortados

---

## 📞 SOPORTE

### Verificar Estado del Sistema

```bash
# Verificar dependencias
python src/verify_dependencies.py

# Ejecutar tests
python tests/test_integration.py
python tests/test_e2e.py
```

### Logs y Debugging

El programa muestra:
- Mensajes de progreso en consola
- Advertencias de modo offline
- Errores descriptivos

Para más detalles, revisar:
- `PDFs_Salida/reporte.json` - Métricas completas
- `PDFs_Salida/*.md` - Contenido extraído

---

**Documentación generada:** 30 de Abril, 2026  
**Versión del sistema:** 2.0  
**Estado:** ✅ Operativo y Validado
