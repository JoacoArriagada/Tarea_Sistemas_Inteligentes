# Sistema Inteligente de Comparación de PDFs v2.0

## Guía de Uso

Este programa analiza dos archivos PDF, los compara usando embeddings locales y análisis semántico con IA (opcional), y genera un diagrama de Venn que muestra su grado de similitud junto con conclusiones lógicas.

---

## Requisitos del Sistema

- Python 3.10 o superior (recomendado: Python 3.12)
- Sistema operativo: Linux, macOS o Windows
- Espacio en disco: ~2 GB para dependencias y modelos

---

## Estructura del Proyecto

```
Programa_Agente/
├── .env                    # Configuración de variables de entorno
├── .env.example            # Template seguro de configuración
├── requirements.txt        # Dependencias de Python
├── src/
│   ├── __init__.py
│   ├── main.py             # Punto de entrada principal
│   ├── pdf_comparator.py   # Lógica de comparación
│   ├── gemini_analyzer.py  # Análisis semántico con Gemini API
│   ├── security_validator.py # Validaciones de seguridad
│   └── verify_dependencies.py # Verificación de dependencias
├── tests/
│   ├── test_integration.py # Tests de integración
│   └── test_e2e.py         # Tests end-to-end
├── PDFs/                   # Carpeta de entrada para los PDFs
├── PDFs_Salida/            # Carpeta de salida para resultados
└── .venv/                  # Entorno virtual de Python
```

---

## Instalación

### Paso 1: Activar o Crear el Entorno Virtual

**Linux/macOS:**
```bash
cd /ruta/al/Programa_Agente
source .venv/bin/activate
```

**Windows:**
```bash
cd \ruta\al\Programa_Agente
.venv\Scripts\activate
```

### Paso 2: Instalar Dependencias

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### Paso 3: Instalar MarkItDown desde Código Local

```bash
cd markitdown
pip install -e 'packages/markitdown[pdf]'
cd ..
```

### Paso 4: Verificar Instalación

```bash
python src/verify_dependencies.py
```

---

## Configuración

### Archivo .env

El archivo `.env` contiene las variables de configuración del sistema.

**Contenido:**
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
GEMINI_API_KEY=tu_api_key_aqui
GEMINI_MODEL=gemini-2.0-flash
GEMINI_ENABLED=false
```

### Configuración de Gemini API (Opcional)

Para habilitar análisis semántico con IA:

1. Obtén una API Key de [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Edita `.env` y agrega:
```env
GEMINI_API_KEY=tu_api_key_aqui
GEMINI_MODEL=gemini-2.0-flash
GEMINI_ENABLED=true
```

**Nota:** El sistema funciona completamente offline sin Gemini API. Cuando `GEMINI_ENABLED=false`, el sistema genera conclusiones basadas en reglas estadísticas.

---

## Uso del Programa

### Paso 1: Preparar los Archivos PDF

Copia exactamente **2 archivos PDF** en la carpeta `PDFs/`:

```bash
cp /ruta/a/documento1.pdf PDFs/
cp /ruta/a/documento2.pdf PDFs/
```

### Paso 2: Ejecutar el Programa

```bash
python src/main.py
```

### Paso 3: Revisar los Resultados

El programa generará los siguientes archivos en `PDFs_Salida/`:

| Archivo | Descripción |
|---------|-------------|
| `documento1.md` | Contenido Markdown del primer PDF |
| `documento2.md` | Contenido Markdown del segundo PDF |
| `venn_diagram.png` | Diagrama de Venn visual (300 DPI) |
| `reporte.json` | Reporte completo con análisis semántico |

---

## Salida del Programa

### Consola

Ejemplo de salida:

```
=== Sistema Inteligente de Comparacion de PDFs ===

Descubriendo PDFs en carpeta de entrada...
  PDF A: PDFs/doc1.pdf
  PDF B: PDFs/doc2.pdf

Convirtiendo PDFs a Markdown...
  Markdown A: PDFs_Salida/doc1.md
  Markdown B: PDFs_Salida/doc2.md

Comparando documentos...
  Similitud: 75.50%
  Indice Jaccard: 0.6700

Generando analisis semantico...
  Modo offline: Analisis con reglas estadisticas
  Conclusion: Los documentos tienen alta similitud. Comparten la mayoria de su contenido...
  Evaluacion: Alta

Generando diagrama de Venn...
  Imagen: PDFs_Salida/venn_diagram.png

Generando reporte JSON...
  Reporte: PDFs_Salida/reporte.json

=== Proceso Completado Exitosamente ===
```

### Reporte JSON

```json
{
    "timestamp": "2026-04-30T10:30:00Z",
    "pdf_a_path": "PDFs/doc1.pdf",
    "pdf_b_path": "PDFs/doc2.pdf",
    "similarity_percentage": 75.50,
    "similarity_score": 0.7550,
    "jaccard_index": 0.6700,
    "unique_to_a_count": 45,
    "unique_to_b_count": 30,
    "common_count": 150,
    "venn_diagram_path": "PDFs_Salida/venn_diagram.png",
    "gemini_analysis": {
        "conclusion": "Los documentos tienen alta similitud...",
        "similarity_assessment": "Alta",
        "key_differences": ["Diferencia 1", "Diferencia 2"],
        "key_similarities": ["Similitud 1", "Similitud 2"],
        "recommendations": ["Recomendación 1"],
        "confidence_score": 0.85,
        "reasoning": "Análisis basado en métricas..."
    }
}
```

---

## Tests

### Ejecutar Tests de Integración

```bash
python tests/test_integration.py
```

### Ejecutar Tests End-to-End

```bash
python tests/test_e2e.py
```

---

## Manejo de Errores

### Error: No hay exactamente 2 PDFs

```
Error: Valor invalido - Se requieren exactamente 2 PDFs, encontrados: 0
```

**Solución:** Coloca exactamente 2 archivos PDF en `PDFs/`.

### Error: API Key inválida

```
Advertencia: Analisis Gemini fallido - API Key formato invalido
```

**Solución:** Verifica que `GEMINI_API_KEY` en `.env` tenga el formato correcto.

---

## Seguridad

El sistema incluye validaciones de seguridad:

- Validación de path traversal
- Sanitización de nombres de archivo
- Verificación de permisos de `.env`
- Validación de tipo MIME de PDFs

---

## Licencia

Este proyecto utiliza Microsoft MarkItDown bajo licencia MIT.

---

**Versión:** 2.0  
**Última actualización:** 30 de Abril, 2026
