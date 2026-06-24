import { F } from "../../config/theme";

export function THead({cols,T}){
  return <thead><tr style={{background:T.panel,borderBottom:`2px solid ${T.border}`}}>
    {cols.map(c=><th key={c} style={{padding:"10px 16px",textAlign:"left",fontSize:9,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,whiteSpace:"nowrap"}}>{c}</th>)}
  </tr></thead>;
}
export function TRow({children,T,hi}){
  return <tr style={{borderBottom:`1px solid ${T.border}`,background:hi?T.accentLo:"transparent",transition:"background .1s"}}
    onMouseEnter={e=>{if(!hi)e.currentTarget.style.background=T.hover;}}
    onMouseLeave={e=>{e.currentTarget.style.background=hi?T.accentLo:"transparent";}}>
    {children}
  </tr>;
}
export function TD({children,sx={}}){return <td style={{padding:"12px 16px",...sx}}>{children}</td>;}
