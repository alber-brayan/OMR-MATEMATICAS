"""Carga en disco por fragmentos; no depende del tamaño total del lote."""
import json
import os
import re
import threading
import uuid

from werkzeug.exceptions import BadRequest, Conflict, NotFound
from werkzeug.utils import secure_filename

_LOCK = threading.Lock()


def create_upload(root, name, size, kind, max_size):
    if kind not in ('image', 'zip'):
        raise BadRequest('Tipo de archivo no válido.')
    if not isinstance(size, int) or isinstance(size, bool) or not 0 < size <= max_size:
        raise BadRequest('El archivo está vacío o supera el tamaño máximo admitido por archivo.')
    filename = secure_filename(str(name or ''))[-100:]
    extensions = ('.jpg', '.jpeg', '.png', '.webp') if kind == 'image' else ('.zip',)
    if not filename.lower().endswith(extensions):
        raise BadRequest('Selecciona una imagen JPG, PNG o WebP.' if kind == 'image' else 'Selecciona un archivo ZIP.')
    upload_id = uuid.uuid4().hex
    folder = os.path.join(root, 'staged', upload_id)
    os.makedirs(folder)
    meta = dict(kind=kind, size=size, filename=upload_id[:12] + '_' + filename)
    with open(os.path.join(folder, 'meta.json'), 'w', encoding='utf-8') as stream:
        json.dump(meta, stream)
    with open(os.path.join(folder, meta['filename']), 'wb'):
        pass
    return upload_id


def get_upload(root, upload_id, kind=None, complete=False):
    if not isinstance(upload_id, str) or not re.fullmatch(r'[a-f0-9]{32}', upload_id):
        raise BadRequest('Identificador de carga no válido.')
    folder = os.path.join(root, 'staged', upload_id)
    try:
        with open(os.path.join(folder, 'meta.json'), encoding='utf-8') as stream:
            meta = json.load(stream)
        path = os.path.join(folder, meta['filename'])
        received = os.path.getsize(path)
    except FileNotFoundError:
        raise NotFound('La carga no existe. Vuelve a seleccionar el archivo.') from None
    if kind is not None and meta['kind'] != kind:
        raise BadRequest('El archivo cargado no corresponde a esta operación.')
    if complete and received != meta['size']:
        raise Conflict('La carga todavía no está completa. Espera a que terminen de subir los archivos.')
    return meta, path, received


def append_chunk(root, upload_id, offset, data):
    with _LOCK:
        meta, path, received = get_upload(root, upload_id)
        if offset < 0 or not data or offset + len(data) > meta['size']:
            raise BadRequest('Fragmento de archivo no válido.')
        if offset < received:
            # Reintento tras perder una respuesta: nunca duplicar los bytes.
            with open(path, 'rb') as stream:
                stream.seek(offset)
                identical = stream.read(len(data)) == data
            if not identical:
                raise Conflict('El fragmento reenviado no coincide con el archivo guardado.')
        elif offset == received:
            with open(path, 'ab') as stream:
                stream.write(data)
            received += len(data)
        else:
            raise Conflict('Falta un fragmento anterior. Vuelve a intentar la carga.')
        return dict(received=received, size=meta['size'], complete=received == meta['size'])
