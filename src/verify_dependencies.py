import sys


def verify_dependencies():
    missing = []
    optional_missing = []

    required_packages = [
        ('markitdown', 'MarkItDown'),
        ('sentence_transformers', 'Sentence Transformers'),
        ('sklearn', 'Scikit-learn'),
        ('matplotlib_venn', 'Matplotlib Venn'),
        ('matplotlib', 'Matplotlib'),
        ('numpy', 'NumPy'),
        ('dotenv', 'Python-dotenv'),
        ('magic', 'Python-magic'),
    ]

    optional_packages = [
        ('google.generativeai', 'Google Generative AI'),
    ]

    print('Verificando dependencias requeridas...')
    print()

    for package, name in required_packages:
        try:
            __import__(package)
            print(f'  [OK] {name}')
        except ImportError:
            print(f'  [FALLA] {name}')
            missing.append(name)

    print()
    print('Verificando dependencias opcionales...')
    print()

    for package, name in optional_packages:
        try:
            __import__(package)
            print(f'  [OK] {name} (opcional)')
        except ImportError:
            print(f'  [NO INSTALADO] {name} (opcional)')
            optional_missing.append(name)

    print()

    if missing:
        print('ERROR: Faltan dependencias requeridas:')
        for dep in missing:
            print(f'  - {dep}')
        print()
        print('Instala las dependencias con:')
        print('  pip install -r requirements.txt')
        return 1

    print('Todas las dependencias requeridas estan instaladas.')
    if optional_missing:
        print()
        print('Dependencias opcionales no instaladas:')
        for dep in optional_missing:
            print(f'  - {dep}')
        print()
        print('Para habilitar analisis con Gemini API:')
        print('  pip install google-generativeai==0.8.4')

    return 0


if __name__ == '__main__':
    sys.exit(verify_dependencies())
