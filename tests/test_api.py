import unittest
from backend.app import app

class ApiTests(unittest.TestCase):
    def setUp(self): self.client=app.test_client()
    def test_health_and_frontend_has_only_three_sections(self):
        self.assertEqual(self.client.get('/api/health').status_code,200)
        response=self.client.get('/'); self.assertEqual(response.status_code,200); page=response.get_data(as_text=True); response.close()
        for section in ('Source','Flowchart','Console Results'): self.assertIn(section,page)
        for removed in ('Intermediate code','Symbol Table','Output console','Execute</button>'): self.assertNotIn(removed,page)
    def test_compile_and_execute_endpoint(self):
        source='START\nx = 20 + 10\nPRINT x\nEND'
        compiled=self.client.post('/api/compile',json={'source_code':source}).json
        self.assertTrue(compiled['success']); self.assertTrue(compiled['intermediate_code']); self.assertIn('flowchart TD',compiled['flowchart'])
        result=self.client.post('/api/execute',json={'source_code':source}); self.assertEqual(result.json['output'],'30')
    def test_compile_failure_blocks_run(self):
        result=self.client.post('/api/execute',json={'source_code':'START\nPRINT missing\nEND'})
        self.assertFalse(result.json['success']); self.assertEqual(result.json['output'],'')
        self.assertEqual(result.json['errors'][0]['phase'],'semantic')

if __name__=='__main__': unittest.main()
