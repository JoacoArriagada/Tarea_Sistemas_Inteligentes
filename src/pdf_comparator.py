import os
import re
import magic
import json
from datetime import datetime, timezone
from pathlib import Path
from dotenv import load_dotenv
from markitdown import MarkItDown
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from matplotlib_venn import venn2
import matplotlib.pyplot as plt

from security_validator import validate_path, is_within_directory, sanitize_filename


def load_config():
    load_dotenv()
    config = {
        'embedding_model': os.getenv('EMBEDDING_MODEL', 'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'),
        'pdf_input_path': os.getenv('PDF_INPUT_PATH', './PDFs'),
        'pdf_output_path': os.getenv('PDF_OUTPUT_PATH', './PDFs_Salida'),
        'max_file_size_mb': int(os.getenv('MAX_FILE_SIZE_MB', '50')),
        'request_timeout': int(os.getenv('REQUEST_TIMEOUT_SECONDS', '30')),
        'max_retries': int(os.getenv('MAX_RETRIES', '3')),
    }
    for path_var in ['pdf_input_path', 'pdf_output_path']:
        path = Path(config[path_var])
        if not path.exists():
            path.mkdir(parents=True, exist_ok=True)
    return config


def validate_pdf(file_path, config=None):
    if config is None:
        config = load_config()
    path = Path(file_path)
    if path.suffix.lower() != '.pdf':
        raise ValueError(f"Extension no permitida: {path.suffix}")
    if not path.exists():
        raise FileNotFoundError(f"Archivo no encontrado: {file_path}")
    file_size = path.stat().st_size
    max_size = config['max_file_size_mb'] * 1024 * 1024
    if file_size > max_size:
        raise ValueError(f"Archivo muy grande: {file_size} bytes (max: {max_size} bytes)")
    mime = magic.from_file(str(path), mime=True)
    if mime not in ['application/pdf', 'application/x-pdf']:
        raise ValueError(f"Tipo MIME invalido: {mime}")
    input_dir = Path(config['pdf_input_path']).resolve()
    validate_path(str(path), str(input_dir))
    return True


def convert_pdf_to_markdown(file_path, config=None):
    if config is None:
        config = load_config()
    validate_pdf(file_path, config)
    md = MarkItDown(enable_plugins=False)
    result = md.convert_local(path=str(file_path))
    return result.text_content


def save_markdown(markdown_content, original_pdf_path, config=None):
    if config is None:
        config = load_config()
    output_dir = Path(config['pdf_output_path'])
    output_dir.mkdir(parents=True, exist_ok=True)
    pdf_name = Path(original_pdf_path).stem
    safe_name = sanitize_filename(pdf_name)
    output_filename = f"{safe_name}.md"
    output_path = output_dir / output_filename
    if not is_within_directory(str(output_path), str(output_dir)):
        raise ValueError(f"Path de salida invalido: {output_path}")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(markdown_content)
    return str(output_path)


def clean_text(markdown_text):
    lines = markdown_text.split('\n')
    cleaned_lines = []
    prev_empty = False
    for line in lines:
        line = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', line)
        line = re.sub(r'[ \t]+', ' ', line)
        line = line.strip()
        is_empty = len(line) == 0
        if is_empty:
            if not prev_empty:
                cleaned_lines.append('')
            prev_empty = True
        else:
            cleaned_lines.append(line)
            prev_empty = False
    cleaned_text = '\n'.join(cleaned_lines)
    cleaned_text = cleaned_text.strip()
    return cleaned_text


_model_cache = {}


def generate_embeddings(text, config=None):
    if config is None:
        config = load_config()
    model_name = config['embedding_model']
    if model_name not in _model_cache:
        _model_cache[model_name] = SentenceTransformer(model_name)
    model = _model_cache[model_name]
    embeddings = model.encode([text])
    return embeddings[0]


def calculate_similarity(embeddings_a, embeddings_b):
    emb_a = np.array(embeddings_a).reshape(1, -1)
    emb_b = np.array(embeddings_b).reshape(1, -1)
    similarity = cosine_similarity(emb_a, emb_b)[0][0]
    return float(similarity)


def extract_sets(text_a, text_b):
    stop_words = {
        'el', 'la', 'los', 'las', 'un', 'una', 'unos', 'unas', 'de', 'del', 'al', 'en', 'con', 'por', 'para', 'sin', 'sobre',
        'the', 'a', 'an', 'and', 'or', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'without', 'is', 'are', 'was', 'were',
        'que', 'como', 'pero', 'tambien', 'esta', 'este', 'ese', 'esa', 'esto', 'eso', 'su', 'sus', 'mi', 'mis', 'tu', 'tus',
        'i', 'it', 'this', 'that', 'these', 'those', 'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could',
        'es', 'son', 'ser', 'estar', 'fue', 'fueron', 'ha', 'han', 'habia', 'habian', 'sido', 'estado', 'estaba', 'estaban'
    }
    words_a = set(re.findall(r'\b[a-zA-Z\u00C0-\u00FF]{3,}\b', text_a.lower()))
    words_b = set(re.findall(r'\b[a-zA-Z\u00C0-\u00FF]{3,}\b', text_b.lower()))
    words_a_filtered = {w for w in words_a if w not in stop_words}
    words_b_filtered = {w for w in words_b if w not in stop_words}
    intersection = words_a_filtered & words_b_filtered
    unique_a = words_a_filtered - words_b_filtered
    unique_b = words_b_filtered - words_a_filtered
    return (len(unique_a), len(unique_b), len(intersection))


def calculate_metrics(text_a, text_b, embeddings_a, embeddings_b, config=None):
    if config is None:
        config = load_config()
    similarity_score = calculate_similarity(embeddings_a, embeddings_b)
    similarity_percentage = round(similarity_score * 100, 2)
    unique_a_count, unique_b_count, common_count = extract_sets(text_a, text_b)
    total_a = unique_a_count + common_count
    total_b = unique_b_count + common_count
    total_union = unique_a_count + unique_b_count + common_count
    jaccard_index = 0.0
    if total_union > 0:
        jaccard_index = round(common_count / total_union, 4)
    timestamp = datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')
    metrics = {
        'similarity_score': round(similarity_score, 4),
        'similarity_percentage': similarity_percentage,
        'jaccard_index': jaccard_index,
        'unique_to_a_count': unique_a_count,
        'unique_to_b_count': unique_b_count,
        'common_count': common_count,
        'total_elements_a': total_a,
        'total_elements_b': total_b,
        'timestamp': timestamp
    }
    return metrics


def generate_venn_diagram(unique_a_count, unique_b_count, common_count, similarity_percentage):
    fig = plt.figure(figsize=(10, 8))
    subsets = (unique_a_count, unique_b_count, common_count)
    venn = venn2(subsets=subsets, set_labels=('PDF A', 'PDF B'))
    plt.title(f'Similitud entre Documentos ({similarity_percentage}%)')
    plt.tight_layout()
    return fig


def save_venn_image(fig, config=None):
    if config is None:
        config = load_config()
    output_dir = Path(config['pdf_output_path'])
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / 'venn_diagram.png'
    if not is_within_directory(str(output_path), str(output_dir)):
        raise ValueError(f"Path de salida invalido: {output_path}")
    fig.savefig(str(output_path), dpi=300, bbox_inches='tight')
    plt.close(fig)
    return str(output_path)
