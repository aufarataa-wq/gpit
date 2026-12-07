import json,tempfile,unittest
from pathlib import Path
from gpit.data import approved_source,ConversationDataset,load_approved_text,load_conversations
from gpit.tokenizer import GPITTokenizer

class DatasetApprovalTests(unittest.TestCase):
    def make_source(self,root,approved=True,scope=None,purpose='conversational_sft'):
        data=root/'conversations.jsonl'; data.write_text(json.dumps({'messages':[{'role':'user','content':'Hai, apa kabar?'},{'role':'assistant','content':'Baik, terima kasih. Ada yang bisa saya bantu?'}]})+'\n',encoding='utf-8')
        manifest=root/'manifest.json'; manifest.write_text(json.dumps({'sources':[{'path':str(data),'purpose':purpose,'origin':'test fixture','license':'test-only','evidence':'test evidence','reviewed_by':'test reviewer','reviewer_role':'qualified_adult','permission_scope':scope or ['model_training'],'approved':approved}]}),encoding='utf-8')
        return data,manifest
    def test_unapproved_source_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            data,manifest=self.make_source(Path(folder),False)
            with self.assertRaises(PermissionError): approved_source(data,manifest,'conversational_sft')
    def test_training_scope_is_required(self):
        with tempfile.TemporaryDirectory() as folder:
            data,manifest=self.make_source(Path(folder),True,['research'])
            with self.assertRaises(PermissionError): approved_source(data,manifest,'conversational_sft')
    def test_approved_source_passes_all_gates(self):
        with tempfile.TemporaryDirectory() as folder:
            data,manifest=self.make_source(Path(folder))
            self.assertEqual(approved_source(data,manifest,'conversational_sft'),data.resolve())
    def test_pretraining_loader_excludes_conversation_jsonl(self):
        with tempfile.TemporaryDirectory() as folder:
            root=Path(folder); corpus=root/'corpus.txt'; corpus.write_text('A broad general language corpus. '*20,encoding='utf-8')
            chats=root/'chats.jsonl'; chats.write_text('{\"messages\":[{\"role\":\"user\",\"content\":\"Hai\"},{\"role\":\"assistant\",\"content\":\"Halo\"}]}\\n',encoding='utf-8')
            rows=[]
            for path,purpose in ((corpus,'pretraining'),(chats,'conversational_sft')):
                rows.append({'path':str(path),'purpose':purpose,'origin':'test fixture','license':'test-only','evidence':'test evidence','reviewed_by':'test reviewer','reviewer_role':'qualified_adult','permission_scope':['model_training'],'approved':True})
            manifest=root/'manifest.json'; manifest.write_text(json.dumps({'sources':rows}),encoding='utf-8')
            loaded=load_approved_text(manifest)
            self.assertIn('broad general language corpus',loaded)
            self.assertNotIn('messages',loaded)
    def test_load_conversations_requires_sft_purpose(self):
        with tempfile.TemporaryDirectory() as folder:
            data,manifest=self.make_source(Path(folder))
            rows=load_conversations(data,manifest)
            self.assertEqual(rows[0][-1]['role'],'assistant')
    def test_conversation_dataset_masks_user_prompt(self):
        with tempfile.TemporaryDirectory() as folder:
            text=('Halo, apa kabar? Saya baik. ' * 50); tokenizer=GPITTokenizer.train(text,Path(folder)/'tokenizer.model',vocab_size=128)
            rows=[[{'role':'user','content':'Apa kabar?'},{'role':'assistant','content':'Saya baik.'}]]; ds=ConversationDataset(rows,tokenizer,64); _,y=ds[0]
            self.assertTrue((y!=-100).any()); self.assertTrue((y==-100).any())
if __name__=='__main__': unittest.main()
