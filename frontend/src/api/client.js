/* ═══ API ═══════════════════════════════════════════════════ */
const BASE="/api";
const tok=()=>{try{return localStorage.getItem("dm_tok")||"";}catch{return "";}};
const ac=async(m,p,b)=>{try{const r=await fetch(BASE+p,{method:m,headers:{"Content-Type":"application/json",Authorization:`Bearer ${tok()}`},body:b?JSON.stringify(b):undefined});if(r.ok)return r.json();try{const e=await r.json();return{_error:true,status:r.status,detail:e.detail||"Request failed"};}catch{return null;}}catch{return null;}};
export const api={get:p=>ac("GET",p),post:(p,b)=>ac("POST",p,b),put:(p,b)=>ac("PUT",p,b),del:p=>ac("DELETE",p)};

/* ═══ JWT REFRESH ═══════════════════════════════════════════ */
function getTokenExp(){
  const t=tok();
  if(!t)return 0;
  try{const parts=t.split(".");if(parts.length!==3)return 0;const payload=JSON.parse(atob(parts[1]));return payload.exp||0;}catch{return 0;}
}

export async function refreshTokenIfNeeded(){
  const exp=getTokenExp();
  if(!exp)return false;
  const now=Math.floor(Date.now()/1000);
  const remaining=exp-now;
  if(remaining>1800)return false; // more than 30 min left, no refresh needed
  if(remaining<0)return false; // already expired, can't refresh
  const res=await api.post("/auth/refresh");
  if(res?.access_token){try{localStorage.setItem("dm_tok",res.access_token);}catch{}return true;}
  return false;
}
