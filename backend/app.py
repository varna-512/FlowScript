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

def compile_source(source):
    tokens=[]; errors=[]; program=None; table=None
    try: tokens=tokenize(source)
    except LexError as e:
        errors.append({'phase':'lexical','line':e.line,'column':e.column,'message':str(e)})
    syntax={'valid':False}; semantic={'valid':False}
    if not errors:
        try:
            program=Parser(tokens).parse(); syntax={'valid':True}
        except ParseError as e: errors.append({'phase':'syntax','line':e.line,'message':str(e)})
    if program:
        sem_errors,table=analyze(program); errors.extend(sem_errors); semantic={'valid':not sem_errors}
    ir=[]; chart=''
    if program and not errors:
        try:
            ir=generate_ir(program)
            chart=generate_flow(program)
            if not isinstance(chart,str) or not chart.strip(): raise ValueError('Flowchart generator returned an empty graph')
        except Exception as e:
            errors.append({'phase':'flowchart','line':getattr(e,'line',1),'message':f'Could not generate flowchart: {e}'})
    result={'success':not errors,'tokens':[t.to_dict() for t in tokens if t.type!='EOF'],'syntax':syntax,'semantic':semantic,
            'symbol_table':table.to_list() if table else [],'intermediate_code':ir if not errors else [],
            'flowchart':chart if not errors else '', 'errors':errors}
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
