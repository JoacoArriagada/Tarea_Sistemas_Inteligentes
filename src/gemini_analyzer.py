import json
import re
import time
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv
import os

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

from security_validator import validate_api_key


ANALYSIS_PROMPT = '''# SYSTEM PROMPT - Analista de Documentos Comparativos

## ROL
Eres un analista experto en comparacion de documentos. Tu funcion es analizar dos documentos y generar una conclusion logica sobre su similitud y diferencias.

## TAREA
1. Analiza semanticamente ambos documentos
2. Identifica temas principales de cada documento
3. Compara el contenido sustantivo (no solo palabras)
4. Genera una conclusion logica basada en tu analisis
5. Proporciona recomendaciones accionables

## FORMATO DE SALIDA (JSON ESTRICTO)
{
    "conclusion": "string - Conclusion principal en 2-3 oraciones",
    "similarity_assessment": "string - Alta (>70%)|Media (40-70%)|Baja (<40%)",
    "key_differences": ["array de strings - Maximo 5 diferencias clave"],
    "key_similarities": ["array de strings - Maximo 5 similitudes clave"],
    "recommendations": ["array de strings - Maximo 3 recomendaciones"],
    "confidence_score": "float - 0.0 a 1.0",
    "reasoning": "string - Explicacion del proceso de razonamiento"
}

## RESTRICCIONES
- Responde UNICAMENTE en JSON valido
- No incluyas texto fuera del JSON
- Usa el idioma espanol para todos los campos
- Se objetivo y basado en evidencia del contenido
'''


class GeminiAnalyzer:
    def __init__(self, api_key: Optional[str] = None, model_name: str = 'gemini-2.0-flash'):
        self.api_key = api_key
        self.model_name = model_name
        self.client = None
        self.model = None
        self.enabled = False

    def load_api_key_from_env(self) -> bool:
        load_dotenv()
        self.enabled = os.getenv('GEMINI_ENABLED', 'false').lower() == 'true'
        if not self.enabled:
            return False
        if not self.api_key:
            self.api_key = os.getenv('GEMINI_API_KEY')
        if self.api_key:
            try:
                validate_api_key(self.api_key)
                return True
            except ValueError:
                self.enabled = False
                return False
        self.enabled = False
        return False

    def initialize(self) -> bool:
        if not GEMINI_AVAILABLE:
            return False
        if not self.api_key:
            return False
        try:
            genai.configure(api_key=self.api_key)
            self.client = genai
            self.model = genai.GenerativeModel(self.model_name)
            return True
        except Exception:
            return False

    def build_analysis_prompt(self, document_a: str, document_b: str) -> str:
        prompt = f"{ANALYSIS_PROMPT}\n\nDOCUMENTO A:\n{document_a}\n\nDOCUMENTO B:\n{document_b}"
        return prompt

    def analyze_markdown(
        self,
        markdown_a: str,
        markdown_b: str,
        max_retries: int = 3,
        timeout: int = 30
    ) -> Optional[str]:
        if not self.enabled or not self.model:
            return None
        prompt = self.build_analysis_prompt(markdown_a, markdown_b)
        for attempt in range(max_retries):
            try:
                response = self.model.generate_content(
                    prompt,
                    generation_config={'temperature': 0.3}
                )
                return response.text
            except Exception:
                if attempt == max_retries - 1:
                    raise
                time.sleep(2 ** attempt)
        return None

    def parse_response(self, response_text: Optional[str]) -> Optional[Dict[str, Any]]:
        if not response_text:
            return None
        json_match = re.search(r'\{[^{}]*\}', response_text, re.DOTALL)
        if json_match:
            json_str = json_match.group(0)
            try:
                parsed = json.loads(json_str)
                required_keys = [
                    'conclusion',
                    'similarity_assessment',
                    'key_differences',
                    'key_similarities',
                    'recommendations',
                    'confidence_score',
                    'reasoning'
                ]
                if all(key in parsed for key in required_keys):
                    return parsed
            except json.JSONDecodeError:
                pass
        return None

    def generate_fallback_analysis(
        self,
        similarity_percentage: float,
        jaccard_index: float,
        unique_to_a_count: int,
        unique_to_b_count: int,
        common_count: int
    ) -> Dict[str, Any]:
        if similarity_percentage >= 70:
            conclusion = "Los documentos tienen alta similitud. Comparten la mayoria de su contenido y estructura."
            assessment = "Alta"
        elif similarity_percentage >= 40:
            conclusion = "Los documentos tienen similitud media. Comparten temas principales pero con diferencias significativas en el contenido."
            assessment = "Media"
        else:
            conclusion = "Los documentos tienen baja similitud. Son sustancialmente diferentes en contenido y estructura."
            assessment = "Baja"

        total = unique_to_a_count + unique_to_b_count + common_count
        if total > 0:
            confidence = min(0.95, similarity_percentage / 100 + 0.1)
        else:
            confidence = 0.5

        return {
            'conclusion': conclusion,
            'similarity_assessment': assessment,
            'key_differences': [
                f"Documento A tiene {unique_to_a_count} elementos unicos",
                f"Documento B tiene {unique_to_b_count} elementos unicos"
            ],
            'key_similarities': [
                f"Ambos documentos comparten {common_count} elementos comunes",
                f"Indice de similitud: {similarity_percentage}%"
            ],
            'recommendations': [
                "Revisar las secciones con contenido unico para identificar diferencias clave",
                "Verificar consistencia en el contenido compartido"
            ],
            'confidence_score': round(confidence, 2),
            'reasoning': f"Analisis basado en metricas estadisticas: similitud {similarity_percentage}%, indice Jaccard {jaccard_index}, con {common_count} elementos comunes de un total de {total}."
        }
