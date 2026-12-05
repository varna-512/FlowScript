import unittest
from backend.parser import parse, ParseError

class ParserTests(unittest.TestCase):
    def test_valid(self): self.assertEqual(parse('START\nPRINT 2\nEND').body[0].kind,'print')
    def test_invalid_assignment(self):
        with self.assertRaises(ParseError): parse('START\na =\nEND')
    def test_expression_cannot_continue_on_next_line(self):
        with self.assertRaises(ParseError): parse('START\na = 1\n+ 2\nEND')
    def test_explicit_end_block_syntax(self):
        self.assertEqual(parse('START\nIF TRUE\nPRINT 1\nEND\nEND').body[0].kind,'if')

if __name__=='__main__': unittest.main()
