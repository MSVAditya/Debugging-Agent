import { F } from "../../config/theme";
import { SNAV, INAV } from "../../config/constants";
import { LogoFull } from "../Logo";

export function Sidebar({role,page,setPage,user,T,onLogout,onLogo}){
  const nav=role==="instructor"?INAV:SNAV;
  return <aside style={{width:224,flexShrink:0,background:T.surface,borderRight:`1px solid ${T.border}`,display:"flex",flexDirection:"column",height:"100vh",position:"sticky",top:0,zIndex:50}}>
    <div style={{padding:"16px 18px 14px",borderBottom:`1px solid ${T.border}`}}><LogoFull T={T} onClick={onLogo} sz={30}/></div>
    <div style={{padding:"9px 10px 5px"}}>
      <div style={{padding:"9px 11px",borderRadius:8,background:T.panel,border:`1px solid ${T.border}`,display:"flex",alignItems:"center",gap:9}}>
        <div style={{width:29,height:29,borderRadius:7,background:T.accentDk,border:`1px solid ${T.accent}44`,display:"flex",alignItems:"center",justifyContent:"center",fontSize:13,fontWeight:700,color:T.accent,flexShrink:0,fontFamily:F.disp}}>{user.name[0]}</div>
        <div style={{minWidth:0}}>
          <div style={{fontSize:12,fontWeight:600,color:T.txt,overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap",fontFamily:F.body}}>{user.name}</div>
          <div style={{fontSize:10,color:T.txt3,textTransform:"capitalize",fontFamily:F.body}}>{role}</div>
        </div>
      </div>
    </div>
    <div style={{padding:"10px 18px 3px"}}><span style={{fontSize:9,fontWeight:700,color:T.txt4,letterSpacing:".12em",textTransform:"uppercase",fontFamily:F.mono}}>WORKSPACE</span></div>
    <nav style={{flex:1,padding:"2px 8px",overflowY:"auto"}}>
      {nav.map(item=>{
        const a=page===item.id;
        return <div key={item.id} onClick={()=>setPage(item.id)} style={{display:"flex",alignItems:"center",gap:9,padding:"8px 10px",borderRadius:7,cursor:"pointer",marginBottom:2,background:a?T.accentLo:"transparent",color:a?T.accent:T.txt2,fontSize:12,fontFamily:F.body,fontWeight:a?700:400,border:`1px solid ${a?T.accent+"33":"transparent"}`,transition:"all .12s",position:"relative"}}
          onMouseEnter={e=>{if(!a){e.currentTarget.style.background=T.hover;e.currentTarget.style.color=T.txt;}}}
          onMouseLeave={e=>{if(!a){e.currentTarget.style.background="transparent";e.currentTarget.style.color=T.txt2;}}}>
          <span style={{fontSize:11,fontFamily:F.mono,opacity:a?1:.5,flexShrink:0}}>{item.icon}</span>
          <span style={{flex:1}}>{item.label}</span>
          {a&&<div style={{position:"absolute",right:0,top:"50%",transform:"translateY(-50%)",width:3,height:18,borderRadius:"2px 0 0 2px",background:T.accent}}/>}
        </div>;
      })}
    </nav>
    <div style={{padding:"8px",borderTop:`1px solid ${T.border}`}}>
      <div onClick={onLogout} style={{display:"flex",alignItems:"center",gap:8,padding:"8px 10px",borderRadius:7,cursor:"pointer",color:T.txt3,fontSize:12,fontFamily:F.body,transition:"all .12s"}}
        onMouseEnter={e=>{e.currentTarget.style.background=T.redBg;e.currentTarget.style.color=T.red;}}
        onMouseLeave={e=>{e.currentTarget.style.background="transparent";e.currentTarget.style.color=T.txt3;}}>
        <span style={{fontFamily:F.mono,fontSize:10}}>↩</span> Sign out
      </div>
    </div>
  </aside>;
}
export default Sidebar;
