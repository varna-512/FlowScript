import unittest
from backend.lexer import tokenize, LexError, KEYWORDS

class LexerTests(unittest.TestCase):
    def test_keyword_and_assignment_tokens(self):
        self.assertEqual([t.type for t in tokenize('a = 12')[:-1]],['IDENTIFIER','OPERATOR','NUMBER'])
        self.assertEqual(KEYWORDS,{'START','END','INPUT','PRINT','IF','ELIF','ELSE','FOR','WHILE','FUNCTION','RETURN','BREAK','CONTINUE'})
    def test_strings_and_operators(self):
        self.assertEqual([t.type for t in tokenize('PRINT "Hello World"')[:-1]],['KEYWORD','STRING'])
        self.assertEqual([t.value for t in tokenize('a >= 2 AND b != 3')[:-1] if t.type=='OPERATOR'],['>=','!='])
    def test_bad_character(self):
        with self.assertRaises(LexError): tokenize('a = $')

if __name__=='__main__': unittest.main()
