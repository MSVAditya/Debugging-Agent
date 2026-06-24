import { F } from "../../config/theme";

export function Sel({label,value,onChange,options,T,sx={}}){
  return <div style={sx}>
    {label&&<div style={{fontSize:9,fontWeight:700,color:T.txt3,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:6}}>{label}</div>}
    <select value={value} onChange={e=>onChange(e.target.value)}
      style={{width:"100%",padding:"9px 12px",borderRadius:7,background:T.panel,border:`1.5px solid ${T.border}`,color:T.txt,fontSize:13,fontFamily:F.body,outline:"none",appearance:"none",backgroundImage:`url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='7' viewBox='0 0 10 7'%3E%3Cpath d='M1 1l4 4 4-4' stroke='%23888' stroke-width='1.5' fill='none'/%3E%3C/svg%3E")`,backgroundRepeat:"no-repeat",backgroundPosition:"right 10px center"}}>
      {options.map(o=><option key={o.value||o} value={o.value||o}>{o.label||o}</option>)}
    </select>
  </div>;
}
export default Sel;
