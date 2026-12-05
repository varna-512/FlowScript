class RuntimeErrorFlow(Exception): pass
class _Break(Exception): pass
class _Continue(Exception): pass
class _Return(Exception):
    def __init__(self,value=None): self.value=value

def execute(program,inputs=None,max_steps=10000):
    values={}; inputs=inputs or {}; output=[]; steps=[0]; functions={}
    def tick():
        steps[0]+=1
        if steps[0]>max_steps: raise RuntimeErrorFlow('Execution step limit exceeded')
    def ev(n,scope):
        if n is None:return None
        if n.kind=='literal':
            if n.literal_type=='STRING':
                raw=n.value[1:-1]; return raw.replace('\\n','\n').replace('\\t','\t').replace('\\"','"').replace("\\'", "'").replace('\\\\','\\')
            if n.literal_type=='BOOLEAN': return n.value.upper()=='TRUE'
            return float(n.value) if '.' in n.value else int(n.value)
        if n.kind=='variable':
            if n.name not in scope: raise RuntimeErrorFlow(f"No value supplied for '{n.name}'")
            return scope[n.name]
        if n.kind=='call':
            args=[ev(a,scope) for a in n.args]; fn=functions[n.name]; local=dict(zip(fn.params,args))
            try: run(fn.body,local,True)
            except _Return as result:return result.value
            return None
        if n.kind=='unary':
            value=ev(n.operand,scope); return not value if n.op=='NOT' else -value
        a=ev(n.left,scope); op=n.op
        if op=='AND': return bool(a) and bool(ev(n.right,scope))
        if op=='OR': return bool(a) or bool(ev(n.right,scope))
        b=ev(n.right,scope)
        try:
            if op=='+': return a+b
            if op=='-': return a-b
            if op=='*': return a*b
            if op=='/': return a/b
            if op=='%': return a%b
            return {'==':a==b,'!=':a!=b,'<':a<b,'>':a>b,'<=':a<=b,'>=':a>=b}[op]
        except ZeroDivisionError: raise RuntimeErrorFlow('Division by zero')
        except (TypeError,ValueError) as e: raise RuntimeErrorFlow(f'Invalid operation: {e}')
    def run(stmts,scope,in_function=False):
        for s in stmts:
            tick()
            if s.kind=='function': functions.setdefault(s.name,s)
            elif s.kind=='assign': scope[s.name]=ev(s.expr,scope)
            elif s.kind=='input':
                if s.name not in inputs: raise RuntimeErrorFlow(f"Missing input for '{s.name}'")
                raw=inputs[s.name]
                if not isinstance(raw,(str,int,float,bool)): raise RuntimeErrorFlow(f"Invalid input for '{s.name}'")
                scope[s.name]=raw
            elif s.kind=='print': output.append(' '.join(str(ev(v,scope)) for v in s.values))
            elif s.kind=='if':
                branch=s.then if ev(s.condition,scope) else None
                if branch is None:
                    for alt in s.elifs:
                        if ev(alt['condition'],scope): branch=alt['body']; break
                if branch is None: branch=s.fields['else']
                run(branch,scope,in_function)
            elif s.kind=='while':
                while ev(s.condition,scope):
                    tick()
                    try: run(s.body,scope,in_function)
                    except _Continue: continue
                    except _Break: break
            elif s.kind=='for':
                start=ev(s.start,scope); end=ev(s.end,scope)
                if isinstance(start,bool) or isinstance(end,bool) or not isinstance(start,int) or not isinstance(end,int): raise RuntimeErrorFlow('FOR bounds must be integers')
                value=start
                while value<end:
                    tick(); scope[s.name]=value
                    try: run(s.body,scope,in_function)
                    except _Continue: value+=1; continue
                    except _Break: break
                    value+=1
            elif s.kind=='break': raise _Break()
            elif s.kind=='continue': raise _Continue()
            elif s.kind=='return': raise _Return(ev(s.expr,scope))
    for s in program.body:
        if s.kind=='function': functions[s.name]=s
    run(program.body,values)
    return {'output':'\n'.join(output),'variables':values,'status':'completed','steps':steps[0]}
