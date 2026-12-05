from dataclasses import dataclass, asdict
import re

KEYWORDS = {"START", "END", "INPUT", "PRINT", "IF", "ELIF", "ELSE", "FOR", "WHILE", "FUNCTION", "RETURN", "BREAK", "CONTINUE"}
_TOKEN = re.compile(r'''(?P<SPACE>[ \t\r]+)|(?P<COMMENT>\#[^\n]*)|(?P<STRING>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|(?P<NUMBER>\d+\.\d+|\d+)|(?P<IDENT>[A-Za-z_][A-Za-z0-9_]*)|(?P<OP>==|!=|<=|>=|[+*/%<>=-])|(?P<LPAREN>\()|(?P<RPAREN>\))|(?P<COMMA>,)|(?P<INVALID>.)''')

@dataclass
class Token:
    type: str
    value: str
    line: int
    column: int
    def to_dict(self): return asdict(self)

class LexError(Exception):
    def __init__(self, message, line, column):
        super().__init__(message); self.line=line; self.column=column

def tokenize(source):
    tokens=[]
    for lineno, line in enumerate(source.splitlines(),1):
        pos=0
        while pos < len(line):
            m=_TOKEN.match(line,pos); kind=m.lastgroup; value=m.group()
            if kind == 'INVALID': raise LexError(f"Invalid character {value!r}",lineno,pos+1)
            if kind not in ('SPACE','COMMENT'):
                if kind=='IDENT' and value.upper() in KEYWORDS: kind='KEYWORD'; value=value.upper()
                elif kind=='IDENT': kind='IDENTIFIER'
                elif kind=='OP': kind='OPERATOR'
                tokens.append(Token(kind,value,lineno,pos+1))
            pos=m.end()
    tokens.append(Token('EOF','',max(1,len(source.splitlines())),1))
    return tokens
