import { F } from "../../config/theme";

export function PageHdr({title,sub,action,T}){
  const dk=T.id==="dark";
  return <div style={{padding:"16px 24px 12px",borderBottom:`1px solid ${T.border}`,background:T.surface,display:"flex",alignItems:"center",justifyContent:"space-between",flexShrink:0,gap:12,flexWrap:"wrap"}}>
    <div>
      <h2 style={{margin:0,fontFamily:F.disp,fontSize:dk?23:19,fontWeight:700,color:T.txt,letterSpacing:dk?".05em":".01em"}}>{dk?title.toUpperCase():title}</h2>
      {sub&&<p style={{margin:"3px 0 0",fontSize:12,color:T.txt3,fontFamily:F.body}}>{sub}</p>}
    </div>
    {action&&<div style={{display:"flex",gap:8,alignItems:"center",flexWrap:"wrap"}}>{action}</div>}
  </div>;
}
export default PageHdr;
