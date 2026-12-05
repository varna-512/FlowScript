from .symbol_table import SymbolTable

def analyze(program):
    table=SymbolTable(); errors=[]; functions={}
    def error(line,msg): errors.append({'phase':'semantic','line':line,'message':msg})
    def collect(stmts,top_level=True):
        for s in stmts:
            if s.kind=='function':
                if not top_level: error(s.line,'FUNCTION definitions must be at program level')
                if s.name in functions: error(s.line,f"Function '{s.name}' is already defined")
                else: functions[s.name]=s
            if s.kind=='if':
                collect(s.then,False)
                for b in s.elifs: collect(b['body'],False)
                collect(s.fields['else'],False)
            elif s.kind in ('while','for'): collect(s.body,False)
            elif s.kind=='function': collect(s.body,False)
    collect(program.body)
    def expr(n,scope):
        if n is None:return 'unknown'
        if n.kind=='literal': return {'NUMBER':'FLOAT' if '.' in n.value else 'INTEGER','STRING':'STRING','BOOLEAN':'BOOLEAN'}[n.literal_type]
        if n.kind=='variable':
            if n.name not in scope: error(n.line,f"Undefined variable '{n.name}'"); return 'unknown'
            return scope[n.name]
        if n.kind=='call':
            args=[expr(a,scope) for a in n.args]
            if n.name not in functions: error(n.line,f"Undefined function '{n.name}'"); return 'unknown'
            fn=functions[n.name]
            if len(args)!=len(fn.params): error(n.line,f"Function '{n.name}' expects {len(fn.params)} argument(s), got {len(args)}")
            return 'unknown'
        if n.kind=='unary':
            typ=expr(n.operand,scope)
            if n.op=='NOT':
                if typ not in ('BOOLEAN','unknown'): error(n.line,'NOT requires a boolean operand')
                return 'BOOLEAN'
            if typ not in ('INTEGER','FLOAT','unknown'): error(n.line,'Unary minus requires a number')
            return typ
        a=expr(n.left,scope); b=expr(n.right,scope)
        if n.op in ('AND','OR'):
            if a not in ('BOOLEAN','unknown') or b not in ('BOOLEAN','unknown'): error(n.line,f'{n.op} requires boolean operands')
            return 'BOOLEAN'
        if n.op in ('+','-','*','/','%'):
            if n.op=='+' and a==b=='STRING': return 'STRING'
            if a not in ('INTEGER','FLOAT','unknown') or b not in ('INTEGER','FLOAT','unknown'): error(n.line,f'Operator {n.op} requires numeric operands'); return 'unknown'
            return 'FLOAT' if n.op=='/' or 'FLOAT' in (a,b) else 'INTEGER'
        if a!='unknown' and b!='unknown' and not (a==b or {a,b}<={'INTEGER','FLOAT'}): error(n.line,'Comparison operands must have compatible types')
        if n.op in ('<','>','<=','>=') and (a=='BOOLEAN' or b=='BOOLEAN'): error(n.line,'Ordered comparisons require numeric or string operands')
        return 'BOOLEAN'
    def block(stmts,scope,loop=0,in_function=False):
        for s in stmts:
            if s.kind=='assign':
                typ=expr(s.expr,scope); scope[s.name]=typ; table.declare(s.name,s.line,typ); table.set(s.name,None,typ)
            elif s.kind=='input':
                scope.setdefault(s.name,'unknown'); table.declare(s.name,s.line,scope[s.name])
            elif s.kind=='print':
                for v in s.values: expr(v,scope)
            elif s.kind=='if':
                conditions=[(s.condition,s.line)]+[(b['condition'],b['line']) for b in s.elifs]
                for c,line in conditions:
                    typ=expr(c,scope)
                    if typ not in ('BOOLEAN','unknown'): error(line,'IF/ELIF condition must be boolean')
                branches=[s.then]+[b['body'] for b in s.elifs]+[s.fields['else']]
                scopes=[]
                for body in branches:
                    inner=dict(scope); block(body,inner,loop,in_function); scopes.append(inner)
                for name in scope:
                    if any(inner.get(name)!=scopes[0].get(name) for inner in scopes[1:]): scope[name]='unknown'
            elif s.kind=='while':
                typ=expr(s.condition,scope)
                if typ not in ('BOOLEAN','unknown'): error(s.line,'WHILE condition must be boolean')
                block(s.body,dict(scope),loop+1,in_function)
            elif s.kind=='for':
                for typ in (expr(s.start,scope),expr(s.end,scope)):
                    if typ not in ('INTEGER','unknown'): error(s.line,'FOR bounds must be integers')
                inner=dict(scope); inner[s.name]='INTEGER'; table.declare(s.name,s.line,'INTEGER'); block(s.body,inner,loop+1,in_function)
            elif s.kind=='break' or s.kind=='continue':
                if loop==0: error(s.line,f'{s.kind.upper()} outside a loop')
            elif s.kind=='return':
                if not in_function: error(s.line,'RETURN outside a function')
                expr(s.expr,scope)
            elif s.kind=='function':
                inner={p:'unknown' for p in s.params}; block(s.body,inner,0,True)
    block(program.body,{},0,False)
    return errors,table
