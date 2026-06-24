import { useId } from "react";
import { F } from "../config/theme";

export function Logo({sz=32,T}){
  const dk=T.id==="dark";
  const uid=useId();
  const gid="lg"+uid.replace(/:/g,"");
  const fid="gw"+uid.replace(/:/g,"");
  return <svg width={sz} height={sz} viewBox="0 0 64 64" fill="none">
    <defs>
      <linearGradient id={gid} x1="0" y1="0" x2="64" y2="64" gradientUnits="userSpaceOnUse">
        <stop offset="0%" stopColor={dk?"#89E900":"#27187E"}/><stop offset="100%" stopColor={dk?"#3db800":"#5040c8"}/>
      </linearGradient>
      <filter id={fid}><feGaussianBlur stdDeviation="1.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    </defs>
    <path d="M32 3L57 14L57 37Q57 54 32 62Q7 54 7 37L7 14Z" fill={dk?"#1a1a1a":"#F7F7FF"} stroke={`url(#${gid})`} strokeWidth="2.2"/>
    <path d="M21 20Q15 20 15 26L15 30Q15 32 12 32Q15 32 15 34L15 38Q15 44 21 44" stroke={`url(#${gid})`} strokeWidth="2.2" strokeLinecap="round" fill="none" filter={`url(#${fid})`}/>
    <path d="M43 20Q49 20 49 26L49 30Q49 32 52 32Q49 32 49 34L49 38Q49 44 43 44" stroke={`url(#${gid})`} strokeWidth="2.2" strokeLinecap="round" fill="none" filter={`url(#${fid})`}/>
    <path d="M32 17Q26 15 22 19Q18 23 19 28Q17 32 21 35Q22 39 27 40L32 40Z" fill="none" stroke={dk?"#89E900":"#27187E"} strokeWidth="1.5"/>
    <path d="M22 23Q25 21 27 24M20 28Q23 27 24 30" stroke={dk?"#89E900":"#27187E"} strokeWidth="1" fill="none" opacity=".6"/>
    <path d="M32 17Q38 15 42 19Q46 23 45 28Q47 32 43 35Q42 39 37 40L32 40Z" fill="none" stroke={dk?"#44c800":"#5040c8"} strokeWidth="1.5"/>
    <line x1="34" y1="21" x2="39" y2="21" stroke={dk?"#89E900":"#27187E"} strokeWidth="1" opacity=".8"/>
    <line x1="39" y1="21" x2="39" y2="25" stroke={dk?"#89E900":"#27187E"} strokeWidth="1" opacity=".8"/>
    <line x1="39" y1="25" x2="43" y2="25" stroke={dk?"#89E900":"#27187E"} strokeWidth="1" opacity=".8"/>
    <line x1="34" y1="29" x2="41" y2="29" stroke={dk?"#89E900":"#27187E"} strokeWidth="1" opacity=".8"/>
    <line x1="41" y1="29" x2="41" y2="33" stroke={dk?"#89E900":"#27187E"} strokeWidth="1" opacity=".8"/>
    <line x1="34" y1="36" x2="39" y2="36" stroke={dk?"#89E900":"#27187E"} strokeWidth="1" opacity=".8"/>
    <circle cx="39" cy="21" r="1.8" fill={dk?"#89E900":"#27187E"} filter={`url(#${fid})`}/>
    <circle cx="41" cy="29" r="1.8" fill={dk?"#44c800":"#5040c8"} filter={`url(#${fid})`}/>
    <circle cx="39" cy="36" r="1.8" fill={dk?"#89E900":"#27187E"} filter={`url(#${fid})`}/>
    <circle cx="24" cy="25" r="1.5" fill={dk?"#89E900":"#27187E"} opacity=".7"/>
    <line x1="32" y1="17" x2="32" y2="40" stroke={`url(#${gid})`} strokeWidth=".8" opacity=".4"/>
  </svg>;
}

export function LogoFull({T,onClick,sz=30}){
  const dk=T.id==="dark";
  return <div onClick={onClick} style={{display:"flex",alignItems:"center",gap:10,cursor:onClick?"pointer":"default",userSelect:"none",flexShrink:0}}>
    <Logo sz={sz} T={T}/>
    <div>
      <div style={{fontFamily:F.disp,fontSize:15,fontWeight:700,letterSpacing:dk?".06em":".02em",lineHeight:1,color:dk?"#89E900":"#27187E"}}>
        DEBUG<span style={{fontWeight:400}}>MENTOR</span>
      </div>
      <div style={{fontFamily:F.mono,fontSize:8.5,color:T.txt3,letterSpacing:".08em",marginTop:2}}>v3.0 · ENTERPRISE</div>
    </div>
  </div>;
}
