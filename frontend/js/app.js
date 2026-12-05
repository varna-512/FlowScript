import {health,compileSource} from './api.js';
import {initEditor} from './editor.js';
import {showResult} from './compiler-ui.js';
import {showFlowchart,zoomIn,zoomOut,fitToScreen} from './flowchart-ui.js';
const $=s=>document.querySelector(s),source=initEditor();
async function check(){const status=$('#connection');try{const r=await health();status.textContent=r.ok?'Connected':'Disconnected';status.className='status '+(r.ok?'online':'')}catch{status.textContent='Disconnected';status.className='status'}}
$('#compile').onclick=async()=>{
  const button=$('#compile'),status=$('#compile-status');button.disabled=true;button.textContent='Compiling…';status.textContent='Compiling…';
  try{
    const {data}=await compileSource(source.value);
    if(!data.success){await showFlowchart('');showResult((data.errors||[]).map(e=>`${e.phase||'compiler'}${e.line?` · line ${e.line}`:''}: ${e.message}`).join('\n')||'Compilation failed.',true);status.textContent='Compilation failed';return}
    try{await showFlowchart(data.flowchart)}catch(error){await showFlowchart('');showResult(`Flowchart rendering failed: ${error.message}`,true);status.textContent='Compilation failed';return}
    showResult('Compilation successful. Lexing, parsing, semantic analysis, intermediate representation, flowchart generation, and rendering completed.');status.textContent='Compilation successful';
  }catch(error){await showFlowchart('');showResult(`Compiler connection error: ${error.message}`,true);status.textContent='Compiler unavailable';$('#connection').textContent='Disconnected';$('#connection').className='status'}
  finally{button.disabled=false;button.textContent='Compile'}
};
$('#zoom-in').onclick=zoomIn;$('#zoom-out').onclick=zoomOut;$('#fit').onclick=fitToScreen;
$('#clear').onclick=()=>{source.value='';source.dispatchEvent(new Event('input'));showResult('Source cleared.');$('#compile-status').textContent='Not compiled';showFlowchart('')};
$('#example').onclick=()=>{source.value='START\na = 10\nb = 20\nsum = a + b\nPRINT sum\nEND';source.dispatchEvent(new Event('input'))};
$('#save').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([source.value],{type:'text/plain'}));a.download='program.flow';a.click();URL.revokeObjectURL(a.href)};
$('#upload').onclick=()=>$('#file').click();$('#file').onchange=async e=>{const f=e.target.files[0];if(f){source.value=await f.text();source.dispatchEvent(new Event('input'));e.target.value=''}};
window.addEventListener('resize',fitToScreen);check();
