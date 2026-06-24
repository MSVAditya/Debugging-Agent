import { F } from "../../config/theme";

export function StatCard({label,value,sub,color,T}){
  return <div style={{padding:"16px 18px",background:T.card,border:`1px solid ${T.border}`,borderRadius:10,borderTop:`3px solid ${color||T.accent}`}}>
    <div style={{fontSize:9,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:10}}>{label}</div>
    <div style={{fontSize:26,fontWeight:800,color:color||T.accent,fontFamily:F.mono,marginBottom:3}}>{value}</div>
    <div style={{fontSize:11,color:T.txt3,fontFamily:F.body}}>{sub}</div>
  </div>;
}
export default StatCard;
