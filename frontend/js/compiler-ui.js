const $=id=>document.getElementById(id);
const stageNames=['lexical','syntax','semantic','intermediate','flowchart'];

function setStatus(id,valid){const el=$(id+'-status');el.textContent=valid?'SUCCESS':'FAILED';el.className=`stage-status ${valid?'success':'failed'}`}
function displayErrors(errors){return errors.length?errors.map(e=>`${e.line?`Line ${e.line}${e.column?`, column ${e.column}`:''}: `:''}${e.message}`).join('\n'):'No diagnostics.'}
function renderTokens(tokens){
  const host=$('tokens');host.replaceChildren();
  if(!tokens?.length){host.textContent='No tokens returned by the lexer.';return}
  const table=document.createElement('table');table.className='token-table';
  const head=document.createElement('thead'),header=document.createElement('tr');
  for(const title of ['Type','Value','Line','Column']){const th=document.createElement('th');th.textContent=title;header.append(th)}
  head.append(header);table.append(head);const body=document.createElement('tbody');
  for(const token of tokens){const row=document.createElement('tr');for(const value of [token.type,token.value,token.line,token.column]){const cell=document.createElement('td');cell.textContent=String(value??'');row.append(cell)}body.append(row)}
  table.append(body);host.append(table);
}

export function renderCompilerResults(data){
  const stages=data.stages||{};
  const errors=Array.isArray(data.errors)?data.errors:[];
  const stageValid={
    lexical:stages.lexical?.valid??!errors.some(e=>e.phase==='lexical'),
    syntax:stages.syntax?.valid??Boolean(data.syntax?.valid),
    semantic:stages.semantic?.valid??Boolean(data.semantic?.valid),
    intermediate:stages.intermediate?.valid??Array.isArray(data.intermediate_code),
    flowchart:stages.flowchart?.valid??Boolean(data.flowchart)
  };

  for(const name of stageNames)setStatus(name,stageValid[name]);
  $('lexical-note').textContent=stages.lexical?.ran===false?'Lexical analysis did not run.':stageValid.lexical?'Lexer returned these tokens.':'Lexical analysis failed.';
  renderTokens(data.tokens);

  const syntaxDiagnostics=errors.filter(e=>e.phase==='syntax');
  $('syntax-note').textContent=stages.syntax?.ran===false?'Syntax analysis did not run because lexical analysis failed.':stageValid.syntax?'Parser accepted the source and produced this AST.':'Parser reported a syntax error.';
  $('syntax-result').textContent=JSON.stringify({parser:data.syntax??null,ast:data.ast??null,diagnostics:syntaxDiagnostics},null,2);

  const semanticDiagnostics=errors.filter(e=>e.phase==='semantic');
  const warnings=Array.isArray(data.semantic?.warnings)?data.semantic.warnings:[];
  $('semantic-note').textContent=stages.semantic?.ran===false?'Semantic analysis did not run because parsing failed.':stageValid.semantic?'Semantic analysis completed.':'Semantic analysis reported errors.';
  $('semantic-result').textContent=JSON.stringify({analysis:data.semantic??null,errors:semanticDiagnostics,warnings},null,2);

  const irDiagnostics=errors.filter(e=>e.phase==='intermediate');
  $('intermediate-note').textContent=stages.intermediate?.ran===false?'IR generation did not run because an earlier stage failed.':stageValid.intermediate?'Generated intermediate instructions.':'IR generation failed.';
  $('ir-result').textContent=[...(data.intermediate_code||[]),...(irDiagnostics.length?['',displayErrors(irDiagnostics)]:[])].join('\n')||'No intermediate instructions returned.';

  const flowDiagnostics=errors.filter(e=>e.phase==='flowchart');
  $('flowchart-note').textContent=stages.flowchart?.ran===false?'Flowchart generation did not run because an earlier stage failed.':stageValid.flowchart?'Flowchart source generated; browser rendering is pending.':'Flowchart generation failed.';
  $('flow-source').textContent=data.flowchart||displayErrors(flowDiagnostics);

  const failed=stageNames.filter(name=>!stageValid[name]);
  $('compile-status').textContent='FAILED';$('compile-status').className='stage-status failed';
  $('compile-summary').textContent=errors.length?`${errors.length} diagnostic(s). Expand a stage to inspect its results.`:failed.length?'One or more compiler stages did not complete.':'Backend stages completed; rendering is pending.';
}

export function setOverallStatus(success,message){
  const status=$('compile-status');status.textContent=success?'SUCCESS':'FAILED';status.className=`stage-status ${success?'success':'failed'}`;
  $('compile-summary').textContent=message;
}

export function setFlowchartStatus(success,message){
  setStatus('flowchart',success);$('flowchart-note').textContent=message;
}

export function showConnectionFailure(message){
  for(const name of stageNames){setStatus(name,false);$(`${name}-note`).textContent=message}
  $('tokens').replaceChildren();$('syntax-result').textContent='';$('semantic-result').textContent='';$('ir-result').textContent='';$('flow-source').textContent='';
  $('compile-status').textContent='FAILED';$('compile-status').className='stage-status failed';$('compile-summary').textContent='Could not retrieve compiler results.';
}

export function resetCompilerResults(){
  $('compile-status').textContent='PENDING';$('compile-status').className='stage-status pending';$('compile-summary').textContent='Compile source to inspect each compiler stage.';
  for(const name of stageNames){const status=$(`${name}-status`);status.textContent='PENDING';status.className='stage-status pending'}
  $('lexical-note').textContent='Tokens will appear after compilation.';$('tokens').replaceChildren();
  $('syntax-note').textContent='Parser results and AST will appear after compilation.';$('syntax-result').textContent='';
  $('semantic-note').textContent='Semantic diagnostics will appear after compilation.';$('semantic-result').textContent='';
  $('intermediate-note').textContent='Generated IR will appear after compilation.';$('ir-result').textContent='';
  $('flowchart-note').textContent='Generated flowchart will appear after compilation.';$('flow-source').textContent='';
}
