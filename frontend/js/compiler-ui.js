const result=document.getElementById('result');
export function showResult(message,isError=false){result.textContent=message;result.classList.toggle('error',isError)}
