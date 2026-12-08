from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from .lexer import tokenize, LexError
from .parser import Parser, ParseError
from .semantic import analyze
from .intermediate import generate as generate_ir
from .flowchart import generate as generate_flow
from .executor import execute as run_program, RuntimeErrorFlow

app=Flask(__name__,static_folder='../frontend',static_url_path='')
CORS(app, resources={r"/api/*": {"origins": "*"}})

@app.get('/')
def frontend(): return send_from_directory(app.static_folder,'index.html')

def serialize_ast(value):
    if hasattr(value,'kind') and hasattr(value,'fields'):
        return {'kind':value.kind,'line':value.line,**{key:serialize_ast(item) for key,item in value.fields.items()}}
    if isinstance(value,list): return [serialize_ast(item) for item in value]
    if isinstance(value,dict): return {key:serialize_ast(item) for key,item in value.items()}
    return value

def compile_source(source):
    tokens=[]; errors=[]; program=None; table=None; ir=[]; chart=''
    stages={'lexical':{'valid':False,'ran':True},'syntax':{'valid':False,'ran':False},
            'semantic':{'valid':False,'ran':False},'intermediate':{'valid':False,'ran':False},
            'flowchart':{'valid':False,'ran':False}}
    try: tokens=tokenize(source)
    except LexError as e:
        errors.append({'phase':'lexical','line':e.line,'column':e.column,'message':str(e)})
    else: stages['lexical']['valid']=True
    syntax={'valid':False,'ran':False}; semantic={'valid':False,'ran':False}
    if not errors:
        stages['syntax']['ran']=True
        syntax['ran']=True
        try:
            program=Parser(tokens).parse(); syntax['valid']=True; stages['syntax']['valid']=True
        except ParseError as e: errors.append({'phase':'syntax','line':e.line,'message':str(e)})
    if program:
        stages['semantic']['ran']=True; semantic['ran']=True
        sem_errors,table=analyze(program); errors.extend(sem_errors); semantic['valid']=not sem_errors; stages['semantic']['valid']=not sem_errors
    if program and not errors:
        stages['intermediate']['ran']=True
        try:
            ir=generate_ir(program)
            stages['intermediate']['valid']=True
        except Exception as e:
            errors.append({'phase':'intermediate','line':getattr(e,'line',1),'message':f'Could not generate intermediate representation: {e}'})
    if program and not errors:
        stages['flowchart']['ran']=True
        try:
            chart=generate_flow(program)
            if not isinstance(chart,str) or not chart.strip(): raise ValueError('Flowchart generator returned an empty graph')
            stages['flowchart']['valid']=True
        except Exception as e:
            errors.append({'phase':'flowchart','line':getattr(e,'line',1),'message':f'Could not generate flowchart: {e}'})
    result={'success':not errors,'stages':stages,'tokens':[t.to_dict() for t in tokens if t.type!='EOF'],
            'syntax':syntax,'ast':serialize_ast(program) if program else None,'semantic':semantic,
            'symbol_table':table.to_list() if table else [],'intermediate_code':ir if stages['intermediate']['valid'] else [],
            'flowchart':chart if stages['flowchart']['valid'] else '', 'errors':errors}
    return result,program

@app.get('/api/health')
def health(): return jsonify({'status':'ok','service':'FlowScript compiler'})

@app.post('/api/compile')
def compile_endpoint():
    data=request.get_json(silent=True) or {}; source=data.get('source_code')
    if not isinstance(source,str): return jsonify({'success':False,'errors':[{'phase':'request','message':'source_code must be a string'}]}),400
    result,_=compile_source(source); return jsonify(result),200 if result['success'] else 422

@app.post('/api/execute')
def execute_endpoint():
    data=request.get_json(silent=True) or {}; source=data.get('source_code'); inputs=data.get('inputs',{})
    if not isinstance(source,str) or not isinstance(inputs,dict): return jsonify({'success':False,'output':'','variables':{},'errors':[{'phase':'request','message':'source_code must be a string and inputs must be an object'}]}),400
    compiled,program=compile_source(source)
    if not compiled['success']: return jsonify({'success':False,'output':'','variables':{},'errors':compiled['errors']}),422
    try:
        result=run_program(program,inputs); return jsonify({'success':True,**result,'errors':[]})
    except RuntimeErrorFlow as e: return jsonify({'success':False,'output':'','variables':{},'errors':[{'phase':'runtime','message':str(e)}]}),422

if __name__=='__main__': app.run(host='127.0.0.1',port=5000,debug=False)
