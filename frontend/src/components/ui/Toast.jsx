import { F } from "../../config/theme";

export function Toast({msg,type,T}){
  const c={success:T.green,error:T.red,info:T.accent,warn:T.amber}[type]||T.accent;
  return <div style={{position:"fixed",bottom:24,right:24,zIndex:3000,padding:"12px 18px",borderRadius:8,background:T.card,border:`1px solid ${c}44`,boxShadow:`0 8px 24px ${T.shadow}`,display:"flex",alignItems:"center",gap:10,fontFamily:F.body,fontSize:13,color:T.txt,animation:"fadeUp .3s ease",minWidth:240}}>
    <div style={{width:8,height:8,borderRadius:"50%",background:c,flexShrink:0}}/>{msg}
  </div>;
}
export default Toast;
