import { useState } from "react";
import { F } from "../../config/theme";

export function Textarea({label,value,onChange,placeholder,rows=4,mono,T,sx={}}){
  const [f,sf]=useState(false);
  return <div style={sx}>
    {label&&<div style={{fontSize:9,fontWeight:700,color:T.txt3,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:6}}>{label}</div>}
    <textarea value={value} onChange={e=>onChange(e.target.value)} placeholder={placeholder} rows={rows}
      onFocus={()=>sf(true)} onBlur={()=>sf(false)}
      style={{width:"100%",padding:"9px 12px",borderRadius:7,background:T.panel,border:`1.5px solid ${f?T.accent:T.border}`,color:T.txt,fontSize:13,fontFamily:mono?F.mono:F.body,outline:"none",transition:"border .12s",boxShadow:f?`0 0 0 3px ${T.accentLo}`:"none"}}/>
  </div>;
}
export default Textarea;
