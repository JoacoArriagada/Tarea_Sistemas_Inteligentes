import os
import re
import stat
import unicodedata
from pathlib import Path
from typing import Optional


def validate_path(file_path: str, allowed_base: str) -> bool:
    base = Path(allowed_base).resolve()
    target = Path(file_path).resolve()
    try:
        target.relative_to(base)
        return True
    except ValueError:
        raise ValueError(f'Path traversal detectado: {file_path}')


def is_within_directory(file_path: str, directory: str) -> bool:
    abs_directory = os.path.abspath(directory)
    abs_file = os.path.abspath(file_path)
    return abs_file.startswith(abs_directory + os.sep) or abs_file == abs_directory


def sanitize_filename(filename: str) -> str:
    normalized = unicodedata.normalize('NFKD', filename)
    ascii_encoded = normalized.encode('ascii', 'ignore').decode('ascii')
    base = os.path.splitext(ascii_encoded)[0]
    ext = os.path.splitext(ascii_encoded)[1].lower()
    safe_base = ''.join(c if c.isalnum() or c in '-_' else '_' for c in base)
    safe_base = safe_base.strip('_')
    if not safe_base:
        safe_base = 'file'
    return safe_base + ext


def validate_api_key(api_key: Optional[str]) -> bool:
    if api_key is None or api_key.strip() == '':
        raise ValueError('API Key no puede estar vacia')
    if len(api_key) < 20:
        raise ValueError('API Key formato invalido')
    return True


def check_env_permissions(env_path: str) -> bool:
    import platform
    path = Path(env_path)
    if not path.exists():
        return False
    if platform.system() == 'Windows':
        return True
    try:
        file_stat = path.stat()
        mode = file_stat.st_mode
        if mode & (stat.S_IRGRP | stat.S_IWGRP | stat.S_IROTH | stat.S_IWOTH):
            return False
        return True
    except OSError:
        return False


def validate_output_path(output_path: str, allowed_dir: str) -> bool:
    if not is_within_directory(output_path, allowed_dir):
        raise ValueError(f'Path de salida invalido: {output_path}')
    return True


def safe_join_path(base_dir: str, filename: str) -> str:
    base = Path(base_dir).resolve()
    safe_name = sanitize_filename(filename)
    result = base / safe_name
    if not is_within_directory(str(result), str(base)):
        raise ValueError(f'Path inseguro detectado: {filename}')
    return str(result)
