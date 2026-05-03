# 📋 PLANIFICACIÓN DE IMPLEMENTACIÓN
## Programa_Agente v2.0 - ICC608 Sistemas Inteligentes

**Fecha:** 30 de Abril, 2026  
**Versión:** 2.0  
**Estado:** Planificación para implementación segura

---

## 🎯 OBJETIVO DE LA PLANIFICACIÓN

Implementar las funcionalidades ausentes identificadas en la auditoría:
1. ✅ Integración con Gemini API gratuita
2. ✅ Prompt interno para análisis de Markdown
3. ✅ Generación de conclusiones lógicas
4. ✅ Corrección de vulnerabilidades de seguridad
5. ✅ Mantener funcionalidades existentes operativas

---

## 🏗️ ARQUITECTURA ACTUALIZADA

### Diagrama de Flujo del Sistema (v2.0)

```mermaid
flowchart TD
    A[PDFs/ Entrada] --> B[Validación de PDFs]
    B --> C[Conversión PDF → Markdown]
    C --> D[Guardado Markdown en PDFs_Salida/]
    D --> E{Modo de Análisis}
    
    E -->|Local| F[Embeddings sentence-transformers]
    E -->|Gemini| G[API Gemini con Prompt]
    
    F --> H[Similitud por Coseno]
    H --> I[Extracción de Conjuntos]
    I --> J[Diagrama de Venn]
    
    G --> K[Análisis Semántico]
    K --> L[Generación de Conclusión]
    L --> M[Recomendaciones]
    
    J --> N[Reporte JSON Consolidado]
    M --> N
    N --> O[PDFs_Salida/ Salida]
    
    style G fill:#4CAF50,color:#fff
    style K fill:#4CAF50,color:#fff
    style L fill:#4CAF50,color:#fff
    style M fill:#4CAF50,color:#fff
```

---

## 📐 DIAGRAMA DE COMPONENTES

```mermaid
classDiagram
    class Main {
        +main() int
        +discover_pdfs() List[str]
        +orchestrate_conversion() List[dict]
        +orchestrate_comparison() dict
        +orchestrate_visualization() str
        +orchestrate_analysis() dict
        +generate_report() str
    }
    
    class PDFComparator {
        +load_config() dict
        +validate_pdf() bool
        +convert_pdf_to_markdown() str
        +save_markdown() str
        +clean_text() str
        +generate_embeddings() ndarray
        +calculate_similarity() float
        +extract_sets() tuple
        +calculate_metrics() dict
        +generate_venn_diagram() Figure
        +save_venn_image() str
    }
    
    class GeminiAnalyzer {
        +load_api_key() str
        +validate_api_key() bool
        +build_analysis_prompt() str
        +analyze_markdown() dict
        +generate_conclusion() str
        +generate_recommendations() List[str]
        +parse_response() dict
    }
    
    class SecurityValidator {
        +validate_path_traversal() bool
        +validate_output_path() bool
        +check_file_permissions() bool
        +sanitize_filename() str
        +verify_model_integrity() bool
    }
    
    Main --> PDFComparator
    Main --> GeminiAnalyzer
    Main --> SecurityValidator
    PDFComparator --> SecurityValidator
    GeminiAnalyzer --> SecurityValidator
    
    style GeminiAnalyzer fill:#4CAF50,color:#fff
    style SecurityValidator fill:#FF9800,color:#fff
```

---

## 🔐 CONTRATO DE SEGURIDAD

### 1. Validación de Paths Reforzada

```python
def validate_path_secure(file_path: str, allowed_base: str) -> bool:
    """
    Valida que un path esté dentro del directorio permitido.
    
    Args:
        file_path: Ruta del archivo a validar
        allowed_base: Directorio base permitido
    
    Returns:
        bool: True si el path es seguro
    
    Raises:
        SecurityError: Si el path intenta salir del directorio permitido
    """
```

### 2. Validación de API Key

```python
def validate_gemini_api_key(api_key: str) -> bool:
    """
    Valida el formato de la API Key de Gemini.
    
    Args:
        api_key: Clave de API a validar
    
    Returns:
        bool: True si el formato es válido
    
    Formato esperado: AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXXX (39 caracteres)
    """
```

### 3. Sanitización de Inputs

```python
def sanitize_filename(filename: str) -> str:
    """
    Sanitiza un nombre de archivo para prevenir path traversal.
    
    Args:
        filename: Nombre original del archivo
    
    Returns:
        str: Nombre sanitizado seguro
    """
```

---

## 📝 CONTRATO DE API GEMINI

### Endpoint y Configuración

| Parámetro | Valor | Descripción |
|-----------|-------|-------------|
| **Endpoint** | `https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent` | API gratuita |
| **Modelo** | `gemini-2.0-flash` | Modelo gratuito recomendado |
| **API Key** | `GOOGLE_API_KEY` | Variable de entorno |
| **Timeout** | 30 segundos | Configurado en .env |
| **Max Retries** | 3 | Reintentos automáticos |

### Request Format

```json
{
    "contents": [{
        "parts": [{
            "text": "<PROMPT_DE_ANALISIS>"
        }]
    }],
    "generationConfig": {
        "temperature": 0.3,
        "topK": 40,
        "topP": 0.95,
        "maxOutputTokens": 2048,
        "responseMimeType": "application/json"
    }
}
```

### Response Format Esperado

```json
{
    "conclusion": "Texto de conclusión lógica del análisis",
    "similarity_assessment": "Alta|Media|Baja",
    "key_differences": ["Diferencia 1", "Diferencia 2"],
    "key_similarities": ["Similitud 1", "Similitud 2"],
    "recommendations": ["Recomendación 1", "Recomendación 2"],
    "confidence_score": 0.85,
    "reasoning": "Explicación del razonamiento aplicado"
}
```

---

## 📋 ESPECIFICACIÓN DE PROMPTS INTERNOS

### Prompt Principal de Análisis

```markdown
# SYSTEM PROMPT - Analista de Documentos Comparativos

## ROL
Eres un analista experto en comparación de documentos. Tu función es analizar 
dos documentos y generar una conclusión lógica sobre su similitud y diferencias.

## TAREA
1. Analiza semánticamente ambos documentos
2. Identifica temas principales de cada documento
3. Compara el contenido sustantivo (no solo palabras)
4. Genera una conclusión lógica basada en tu análisis
5. Proporciona recomendaciones accionables

## FORMATO DE SALIDA (JSON ESTRICTO)
{
    "conclusion": "string - Conclusión principal en 2-3 oraciones",
    "similarity_assessment": "string - Alta (>70%)|Media (40-70%)|Baja (<40%)",
    "key_differences": ["array de strings - Máximo 5 diferencias clave"],
    "key_similarities": ["array de strings - Máximo 5 similitudes clave"],
    "recommendations": ["array de strings - Máximo 3 recomendaciones"],
    "confidence_score": "float - 0.0 a 1.0",
    "reasoning": "string - Explicación del proceso de razonamiento"
}

## RESTRICCIONES
- Responde ÚNICAMENTE en JSON válido
- No incluyas texto fuera del JSON
- Usa el idioma español para todos los campos
- Sé objetivo y basado en evidencia del contenido
```

### Prompt de Fallback (Offline)

```markdown
# SYSTEM PROMPT - Análisis por Reglas (Modo Offline)

## ROL
Eres un sistema de análisis basado en reglas para comparación de documentos.

## ENTRADA
- similarity_percentage: float
- jaccard_index: float
- unique_to_a_count: int
- unique_to_b_count: int
- common_count: int

## REGLAS DE CONCLUSIÓN

SI similarity_percentage >= 70:
    conclusion = "Los documentos tienen alta similitud. Comparten la mayoría de su contenido."
    assessment = "Alta"
SINO SI similarity_percentage >= 40:
    conclusion = "Los documentos tienen similitud media. Comparten temas pero con diferencias significativas."
    assessment = "Media"
SINO:
    conclusion = "Los documentos tienen baja similitud. Son sustancialmente diferentes."
    assessment = "Baja"

## SALIDA
Generar JSON con la estructura definida en el prompt principal.
```

---

## 🔧 PLAN DE CORRECCIONES DE SEGURIDAD

### Vulnerabilidades a Corregir

| ID | Vulnerabilidad | Prioridad | Acción |
|----|---------------|-----------|--------|
| SEC-01 | Path traversal insuficiente | CRÍTICA | Implementar validación con `startswith()` |
| SEC-02 | Escritura sin validación de output | ALTA | Validar paths de salida |
| SEC-03 | Modelo sin verificación de integridad | ALTA | Agregar hash verification |
| SEC-04 | Versiones sin pinned | MEDIA | Pinnear versiones exactas |
| SEC-05 | Permisos .env no verificados | BAJA | Agregar validación de permisos |
| SEC-06 | datetime.utcnow() deprecated | BAJA | Usar `datetime.now(timezone.utc)` |

---

## 📦 ACTUALIZACIÓN DE DEPENDENCIAS

### requirements.txt Actualizado

```txt
# Dependencias principales
markitdown[pdf]==0.1.6
sentence-transformers==5.4.1
scikit-learn>=1.5.0,<2.0.0
matplotlib-venn==1.1.2
matplotlib>=3.8.0,<4.0.0
numpy>=1.24.0,<2.0.0
python-dotenv==1.2.2
python-magic==0.4.27

# Nueva dependencia para Gemini API
google-generativeai==0.8.4

# Utilidades de seguridad
hashlib-compat==1.0.0
```

### .env Actualizado

```env
# Configuración de Embeddings (modo offline)
EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2

# Configuración de Gemini API (modo online)
GOOGLE_API_KEY=tu_api_key_aqui
GEMINI_MODEL=gemini-2.0-flash
GEMINI_API_URL=https://generativelanguage.googleapis.com/v1beta/models

# Rutas de archivos
PDF_INPUT_PATH=./PDFs
PDF_OUTPUT_PATH=./PDFs_Salida

# Límites y timeouts
MAX_FILE_SIZE_MB=50
REQUEST_TIMEOUT_SECONDS=30
MAX_RETRIES=3

# Configuración de seguridad
ALLOWED_DIRECTORIES=./PDFs,./PDFs_Salida
ENV_FILE_PERMISSIONS=600
```

---

## 📊 DIAGRAMA DE SECUENCIA

```mermaid
sequenceDiagram
    participant U as Usuario
    participant M as main.py
    participant PC as PDFComparator
    participant GA as GeminiAnalyzer
    participant SV as SecurityValidator
    participant G as Gemini API
    
    U->>M: Ejecutar python src/main.py
    M->>PC: discover_pdfs()
    PC->>SV: validate_path_secure()
    SV-->>PC: Paths válidos
    PC-->>M: [pdf_a, pdf_b]
    
    M->>PC: orchestrate_conversion()
    PC->>PC: convert_pdf_to_markdown()
    PC-->>M: [markdown_a, markdown_b]
    
    M->>PC: orchestrate_comparison()
    PC->>PC: generate_embeddings()
    PC->>PC: calculate_similarity()
    PC-->>M: metrics
    
    M->>GA: orchestrate_analysis()
    GA->>SV: validate_api_key()
    SV-->>GA: API Key válida
    GA->>GA: build_analysis_prompt()
    GA->>G: POST /generateContent
    G-->>GA: Response JSON
    GA->>GA: parse_response()
    GA-->>M: analysis_result
    
    M->>PC: orchestrate_visualization()
    PC-->>M: venn_image_path
    
    M->>M: generate_report()
    M-->>U: Resultados en PDFs_Salida/
```

---

## 📁 ESTRUCTURA DE ARCHIVOS RESULTANTE

```
Programa_Agente/
├── .env                          # Actualizado con GOOGLE_API_KEY
├── .env.example                  # Nuevo: Template seguro
├── requirements.txt              # Actualizado con google-generativeai
├── README.md                     # Actualizado con nueva funcionalidad
├── Planificación.md              # Documento original
├── Implementacion02.md           # Este documento
├── tasks_atomicas.json           # Tareas atómicas JSON
├── markitdown/                   # Submódulo existente
├── PDFs/                         # Entrada de PDFs
├── PDFs_Salida/                  # Salida de resultados
└── src/
    ├── __init__.py
    ├── main.py                   # Actualizado con orquestación de análisis
    ├── pdf_comparator.py         # Actualizado con seguridad reforzada
    ├── gemini_analyzer.py        # NUEVO: Módulo de análisis con Gemini
    ├── security_validator.py     # NUEVO: Módulo de validación de seguridad
    └── verify_dependencies.py    # NUEVO: Verificación de dependencias
```

---

## ✅ CRITERIOS DE ACEPTACIÓN

### Funcionales

- [ ] El sistema se conecta exitosamente a Gemini API
- [ ] El prompt interno genera análisis semántico válido
- [ ] Se produce una conclusión lógica en lenguaje natural
- [ ] El diagrama de Venn se genera correctamente
- [ ] El reporte JSON incluye conclusiones y recomendaciones
- [ ] La API Key se carga desde .env de forma segura
- [ ] El modo offline funciona como fallback

### Seguridad

- [ ] Validación de path traversal reforzada
- [ ] Paths de salida validados antes de escritura
- [ ] API Key validada antes de uso
- [ ] Permisos de .env verificados
- [ ] No hay credenciales hardcodeadas
- [ ] Logs no exponen información sensible

### Calidad

- [ ] Código sin comentarios (autoexplicativo)
- [ ] Código sin emojis
- [ ] Manejo de errores robusto
- [ ] Tests de integración pasan
- [ ] Documentación actualizada

---

## 📋 TAREAS ATÓMICAS DE IMPLEMENTACIÓN

### FASE 1: Configuración y Dependencias (4 tareas)

| ID | Tarea | Prioridad | Tiempo |
|----|-------|-----------|--------|
| T1.1 | Actualizar requirements.txt con google-generativeai | HIGH | 10 min |
| T1.2 | Actualizar .env con variables de Gemini | CRITICAL | 10 min |
| T1.3 | Crear .env.example como template seguro | HIGH | 15 min |
| T1.4 | Verificar instalación de dependencias | MEDIUM | 20 min |

### FASE 2: Módulo de Seguridad (4 tareas)

| ID | Tarea | Prioridad | Tiempo |
|----|-------|-----------|--------|
| T2.1 | Crear security_validator.py con validación de paths | CRITICAL | 45 min |
| T2.2 | Implementar validación de API Key | CRITICAL | 20 min |
| T2.3 | Implementar sanitización de filenames | HIGH | 25 min |
| T2.4 | Agregar verificación de permisos de .env | HIGH | 20 min |

### FASE 3: Módulo Gemini Analyzer (5 tareas)

| ID | Tarea | Prioridad | Tiempo |
|----|-------|-----------|--------|
| T3.1 | Crear gemini_analyzer.py con estructura base | HIGH | 30 min |
| T3.2 | Implementar carga y validación de API Key | CRITICAL | 25 min |
| T3.3 | Implementar build_analysis_prompt con el prompt definido | HIGH | 30 min |
| T3.4 | Implementar analyze_markdown con llamada a API | HIGH | 35 min |
| T3.5 | Implementar parse_response para JSON | HIGH | 30 min |

### FASE 4: Actualizar pdf_comparator.py (3 tareas)

| ID | Tarea | Prioridad | Tiempo |
|----|-------|-----------|--------|
| T4.1 | Reforzar validación de path traversal (SEC-01) | CRITICAL | 25 min |
| T4.2 | Agregar validación de output paths (SEC-02) | HIGH | 20 min |
| T4.3 | Corregir datetime.utcnow() deprecated (SEC-06) | MEDIUM | 10 min |

### FASE 5: Actualizar main.py (3 tareas)

| ID | Tarea | Prioridad | Tiempo |
|----|-------|-----------|--------|
| T5.1 | Importar nuevos módulos (GeminiAnalyzer, SecurityValidator) | HIGH | 15 min |
| T5.2 | Agregar orchestrate_analysis() para análisis con Gemini | HIGH | 35 min |
| T5.3 | Actualizar generate_report() para incluir conclusiones | HIGH | 25 min |

### FASE 6: Documentación y Tests (3 tareas)

| ID | Tarea | Prioridad | Tiempo |
|----|-------|-----------|--------|
| T6.1 | Actualizar README.md con nueva funcionalidad | MEDIUM | 40 min |
| T6.2 | Crear script de test de integración | MEDIUM | 45 min |
| T6.3 | Verificar flujo completo end-to-end | LOW | 30 min |

---

## 📊 RESUMEN DE MÉTRICAS

| Métrica | Valor |
|---------|-------|
| **Total de Tareas** | 22 |
| **Tareas CRITICAL** | 4 |
| **Tareas HIGH** | 12 |
| **Tareas MEDIUM** | 5 |
| **Tareas LOW** | 1 |
| **Tiempo Estimado Total** | ~585 minutos (9.75 horas) |
| **Nuevos Archivos a Crear** | 6 |
| **Archivos a Modificar** | 5 |

---

## 🎯 INSTRUCCIONES DE EJECUCIÓN

### Paso 1: Guardar Tareas Atómicas

El archivo `tasks_atomicas.json` debe guardarse en la raíz del proyecto con el contenido JSON generado por @06-task-decomposer.

### Paso 2: Ejecutar Fases Secuencialmente

```bash
# Fase 1: Configuración
# - Ejecutar T1.1, T1.2, T1.3, T1.4

# Fase 2: Seguridad (CRÍTICO)
# - Ejecutar T2.1, T2.2, T2.3, T2.4

# Fase 3: Gemini Analyzer
# - Ejecutar T3.1, T3.2, T3.3, T3.4, T3.5

# Fase 4: Actualizar pdf_comparator.py
# - Ejecutar T4.1, T4.2, T4.3

# Fase 5: Actualizar main.py
# - Ejecutar T5.1, T5.2, T5.3

# Fase 6: Documentación y Tests
# - Ejecutar T6.1, T6.2, T6.3
```

### Paso 3: Verificación Final

```bash
# Verificar instalación de dependencias
python src/verify_dependencies.py

# Ejecutar tests de integración
python tests/test_integration.py

# Ejecutar test end-to-end
python tests/test_e2e.py

# Ejecutar el sistema completo
python src/main.py
```

---

## 🎯 CONCLUSIÓN DE LA PLANIFICACIÓN

La planificación está **COMPLETA** y lista para implementación. Las 22 tareas atómicas están organizadas en 6 fases secuenciales con dependencias claras y criterios de aceptación definidos.

### Próximos Pasos

1. **Guardar** `tasks_atomicas.json` en la raíz del proyecto
2. **Revisar** cada tarea con el equipo de desarrollo
3. **Ejecutar** las fases en orden secuencial
4. **Validar** criterios de aceptación después de cada fase

---

**Planificación Generada por:** Planifier Chief  
**Subagente Ejecutor:** @06-task-decomposer  
**Fecha:** 30 de Abril, 2026  
**Versión del Documento:** 1.0
