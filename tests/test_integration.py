import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from pathlib import Path
from gemini_analyzer import GeminiAnalyzer, GEMINI_AVAILABLE
from security_validator import validate_api_key, sanitize_filename, is_within_directory, validate_path


def test_security_validator():
    print('Testing security_validator...')
    errors = []

    try:
        result = sanitize_filename('test.pdf')
        assert result == 'test.pdf', f'Expected test.pdf, got {result}'
        print('  [PASS] sanitize_filename basico')
    except AssertionError as e:
        errors.append(f'sanitize_filename basico: {e}')
        print(f'  [FAIL] sanitize_filename basico: {e}')

    try:
        result = sanitize_filename('../evil.pdf')
        assert result == 'evil.pdf', f'Expected evil.pdf, got {result}'
        print('  [PASS] sanitize_filename path traversal')
    except AssertionError as e:
        errors.append(f'sanitize_filename path traversal: {e}')
        print(f'  [FAIL] sanitize_filename path traversal: {e}')

    try:
        result = sanitize_filename('archivo con espacios y ñ.pdf')
        assert result == 'archivo_con_espacios_y_n.pdf', f'Expected archivo_con_espacios_y_n.pdf, got {result}'
        print('  [PASS] sanitize_filename unicode')
    except AssertionError as e:
        errors.append(f'sanitize_filename unicode: {e}')
        print(f'  [FAIL] sanitize_filename unicode: {e}')

    try:
        result = is_within_directory('/home/user/project/output.md', '/home/user/project')
        assert result == True, f'Expected True, got {result}'
        print('  [PASS] is_within_directory valido')
    except AssertionError as e:
        errors.append(f'is_within_directory valido: {e}')
        print(f'  [FAIL] is_within_directory valido: {e}')

    try:
        result = is_within_directory('/home/user/other/output.md', '/home/user/project')
        assert result == False, f'Expected False, got {result}'
        print('  [PASS] is_within_directory invalido')
    except AssertionError as e:
        errors.append(f'is_within_directory invalido: {e}')
        print(f'  [FAIL] is_within_directory invalido: {e}')

    try:
        validate_api_key('AIzaSyXXXXXXXXXXXXXXXXXXXXXXXXXXXXX')
        print('  [PASS] validate_api_key valido')
    except ValueError:
        print('  [FAIL] validate_api_key valido')
        errors.append('validate_api_key valido')

    try:
        validate_api_key('')
        print('  [FAIL] validate_api_key vacio (deberia fallar)')
        errors.append('validate_api_key vacio no fallo')
    except ValueError:
        print('  [PASS] validate_api_key vacio')

    print()
    return len(errors) == 0, errors


def test_gemini_analyzer():
    print('Testing gemini_analyzer...')
    errors = []

    try:
        analyzer = GeminiAnalyzer()
        assert analyzer.model_name == 'gemini-2.0-flash', f'Expected gemini-2.0-flash, got {analyzer.model_name}'
        print('  [PASS] GeminiAnalyzer inicializacion')
    except Exception as e:
        errors.append(f'GeminiAnalyzer inicializacion: {e}')
        print(f'  [FAIL] GeminiAnalyzer inicializacion: {e}')

    try:
        analyzer = GeminiAnalyzer()
        result = analyzer.load_api_key_from_env()
        print(f'  [INFO] Gemini enabled: {analyzer.enabled}')
        print('  [PASS] load_api_key_from_env')
    except Exception as e:
        errors.append(f'load_api_key_from_env: {e}')
        print(f'  [FAIL] load_api_key_from_env: {e}')

    try:
        analyzer = GeminiAnalyzer()
        doc_a = 'Este es un documento de prueba sobre perros.'
        doc_b = 'Este es un documento de prueba sobre gatos.'
        prompt = analyzer.build_analysis_prompt(doc_a, doc_b)
        assert 'DOCUMENTO A' in prompt, 'Prompt should contain DOCUMENTO A'
        assert 'DOCUMENTO B' in prompt, 'Prompt should contain DOCUMENTO B'
        print('  [PASS] build_analysis_prompt')
    except Exception as e:
        errors.append(f'build_analysis_prompt: {e}')
        print(f'  [FAIL] build_analysis_prompt: {e}')

    try:
        analyzer = GeminiAnalyzer()
        test_response = '{"conclusion": "test", "similarity_assessment": "Alta", "key_differences": [], "key_similarities": [], "recommendations": [], "confidence_score": 0.9, "reasoning": "test"}'
        parsed = analyzer.parse_response(test_response)
        assert parsed is not None, 'Expected parsed response'
        assert parsed['conclusion'] == 'test', f'Expected test, got {parsed["conclusion"]}'
        print('  [PASS] parse_response')
    except Exception as e:
        errors.append(f'parse_response: {e}')
        print(f'  [FAIL] parse_response: {e}')

    try:
        analyzer = GeminiAnalyzer()
        fallback = analyzer.generate_fallback_analysis(
            similarity_percentage=75.5,
            jaccard_index=0.67,
            unique_to_a_count=45,
            unique_to_b_count=30,
            common_count=150
        )
        assert 'conclusion' in fallback, 'Fallback should have conclusion'
        assert 'similarity_assessment' in fallback, 'Fallback should have similarity_assessment'
        assert fallback['similarity_assessment'] == 'Alta', f'Expected Alta, got {fallback["similarity_assessment"]}'
        print('  [PASS] generate_fallback_analysis')
    except Exception as e:
        errors.append(f'generate_fallback_analysis: {e}')
        print(f'  [FAIL] generate_fallback_analysis: {e}')

    print()
    return len(errors) == 0, errors


def test_dependencies():
    print('Testing dependencies...')
    errors = []

    try:
        from markitdown import MarkItDown
        print('  [PASS] markitdown')
    except ImportError:
        errors.append('markitdown')
        print('  [FAIL] markitdown')

    try:
        from sentence_transformers import SentenceTransformer
        print('  [PASS] sentence_transformers')
    except ImportError:
        errors.append('sentence_transformers')
        print('  [FAIL] sentence_transformers')

    try:
        from sklearn.metrics.pairwise import cosine_similarity
        print('  [PASS] sklearn')
    except ImportError:
        errors.append('sklearn')
        print('  [FAIL] sklearn')

    try:
        from matplotlib_venn import venn2
        print('  [PASS] matplotlib_venn')
    except ImportError:
        errors.append('matplotlib_venn')
        print('  [FAIL] matplotlib_venn')

    print()
    return len(errors) == 0, errors


def main():
    print('=' * 60)
    print('Tests de Integracion - Programa_Agente v2.0')
    print('=' * 60)
    print()

    all_passed = True
    all_errors = []

    passed, errors = test_dependencies()
    all_passed = all_passed and passed
    all_errors.extend(errors)

    passed, errors = test_security_validator()
    all_passed = all_passed and passed
    all_errors.extend(errors)

    passed, errors = test_gemini_analyzer()
    all_passed = all_passed and passed
    all_errors.extend(errors)

    print('=' * 60)
    if all_passed:
        print('Todos los tests de integracion pasaron exitosamente!')
        print('=' * 60)
        return 0
    else:
        print(f'Tests fallidos: {len(all_errors)}')
        for error in all_errors:
            print(f'  - {error}')
        print('=' * 60)
        return 1


if __name__ == '__main__':
    sys.exit(main())
