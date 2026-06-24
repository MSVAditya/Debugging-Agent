import { F } from "../../config/theme";
import { Btn } from "./Btn";

export function Modal({open,onClose,title,children,T,w=560}){
  if(!open)return null;
  return <div style={{position:"fixed",inset:0,background:"rgba(0,0,0,.76)",display:"flex",alignItems:"center",justifyContent:"center",zIndex:2000,padding:20}} onClick={onClose}>
    <div onClick={e=>e.stopPropagation()} style={{background:T.surface,border:`1px solid ${T.border}`,borderRadius:14,width:"100%",maxWidth:w,maxHeight:"90vh",display:"flex",flexDirection:"column",boxShadow:`0 24px 64px ${T.shadow}`}}>
      <div style={{padding:"18px 22px 16px",borderBottom:`1px solid ${T.border}`,display:"flex",alignItems:"center",justifyContent:"space-between",flexShrink:0}}>
        <div style={{fontFamily:T.id==="dark"?F.disp:F.body,fontSize:T.id==="dark"?20:16,fontWeight:700,color:T.txt,letterSpacing:T.id==="dark"?".04em":"normal"}}>{title}</div>
        <Btn v="ghost" sz="sm" T={T} onClick={onClose}>✕</Btn>
      </div>
      <div style={{padding:22,overflowY:"auto"}}>{children}</div>
    </div>
  </div>;
}
export default Modal;
