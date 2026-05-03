import sys
import os
import subprocess
import json
from pathlib import Path


def test_e2e():
    project_root = Path(__file__).parent.parent
    test_pdfs = project_root / 'PDFs'
    test_output = project_root / 'PDFs_Salida'

    print('Iniciando test end-to-end...')
    print()

    pdf_count = len(list(test_pdfs.glob('*.pdf')))
    print(f'PDFs encontrados en {test_pdfs}: {pdf_count}')

    if pdf_count != 2:
        print(f'ERROR: Se requieren 2 PDFs en {test_pdfs}')
        print('Copie 2 archivos PDF a la carpeta PDFs/ para ejecutar este test.')
        return False

    print('Ejecutando main.py...')
    print()

    result = subprocess.run(
        [sys.executable, str(project_root / 'src' / 'main.py')],
        cwd=str(project_root),
        capture_output=True,
        text=True
    )

    print(result.stdout)

    if result.returncode != 0:
        print(f'ERROR en ejecucion:')
        print(result.stderr)
        return False

    print('Verificando outputs...')

    expected_outputs = ['reporte.json', 'venn_diagram.png']
    missing_outputs = []

    for output in expected_outputs:
        output_path = test_output / output
        if output_path.exists():
            print(f'  [OK] {output}')
        else:
            print(f'  [FALLA] {output}')
            missing_outputs.append(output)

    if missing_outputs:
        print(f'ERROR: Outputs faltantes: {missing_outputs}')
        return False

    print()
    print('Verificando contenido de reporte.json...')

    report_path = test_output / 'reporte.json'
    try:
        with open(report_path, 'r', encoding='utf-8') as f:
            report = json.load(f)

        required_fields = [
            'timestamp',
            'pdf_a_path',
            'pdf_b_path',
            'similarity_percentage',
            'similarity_score',
            'jaccard_index',
            'unique_to_a_count',
            'unique_to_b_count',
            'common_count',
            'venn_diagram_path',
            'gemini_analysis'
        ]

        missing_fields = []
        for field in required_fields:
            if field in report:
                print(f'  [OK] {field}')
            else:
                print(f'  [FALLA] {field}')
                missing_fields.append(field)

        if missing_fields:
            print(f'ERROR: Campos faltantes en reporte: {missing_fields}')
            return False

        if report['gemini_analysis'] is None:
            print('  [INFO] gemini_analysis es null (modo offline)')
        else:
            print('  [OK] gemini_analysis presente')

        print()
        print('Resumen del reporte:')
        print(f'  Similitud: {report["similarity_percentage"]}%')
        print(f'  Indice Jaccard: {report["jaccard_index"]}')
        print(f'  Elementos comunes: {report["common_count"]}')

        if report.get('gemini_analysis'):
            print()
            print('Analisis semantico:')
            print(f'  Evaluacion: {report["gemini_analysis"]["similarity_assessment"]}')
            print(f'  Conclusion: {report["gemini_analysis"]["conclusion"][:80]}...')

    except json.JSONDecodeError as e:
        print(f'ERROR: reporte.json no es JSON valido: {e}')
        return False
    except Exception as e:
        print(f'ERROR: {e}')
        return False

    print()
    print('=' * 60)
    print('Test end-to-end completado exitosamente!')
    print('=' * 60)
    return True


if __name__ == '__main__':
    success = test_e2e()
    sys.exit(0 if success else 1)
