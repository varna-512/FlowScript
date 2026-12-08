import {health,compileSource} from './api.js';
import {initEditor} from './editor.js';
import {renderCompilerResults,setOverallStatus,setFlowchartStatus,showConnectionFailure,resetCompilerResults} from './compiler-ui.js';
import {showFlowchart,zoomIn,zoomOut,fitToScreen} from './flowchart-ui.js';
const $=s=>document.querySelector(s),source=initEditor();
async function check(){const status=$('#connection');try{const r=await health();status.textContent=r.ok?'Connected':'Disconnected';status.className='status '+(r.ok?'online':'')}catch{status.textContent='Disconnected';status.className='status'}}
$('#compile').onclick=async()=>{
  const button=$('#compile');button.disabled=true;button.textContent='Compiling…';$('#compile-status').textContent='RUNNING';$('#compile-status').className='stage-status pending';$('#compile-summary').textContent='Running compiler stages…';
  try{
    const {data}=await compileSource(source.value);
    renderCompilerResults(data);
    if(!data.success){await showFlowchart('');const first=data.errors?.[0];setOverallStatus(false,first?`Compilation stopped: ${first.phase}${first.line?` on line ${first.line}`:''}. Expand the failed stage for details.`:'Compilation failed. Expand stages for details.');return}
    try{
      if(!data.flowchart)throw new Error('The backend returned no flowchart source.');
      await showFlowchart(data.flowchart);
      setFlowchartStatus(true,'Flowchart generated and rendered successfully.');
      setOverallStatus(true,'All compiler stages and flowchart rendering completed successfully.');
    }catch(error){
      await showFlowchart('');setFlowchartStatus(false,`Rendering failed: ${error.message}`);setOverallStatus(false,`Flowchart renderer failed: ${error.message}`);
    }
  }catch(error){
    await showFlowchart('');showConnectionFailure(`Compiler request failed: ${error.message}`);$('#connection').textContent='Disconnected';$('#connection').className='status';
  }finally{button.disabled=false;button.textContent='Compile'}
};
$('#zoom-in').onclick=zoomIn;$('#zoom-out').onclick=zoomOut;$('#fit').onclick=fitToScreen;
document.querySelector('[data-stage="flowchart"]').addEventListener('toggle',event=>{if(event.currentTarget.open)requestAnimationFrame(fitToScreen)});
$('#clear').onclick=()=>{source.value='';source.dispatchEvent(new Event('input'));resetCompilerResults();showFlowchart('')};
$('#example').onclick=()=>{source.value='START\na = 10\nb = 20\nsum = a + b\nPRINT sum\nEND';source.dispatchEvent(new Event('input'))};
$('#save').onclick=()=>{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([source.value],{type:'text/plain'}));a.download='program.flow';a.click();URL.revokeObjectURL(a.href)};
$('#upload').onclick=()=>$('#file').click();$('#file').onchange=async e=>{const f=e.target.files[0];if(f){source.value=await f.text();source.dispatchEvent(new Event('input'));e.target.value=''}};
window.addEventListener('resize',fitToScreen);check();
