import { F } from "../../config/theme";

export function Topbar({crumb,T,dark,setDark,showPanelToggle,panelOpen,setPanelOpen,sidebarOpen,setSidebarOpen}){
  return <header style={{height:50,background:T.surface,borderBottom:`1px solid ${T.border}`,display:"flex",alignItems:"center",padding:"0 24px",justifyContent:"space-between",flexShrink:0}}>
    <div style={{display:"flex",alignItems:"center",gap:8}}>
      <div onClick={()=>setSidebarOpen(s=>!s)} title={sidebarOpen?"Hide sidebar":"Show sidebar"} style={{width:30,height:30,borderRadius:6,background:sidebarOpen?T.panel:"transparent",border:`1px solid ${sidebarOpen?T.border:"transparent"}`,display:"flex",alignItems:"center",justifyContent:"center",cursor:"pointer",fontSize:14,color:T.txt3,transition:"all .15s",flexShrink:0}}>≡</div>
      {showPanelToggle&&<div onClick={()=>setPanelOpen(p=>!p)} title={panelOpen?"Hide panel":"Show panel"} style={{width:30,height:30,borderRadius:6,background:panelOpen?T.accentLo:T.panel,border:`1px solid ${panelOpen?T.accent+"44":T.border}`,display:"flex",alignItems:"center",justifyContent:"center",cursor:"pointer",fontSize:12,color:panelOpen?T.accent:T.txt3,transition:"all .15s",flexShrink:0}}>{panelOpen?"\u25C2":"\u25B8"}</div>}
      {crumb?.map((b,i)=><span key={i} style={{display:"flex",alignItems:"center",gap:6}}>
        {i>0&&<span style={{color:T.txt4,fontSize:10}}>/</span>}
        <span style={{fontSize:12,fontFamily:F.body,color:i===crumb.length-1?T.txt2:T.txt3,fontWeight:i===crumb.length-1?500:400}}>{b}</span>
      </span>)}
    </div>
    <div style={{display:"flex",alignItems:"center",gap:8}}>
      <div style={{display:"flex",alignItems:"center",gap:5,padding:"4px 10px",borderRadius:5,background:T.greenBg,border:`1px solid ${T.green}22`}}>
        <div style={{width:5,height:5,borderRadius:"50%",background:T.green,animation:"pulse 2s infinite"}}/>
        <span style={{fontSize:10,color:T.green,fontFamily:F.mono,fontWeight:600}}>connected</span>
      </div>
      <div onClick={()=>setDark(d=>!d)} style={{width:36,height:36,borderRadius:8,background:T.panel,border:`1px solid ${T.border}`,display:"flex",alignItems:"center",justifyContent:"center",cursor:"pointer",fontSize:15}}>{dark?"☀️":"🌙"}</div>
    </div>
  </header>;
}
export default Topbar;
