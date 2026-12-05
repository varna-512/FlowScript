const viewport=document.getElementById('flow-viewport'), host=document.getElementById('flowchart');
let scale=1, base={width:900,height:600};
function dimensions(){const svg=host.querySelector('svg');if(!svg)return;const vb=svg.viewBox?.baseVal;if(vb?.width&&vb?.height)base={width:vb.width,height:vb.height};}
function applyScale(){const svg=host.querySelector('svg');if(!svg)return;svg.style.width=`${Math.round(base.width*scale)}px`;svg.style.height=`${Math.round(base.height*scale)}px`;}
export function zoomIn(){scale=Math.min(scale*1.2,4);applyScale()}
export function zoomOut(){scale=Math.max(scale/1.2,.1);applyScale()}
export function fitToScreen(){dimensions();const w=Math.max(100,viewport.clientWidth-32),h=Math.max(100,viewport.clientHeight-32);scale=Math.min(w/base.width,h/base.height);applyScale();viewport.scrollTo(0,0)}
export async function showFlowchart(code){
  if(!code){host.innerHTML='<div class="empty">Compile a valid program to see its flowchart.</div>';return false}
  if(!window.mermaid)throw new Error('Flowchart renderer is unavailable. Check the network connection and try again.');
  window.mermaid.initialize({startOnLoad:false,theme:'dark',securityLevel:'strict',flowchart:{htmlLabels:true,curve:'linear'}});
  const {svg}=await window.mermaid.render(`flowscript-${Date.now()}`,code);
  host.innerHTML=svg;dimensions();scale=1;fitToScreen();return true;
}
