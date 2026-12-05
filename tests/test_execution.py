import unittest
from backend.parser import parse
from backend.semantic import analyze
from backend.executor import execute
from backend.intermediate import generate

def run(source,inputs=None):
    program=parse(source); errors,_=analyze(program)
    if errors: raise AssertionError(errors)
    return execute(program,inputs)

class ExecutionTests(unittest.TestCase):
    def test_basic_assignments_and_arithmetic(self):
        self.assertEqual(run('START\na=10\nb=20\nsum=a+b\nPRINT sum\nEND')['output'],'30')
    def test_input_print_and_strings(self):
        self.assertEqual(run('START\nINPUT value\nPRINT "Result:", value\nPRINT "Hello World"\nEND',{'value':7})['output'],'Result: 7\nHello World')
    def test_if_elif_else_and_multiple_elif(self):
        src='START\nn=3\nIF n==1\nPRINT "one"\nELIF n==2\nPRINT "two"\nELIF n==3\nPRINT "three"\nELSE\nPRINT "other"\nEND\nEND'
        self.assertEqual(run(src)['output'],'three')
    def test_nested_if(self):
        self.assertEqual(run('START\nx=2\nIF x>0\nIF x==2\nPRINT "ok"\nEND\nEND\nEND')['output'],'ok')
    def test_while_loop(self):
        self.assertEqual(run('START\ni=1\nWHILE i<=3\nPRINT i\ni=i+1\nEND\nEND')['output'],'1\n2\n3')
    def test_for_loop_is_end_exclusive(self):
        self.assertEqual(run('START\nFOR i IN RANGE(1, 4)\nPRINT i\nEND\nEND')['output'],'1\n2\n3')
    def test_nested_for_and_while(self):
        src='START\ni=0\nWHILE i<2\nFOR j IN RANGE(1, 3)\nPRINT j\nEND\ni=i+1\nEND\nEND'
        self.assertEqual(run(src)['output'],'1\n2\n1\n2')
    def test_nested_while_continue_inside_if(self):
        src='START\ni=0\nWHILE i<3\ni=i+1\nIF i==2\nCONTINUE\nEND\nPRINT i\nEND\nEND'
        self.assertEqual(run(src)['output'],'1\n3')
    def test_break_and_continue(self):
        src='START\nFOR i IN RANGE(0, 8)\nIF i==2\nCONTINUE\nEND\nIF i==5\nBREAK\nEND\nPRINT i\nEND\nEND'
        self.assertEqual(run(src)['output'],'0\n1\n3\n4')
    def test_nested_loop_break_is_nearest(self):
        src='START\nFOR i IN RANGE(0, 3)\nFOR j IN RANGE(0, 3)\nBREAK\nEND\nPRINT i\nEND\nEND'
        self.assertEqual(run(src)['output'],'0\n1\n2')
    def test_function_arguments_return_and_early_return(self):
        src='START\nFUNCTION add(a,b)\nIF a<0\nRETURN 0\nEND\nRETURN a+b\nEND\nPRINT add(10,20)\nPRINT add(-1,9)\nEND'
        self.assertEqual(run(src)['output'],'30\n0')
    def test_ir_has_control_flow(self):
        self.assertTrue(any('GOTO' in line for line in generate(parse('START\nWHILE TRUE\nBREAK\nEND\nEND'))))
