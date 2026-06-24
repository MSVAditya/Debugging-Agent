import { F } from "../../config/theme";

export function FilterTabs({options,active,onChange,T}){
  return <>{options.map(f=><div key={f} onClick={()=>onChange(f)} style={{padding:"5px 11px",borderRadius:6,cursor:"pointer",fontSize:12,fontFamily:F.body,fontWeight:active===f?700:400,background:active===f?T.accentLo:"transparent",color:active===f?T.accent:T.txt3,border:`1px solid ${active===f?T.accent+"44":T.border}`,transition:"all .12s"}}>{f}</div>)}</>;
}
export default FilterTabs;
