export function Spin({T,size=24}){return <div style={{width:size,height:size,border:`2px solid ${T.border}`,borderTopColor:T.accent,borderRadius:"50%",animation:"spin .7s linear infinite",flexShrink:0,display:"inline-block"}}/>;}
export default Spin;
