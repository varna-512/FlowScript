def generate(program):
    code=[]; temp=0; label=0; loops=[]
    def fresh(prefix='L'):
        nonlocal label
        label+=1; return f'{prefix}{label}'
    def expr(n):
        nonlocal temp
        if n is None:return ''
        if n.kind=='literal': return n.value
        if n.kind=='variable': return n.name
        if n.kind=='call':
            args=[expr(a) for a in n.args]; code.append(f'CALL {n.name}, {", ".join(args)}'); temp+=1; return f't{temp}'
        if n.kind=='unary':
            a=expr(n.operand); temp+=1; t=f't{temp}'; code.append(f'{t} = {n.op} {a}'); return t
        a=expr(n.left); b=expr(n.right); temp+=1; t=f't{temp}'; code.append(f'{t} = {a} {n.op} {b}'); return t
    def block(stmts):
        for s in stmts:
            if s.kind=='function':
                code.append(f'FUNCTION {s.name}({", ".join(s.params)})'); block(s.body); code.append('END FUNCTION')
            elif s.kind=='assign': code.append(f'{s.name} = {expr(s.expr)}')
            elif s.kind=='input': code.append(f'INPUT {s.name}')
            elif s.kind=='print': code.append('PRINT '+', '.join(expr(v) for v in s.values))
            elif s.kind=='if':
                end=fresh(); branches=[(s.condition,s.then)]+[(b['condition'],b['body']) for b in s.elifs]
                for cond,body in branches:
                    yes,no=fresh(),fresh(); c=expr(cond); code.extend([f'IF {c} GOTO {yes}',f'GOTO {no}',f'{yes}:']); block(body); code.extend([f'GOTO {end}',f'{no}:'])
                block(s.fields['else']); code.append(f'{end}:')
            elif s.kind=='while':
                test,body,end=fresh(),fresh(),fresh(); code.append(f'{test}:'); c=expr(s.condition); code.extend([f'IF {c} GOTO {body}',f'GOTO {end}',f'{body}:']); loops.append((end,test)); block(s.body); loops.pop(); code.extend([f'GOTO {test}',f'{end}:'])
            elif s.kind=='for':
                test,body,increment,end=fresh(),fresh(),fresh(),fresh(); start=expr(s.start); finish=expr(s.end); code.extend([f'{s.name} = {start}',f'{test}:',f'IF {s.name} < {finish} GOTO {body}',f'GOTO {end}',f'{body}:']); loops.append((end,increment)); block(s.body); loops.pop(); code.extend([f'{increment}:',f'{s.name} = {s.name} + 1',f'GOTO {test}',f'{end}:'])
            elif s.kind=='break' and loops: code.append(f'GOTO {loops[-1][0]}')
            elif s.kind=='continue' and loops: code.append(f'GOTO {loops[-1][1]}')
            elif s.kind=='return': code.append('RETURN'+(f' {expr(s.expr)}' if s.expr else ''))
    block(program.body); return code
