/* Transfiere los bytes originales en fragmentos; nunca recomprime las fotos. */
(function (root) {
    'use strict';

    async function requestJSON(url, options) {
        const response = await fetch(url, options);
        const raw = await response.text();
        let body;
        try { body = JSON.parse(raw); } catch (_) { body = {}; }
        if (!response.ok) {
            const message = response.status === 413
                ? 'El envío supera el límite permitido. Recarga la página para cargar los archivos por partes.'
                : body.error || `No se pudo completar la operación (HTTP ${response.status}).`;
            const error = new Error(message);
            error.status = response.status;
            error.data = body;
            throw error;
        }
        if (!raw || !Object.keys(body).length) throw new Error('El servidor devolvió una respuesta no válida.');
        return body;
    }

    function postJSON(url, data) {
        return requestJSON(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) });
    }

    async function uploadFile(file, kind, onProgress) {
        const started = await postJSON('/upload/start', { name: file.name, size: file.size, kind });
        const chunkSize = Number(started.chunk_bytes);
        if (!started.upload_id || !Number.isInteger(chunkSize) || chunkSize <= 0) {
            throw new Error('El servidor no pudo iniciar la carga.');
        }
        let offset = 0;
        while (offset < file.size) {
            const end = Math.min(offset + chunkSize, file.size);
            const fragment = file.slice(offset, end);
            let status;
            for (let attempt = 0; attempt < 3; attempt++) {
                try {
                    status = await requestJSON(`/upload/${started.upload_id}?offset=${offset}`, {
                        method: 'PUT', headers: { 'Content-Type': 'application/octet-stream' }, body: fragment
                    });
                    break;
                } catch (error) {
                    if (attempt === 2 || (error.status && error.status < 500)) throw error;
                    await new Promise(resolve => setTimeout(resolve, 300 * (attempt + 1)));
                }
            }
            if (!Number.isInteger(status.received) || status.received < end || status.received > file.size) {
                throw new Error('El servidor no confirmó el fragmento completo.');
            }
            offset = status.received;
            if (onProgress) onProgress({ loaded: offset, total: file.size, name: file.name, phase: 'upload' });
        }
        return started.upload_id;
    }

    async function uploadImages(files, fields, onProgress) {
        const list = Array.from(files);
        const total = list.reduce((sum, file) => sum + file.size, 0);
        const ids = [];
        let completedBytes = 0;
        for (let i = 0; i < list.length; i++) {
            ids.push(await uploadFile(list[i], 'image', state => {
                if (onProgress) onProgress({ ...state, loaded: completedBytes + state.loaded,
                    total, index: i + 1, files: list.length });
            }));
            completedBytes += list[i].size;
        }
        if (onProgress) onProgress({ phase: 'processing', loaded: total, total, files: list.length });
        return postJSON('/batch_scan', { ...fields, upload_ids: ids });
    }

    async function uploadZip(file, onProgress) {
        const id = await uploadFile(file, 'zip', onProgress);
        if (onProgress) onProgress({ phase: 'processing', loaded: file.size, total: file.size });
        return postJSON('/pack_ingest', { upload_id: id });
    }

    async function scanImage(file, fields, onProgress) {
        const id = await uploadFile(file, 'image', onProgress);
        return postJSON('/scan', { ...fields, upload_id: id });
    }

    const api = { uploadImages, uploadZip, scanImage, requestJSON };
    root.OMRUploads = api;
    if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(globalThis);
