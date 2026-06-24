import { useState } from "react";
import { F } from "../../config/theme";

export function Input({label,value,onChange,placeholder,type="text",mono,T,required,readOnly,sx={}}){
  const [f,sf]=useState(false);
  return <div style={sx}>
    {label&&<div style={{fontSize:9,fontWeight:700,color:T.txt3,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:6}}>{label}{required&&<span style={{color:T.red,marginLeft:3}}>*</span>}</div>}
    <input type={type} value={value} onChange={e=>onChange&&onChange(e.target.value)} placeholder={placeholder} readOnly={readOnly}
      onFocus={()=>sf(true)} onBlur={()=>sf(false)}
      style={{width:"100%",padding:"9px 12px",borderRadius:7,background:readOnly?T.bg:T.panel,border:`1.5px solid ${f&&!readOnly?T.accent:T.border}`,color:T.txt,fontSize:13,fontFamily:mono?F.mono:F.body,outline:"none",transition:"border .12s",boxShadow:f&&!readOnly?`0 0 0 3px ${T.accentLo}`:"none"}}/>
  </div>;
}
export default Input;
