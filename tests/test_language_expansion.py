import re
import unittest
from backend.app import compile_source
from backend.executor import execute
from backend.parser import parse
from backend.semantic import analyze
from backend.flowchart import generate

def checked(src):
    program=parse(src); errors,_=analyze(program)
    if errors: raise AssertionError(errors)
    return program

class LanguageTests(unittest.TestCase):
    def test_arithmetic_precedence_and_parentheses(self):
        self.assertEqual(execute(checked('START\nx=2+3*4\nPRINT (x-2)/2\nEND'))['output'],'6.0')
    def test_undefined_variable(self):
        errors,_=analyze(parse('START\nPRINT missing\nEND')); self.assertTrue(any('Undefined variable' in e['message'] and e['line']==2 for e in errors))
    def test_break_continue_return_outside_scope(self):
        for keyword in ('BREAK','CONTINUE','RETURN'):
            errors,_=analyze(parse(f'START\n{keyword}\nEND')); self.assertTrue(any(keyword in e['message'] for e in errors))
    def test_undefined_function_and_wrong_arity(self):
        errors,_=analyze(parse('START\nPRINT missing(1)\nEND')); self.assertTrue(any('Undefined function' in e['message'] for e in errors))
        src='START\nFUNCTION f(a,b)\nRETURN a\nEND\nPRINT f(1)\nEND'
        errors,_=analyze(parse(src)); self.assertTrue(any('expects 2' in e['message'] for e in errors))
    def test_invalid_syntax_and_block_termination(self):
        for src in ('START\na =\nEND','START\nIF TRUE\nPRINT 1\nEND','START\nWHILE TRUE\nEND'):
            result,_=compile_source(src); self.assertFalse(result['success']); self.assertTrue(result['errors'])
    def test_missing_start_and_end(self):
        for src in ('PRINT 1\nEND','START\nPRINT 1'):
            result,_=compile_source(src); self.assertFalse(result['success'])
    def test_flowchart_shapes_and_escaped_strings(self):
        src='START\nINPUT name\nIF name=="a&b"\nPRINT "Hello \\"World\\""\nELSE\nPRINT name\nEND\nEND'
        chart=generate(checked(src)); self.assertIn('[/"INPUT name"/]',chart); self.assertIn('{"name ==',chart); self.assertIn('PRINT',chart); self.assertIn('&amp;',chart); self.assertIn('&quot;',chart)
    def test_flowchart_loop_and_branch_edges(self):
        src='START\nFOR i IN RANGE(0, 4)\nIF i==1\nCONTINUE\nELIF i==3\nBREAK\nELSE\nPRINT i\nEND\nEND\nEND'
        chart=generate(checked(src)); self.assertIn('-->|YES|',chart); self.assertIn('-->|NO|',chart); self.assertIn('CONTINUE',chart); self.assertIn('BREAK',chart); self.assertIn('i = i + 1',chart)
        self.assertRegex(chart,r'N\d+ --> N\d+\n  N\d+ --> N\d+')
    def test_function_flow_separate_and_return_terminates_path(self):
        chart=generate(checked('START\nFUNCTION f(x)\nRETURN x\ny=4\nEND\nPRINT f(1)\nEND'))
        self.assertIn('subgraph FUNCTION_',chart); self.assertIn('[["FUNCTION f(x)"]]',chart); self.assertNotIn('y = 4',chart)
    def test_unique_nodes_and_valid_edge_references(self):
        chart=generate(checked('START\nx=1\nWHILE x<3\nIF x==2\nBREAK\nELSE\nx=x+1\nEND\nEND\nEND'))
        nodes=re.findall(r'^\s*(N\d+)(?:\[|\{|\()',chart,re.M); self.assertEqual(len(nodes),len(set(nodes)))
        ids=set(nodes)
        for source,dest in re.findall(r'^\s*(N\d+)\s+-->[^\n]*?(N\d+)\s*$',chart,re.M):
            self.assertIn(source,ids); self.assertIn(dest,ids)

    def test_nested_loop_control_targets_nearest_loop(self):
        chart=generate(checked('START\nFOR i IN RANGE(0, 4)\nWHILE i<2\nIF i==1\nCONTINUE\nEND\nBREAK\nEND\nEND\nEND'))
        break_id=re.search(r'\s+(N\d+)\["BREAK"\]',chart).group(1)
        while_exit=re.search(r'\s+(N\d+)\["After WHILE"\]',chart).group(1)
        self.assertIn(f'  {break_id} --> {while_exit}',chart)
        continue_id=re.search(r'\s+(N\d+)\["CONTINUE"\]',chart).group(1)
        condition_id=re.search(r'\s+(N\d+)\{"i &lt; 2"\}',chart).group(1)
        self.assertIn(f'  {continue_id} --> {condition_id}',chart)

    def test_empty_decision_paths_are_labelled(self):
        chart=generate(checked('START\nIF TRUE\nELSE\nEND\nEND'))
        self.assertRegex(chart,r'-->\|YES\| N\d+')
        self.assertRegex(chart,r'-->\|NO\| N\d+')

if __name__=='__main__': unittest.main()
