import unittest
from backend.app import app

class ApiTests(unittest.TestCase):
    def setUp(self): self.client=app.test_client()
    def test_health_and_frontend_has_only_three_sections(self):
        self.assertEqual(self.client.get('/api/health').status_code,200)
        response=self.client.get('/'); self.assertEqual(response.status_code,200); page=response.get_data(as_text=True); response.close()
        for section in ('Source','Compiler Results','Flowchart Generation'): self.assertIn(section,page)
        for removed in ('Intermediate code','Symbol Table','Output console','Execute</button>'): self.assertNotIn(removed,page)
        for stage in ('lexical','syntax','semantic','intermediate','flowchart'):
            self.assertIn(f'data-stage="{stage}"',page)
            self.assertIn(f'id="{stage}-status"',page)
        script_response=self.client.get('/js/compiler-ui.js'); script=script_response.get_data(as_text=True); script_response.close()
        for result_field in ('data.tokens','data.ast','data.semantic','data.intermediate_code','data.flowchart'):
            self.assertIn(result_field,script)
        app_response=self.client.get('/js/app.js'); app_script=app_response.get_data(as_text=True); app_response.close()
        self.assertIn('renderCompilerResults(data)',app_script); self.assertIn('showFlowchart(data.flowchart)',app_script)
        self.assertNotIn('executeSource',app_script)
    def test_compile_and_execute_endpoint(self):
        source='START\nx = 20 + 10\nPRINT x\nEND'
        compiled=self.client.post('/api/compile',json={'source_code':source}).json
        self.assertTrue(compiled['success']); self.assertTrue(compiled['intermediate_code']); self.assertIn('flowchart TD',compiled['flowchart'])
        self.assertTrue(all(compiled['stages'][stage]['valid'] for stage in ('lexical','syntax','semantic','intermediate','flowchart')))
        self.assertEqual(compiled['ast']['kind'],'program'); self.assertEqual(compiled['tokens'][0]['value'],'START')
        result=self.client.post('/api/execute',json={'source_code':source}); self.assertEqual(result.json['output'],'30')
    def test_failed_stage_responses_retain_actual_prior_results(self):
        syntax=self.client.post('/api/compile',json={'source_code':'START\na =\nEND'}).json
        self.assertFalse(syntax['stages']['syntax']['valid']); self.assertTrue(syntax['stages']['lexical']['valid'])
        semantic=self.client.post('/api/compile',json={'source_code':'START\nPRINT missing\nEND'}).json
        self.assertTrue(semantic['stages']['syntax']['valid']); self.assertFalse(semantic['stages']['semantic']['valid'])
        self.assertEqual(semantic['ast']['kind'],'program'); self.assertIn('Undefined variable',semantic['errors'][0]['message'])
    def test_compile_failure_blocks_run(self):
        result=self.client.post('/api/execute',json={'source_code':'START\nPRINT missing\nEND'})
        self.assertFalse(result.json['success']); self.assertEqual(result.json['output'],'')
        self.assertEqual(result.json['errors'][0]['phase'],'semantic')

if __name__=='__main__': unittest.main()
