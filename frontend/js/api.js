const BASE=`${window.location.origin}/api`;
async function request(path,body){const response=await fetch(`${BASE}${path}`,{method:body?'POST':'GET',headers:body?{'Content-Type':'application/json'}:undefined,body:body?JSON.stringify(body):undefined,signal:AbortSignal.timeout(10000)});let data;try{data=await response.json()}catch{throw new Error(`Server returned HTTP ${response.status} with an unreadable response`)}return {ok:response.ok,data,status:response.status}}
export const health=()=>request('/health');
export const compileSource=source_code=>request('/compile',{source_code});
export const executeSource=(source_code,inputs)=>request('/execute',{source_code,inputs});
