import { useState } from "react";
import { F } from "../../config/theme";

export function Chip({color,bg,dot,children,T}){
  const c=color||T.accent;
  return <span style={{display:"inline-flex",alignItems:"center",gap:5,fontSize:11,fontWeight:600,padding:"2px 8px",borderRadius:4,fontFamily:F.body,whiteSpace:"nowrap",color:c,background:bg||(c+"18"),border:`1px solid ${c}2a`}}>
    {dot&&<span style={{width:5,height:5,borderRadius:"50%",background:c,flexShrink:0}}/>}{children}
  </span>;
}

export function LangChip({lang,T}){const m=T.tags[lang]||{c:T.txt2,b:T.hover};return <Chip color={m.c} bg={m.b} T={T}>{lang}</Chip>;}
export function DiffChip({diff,T}){const m={Easy:{c:T.green,b:T.greenBg},Medium:{c:T.amber,b:T.amberBg},Hard:{c:T.red,b:T.redBg}}[diff]||{c:T.txt2,b:T.hover};return <Chip color={m.c} bg={m.b} T={T}>{diff}</Chip>;}
export function StatusChip({status,T}){return <Chip color={status==="active"?T.green:T.red} T={T} dot>{status==="active"?"Active":"Blocked"}</Chip>;}
