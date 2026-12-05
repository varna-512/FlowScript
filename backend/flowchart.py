import html

def generate(program):
    lines=['flowchart TD']; counter=0
    def node(label,shape='box'):
        nonlocal counter
        counter+=1; ident=f'N{counter}'; text=html.escape(str(label),quote=True).replace('&#x27;','&#39;').replace('\n','<br/>')
        syntax={'start':f'{ident}(["{text}"])','end':f'{ident}(["{text}"])','box':f'{ident}["{text}"]','diamond':f'{ident}{{"{text}"}}','io':f'{ident}[/"{text}"/]','function':f'{ident}[["{text}"]]'}
        lines.append('  '+syntax[shape]); return ident
    def edge(a,b,label=None): lines.append(f'  {a} -->'+(f'|{label}|' if label else '')+f' {b}')
    def exp(n):
        if n is None:return ''
        if n.kind=='literal':return n.value
        if n.kind=='variable':return n.name
        if n.kind=='call':return f"{n.name}({', '.join(exp(x) for x in n.args)})"
        if n.kind=='unary':return f'{n.op} {exp(n.operand)}'
        return f'{exp(n.left)} {n.op} {exp(n.right)}'
    def build(stmts,incoming,loop=None,return_target=None,incoming_label=None):
        exits=incoming; label=incoming_label
        for s in stmts:
            if not exits: break
            if s.kind=='function': continue
            if s.kind=='if':
                conds=[(s.condition,s.then)]+[(b['condition'],b['body']) for b in s.elifs]
                first=node(exp(conds[0][0]),'diamond')
                for p in exits: edge(p,first,label)
                normal=[]; empty_paths=[]
                for i,(condition,body) in enumerate(conds):
                    test=first if i==0 else node(exp(condition),'diamond')
                    if i>0: edge(false_test,test,'NO')
                    branch=build(body,[test],loop,return_target,'YES')
                    if body: normal.extend(branch)
                    else: empty_paths.append((test,'YES'))
                    false_test=test
                if s.fields['else']:
                    branch=build(s.fields['else'],[false_test],loop,return_target,'NO')
                    if s.fields['else']: normal.extend(branch)
                    else: empty_paths.append((false_test,'NO'))
                if not s.fields['else']: empty_paths.append((false_test,'NO'))
                if normal or empty_paths:
                    join=node('Merge','box')
                    for source,branch_label in empty_paths: edge(source,join,branch_label)
                    for p in normal: edge(p,join)
                    exits=[join]
                else: exits=[]
                label=None
            elif s.kind=='while':
                test=node(exp(s.condition),'diamond'); after=node('After WHILE','box')
                for p in exits: edge(p,test,label)
                edge(test,after,'NO'); ctx={'break':after,'continue':test}
                body=build(s.body,[test],ctx,return_target,'YES')
                for p in body: edge(p,test)
                if not s.body: edge(test,test,'YES')
                exits=[after]; label=None
            elif s.kind=='for':
                init=node(f'{s.name} = {exp(s.start)}','box'); test=node(f'{s.name} < {exp(s.end)}','diamond'); inc=node(f'{s.name} = {s.name} + 1','box'); after=node('After FOR','box')
                for p in exits: edge(p,init,label)
                edge(init,test); edge(test,after,'NO'); ctx={'break':after,'continue':inc}
                body=build(s.body,[test],ctx,return_target,'YES')
                for p in body: edge(p,inc)
                if not s.body: edge(test,inc,'YES')
                edge(inc,test); exits=[after]; label=None
            elif s.kind in ('break','continue'):
                n=node(s.kind.upper())
                for p in exits: edge(p,n,label)
                if loop: edge(n,loop[s.kind])
                exits=[]; label=None
            elif s.kind=='return':
                n=node('RETURN'+(f' {exp(s.expr)}' if s.expr else ''))
                for p in exits: edge(p,n,label)
                if return_target: edge(n,return_target)
                exits=[]; label=None
            else:
                if s.kind=='assign': text=f'{s.name} = {exp(s.expr)}'; shape='box'
                elif s.kind=='input': text=f'INPUT {s.name}'; shape='io'
                elif s.kind=='print': text='PRINT '+', '.join(exp(v) for v in s.values); shape='io'
                else: text=s.kind.upper(); shape='box'
                n=node(text,shape)
                for p in exits: edge(p,n,label)
                exits=[n]; label=None
        return exits
    start=node('START','start'); end=node('END','end')
    main=[s for s in program.body if s.kind!='function']; exits=build(main,[start])
    for p in exits: edge(p,end)
    for fn in (s for s in program.body if s.kind=='function'):
        lines.append(f'  subgraph FUNCTION_{counter+1}["FUNCTION {html.escape(fn.name)}"]')
        fs=node(f'FUNCTION {fn.name}({", ".join(fn.params)})','function'); fe=node('Function end','end')
        exits=build(fn.body,[fs],None,fe)
        for p in exits: edge(p,fe)
        lines.append('  end')
    return '\n'.join(lines)
