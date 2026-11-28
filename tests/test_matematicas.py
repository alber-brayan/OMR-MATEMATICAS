"""Recorre los cinco grados con claves distintas y exportaciones reales."""
import io
from pathlib import Path
import zipfile
import unittest

import cv2
import pymupdf
from openpyxl import load_workbook

from domain import LEVELS, SECTORS, level
from tests import test_fisma as workflow
photo = workflow.photo


class MathematicsTests(unittest.TestCase):
    setUp = workflow.WorkflowTests.setUp
    tearDown = workflow.WorkflowTests.tearDown

    def test_all_five_grades_choose_their_own_key_and_export(self):
        keys = []
        images = []
        for grade_index, grade in enumerate(LEVELS):
            for type_index, kind in enumerate(SECTORS):
                answers = ['ABCDE'[(i + grade_index + type_index) % 5] for i in range(13)]
                keys.append({'Salon': grade, 'Curso': kind,
                             **{f'Q{i+1}': value for i, value in enumerate(answers)}})
                marked = answers.copy()
                marked[10] = 'ABCDE'[('ABCDE'.index(marked[10]) + 1) % 5]
                marked[11] = '-'
                ok, encoded = cv2.imencode('.jpg', photo(13, 5, marked,
                    nivel=grade_index, tipo=type_index, distort=True))
                self.assertTrue(ok)
                images.append((io.BytesIO(encoded.tobytes()), f'grado_{grade_index+1}_{kind}.jpg'))
        self.assertEqual(self.client.post('/save_keys', json=keys).status_code, 200)
        response = self.client.post('/batch_scan', data={'images': images,
            'salon': '1°', 'curso': 'Publico', 'read_categories': '1'})
        self.assertEqual(response.status_code, 200, response.json)
        data = response.json
        self.assertEqual(data['errors'], [])
        self.assertEqual(data['processed'], 10)
        self.assertEqual([(r['salon'], r['curso']) for r in data['results']],
                         [(g, k) for g in LEVELS for k in SECTORS])
        for row in data['results']:
            self.assertEqual((row['buenas'], row['malas'], row['en_blanco']), (11, 1, 1))
            self.assertEqual(len(row['answers']), 13)
        with self.client.get(data['download_pdf_url']) as pdf:
            with pymupdf.open(stream=pdf.data, filetype='pdf') as document:
                self.assertEqual(len(document), 11)
        with self.client.get('/download_report') as report:
            workbook = load_workbook(io.BytesIO(report.data))
        self.assertEqual(set(workbook.sheetnames), {'Detalle General', *LEVELS})
        for grade in LEVELS:
            self.assertEqual(workbook[grade].max_row, 3)
            headers = [c.value for c in workbook[grade][1]]
            self.assertIn('Q13', headers)
            self.assertNotIn('Q14', headers)
        workbook.close()

    def test_degree_aliases_and_old_physics_pack(self):
        from omr_pack import parse_rel_path
        for i, grade in enumerate(LEVELS, 1):
            for alias in (grade, f'{i}º', f'Grado {i}', f'Sec {i}', str(i)):
                self.assertEqual(level(alias), grade)
                self.assertEqual(parse_rel_path(f'Lote/{alias}/Publico/foto.jpg'), (grade, 'Publico'))
        self.assertIsNone(level('Nivel VI'))
        packed = io.BytesIO()
        with zipfile.ZipFile(packed, 'w') as archive:
            archive.writestr('manifest.json', '{"sheet":{"questions":15,"alternatives":5}}')
            archive.writestr('1°/Publico/foto.jpg', b'example')
        response = self.client.post('/pack_ingest', data={'pack': (io.BytesIO(packed.getvalue()), 'Fisica.zip')})
        self.assertEqual(response.status_code, 409, response.json)
        self.assertEqual(response.json['required_profile'], {'num_questions': 13, 'num_alternatives': 5})
