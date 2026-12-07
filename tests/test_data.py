import json
import tempfile
import unittest
from pathlib import Path

from gpit.data import approved_source

class DatasetApprovalTests(unittest.TestCase):
    def test_unapproved_source_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder); data=root/'corpus.txt'; data.write_text('sample corpus',encoding='utf-8')
            manifest=root/'manifest.json'
            manifest.write_text(json.dumps({'sources':[{'path':str(data),'origin':'test','license':'test license','evidence':'test evidence','reviewed_by':'reviewer','reviewer_role':'qualified_adult','permission_scope':['model_training'],'approved':False}]}),encoding='utf-8')
            with self.assertRaises(PermissionError): approved_source(data,manifest)

    def test_approved_source_requires_model_training_scope(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder); data=root/'corpus.txt'; data.write_text('sample corpus',encoding='utf-8')
            manifest=root/'manifest.json'
            manifest.write_text(json.dumps({'sources':[{'path':str(data),'origin':'test','license':'test license','evidence':'test evidence','reviewed_by':'reviewer','reviewer_role':'qualified_adult','permission_scope':['research'],'approved':True}]}),encoding='utf-8')
            with self.assertRaises(PermissionError): approved_source(data,manifest)

    def test_approved_source_passes_all_required_gates(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder); data=root/'corpus.txt'; data.write_text('sample corpus',encoding='utf-8')
            manifest=root/'manifest.json'
            manifest.write_text(json.dumps({'sources':[{'path':str(data),'origin':'test','license':'test license','evidence':'test evidence','reviewed_by':'reviewer','reviewer_role':'qualified_adult','permission_scope':['model_training'],'approved':True}]}),encoding='utf-8')
            self.assertEqual(approved_source(data,manifest),data.resolve())

if __name__=='__main__': unittest.main()
