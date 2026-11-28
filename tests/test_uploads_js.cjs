/* Prueba del cliente real con fetch simulado: muchos archivos y reintento de fragmento. */
const assert = require('node:assert/strict');
const uploads = require('../static/uploads.js');

async function main() {
    const stored = new Map();
    let retried = false;
    let nextId = 0;
    global.fetch = async (url, options) => {
        if (url === '/upload/start') {
            const meta = JSON.parse(options.body);
            const id = String(++nextId);
            stored.set(id, { meta, bytes: [] });
            return Response.json({ upload_id: id, chunk_bytes: 3 });
        }
        if (url.startsWith('/upload/')) {
            const parsed = new URL(url, 'http://localhost');
            const upload = stored.get(parsed.pathname.split('/').at(-1));
            const offset = Number(parsed.searchParams.get('offset'));
            const bytes = Array.from(new Uint8Array(await options.body.arrayBuffer()));
            assert(bytes.length <= 3);
            if (offset === upload.bytes.length) upload.bytes.push(...bytes);
            else assert.deepEqual(upload.bytes.slice(offset, offset + bytes.length), bytes);
            // La respuesta se pierde después de guardar el primer fragmento.
            if (!retried) { retried = true; throw new TypeError('conexión interrumpida'); }
            return Response.json({ received: upload.bytes.length });
        }
        if (url === '/batch_scan') {
            const payload = JSON.parse(options.body);
            assert.equal(payload.upload_ids.length, 1001);
            assert.equal(payload.start_index, '1');
            for (const id of payload.upload_ids) assert.deepEqual(stored.get(id).bytes, [1, 2, 3, 4, 5]);
            return Response.json({ processed: 1001, batch_id: 'un_solo_lote' });
        }
        if (url === '/pack_ingest') return Response.json({ total: 1 });
        throw new Error('Ruta inesperada: ' + url);
    };
    const files = Array.from({ length: 1001 }, (_, i) => new File([new Uint8Array([1, 2, 3, 4, 5])], `foto_${i}.jpg`));
    const result = await uploads.uploadImages(files, { start_index: '1' });
    assert.equal(result.processed, 1001);
    assert.equal(retried, true);
    assert.equal((await uploads.uploadZip(new File(['zip grande'], 'lote.zip'))).total, 1);
    global.fetch = async () => new Response('The data value transmitted exceeds the capacity limit.', { status: 413 });
    await assert.rejects(() => uploads.requestJSON('/otro'), /Recarga la página/);
    console.log('OK: 1001 archivos, fragmentos, reintento sin duplicación y error 413 en español.');
}
main().catch(error => { console.error(error); process.exitCode = 1; });
