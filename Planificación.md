# Planificación de Implementación
## Sistema Inteligente de Comparación de PDFs

**Proyecto:** Programa_Agente - ICC608 Sistemas Inteligentes  
**Fecha:** 29 de Abril, 2026  
**Versión:** 1.0

---

## Objetivo General

Implementar un programa funcional en Python que analice dos archivos PDF de entrada, los compare y genere una imagen de un diagrama de Venn que muestre cuánto se parecen.

---

## Estructura de Archivos Resultante

```
Programa_Agente/
├── .env
├── requirements.txt
├── Planificación.md
├── markitdown/
├── PDFs/
├── PDFs_Salida/
└── src/
    ├── __init__.py
    ├── main.py
    └── pdf_comparator.py
```

---

## Paso 1: Configuración del Entorno y Dependencias

### 1.1 Crear requirements.txt

Crear el archivo `requirements.txt` en la raíz del proyecto con las siguientes dependencias:

- markitdown[pdf]>=0.1.0
- sentence-transformers>=5.4.1
- scikit-learn>=1.5.0
- matplotlib-venn>=1.1.2
- matplotlib>=3.8.0
- numpy>=1.24.0
- python-dotenv>=1.2.2
- python-magic>=0.4.27

### 1.2 Crear archivo .env

Crear el archivo `.env` en la raíz del proyecto con las siguientes variables:

```
EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
PDF_INPUT_PATH=./PDFs
PDF_OUTPUT_PATH=./PDFs_Salida
MAX_FILE_SIZE_MB=50
REQUEST_TIMEOUT_SECONDS=30
MAX_RETRIES=3
```

### 1.3 Instalar MarkItDown desde código local

Ejecutar el siguiente comando para instalar MarkItDown desde el repositorio local:

```
cd markitdown
pip install -e 'packages/markitdown[pdf]'
```

### 1.4 Instalar dependencias

Ejecutar el siguiente comando en la raíz del proyecto:

```
pip install -r requirements.txt
```

### 1.5 Configurar permisos de seguridad

Ejecutar los siguientes comandos para asegurar el archivo .env:

```
chmod 600 .env
```

---

## Paso 2: Implementación de la Conversión PDF a Markdown

### 2.1 Función de validación de PDF

En el archivo `src/pdf_comparator.py`, implementar una función que valide archivos PDF verificando:

- Que la extensión del archivo sea .pdf
- Que el archivo exista en la ruta especificada
- Que el tamaño del archivo no exceda el máximo configurado en MAX_FILE_SIZE_MB
- Que el tipo MIME real sea application/pdf usando python-magic
- Que el archivo esté dentro del directorio permitido para prevenir path traversal

### 2.2 Función de conversión con MarkItDown

En el archivo `src/pdf_comparator.py`, implementar una función que convierta PDF a Markdown:

- Instanciar MarkItDown con enable_plugins=False
- Usar el método convert_local pasando la ruta completa del archivo PDF
- Capturar el resultado y extraer el atributo text_content
- Retornar el texto Markdown como string

### 2.3 Función de guardado de Markdown

En el archivo `src/pdf_comparator.py`, implementar una función que guarde el texto Markdown:

- Generar nombre de archivo de salida basado en el nombre del PDF original con extensión .md
- Construir ruta completa en PDFs_Salida/
- Crear el directorio de salida si no existe
- Escribir el contenido Markdown con encoding UTF-8
- Retornar la ruta del archivo guardado

### 2.4 Función de limpieza de texto

En el archivo `src/pdf_comparator.py`, implementar una función que normalice el texto Markdown:

- Eliminar líneas vacías consecutivas
- Remover caracteres de control no imprimibles
- Normalizar espacios en blanco múltiples a espacio simple
- Mantener la estructura básica de párrafos
- Retornar texto limpio para comparación

---

## Paso 3: Implementación de la Comparación Inteligente

### 3.1 Función de carga de configuración

En el archivo `src/pdf_comparator.py`, implementar una función que cargue la configuración:

- Usar load_dotenv para cargar variables de entorno
- Leer EMBEDDING_MODEL con valor por defecto al modelo multilingüe
- Leer PDF_INPUT_PATH y PDF_OUTPUT_PATH con valores por defecto
- Leer MAX_FILE_SIZE_MB, REQUEST_TIMEOUT_SECONDS, MAX_RETRIES
- Retornar diccionario con todas las configuraciones

### 3.2 Función de generación de embeddings

En el archivo `src/pdf_comparator.py`, implementar una función que genere embeddings:

- Instanciar SentenceTransformer con el modelo configurado
- Codificar el texto de entrada generando vector de embeddings
- Retornar el array numérico resultante
- Manejar caché del modelo para evitar descargas repetidas

### 3.3 Función de cálculo de similitud

En el archivo `src/pdf_comparator.py`, implementar una función que calcule similitud:

- Usar cosine_similarity de scikit-learn
- Pasar los dos embeddings como arrays bidimensionales
- Extraer el valor escalar de similitud (0 a 1)
- Retornar el valor de similitud como float

### 3.4 Función de extracción de conjuntos

En el archivo `src/pdf_comparator.py`, implementar una función que identifique contenido único y compartido:

- Tokenizar ambos textos en conjuntos de palabras significativas
- Calcular intersección para contenido compartido
- Calcular diferencia A-B para contenido único del primer PDF
- Calcular diferencia B-A para contenido único del segundo PDF
- Retornar tupla con los tres conteos para el diagrama de Venn

### 3.5 Función de cálculo de métricas completas

En el archivo `src/pdf_comparator.py`, implementar una función que consolide todas las métricas:

- Calcular porcentaje de similitud (0 a 100)
- Calcular índice de Jaccard como referencia adicional
- Contar elementos únicos de cada documento
- Contar elementos compartidos
- Incluir timestamp de procesamiento
- Retornar diccionario con todas las métricas

---

## Paso 4: Implementación de Generación de Gráficos

### 4.1 Función de generación de diagrama de Venn

En el archivo `src/pdf_comparator.py`, implementar una función que genere el diagrama:

- Importar venn2 de matplotlib_venn
- Importar pyplot de matplotlib
- Pasar los tres valores de conjuntos (solo A, solo B, intersección)
- Configurar etiquetas de los círculos como PDF A y PDF B
- Añadir título con porcentaje de similitud
- Configurar figura con tamaño adecuado y DPI alto

### 4.2 Función de guardado de imagen

En el archivo `src/pdf_comparator.py`, implementar una función que guarde el diagrama:

- Construir ruta de salida en PDFs_Salida/venn_diagram.png
- Usar savefig con dpi=300 para alta resolución
- Usar bbox_inches=tight para evitar bordes cortados
- Cerrar la figura con close para liberar memoria
- Retornar ruta del archivo guardado

---

## Paso 5: Orquestación Principal

### 5.1 Crear archivo src/__init__.py

Crear un archivo vacío `src/__init__.py` para inicializar el paquete Python.

### 5.2 Función de descubrimiento de PDFs

En el archivo `src/main.py`, implementar una función que identifique los PDFs a procesar:

- Listar todos los archivos .pdf en la carpeta PDFs/
- Validar que existan exactamente 2 archivos
- Ordenar alfabéticamente para consistencia
- Retornar lista con las dos rutas completas
- Lanzar excepción si no hay exactamente 2 PDFs

### 5.3 Función de orquestación de conversión

En el archivo `src/main.py`, implementar una función que coordine la conversión:

- Recibir lista de dos rutas de PDF
- Validar cada PDF usando la función de validación
- Convertir cada PDF a Markdown usando MarkItDown
- Guardar cada Markdown en PDFs_Salida/
- Retornar lista con los dos textos Markdown procesados

### 5.4 Función de orquestación de comparación

En el archivo `src/main.py`, implementar una función que coordine la comparación:

- Recibir los dos textos Markdown
- Limpiar y normalizar ambos textos
- Generar embeddings para cada texto
- Calcular similitud por coseno
- Extraer conjuntos para el diagrama
- Retornar diccionario completo de métricas

### 5.5 Función de orquestación de visualización

En el archivo `src/main.py`, implementar una función que coordine la generación del gráfico:

- Recibir métricas de comparación
- Extraer valores de conjuntos para Venn
- Generar diagrama de Venn
- Guardar imagen en PDFs_Salida/
- Retornar ruta de la imagen generada

### 5.6 Función de generación de reporte

En el archivo `src/main.py`, implementar una función que genere el reporte final:

- Construir diccionario con todas las métricas y rutas
- Incluir timestamp, paths de entrada y salida
- Incluir similitud, conteos de conjuntos
- Guardar como JSON en PDFs_Salida/reporte.json
- Retornar ruta del reporte

### 5.7 Función principal main

En el archivo `src/main.py`, implementar la función main que secuencie todo el flujo:

- Cargar configuración desde .env
- Descubrir los 2 PDFs en la carpeta de entrada
- Ejecutar conversión de ambos PDFs a Markdown
- Ejecutar comparación de los textos
- Ejecutar generación del diagrama de Venn
- Ejecutar generación del reporte JSON
- Imprimir resumen de resultados en consola
- Retornar código de exito o error

### 5.8 Punto de entrada CLI

En el archivo `src/main.py`, añadir el bloque if __name__ == __main__:

- Llamar a la función main
- Capturar excepciones y mostrar mensajes de error
- Retornar código de salida apropiado para shell

---

## Paso 6: Revisión de Restricciones

### 6.1 Verificar ausencia de comentarios

Revisar ambos archivos de código (main.py y pdf_comparator.py) para asegurar que:

- No existan comentarios de línea con símbolo #
- No existan docstrings entre triples comillas
- No existan comentarios inline en las funciones
- El código sea autoexplicativo mediante nombres descriptivos

### 6.2 Verificar ausencia de emojis

Revisar ambos archivos para asegurar que:

- No existan caracteres emoji en el código
- No existan caracteres emoji en strings de salida
- Los mensajes de consola usen solo texto ASCII

### 6.3 Verificar funcionalidad completa

Revisar que el código implemente todos los requisitos:

- Lectura de exactamente 2 PDFs de la carpeta PDFs/
- Conversión a Markdown usando MarkItDown
- Guardado de Markdown en PDFs_Salida/
- Generación de embeddings con sentence-transformers
- Cálculo de similitud por coseno
- Generación de diagrama de Venn con matplotlib-venn
- Guardado de imagen PNG en PDFs_Salida/
- Generación de reporte JSON en PDFs_Salida/
- Lectura de configuración desde .env

### 6.4 Verificar estructura modular

Revisar que la organización del código sea clara:

- pdf_comparator.py contiene toda la lógica de negocio
- main.py contiene la orquestación y punto de entrada
- Las funciones tienen responsabilidades únicas y claras
- No hay código duplicado entre archivos

### 6.5 Verificar manejo de errores

Revisar que el código maneje casos de error:

- Validación de existencia de archivos
- Validación de formato PDF
- Validación de tamaño de archivos
- Manejo de excepciones de MarkItDown
- Manejo de excepciones de sentence-transformers
- Mensajes de error claros para el usuario

---

## Secuencia de Implementación Recomendada

1. Completar Paso 1 (Configuración) antes de escribir cualquier código
2. Implementar src/pdf_comparator.py completo (Pasos 2, 3, 4)
3. Implementar src/main.py completo (Paso 5)
4. Ejecutar Paso 6 (Revisión) en ambos archivos
5. Probar el sistema con 2 PDFs de ejemplo
6. Verificar que todos los archivos de salida se generen correctamente

---

## Criterios de Aceptación

El sistema se considera completo cuando:

- Al colocar 2 PDFs en la carpeta PDFs/ y ejecutar python src/main.py
- Se generen 2 archivos .md en PDFs_Salida/
- Se genere 1 archivo venn_diagram.png en PDFs_Salida/
- Se genere 1 archivo reporte.json en PDFs_Salida/
- El reporte JSON contenga porcentaje de similitud válido (0 a 100)
- El diagrama de Venn muestre visualmente la relación entre documentos
- No haya errores o excepciones no manejadas durante la ejecución

---

## Flujo de Datos del Sistema

```
PDFs/ (Entrada)
    │
    ▼
Validación de PDFs
    │
    ▼
MarkItDown (Conversión PDF → Markdown)
    │
    ▼
PDFs_Salida/ (Archivos .md)
    │
    ▼
Limpieza y Normalización de Texto
    │
    ▼
sentence-transformers (Generación de Embeddings)
    │
    ▼
scikit-learn (Cálculo de Similitud por Coseno)
    │
    ▼
Extracción de Conjuntos (Único A, Único B, Intersección)
    │
    ▼
matplotlib-venn (Generación de Diagrama de Venn)
    │
    ▼
PDFs_Salida/venn_diagram.png (Salida Visual)
    │
    ▼
PDFs_Salida/reporte.json (Reporte Final)
```

---

## Componentes de Software

| Módulo | Archivo | Responsabilidad |
|--------|---------|-----------------|
| Validación de PDFs | pdf_comparator.py | Verificar formato, tamaño y tipo MIME |
| Conversión | pdf_comparator.py | PDF a Markdown con MarkItDown |
| Limpieza de Texto | pdf_comparator.py | Normalización y pre-procesamiento |
| Embeddings | pdf_comparator.py | Generación de vectores con sentence-transformers |
| Similitud | pdf_comparator.py | Cálculo de coseno y métricas |
| Conjuntos | pdf_comparator.py | Extracción de contenido único y compartido |
| Visualización | pdf_comparator.py | Generación de diagrama de Venn |
| Orquestación | main.py | Coordinación de todo el flujo |
| Reporte | main.py | Generación de JSON final |

---

## Dependencias Clave

| Biblioteca | Propósito | Versión Mínima |
|------------|-----------|----------------|
| markitdown[pdf] | Conversión PDF a Markdown | 0.1.0 |
| sentence-transformers | Embeddings locales | 5.4.1 |
| scikit-learn | Similitud por coseno | 1.5.0 |
| matplotlib-venn | Diagrama de Venn | 1.1.2 |
| matplotlib | Renderizado de gráficos | 3.8.0 |
| numpy | Operaciones numéricas | 1.24.0 |
| python-dotenv | Carga de .env | 1.2.2 |
| python-magic | Validación MIME | 0.4.27 |

---

## Configuración de Seguridad

- MarkItDown debe usarse con enable_plugins=False
- Usar convert_local() en lugar de convert() genérico
- Validar que los archivos estén dentro del directorio permitido
- Sanitizar nombres de archivo para prevenir path traversal
- El archivo .env debe tener permisos 600
- Nunca commitear .env al repositorio

---

## Modelo de Embeddings Recomendado

**Nombre:** sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2

**Características:**
- Soporta 50+ idiomas incluyendo español
- 384 dimensiones
- Tamaño aproximado: 420 MB
- Optimizado para CPU
- No requiere API Key

---

## Archivos de Salida Generados

| Archivo | Ubicación | Contenido |
|---------|-----------|-----------|
| PDF_A.md | PDFs_Salida/ | Markdown del primer PDF |
| PDF_B.md | PDFs_Salida/ | Markdown del segundo PDF |
| venn_diagram.png | PDFs_Salida/ | Diagrama de Venn visual |
| reporte.json | PDFs_Salida/ | Métricas completas en JSON |

---

## Estructura del Reporte JSON

```json
{
    "timestamp": "2026-04-29T10:30:00Z",
    "pdf_a_path": "PDFs/documento_a.pdf",
    "pdf_b_path": "PDFs/documento_b.pdf",
    "markdown_a_path": "PDFs_Salida/documento_a.md",
    "markdown_b_path": "PDFs_Salida/documento_b.md",
    "similarity_percentage": 75.5,
    "similarity_score": 0.755,
    "jaccard_index": 0.67,
    "unique_to_a_count": 45,
    "unique_to_b_count": 30,
    "common_count": 150,
    "venn_diagram_path": "PDFs_Salida/venn_diagram.png",
    "processing_time_seconds": 12.5
}
```

---

## Comandos de Ejecución

**Instalación:**
```
cd /home/joaquin/Descargas/2026-1/ICC608\ -\ Sistemas\ Inteligentes/Programa_Agente
pip install -r requirements.txt
cd markitdown && pip install -e 'packages/markitdown[pdf]' && cd ..
```

**Ejecución:**
```
python src/main.py
```

**Verificación de resultados:**
```
ls -la PDFs_Salida/
```

---

**Fin del Documento de Planificación**
