class SymbolTable:
    def __init__(self): self.symbols={}
    def declare(self,name,line,datatype='unknown'):
        if name not in self.symbols: self.symbols[name]={'name':name,'type':datatype,'value':None,'declared_at':line,'assignments':[]}
        elif self.symbols[name]['type']=='unknown' and datatype!='unknown': self.symbols[name]['type']=datatype
    def set(self,name,value,datatype=None):
        s=self.symbols[name]; s['value']=value
        if datatype: s['type']=datatype
    def to_list(self): return [dict(v) for v in self.symbols.values()]
