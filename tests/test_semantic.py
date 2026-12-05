import unittest
from backend.parser import parse
from backend.semantic import analyze

class SemanticTests(unittest.TestCase):
    def test_assignments_and_input(self): self.assertEqual(analyze(parse('START\nINPUT value\nx=value+1\nPRINT x\nEND'))[0],[])
    def test_undefined_variable(self): self.assertIn('Undefined',analyze(parse('START\nPRINT value\nEND'))[0][0]['message'])
    def test_invalid_types(self):
        errors,_=analyze(parse('START\nx="a"-1\nEND')); self.assertTrue(any('numeric operands' in e['message'] for e in errors))

if __name__=='__main__': unittest.main()
