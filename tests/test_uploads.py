"""Regresiones del error 413 con límites pequeños y archivos mayores al límite."""
import io
import zipfile
import unittest
from unittest.mock import patch

import cv2
import pymupdf

from tests import test_fisma as workflow
from upload_store import get_upload


class UploadTests(unittest.TestCase):
    setUp = workflow.WorkflowTests.setUp
    tearDown = workflow.WorkflowTests.tearDown
    keys = workflow.WorkflowTests.keys

    def stage(self, raw, name, kind):
        started = self.client.post('/upload/start', json={'name': name, 'size': len(raw), 'kind': kind})
        self.assertEqual(started.status_code, 200, started.json)
        upload_id = started.json['upload_id']
        step = started.json['chunk_bytes']
        for offset in range(0, len(raw), step):
            response = self.client.put(f'/upload/{upload_id}?offset={offset}', data=raw[offset:offset+step])
            self.assertEqual(response.status_code, 200, response.json)
        self.assertTrue(response.json['complete'])
        return upload_id

    def test_zip_larger_than_request_limit_uploads_without_recompression(self):
        with patch.dict(workflow.web.app.config, MAX_CONTENT_LENGTH=4096, UPLOAD_CHUNK_BYTES=2048):
            packed = io.BytesIO()
            with zipfile.ZipFile(packed, 'w', zipfile.ZIP_STORED) as archive:
                archive.writestr('3°/Publico/foto.jpg', b'photo' * 3000)
            raw = packed.getvalue()
            rejected = self.client.post('/pack_ingest', data={'pack': (io.BytesIO(raw), 'lote.zip')})
            self.assertEqual(rejected.status_code, 413)
            self.assertEqual(rejected.json['code'], 'upload_too_large')
            self.assertIn('por partes', rejected.json['error'])
            upload_id = self.stage(raw, 'lote.zip', 'zip')
            _, path, _ = get_upload(workflow.web.UPLOAD_FOLDER, upload_id, complete=True)
            with open(path, 'rb') as stream:
                self.assertEqual(stream.read(), raw)
            response = self.client.post('/pack_ingest', json={'upload_id': upload_id})
            self.assertEqual(response.status_code, 200, response.json)
            self.assertEqual(response.json['total'], 1)
            self.assertEqual((response.json['lots'][0]['salon'], response.json['lots'][0]['curso']), ('3°', 'Publico'))

    def test_fragment_retry_does_not_duplicate_bytes_and_incomplete_load_is_rejected(self):
        started = self.client.post('/upload/start', json={'name': 'foto.jpg', 'size': 8, 'kind': 'image'}).json
        upload_id = started['upload_id']
        first = self.client.put(f'/upload/{upload_id}?offset=0', data=b'1234')
        self.assertEqual(first.status_code, 200)
        retry = self.client.put(f'/upload/{upload_id}?offset=0', data=b'1234')
        self.assertEqual(retry.json['received'], 4)
        self.assertEqual(self.client.put(f'/upload/{upload_id}?offset=0', data=b'XXXX').status_code, 409)
        self.assertEqual(self.client.post('/scan', json={'upload_id': upload_id, 'salon': '1°', 'curso': 'Publico'}).status_code, 409)
        final = self.client.put(f'/upload/{upload_id}?offset=4', data=b'5678')
        self.assertTrue(final.json['complete'])
        self.assertEqual(self.client.post('/batch_scan', json={'upload_ids': ['../archivo'], 'salon': '1°', 'curso': 'Publico'}).status_code, 400)

    def test_staged_photos_keep_order_manual_categories_and_one_export(self):
        self.client.post('/save_keys', json=self.keys())
        image = workflow.photo(13, 5, ['ABCDE'[i % 5] for i in range(13)], nivel=None, tipo=None)
        ok, encoded = cv2.imencode('.jpg', image)
        self.assertTrue(ok)
        raw = encoded.tobytes()
        with patch.dict(workflow.web.app.config, MAX_CONTENT_LENGTH=32768, UPLOAD_CHUNK_BYTES=16384):
            self.assertGreater(len(raw), workflow.web.app.config['MAX_CONTENT_LENGTH'])
            ids = [self.stage(raw, 'misma_foto.jpg', 'image') for _ in range(2)]
            single = self.client.post('/scan', json={'upload_id': ids[0], 'salon': '2°', 'curso': 'Privado', 'read_categories': '0'})
            self.assertEqual(single.status_code, 200, single.json)
            self.assertEqual(single.json['buenas'], 13)
            response = self.client.post('/batch_scan', json={'upload_ids': ids, 'salon': '2°',
                'curso': 'Privado', 'read_categories': '0', 'start_index': 5})
            self.assertEqual(response.status_code, 200, response.json)
            data = response.json
            self.assertEqual(data['errors'], [])
            self.assertEqual(data['processed'], 2)
            self.assertEqual([r['student_name'] for r in data['results']], ['Est 05', 'Est 06'])
            self.assertEqual([r['buenas'] for r in data['results']], [13, 13])
            self.assertEqual(len({r['graded_image_url'] for r in data['results']}), 2)
            with self.client.get(data['download_pdf_url']) as response_pdf:
                with pymupdf.open(stream=response_pdf.data, filetype='pdf') as document:
                    self.assertEqual(len(document), 3)
            with self.client.get('/download_report') as report:
                self.assertEqual(report.status_code, 200)
