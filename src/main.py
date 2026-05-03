import sys
import json
from pathlib import Path
from pdf_comparator import (
    load_config,
    validate_pdf,
    convert_pdf_to_markdown,
    save_markdown,
    clean_text,
    generate_embeddings,
    calculate_metrics,
    generate_venn_diagram,
    save_venn_image
)
from gemini_analyzer import GeminiAnalyzer
from security_validator import check_env_permissions


def discover_pdfs(config=None):
    if config is None:
        config = load_config()
    input_dir = Path(config['pdf_input_path'])
    pdf_files = sorted([f for f in input_dir.glob('*.pdf') if f.is_file()])
    if len(pdf_files) != 2:
        raise ValueError(f"Se requieren exactamente 2 PDFs, encontrados: {len(pdf_files)}")
    return [str(pdf_files[0]), str(pdf_files[1])]


def orchestrate_conversion(pdf_paths, config=None):
    if config is None:
        config = load_config()
    markdown_texts = []
    for pdf_path in pdf_paths:
        validate_pdf(pdf_path, config)
        markdown = convert_pdf_to_markdown(pdf_path, config)
        saved_path = save_markdown(markdown, pdf_path, config)
        cleaned = clean_text(markdown)
        markdown_texts.append({
            'raw': markdown,
            'cleaned': cleaned,
            'saved_path': saved_path
        })
    return markdown_texts


def orchestrate_comparison(markdown_texts, config=None):
    if config is None:
        config = load_config()
    text_a = markdown_texts[0]['cleaned']
    text_b = markdown_texts[1]['cleaned']
    emb_a = generate_embeddings(text_a, config)
    emb_b = generate_embeddings(text_b, config)
    metrics = calculate_metrics(text_a, text_b, emb_a, emb_b, config)
    return metrics


def orchestrate_analysis(markdown_texts, metrics, config=None):
    if config is None:
        config = load_config()
    analyzer = GeminiAnalyzer()
    if not analyzer.load_api_key_from_env():
        print('  Modo offline: Analisis con reglas estadisticas')
        fallback_analysis = analyzer.generate_fallback_analysis(
            metrics['similarity_percentage'],
            metrics['jaccard_index'],
            metrics['unique_to_a_count'],
            metrics['unique_to_b_count'],
            metrics['common_count']
        )
        return fallback_analysis
    try:
        if not analyzer.initialize():
            print('  Modo offline: No se pudo inicializar Gemini')
            fallback_analysis = analyzer.generate_fallback_analysis(
                metrics['similarity_percentage'],
                metrics['jaccard_index'],
                metrics['unique_to_a_count'],
                metrics['unique_to_b_count'],
                metrics['common_count']
            )
            return fallback_analysis
        text_a = markdown_texts[0]['cleaned']
        text_b = markdown_texts[1]['cleaned']
        print('  Conectando con Gemini API para analisis semantico...')
        response = analyzer.analyze_markdown(text_a, text_b)
        if response:
            parsed = analyzer.parse_response(response)
            if parsed:
                print('  Analisis semantico completado exitosamente')
                return parsed
        print('  Modo offline: Respuesta de API no valida')
    except Exception as e:
        print(f'  Advertencia: Analisis Gemini fallido - {e}')
        print('  Usando analisis por reglas estadisticas')
    fallback_analysis = analyzer.generate_fallback_analysis(
        metrics['similarity_percentage'],
        metrics['jaccard_index'],
        metrics['unique_to_a_count'],
        metrics['unique_to_b_count'],
        metrics['common_count']
    )
    return fallback_analysis


def orchestrate_visualization(metrics, config=None):
    if config is None:
        config = load_config()
    fig = generate_venn_diagram(
        metrics['unique_to_a_count'],
        metrics['unique_to_b_count'],
        metrics['common_count'],
        metrics['similarity_percentage']
    )
    image_path = save_venn_image(fig, config)
    return image_path


def generate_report(pdf_paths, markdown_texts, metrics, image_path, gemini_analysis=None, config=None):
    if config is None:
        config = load_config()
    output_dir = Path(config['pdf_output_path'])
    output_dir.mkdir(parents=True, exist_ok=True)
    report = {
        'timestamp': metrics['timestamp'],
        'pdf_a_path': pdf_paths[0],
        'pdf_b_path': pdf_paths[1],
        'markdown_a_path': markdown_texts[0]['saved_path'],
        'markdown_b_path': markdown_texts[1]['saved_path'],
        'similarity_percentage': metrics['similarity_percentage'],
        'similarity_score': metrics['similarity_score'],
        'jaccard_index': metrics['jaccard_index'],
        'unique_to_a_count': metrics['unique_to_a_count'],
        'unique_to_b_count': metrics['unique_to_b_count'],
        'common_count': metrics['common_count'],
        'total_elements_a': metrics['total_elements_a'],
        'total_elements_b': metrics['total_elements_b'],
        'venn_diagram_path': image_path,
        'gemini_analysis': gemini_analysis
    }
    report_path = output_dir / 'reporte.json'
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=4, ensure_ascii=False)
    return str(report_path)


def main():
    try:
        config = load_config()
        env_path = Path('.env')
        if env_path.exists() and not check_env_permissions(str(env_path)):
            print('Advertencia: El archivo .env tiene permisos inseguros')
        print('=== Sistema Inteligente de Comparacion de PDFs ===')
        print()
        print('Descubriendo PDFs en carpeta de entrada...')
        pdf_paths = discover_pdfs(config)
        print(f'  PDF A: {pdf_paths[0]}')
        print(f'  PDF B: {pdf_paths[1]}')
        print()
        print('Convirtiendo PDFs a Markdown...')
        markdown_texts = orchestrate_conversion(pdf_paths, config)
        print(f'  Markdown A: {markdown_texts[0]["saved_path"]}')
        print(f'  Markdown B: {markdown_texts[1]["saved_path"]}')
        print()
        print('Comparando documentos...')
        metrics = orchestrate_comparison(markdown_texts, config)
        print(f'  Similitud: {metrics["similarity_percentage"]}%')
        print(f'  Indice Jaccard: {metrics["jaccard_index"]}')
        print()
        print('Generando analisis semantico...')
        gemini_analysis = orchestrate_analysis(markdown_texts, metrics, config)
        if gemini_analysis:
            print(f'  Conclusion: {gemini_analysis["conclusion"][:80]}...')
            print(f'  Evaluacion: {gemini_analysis["similarity_assessment"]}')
        print()
        print('Generando diagrama de Venn...')
        image_path = orchestrate_visualization(metrics, config)
        print(f'  Imagen: {image_path}')
        print()
        print('Generando reporte JSON...')
        report_path = generate_report(pdf_paths, markdown_texts, metrics, image_path, gemini_analysis, config)
        print(f'  Reporte: {report_path}')
        print()
        print('=== Proceso Completado Exitosamente ===')
        print()
        print('Resumen:')
        print(f'  Similitud entre documentos: {metrics["similarity_percentage"]}%')
        print(f'  Elementos unicos PDF A: {metrics["unique_to_a_count"]}')
        print(f'  Elementos unicos PDF B: {metrics["unique_to_b_count"]}')
        print(f'  Elementos comunes: {metrics["common_count"]}')
        if gemini_analysis:
            print()
            print('Analisis Semantico:')
            print(f'  Evaluacion: {gemini_analysis["similarity_assessment"]}')
            print(f'  Confianza: {gemini_analysis["confidence_score"]}')
            if gemini_analysis.get('recommendations'):
                print('  Recomendaciones:')
                for rec in gemini_analysis['recommendations'][:2]:
                    print(f'    - {rec}')
        return 0
    except FileNotFoundError as e:
        print(f'Error: Archivo no encontrado - {e}')
        return 1
    except ValueError as e:
        print(f'Error: Valor invalido - {e}')
        return 1
    except Exception as e:
        print(f'Error inesperado: {e}')
        return 1


if __name__ == '__main__':
    sys.exit(main())
