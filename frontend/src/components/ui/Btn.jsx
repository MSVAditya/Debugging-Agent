import { useState } from "react";
import { F } from "../../config/theme";

export function Btn({children,v="ghost",sz="md",onClick,disabled,full,T,style:sx={}}){
  const [h,sh]=useState(false);const dk=T.id==="dark";
  const pad={sm:"4px 10px",md:"7px 14px",lg:"10px 22px"}[sz];const fs={sm:11,md:13,lg:14}[sz];
  const V={
    primary:{bg:h?(dk?"#6db800":T.accentDim):T.accent,color:dk?"#111":"#fff",border:T.accent},
    ghost:{bg:h?T.hover:"transparent",color:h?T.txt:T.txt2,border:T.border},
    outline:{bg:h?T.accentLo:"transparent",color:h?T.accent:T.txt2,border:h?T.accent:T.borderMd},
    danger:{bg:h?T.redBg:"transparent",color:T.red,border:h?T.red+"55":T.border},
    success:{bg:h?T.greenBg:"transparent",color:T.green,border:h?T.green+"55":T.border},
    accent:{bg:h?T.accentMd:T.accentLo,color:T.accent,border:T.accent+"44"},
    amber:{bg:h?T.amberBg:"transparent",color:T.amber,border:h?T.amber+"55":T.border},
  }[v]||{};
  return <button onMouseEnter={()=>sh(true)} onMouseLeave={()=>sh(false)} onClick={onClick} disabled={disabled}
    style={{display:"inline-flex",alignItems:"center",gap:6,padding:pad,fontSize:fs,fontWeight:600,fontFamily:F.body,background:V.bg,color:V.color,border:`1px solid ${V.border}`,borderRadius:6,cursor:disabled?"not-allowed":"pointer",opacity:disabled?.4:1,transition:"all .12s",outline:"none",width:full?"100%":undefined,justifyContent:full?"center":undefined,whiteSpace:"nowrap",...sx}}>
    {children}
  </button>;
}
export default Btn;
