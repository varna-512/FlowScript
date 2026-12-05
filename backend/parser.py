from dataclasses import dataclass, field
from .lexer import tokenize

@dataclass
class Node:
    kind: str
    line: int
    fields: dict = field(default_factory=dict)
    def __getattr__(self,k):
        try:return self.fields[k]
        except KeyError:raise AttributeError(k)

class ParseError(Exception):
    def __init__(self,message,line): super().__init__(message); self.line=line

class Parser:
    def __init__(self,tokens): self.t=tokens; self.i=0
    @property
    def cur(self): return self.t[self.i]
    def take(self): x=self.cur; self.i+=1; return x
    def need(self,value):
        if self.cur.value.upper()!=value: raise ParseError(f"Expected {value}, found {self.cur.value or 'end of file'}",self.cur.line)
        return self.take()
    def expect(self,typ,msg):
        if self.cur.type!=typ: raise ParseError(msg,self.cur.line)
        return self.take()
    def parse(self):
        self.need('START'); body=self.statements({'END'}); self.need('END')
        if self.cur.type!='EOF': raise ParseError('Unexpected content after END',self.cur.line)
        return Node('program',1,{'body':body})
    def statements(self,stops):
        out=[]
        while self.cur.type!='EOF' and self.cur.value.upper() not in stops:
            t=self.cur; word=t.value.upper()
            if t.type=='IDENTIFIER' and self.t[self.i+1].value=='=':
                name=self.take().value; self.take(); out.append(Node('assign',t.line,{'name':name,'expr':self.expression()}))
            elif word=='INPUT':
                self.take(); n=self.expect('IDENTIFIER','Expected variable name after INPUT'); out.append(Node('input',t.line,{'name':n.value}))
            elif word=='PRINT':
                self.take(); vals=[self.expression()]
                while self.cur.type=='COMMA' and self.cur.line==t.line: self.take(); vals.append(self.expression())
                out.append(Node('print',t.line,{'values':vals}))
            elif word=='IF': out.append(self.parse_if())
            elif word=='WHILE':
                self.take(); cond=self.expression(); body=self.statements({'END'}); self.need('END'); out.append(Node('while',t.line,{'condition':cond,'body':body}))
            elif word=='FOR':
                self.take(); name=self.expect('IDENTIFIER','Expected loop variable after FOR'); self.need('IN'); self.need('RANGE'); self.need('('); start=self.expression(); self.need(','); end=self.expression(); self.need(')')
                body=self.statements({'END'}); self.need('END'); out.append(Node('for',t.line,{'name':name.value,'start':start,'end':end,'body':body}))
            elif word=='FUNCTION':
                self.take(); name=self.expect('IDENTIFIER','Expected function name after FUNCTION'); self.need('('); params=[]
                if self.cur.value!=')':
                    params.append(self.expect('IDENTIFIER','Expected parameter name').value)
                    while self.cur.type=='COMMA': self.take(); params.append(self.expect('IDENTIFIER','Expected parameter name').value)
                self.need(')'); body=self.statements({'END'}); self.need('END'); out.append(Node('function',t.line,{'name':name.value,'params':params,'body':body}))
            elif word=='RETURN':
                self.take(); value=self.expression() if self.cur.type!='EOF' and self.cur.line==t.line and self.cur.value.upper() not in stops else None
                out.append(Node('return',t.line,{'expr':value}))
            elif word in ('BREAK','CONTINUE'):
                self.take(); out.append(Node(word.lower(),t.line))
            else: raise ParseError(f"Unexpected statement {t.value!r}",t.line)
        return out
    def parse_if(self):
        t=self.need('IF'); cond=self.expression(); yes=self.statements({'ELIF','ELSE','END'}); branches=[]
        while self.cur.value.upper()=='ELIF':
            e=self.take(); ec=self.expression(); eb=self.statements({'ELIF','ELSE','END'}); branches.append({'line':e.line,'condition':ec,'body':eb})
        no=[]
        if self.cur.value.upper()=='ELSE': self.take(); no=self.statements({'END'})
        self.need('END')
        return Node('if',t.line,{'condition':cond,'then':yes,'elifs':branches,'else':no})
    def expression(self,minp=0):
        t=self.take(); line=t.line; word=t.value.upper()
        if t.type in ('NUMBER','STRING'): left=Node('literal',t.line,{'value':t.value,'literal_type':t.type})
        elif word in ('TRUE','FALSE'): left=Node('literal',t.line,{'value':word,'literal_type':'BOOLEAN'})
        elif t.type=='IDENTIFIER':
            if self.cur.type=='LPAREN':
                self.take(); args=[]
                if self.cur.type!='RPAREN':
                    args.append(self.expression())
                while self.cur.type=='COMMA' and self.cur.line==line: self.take(); args.append(self.expression())
                self.need(')'); left=Node('call',t.line,{'name':t.value,'args':args})
            else: left=Node('variable',t.line,{'name':t.value})
        elif word=='NOT': left=Node('unary',t.line,{'op':'NOT','operand':self.expression(6)})
        elif t.value=='-': left=Node('unary',t.line,{'op':'-','operand':self.expression(6)})
        elif t.type=='LPAREN': left=self.expression(); self.need(')')
        else: raise ParseError(f"Expected expression, found {t.value or 'end of file'}",t.line)
        prec={'OR':1,'AND':2,'==':3,'!=':3,'<':3,'>':3,'<=':3,'>=':3,'+':4,'-':4,'*':5,'/':5,'%':5}
        while self.cur.line==line and self.cur.value.upper() in prec and prec[self.cur.value.upper()]>=minp:
            op=self.take(); opval=op.value.upper() if op.value.upper() in ('AND','OR') else op.value
            right=self.expression(prec[opval]+1); left=Node('binary',op.line,{'op':opval,'left':left,'right':right})
        return left

def parse(source): return Parser(tokenize(source)).parse()
