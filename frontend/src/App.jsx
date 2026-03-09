import { useState, useEffect, useRef, useId, useCallback } from "react";
import { EditorView } from "@codemirror/view";
import { EditorState } from "@codemirror/state";
import { basicSetup } from "codemirror";
import { python } from "@codemirror/lang-python";
import { java } from "@codemirror/lang-java";
import { cpp } from "@codemirror/lang-cpp";
import { javascript } from "@codemirror/lang-javascript";
import { oneDark } from "@codemirror/theme-one-dark";

/* ═══ THEMES ════════════════════════════════════════════════ */
const D={id:"dark",bg:"#1a1a1a",surface:"#222",panel:"#282828",card:"#2d2d2d",hover:"#333",border:"#383838",borderMd:"#484848",txt:"#f0f0f0",txt2:"#aaa",txt3:"#999",txt4:"#777",accent:"#89E900",accentDim:"#5c9d00",accentLo:"rgba(137,233,0,.09)",accentMd:"rgba(137,233,0,.17)",accentDk:"#1c2800",green:"#89E900",greenBg:"rgba(137,233,0,.08)",red:"#ff4d4d",redBg:"rgba(255,77,77,.08)",amber:"#ffb800",amberBg:"rgba(255,184,0,.08)",cyan:"#00e5cc",cyanBg:"rgba(0,229,204,.08)",purple:"#c084fc",editorBg:"#0d0d0d",editorTxt:"#d4d4d4",scrollbar:"#333",shadow:"rgba(0,0,0,.7)",tags:{Python:{c:"#89E900",b:"rgba(137,233,0,.1)"},C:{c:"#00e5cc",b:"rgba(0,229,204,.1)"},"C++":{c:"#c084fc",b:"rgba(192,132,252,.1)"},Java:{c:"#ffb800",b:"rgba(255,184,0,.1)"},JavaScript:{c:"#60a5fa",b:"rgba(96,165,250,.1)"}}};
const L={id:"light",bg:"#ecedf5",surface:"#F7F7FF",panel:"#eeeef8",card:"#F7F7FF",hover:"#e8e8f4",border:"#d8d8ea",borderMd:"#c4c4dc",txt:"#0c0c28",txt2:"#383872",txt3:"#666688",txt4:"#8888aa",accent:"#27187E",accentDim:"#1a1058",accentLo:"rgba(39,24,126,.07)",accentMd:"rgba(39,24,126,.14)",accentDk:"#e6e4f8",green:"#2e7d32",greenBg:"rgba(46,125,50,.07)",red:"#c62828",redBg:"rgba(198,40,40,.07)",amber:"#d84315",amberBg:"rgba(216,67,21,.07)",cyan:"#006064",cyanBg:"rgba(0,96,100,.07)",purple:"#6a1b9a",editorBg:"#1e1e2e",editorTxt:"#cdd6f4",scrollbar:"#d0d0e4",shadow:"rgba(39,24,126,.13)",tags:{Python:{c:"#27187E",b:"rgba(39,24,126,.1)"},C:{c:"#006064",b:"rgba(0,96,100,.1)"},"C++":{c:"#6a1b9a",b:"rgba(106,27,154,.1)"},Java:{c:"#d84315",b:"rgba(216,67,21,.1)"},JavaScript:{c:"#1565c0",b:"rgba(21,101,192,.1)"}}};
const F={disp:"'Barlow Condensed','Arial Narrow',sans-serif",body:"'DM Sans',system-ui,sans-serif",mono:"'JetBrains Mono','Fira Code',monospace"};

/* ═══ API ═══════════════════════════════════════════════════ */
const BASE="/api";
const tok=()=>{try{return localStorage.getItem("dm_tok")||"";}catch{return "";}};
const ac=async(m,p,b)=>{try{const r=await fetch(BASE+p,{method:m,headers:{"Content-Type":"application/json",Authorization:`Bearer ${tok()}`},body:b?JSON.stringify(b):undefined});if(r.ok)return r.json();try{const e=await r.json();return{_error:true,status:r.status,detail:e.detail||"Request failed"};}catch{return null;}}catch{return null;}};
const api={get:p=>ac("GET",p),post:(p,b)=>ac("POST",p,b),put:(p,b)=>ac("PUT",p,b),del:p=>ac("DELETE",p)};

/* ═══ CONSTANTS ══════════════════════════════════════════════ */
const LANGS=["Python","Java","C","C++"];
const PIPE=[{label:"Static Analysis",ms:1400},{label:"Build Context",ms:900},{label:"AI Reasoning",ms:2000},{label:"Verify Fix",ms:900},{label:"Generate Report",ms:600}];
/* DIFF constant removed — was stale mock data */

/* ═══ GLOBAL CSS ════════════════════════════════════════════ */
const css=T=>`
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@400;600;700;800&family=DM+Sans:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');
*{box-sizing:border-box;margin:0;padding:0;}
html,body,#root{width:100%;height:100%;}body{overflow:hidden;}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes fadeUp{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.5}}
.fadeUp{animation:fadeUp .35s ease both;}
::-webkit-scrollbar{width:4px;height:4px;}
::-webkit-scrollbar-track{background:${T.surface};}
::-webkit-scrollbar-thumb{background:${T.scrollbar};border-radius:2px;}
input,button,textarea,select{font-family:inherit;}
button{cursor:pointer;outline:none;}
textarea{resize:vertical;}
table{border-collapse:collapse;width:100%;}
`;

/* ═══ CODEMIRROR EDITOR ═════════════════════════════════════ */
const LANG_EXT={Python:python,Java:java,C:cpp,"C++":cpp,JavaScript:javascript};
const cmLightTheme=EditorView.theme({
  "&":{backgroundColor:"#1e1e2e",color:"#cdd6f4"},
  ".cm-content":{caretColor:"#cdd6f4"},
  ".cm-cursor,.cm-dropCursor":{borderLeftColor:"#cdd6f4"},
  "&.cm-focused .cm-selectionBackground, .cm-selectionBackground, .cm-content ::selection":{backgroundColor:"#44475a"},
  ".cm-panels":{backgroundColor:"#282a36",color:"#f8f8f2"},
  ".cm-panels.cm-panels-top":{borderBottom:"2px solid black"},
  ".cm-panels.cm-panels-bottom":{borderTop:"2px solid black"},
  ".cm-searchMatch":{backgroundColor:"#72add8",outline:"1px solid #457dff"},
  ".cm-searchMatch.cm-searchMatch-selected":{backgroundColor:"#6199ff2f"},
  ".cm-activeLine":{backgroundColor:"#ffffff08"},
  ".cm-selectionMatch":{backgroundColor:"#aafe661a"},
  "&.cm-focused .cm-matchingBracket, &.cm-focused .cm-nonmatchingBracket":{backgroundColor:"#bad0f847"},
  ".cm-gutters":{backgroundColor:"#1e1e2e",color:"#6272a4",border:"none"},
  ".cm-activeLineGutter":{backgroundColor:"#ffffff08"},
  ".cm-foldPlaceholder":{backgroundColor:"transparent",border:"none",color:"#ddd"},
  ".cm-tooltip":{border:"none",backgroundColor:"#282a36"},
  ".cm-tooltip .cm-tooltip-arrow:before":{borderTopColor:"transparent",borderBottomColor:"transparent"},
  ".cm-tooltip .cm-tooltip-arrow:after":{borderTopColor:"#282a36",borderBottomColor:"#282a36"},
  ".cm-tooltip-autocomplete":{"& > ul > li[aria-selected]":{backgroundColor:"#44475a",color:"#f8f8f2"}},
},{dark:true});

function CodeEditor({value,onChange,lang,T,readOnly=false}){
  const containerRef=useRef(null);
  const viewRef=useRef(null);
  const onChangeRef=useRef(onChange);
  onChangeRef.current=onChange;
  const valueRef=useRef(value);
  valueRef.current=value;
  const externalUpdate=useRef(false);

  const getLangExt=useCallback(()=>{const fn=LANG_EXT[lang];return fn?fn():[];},[lang]);

  useEffect(()=>{
    if(!containerRef.current)return;
    const isDark=T.id==="dark";
    const updateListener=EditorView.updateListener.of(update=>{
      if(update.docChanged&&!externalUpdate.current){
        onChangeRef.current(update.state.doc.toString());
      }
    });
    const state=EditorState.create({
      doc:valueRef.current||"",
      extensions:[
        basicSetup,
        getLangExt(),
        isDark?oneDark:cmLightTheme,
        updateListener,
        EditorView.lineWrapping,
        EditorView.theme({
          "&":{fontSize:"13px",fontFamily:"'JetBrains Mono','Fira Code',monospace"},
          ".cm-scroller":{lineHeight:"1.75"},
          ".cm-content":{padding:"12px 0"},
          ".cm-gutters":{paddingRight:"4px"},
        }),
        ...(readOnly?[EditorState.readOnly.of(true),EditorView.editable.of(false)]:[]),
      ],
    });
    const view=new EditorView({state,parent:containerRef.current});
    viewRef.current=view;
    return()=>{view.destroy();viewRef.current=null;};
  },[lang,T.id,readOnly]);

  // Sync external value changes
  useEffect(()=>{
    const view=viewRef.current;
    if(!view)return;
    const currentDoc=view.state.doc.toString();
    if(value!==currentDoc){
      externalUpdate.current=true;
      view.dispatch({changes:{from:0,to:currentDoc.length,insert:value||""}});
      externalUpdate.current=false;
    }
  },[value]);

  return <div ref={containerRef} style={{position:"absolute",inset:0,overflow:"auto"}}/>;
}

/* ═══ LOGO ══════════════════════════════════════════════════ */
function Logo({sz=32,T}){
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
function LogoFull({T,onClick,sz=30}){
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

/* ═══ ATOMS ═════════════════════════════════════════════════ */
function Chip({color,bg,dot,children,T}){
  const c=color||T.accent;
  return <span style={{display:"inline-flex",alignItems:"center",gap:5,fontSize:11,fontWeight:600,padding:"2px 8px",borderRadius:4,fontFamily:F.body,whiteSpace:"nowrap",color:c,background:bg||(c+"18"),border:`1px solid ${c}2a`}}>
    {dot&&<span style={{width:5,height:5,borderRadius:"50%",background:c,flexShrink:0}}/>}{children}
  </span>;
}
function LangChip({lang,T}){const m=T.tags[lang]||{c:T.txt2,b:T.hover};return <Chip color={m.c} bg={m.b} T={T}>{lang}</Chip>;}
function DiffChip({diff,T}){const m={Easy:{c:T.green,b:T.greenBg},Medium:{c:T.amber,b:T.amberBg},Hard:{c:T.red,b:T.redBg}}[diff]||{c:T.txt2,b:T.hover};return <Chip color={m.c} bg={m.b} T={T}>{diff}</Chip>;}
function StatusChip({status,T}){return <Chip color={status==="active"?T.green:T.red} T={T} dot>{status==="active"?"Active":"Blocked"}</Chip>;}

function Btn({children,v="ghost",sz="md",onClick,disabled,full,T,style:sx={}}){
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

function Input({label,value,onChange,placeholder,type="text",mono,T,required,readOnly,sx={}}){
  const [f,sf]=useState(false);
  return <div style={sx}>
    {label&&<div style={{fontSize:9,fontWeight:700,color:T.txt3,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:6}}>{label}{required&&<span style={{color:T.red,marginLeft:3}}>*</span>}</div>}
    <input type={type} value={value} onChange={e=>onChange&&onChange(e.target.value)} placeholder={placeholder} readOnly={readOnly}
      onFocus={()=>sf(true)} onBlur={()=>sf(false)}
      style={{width:"100%",padding:"9px 12px",borderRadius:7,background:readOnly?T.bg:T.panel,border:`1.5px solid ${f&&!readOnly?T.accent:T.border}`,color:T.txt,fontSize:13,fontFamily:mono?F.mono:F.body,outline:"none",transition:"border .12s",boxShadow:f&&!readOnly?`0 0 0 3px ${T.accentLo}`:"none"}}/>
  </div>;
}

function Textarea({label,value,onChange,placeholder,rows=4,mono,T,sx={}}){
  const [f,sf]=useState(false);
  return <div style={sx}>
    {label&&<div style={{fontSize:9,fontWeight:700,color:T.txt3,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:6}}>{label}</div>}
    <textarea value={value} onChange={e=>onChange(e.target.value)} placeholder={placeholder} rows={rows}
      onFocus={()=>sf(true)} onBlur={()=>sf(false)}
      style={{width:"100%",padding:"9px 12px",borderRadius:7,background:T.panel,border:`1.5px solid ${f?T.accent:T.border}`,color:T.txt,fontSize:13,fontFamily:mono?F.mono:F.body,outline:"none",transition:"border .12s",boxShadow:f?`0 0 0 3px ${T.accentLo}`:"none"}}/>
  </div>;
}

function Sel({label,value,onChange,options,T,sx={}}){
  return <div style={sx}>
    {label&&<div style={{fontSize:9,fontWeight:700,color:T.txt3,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:6}}>{label}</div>}
    <select value={value} onChange={e=>onChange(e.target.value)}
      style={{width:"100%",padding:"9px 12px",borderRadius:7,background:T.panel,border:`1.5px solid ${T.border}`,color:T.txt,fontSize:13,fontFamily:F.body,outline:"none",appearance:"none",backgroundImage:`url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='7' viewBox='0 0 10 7'%3E%3Cpath d='M1 1l4 4 4-4' stroke='%23888' stroke-width='1.5' fill='none'/%3E%3C/svg%3E")`,backgroundRepeat:"no-repeat",backgroundPosition:"right 10px center"}}>
      {options.map(o=><option key={o.value||o} value={o.value||o}>{o.label||o}</option>)}
    </select>
  </div>;
}

function StatCard({label,value,sub,color,T}){
  return <div style={{padding:"16px 18px",background:T.card,border:`1px solid ${T.border}`,borderRadius:10,borderTop:`3px solid ${color||T.accent}`}}>
    <div style={{fontSize:9,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:10}}>{label}</div>
    <div style={{fontSize:26,fontWeight:800,color:color||T.accent,fontFamily:F.mono,marginBottom:3}}>{value}</div>
    <div style={{fontSize:11,color:T.txt3,fontFamily:F.body}}>{sub}</div>
  </div>;
}

function Spin({T,size=24}){return <div style={{width:size,height:size,border:`2px solid ${T.border}`,borderTopColor:T.accent,borderRadius:"50%",animation:"spin .7s linear infinite",flexShrink:0,display:"inline-block"}}/>;}

function THead({cols,T}){
  return <thead><tr style={{background:T.panel,borderBottom:`2px solid ${T.border}`}}>
    {cols.map(c=><th key={c} style={{padding:"10px 16px",textAlign:"left",fontSize:9,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,whiteSpace:"nowrap"}}>{c}</th>)}
  </tr></thead>;
}
function TRow({children,T,hi}){
  return <tr style={{borderBottom:`1px solid ${T.border}`,background:hi?T.accentLo:"transparent",transition:"background .1s"}}
    onMouseEnter={e=>{if(!hi)e.currentTarget.style.background=T.hover;}}
    onMouseLeave={e=>{e.currentTarget.style.background=hi?T.accentLo:"transparent";}}>
    {children}
  </tr>;
}
function TD({children,sx={}}){return <td style={{padding:"12px 16px",...sx}}>{children}</td>;}

function Modal({open,onClose,title,children,T,w=560}){
  if(!open)return null;
  return <div style={{position:"fixed",inset:0,background:"rgba(0,0,0,.76)",display:"flex",alignItems:"center",justifyContent:"center",zIndex:2000,padding:20}} onClick={onClose}>
    <div onClick={e=>e.stopPropagation()} style={{background:T.surface,border:`1px solid ${T.border}`,borderRadius:14,width:"100%",maxWidth:w,maxHeight:"90vh",display:"flex",flexDirection:"column",boxShadow:`0 24px 64px ${T.shadow}`}}>
      <div style={{padding:"18px 22px 16px",borderBottom:`1px solid ${T.border}`,display:"flex",alignItems:"center",justifyContent:"space-between",flexShrink:0}}>
        <div style={{fontFamily:T.id==="dark"?F.disp:F.body,fontSize:T.id==="dark"?20:16,fontWeight:700,color:T.txt,letterSpacing:T.id==="dark"?".04em":"normal"}}>{title}</div>
        <Btn v="ghost" sz="sm" T={T} onClick={onClose}>✕</Btn>
      </div>
      <div style={{padding:22,overflowY:"auto"}}>{children}</div>
    </div>
  </div>;
}

function Toast({msg,type,T}){
  const c={success:T.green,error:T.red,info:T.accent,warn:T.amber}[type]||T.accent;
  return <div style={{position:"fixed",bottom:24,right:24,zIndex:3000,padding:"12px 18px",borderRadius:8,background:T.card,border:`1px solid ${c}44`,boxShadow:`0 8px 24px ${T.shadow}`,display:"flex",alignItems:"center",gap:10,fontFamily:F.body,fontSize:13,color:T.txt,animation:"fadeUp .3s ease",minWidth:240}}>
    <div style={{width:8,height:8,borderRadius:"50%",background:c,flexShrink:0}}/>{msg}
  </div>;
}

function PageHdr({title,sub,action,T}){
  const dk=T.id==="dark";
  return <div style={{padding:"16px 24px 12px",borderBottom:`1px solid ${T.border}`,background:T.surface,display:"flex",alignItems:"center",justifyContent:"space-between",flexShrink:0,gap:12,flexWrap:"wrap"}}>
    <div>
      <h2 style={{margin:0,fontFamily:F.disp,fontSize:dk?23:19,fontWeight:700,color:T.txt,letterSpacing:dk?".05em":".01em"}}>{dk?title.toUpperCase():title}</h2>
      {sub&&<p style={{margin:"3px 0 0",fontSize:12,color:T.txt3,fontFamily:F.body}}>{sub}</p>}
    </div>
    {action&&<div style={{display:"flex",gap:8,alignItems:"center",flexWrap:"wrap"}}>{action}</div>}
  </div>;
}

function SearchBar({value,onChange,placeholder="Search…",T}){
  return <div style={{position:"relative"}}>
    <span style={{position:"absolute",left:9,top:"50%",transform:"translateY(-50%)",fontSize:13,color:T.txt3,pointerEvents:"none"}}>⌕</span>
    <input value={value} onChange={e=>onChange(e.target.value)} placeholder={placeholder}
      style={{padding:"6px 12px 6px 28px",borderRadius:6,background:T.panel,border:`1px solid ${T.border}`,color:T.txt,fontSize:12,outline:"none",width:190}}/>
  </div>;
}

function FilterTabs({options,active,onChange,T}){
  return <>{options.map(f=><div key={f} onClick={()=>onChange(f)} style={{padding:"5px 11px",borderRadius:6,cursor:"pointer",fontSize:12,fontFamily:F.body,fontWeight:active===f?700:400,background:active===f?T.accentLo:"transparent",color:active===f?T.accent:T.txt3,border:`1px solid ${active===f?T.accent+"44":T.border}`,transition:"all .12s"}}>{f}</div>)}</>;
}

/* ═══ SIDEBAR + TOPBAR ══════════════════════════════════════ */
const SNAV=[{id:"custom-debug",icon:"⌬",label:"Custom Debugger"},{id:"problems",icon:"▦",label:"Problem Set"},{id:"history",icon:"◷",label:"My History"},{id:"profile",icon:"◎",label:"Profile"}];
const INAV=[{id:"dashboard",icon:"▦",label:"Dashboard"},{id:"students",icon:"◈",label:"Manage Students"},{id:"active-students",icon:"◉",label:"Active Students"},{id:"problems-mgmt",icon:"⊟",label:"Problem Management"},{id:"submissions",icon:"◫",label:"All Submissions"},{id:"performance",icon:"◷",label:"Performance Tracker"},{id:"solved-students",icon:"✓",label:"Problem Solved"},{id:"profile",icon:"◎",label:"Profile"}];

function Sidebar({role,page,setPage,user,T,onLogout,onLogo}){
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

function Topbar({crumb,T,dark,setDark,showPanelToggle,panelOpen,setPanelOpen,sidebarOpen,setSidebarOpen}){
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

/* ═══ AUTH ══════════════════════════════════════════════════ */
function LoginPage({onLogin,dark,setDark,T,goForgot}){
  const dk=T.id==="dark";
  const [email,setEmail]=useState("student@pvp.edu");
  const [pw,setPw]=useState("password");
  const [role,setRole]=useState("student");
  const [loading,setLoading]=useState(false);
  const [foc,setFoc]=useState(null);
  const [err,setErr]=useState("");
  const [showPw,setShowPw]=useState(false);
  const submit=async()=>{
    setLoading(true);
    setErr("");
    const res=await api.post("/auth/login",{email,password:pw,role});
    if(res?.access_token){try{localStorage.setItem("dm_tok",res.access_token);}catch{}onLogin(role,email,res.name||"User");setLoading(false);return;}
    setLoading(false);
    if(res===null)setErr("Login failed. Backend may be offline.");
    else if(res?._error)setErr(res.detail||"Invalid email or password.");
    else setErr("Login failed. Check credentials.");
  };
  return <div style={{minHeight:"100vh",display:"flex",background:T.bg}}>
    {/* Brand panel */}
    <div style={{width:"44%",background:T.surface,borderRight:`1px solid ${T.border}`,padding:"52px 48px",display:"flex",flexDirection:"column",justifyContent:"space-between",position:"relative",overflow:"hidden"}}>
      {dk&&<div style={{position:"absolute",inset:0,opacity:.04,backgroundImage:"linear-gradient(#89E900 1px,transparent 1px),linear-gradient(90deg,#89E900 1px,transparent 1px)",backgroundSize:"28px 28px",pointerEvents:"none"}}/>}
      <div style={{position:"relative"}}>
        <div style={{display:"flex",alignItems:"center",justifyContent:"space-between",marginBottom:44}}>
          <LogoFull sz={34} T={T}/>
          <div onClick={()=>setDark(d=>!d)} style={{width:36,height:36,borderRadius:8,background:T.panel,border:`1px solid ${T.border}`,display:"flex",alignItems:"center",justifyContent:"center",cursor:"pointer",fontSize:14}}>{dk?"☀️":"🌙"}</div>
        </div>
        <div style={{display:"inline-flex",alignItems:"center",gap:6,background:T.accentLo,border:`1px solid ${T.accent}33`,borderRadius:100,padding:"4px 14px",marginBottom:20}}>
          <div style={{width:6,height:6,borderRadius:"50%",background:T.green}}/>
          <span style={{fontSize:11,color:T.accent,fontWeight:600}}>Enterprise Educational Platform</span>
        </div>
        <h2 style={{fontFamily:F.disp,fontSize:dk?38:28,fontWeight:700,color:T.txt,lineHeight:1.15,marginBottom:18,letterSpacing:dk?".05em":".01em"}}>
          {dk?<>AI-POWERED<br/>DEBUGGING<br/><span style={{color:T.accent}}>EDUCATION</span></>:<>AI-powered debugging<br/>for engineering education</>}
        </h2>
        <p style={{fontSize:13,color:T.txt2,lineHeight:1.8,marginBottom:28,fontFamily:F.body}}>The agent analyses code, generates a verified fix, and explains the concept — students learn, not just copy.</p>
        {["Python · Java · C · C++ · JavaScript","Custom code + predefined problem debugger","Test case runner with AI fix verification","Instructor: full problem & student management","Real-time performance tracking & analytics"].map(t=><div key={t} style={{display:"flex",alignItems:"center",gap:10,marginBottom:10}}>
          <span style={{color:T.accent,fontSize:11,flexShrink:0,fontFamily:F.mono}}>▸</span>
          <span style={{fontSize:13,color:T.txt2,fontFamily:F.body}}>{t}</span>
        </div>)}
      </div>
      <div>
        <div style={{height:1,background:T.border,marginBottom:16}}/>
        <div style={{display:"flex",gap:28}}>
          {[["5","Languages"],["40+","Bug examples"],["3-step","AI pipeline"]].map(([v,l])=><div key={l}><div style={{fontSize:20,fontWeight:800,color:T.accent,fontFamily:F.mono}}>{v}</div><div style={{fontSize:11,color:T.txt3,fontFamily:F.body}}>{l}</div></div>)}
        </div>
      </div>
    </div>
    {/* Form panel */}
    <div style={{flex:1,display:"flex",alignItems:"center",justifyContent:"center",padding:40}}>
      <div style={{width:"100%",maxWidth:390}}>
        <h1 style={{fontFamily:dk?F.disp:F.body,fontSize:dk?28:22,fontWeight:700,color:T.txt,marginBottom:6,letterSpacing:dk?".04em":"normal"}}>{dk?"SIGN IN":"Sign in to your workspace"}</h1>
        <p style={{fontSize:13,color:T.txt3,marginBottom:28,fontFamily:F.body}}>Enter your institutional credentials to continue.</p>
        <div style={{marginBottom:20}}>
          <div style={{fontSize:9,fontWeight:700,color:T.txt3,marginBottom:7,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono}}>Account Type</div>
          <div style={{display:"grid",gridTemplateColumns:"1fr 1fr",gap:8}}>
            {[{r:"student",lbl:"👨‍💻 Student"},{r:"instructor",lbl:"🎓 Instructor"}].map(({r,lbl})=><div key={r} onClick={()=>setRole(r)} style={{padding:"11px",borderRadius:8,cursor:"pointer",textAlign:"center",fontFamily:F.body,fontSize:12,fontWeight:role===r?700:400,transition:"all .12s",border:`1.5px solid ${role===r?T.accent:T.border}`,background:role===r?T.accentLo:T.panel,color:role===r?T.accent:T.txt3}}>{lbl}</div>)}
          </div>
        </div>
        <div style={{marginBottom:12}}>
          <div style={{fontSize:9,fontWeight:700,color:T.txt3,marginBottom:6,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono}}>Email *</div>
          <input value={email} onChange={e=>setEmail(e.target.value)} onFocus={()=>setFoc("e")} onBlur={()=>setFoc(null)} style={{width:"100%",padding:"10px 12px",borderRadius:7,background:T.panel,border:`1.5px solid ${foc==="e"?T.accent:T.border}`,color:T.txt,fontSize:13,fontFamily:F.body,outline:"none",transition:"all .12s",boxShadow:foc==="e"?`0 0 0 3px ${T.accentLo}`:"none"}}/>
        </div>
        <div style={{marginBottom:8}}>
          <div style={{fontSize:9,fontWeight:700,color:T.txt3,marginBottom:6,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono}}>Password *</div>
          <div style={{position:"relative"}}>
            <input type={showPw?"text":"password"} value={pw} onChange={e=>setPw(e.target.value)} onFocus={()=>setFoc("p")} onBlur={()=>setFoc(null)} style={{width:"100%",padding:"10px 38px 10px 12px",borderRadius:7,background:T.panel,border:`1.5px solid ${foc==="p"?T.accent:T.border}`,color:T.txt,fontSize:13,fontFamily:F.body,outline:"none",transition:"all .12s",boxShadow:foc==="p"?`0 0 0 3px ${T.accentLo}`:"none"}}/>
            <div onClick={()=>setShowPw(v=>!v)} style={{position:"absolute",right:10,top:"50%",transform:"translateY(-50%)",cursor:"pointer",color:T.txt2,display:"flex",alignItems:"center",justifyContent:"center",width:22,height:22}} title={showPw?"Hide password":"Show password"}>
              {showPw
                ? <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94"/><path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19"/><path d="M1 1l22 22"/><path d="M14.12 14.12a3 3 0 1 1-4.24-4.24"/></svg>
                : <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>}
            </div>
          </div>
        </div>
        <div style={{textAlign:"right",marginBottom:20}}><span onClick={goForgot} style={{fontSize:12,color:T.accent,cursor:"pointer",fontFamily:F.body}}>Forgot password?</span></div>
        <button onClick={submit} disabled={loading} style={{width:"100%",padding:"11px",fontFamily:F.body,fontSize:14,fontWeight:700,border:"none",borderRadius:7,cursor:loading?"not-allowed":"pointer",transition:"all .12s",display:"flex",alignItems:"center",justifyContent:"center",gap:8,background:loading?T.accentDk:T.accent,color:dk?"#111":"#fff"}}>
          {loading?<><Spin T={T} size={14}/>Signing in…</>:"Sign in →"}
        </button>
        {err&&<div style={{marginTop:10,padding:"8px 10px",borderRadius:6,background:T.redBg,border:`1px solid ${T.red}33`,fontSize:12,color:T.red,fontFamily:F.body}}>{err}</div>}
        <div style={{marginTop:22,padding:14,background:T.panel,border:`1px solid ${T.border}`,borderRadius:8}}>
          <div style={{fontSize:9,fontWeight:700,color:T.txt4,marginBottom:9,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono}}>Demo — click to fill</div>
          {[{l:"Student",e:"student@pvp.edu",r:"student"},{l:"Instructor",e:"instructor@pvp.edu",r:"instructor"}].map(d=><div key={d.l} onClick={()=>{setEmail(d.e);setRole(d.r);setPw("password");}} style={{display:"flex",justifyContent:"space-between",padding:"7px 9px",borderRadius:5,cursor:"pointer",background:T.card,marginBottom:4,transition:"background .1s"}} onMouseEnter={e=>e.currentTarget.style.background=T.hover} onMouseLeave={e=>e.currentTarget.style.background=T.card}>
            <span style={{fontSize:11,color:T.txt3,fontFamily:F.body}}>{d.l}</span>
            <span style={{fontSize:11,color:T.accent,fontFamily:F.mono}}>{d.e}</span>
          </div>)}
        </div>
      </div>
    </div>
  </div>;
}

function ForgotPage({T,goBack,goReset}){
  const dk=T.id==="dark";
  const [email,setEmail]=useState("");const [sent,setSent]=useState(false);const [loading,setLoading]=useState(false);const [err,setErr]=useState("");
  const submit=async()=>{if(!email)return;setLoading(true);setErr("");const res=await api.post("/auth/forgot-password",{email});setLoading(false);if(res&&res.message){setSent(true);}else{setErr("Failed to send reset link. Backend may be offline.");}};
  return <div style={{minHeight:"100vh",display:"flex",alignItems:"center",justifyContent:"center",background:T.bg,padding:20}}>
    <div style={{width:"100%",maxWidth:440,background:T.surface,border:`1px solid ${T.border}`,borderRadius:16,padding:40,boxShadow:`0 16px 48px ${T.shadow}`}}>
      <div style={{display:"flex",justifyContent:"center",marginBottom:24}}><Logo sz={44} T={T}/></div>
      {!sent?<>
        <h2 style={{fontFamily:dk?F.disp:F.body,fontSize:dk?24:20,fontWeight:700,color:T.txt,marginBottom:8,textAlign:"center"}}>{dk?"FORGOT PASSWORD":"Forgot Password"}</h2>
        <p style={{fontSize:13,color:T.txt3,textAlign:"center",marginBottom:28,lineHeight:1.6,fontFamily:F.body}}>Enter your institutional email — we'll send a reset link.</p>
        <Input label="Email Address" value={email} onChange={setEmail} placeholder="you@institution.edu" T={T} required sx={{marginBottom:14}}/>
        {err&&<div style={{padding:"8px 12px",borderRadius:6,background:T.redBg,border:`1px solid ${T.red}30`,fontSize:12,color:T.red,marginBottom:14,fontFamily:F.body}}>{err}</div>}
        <Btn v="primary" sz="lg" T={T} onClick={submit} full disabled={loading}>{loading?<><Spin T={T} size={14}/>Sending…</>:"Send Reset Link"}</Btn>
        <div style={{textAlign:"center",marginTop:16}}><span onClick={goBack} style={{fontSize:12,color:T.accent,cursor:"pointer",fontFamily:F.body}}>← Back to sign in</span></div>
      </>:<div style={{textAlign:"center"}}>
        <div style={{fontSize:48,marginBottom:16}}>📧</div>
        <h2 style={{fontFamily:dk?F.disp:F.body,fontSize:dk?22:18,fontWeight:700,color:T.txt,marginBottom:10}}>{dk?"CHECK YOUR EMAIL":"Check Your Email"}</h2>
        <p style={{fontSize:13,color:T.txt3,lineHeight:1.7,marginBottom:24,fontFamily:F.body}}>Reset link sent to <strong style={{color:T.txt}}>{email}</strong>. Expires in 30 min.</p>
        <Btn v="primary" T={T} onClick={goReset} full>Enter Reset Code</Btn>
        <div style={{marginTop:14}}><span onClick={goBack} style={{fontSize:12,color:T.accent,cursor:"pointer",fontFamily:F.body}}>← Back to sign in</span></div>
      </div>}
    </div>
  </div>;
}

function ResetPage({T,goBack}){
  const dk=T.id==="dark";
  const [code,setCode]=useState("");const [pw,setPw]=useState("");const [pw2,setPw2]=useState("");
  const [done,setDone]=useState(false);const [loading,setLoading]=useState(false);const [err,setErr]=useState("");
  const submit=async()=>{if(pw!==pw2){setErr("Passwords don't match");return;}if(pw.length<6){setErr("Min 6 characters");return;}setLoading(true);setErr("");const res=await api.post("/auth/reset-password",{code,password:pw});setLoading(false);if(res&&!res._error&&res.message){setDone(true);}else{setErr(res?._error?res.detail:"Invalid or expired reset code.");}};
  return <div style={{minHeight:"100vh",display:"flex",alignItems:"center",justifyContent:"center",background:T.bg,padding:20}}>
    <div style={{width:"100%",maxWidth:440,background:T.surface,border:`1px solid ${T.border}`,borderRadius:16,padding:40,boxShadow:`0 16px 48px ${T.shadow}`}}>
      <div style={{display:"flex",justifyContent:"center",marginBottom:24}}><Logo sz={44} T={T}/></div>
      {!done?<>
        <h2 style={{fontFamily:dk?F.disp:F.body,fontSize:dk?24:20,fontWeight:700,color:T.txt,marginBottom:8,textAlign:"center"}}>{dk?"RESET PASSWORD":"Reset Password"}</h2>
        <p style={{fontSize:13,color:T.txt3,textAlign:"center",marginBottom:24,fontFamily:F.body}}>Enter the code from your email and choose a new password.</p>
        <Input label="Reset Code" value={code} onChange={setCode} placeholder="6-digit code" mono T={T} sx={{marginBottom:12}} required/>
        <Input label="New Password" value={pw} onChange={setPw} type="password" T={T} sx={{marginBottom:12}} required/>
        <Input label="Confirm Password" value={pw2} onChange={setPw2} type="password" T={T} sx={{marginBottom:20}} required/>
        {err&&<div style={{padding:"8px 12px",borderRadius:6,background:T.redBg,border:`1px solid ${T.red}30`,fontSize:12,color:T.red,marginBottom:14,fontFamily:F.body}}>{err}</div>}
        <Btn v="primary" sz="lg" T={T} onClick={submit} full disabled={loading}>{loading?<><Spin T={T} size={14}/>Updating…</>:"Reset Password"}</Btn>
        <div style={{textAlign:"center",marginTop:16}}><span onClick={goBack} style={{fontSize:12,color:T.accent,cursor:"pointer",fontFamily:F.body}}>← Back to sign in</span></div>
      </>:<div style={{textAlign:"center"}}>
        <div style={{fontSize:48,marginBottom:16}}>✅</div>
        <h2 style={{fontFamily:dk?F.disp:F.body,fontSize:dk?22:18,fontWeight:700,color:T.green,marginBottom:10}}>Password Updated!</h2>
        <p style={{fontSize:13,color:T.txt3,marginBottom:24,fontFamily:F.body}}>Your password has been reset successfully.</p>
        <Btn v="primary" T={T} onClick={goBack} full>Back to Sign In</Btn>
      </div>}
    </div>
  </div>;
}

/* ═══ DRAG HANDLE (resizable panel divider) ════════════════ */
function DragHandle({T,onDrag}){
  const handleMouseDown=useCallback(e=>{
    e.preventDefault();
    const startX=e.clientX;
    const onMove=ev=>{onDrag(ev.clientX-startX);};
    const onUp=()=>{document.removeEventListener("mousemove",onMove);document.removeEventListener("mouseup",onUp);document.body.style.cursor="";document.body.style.userSelect="";};
    document.body.style.cursor="col-resize";document.body.style.userSelect="none";
    document.addEventListener("mousemove",onMove);document.addEventListener("mouseup",onUp);
  },[onDrag]);
  return <div onMouseDown={handleMouseDown} style={{width:6,flexShrink:0,cursor:"col-resize",background:"transparent",display:"flex",alignItems:"center",justifyContent:"center",transition:"background .15s"}}
    onMouseEnter={e=>e.currentTarget.style.background=T.border}
    onMouseLeave={e=>e.currentTarget.style.background="transparent"}>
    <div style={{width:2,height:32,borderRadius:1,background:T.txt4,opacity:.5}}/>
  </div>;
}

/* ═══ DEBUG ENGINE ══════════════════════════════════════════ */
function DebugEngine({T,initialCode="",initialLang="Python",testCases=[],hints=[],showLangSelect,onApplyFix,problemId,problemDesc="",onTestCasesChange,onProblemDescChange,isCustom,hideTimer}){
  const dk=T.id==="dark";
  const [lang,setLang]=useState(initialLang);
  const [code,setCode]=useState(initialCode);
  const [state,setState]=useState("idle");
  const [step,setStep]=useState(-1);
  const [done,setDone]=useState(false);
  const [tab,setTab]=useState("diff");
  const [hint,setHint]=useState(-1);
  const [tcRes,setTcRes]=useState([]);
  const [tcRun,setTcRun]=useState(false);
  const [disc,setDisc]=useState([]);
  const [msg,setMsg]=useState("");

  const [secs,setSecs]=useState(2700);
  const [timerOn,setTimerOn]=useState(false);
  const [tabSw,setTabSw]=useState(0);
  const [apiErr,setApiErr]=useState("");
  const [result,setResult]=useState(null);
  const [elapsed,setElapsed]=useState(0);
  const tick=useRef(null);
  const elTick=useRef(null);

  useEffect(()=>{if(timerOn&&secs>0){tick.current=setInterval(()=>setSecs(s=>s-1),1000);}return()=>clearInterval(tick.current);},[timerOn,secs>0]);
  useEffect(()=>{const h=()=>{if(document.hidden&&timerOn)setTabSw(w=>w+1);};document.addEventListener("visibilitychange",h);return()=>document.removeEventListener("visibilitychange",h);},[timerOn]);
  useEffect(()=>{const h=e=>{if((e.ctrlKey||e.metaKey)&&e.key==="Enter"){e.preventDefault();if(state==="idle")runDebug();}};window.addEventListener("keydown",h);return()=>window.removeEventListener("keydown",h);},[state,code,lang]);

  const runTests=async()=>{
    if(!code||!code.trim()){setApiErr("Please paste or write some code before running tests.");return;}
    setTcRun(true);setApiErr("");
    const res=await api.post("/run-tests",{code,language:lang,test_cases:testCases,problem_id:problemId});
    if(res?.results&&Array.isArray(res.results)){
      setTcRes(res.results.map((r,i)=>({
        input:r.input ?? testCases[i]?.input ?? "",
        expected:r.expected ?? testCases[i]?.expected ?? "",
        got:r.got ?? "",
        passed:!!r.passed,
      })));
      setApiErr("");
    }else{
      setApiErr("Run tests failed: backend did not return results.");
    }
    setTcRun(false);
  };

  const runDebug=async()=>{
    // ── Input validation ──
    if(!code||!code.trim()){setApiErr("Please paste or write some code before debugging.");return;}
    if(!problemId&&!problemDesc?.trim()&&testCases.every(tc=>!tc.input&&!tc.expected_output&&!tc.expected)){
      setApiErr("Please add a problem description or at least one test case for custom debugging.");return;
    }
    setState("running");setDone(false);setTimerOn(true);setApiErr("");setElapsed(0);
    elTick.current=setInterval(()=>setElapsed(e=>e+1),1000);
    let debugRes;
    if(problemId){
      // Predefined problem — use /api/debug
      debugRes=await api.post("/debug",{problem_id:problemId,code,language:lang});
    }else{
      // Custom code — use /api/debug-ai with problem description + test cases
      debugRes=await api.post("/debug-ai",{code,language:lang.toLowerCase(),problem_desc:problemDesc||"Debug and fix this code",test_cases:testCases.filter(tc=>tc.input||tc.expected_output).map(tc=>({input:tc.input||"",expected_output:tc.expected_output||tc.expected||""}))});
    }
    if(!debugRes||debugRes._error){
      setState("idle");
      setTimerOn(false);
      clearInterval(elTick.current);
      setApiErr(debugRes?.detail||"Debug failed: backend unavailable or returned error.");
      return;
    }
    // Detect AI rate-limit / total failure
    const conf=debugRes.confidence||0;
    const fixedSame=debugRes.fixed_code&&debugRes.fixed_code.trim()===code.trim();
    if(conf<=30&&fixedSame){
      setApiErr("AI providers are currently rate-limited or unavailable. Your code was not analyzed. Please try again in a few minutes.");
    }else if(conf<=30){
      setApiErr("AI analysis had low confidence. Results may be incomplete — review carefully.");
    }
    setResult(debugRes);
    let s=0;
    const next=()=>{setStep(s);const ms=PIPE[s].ms;if(s<PIPE.length-1){setTimeout(()=>{s++;next();},ms);}else{setTimeout(()=>{setState("done");setDone(true);setTimerOn(false);clearInterval(tick.current);clearInterval(elTick.current);},ms);}};
    next();
  };

  const applyFix=()=>{
    const f=result?.fixed_code||code;
    setCode(f);onApplyFix&&onApplyFix(f);
  };

  const fmt=s=>`${String(Math.floor(s/60)).padStart(2,"0")}:${String(s%60).padStart(2,"0")}`;
  const tc=secs<300?T.red:secs<600?T.amber:T.green;

  return <div style={{display:"flex",flexDirection:"column",overflow:"hidden",flex:1}}>
    <div style={{padding:"10px 20px",background:T.surface,borderBottom:`1px solid ${T.border}`,display:"flex",alignItems:"center",justifyContent:"space-between",flexShrink:0,gap:12}}>
      <div style={{display:"flex",alignItems:"center",gap:12,flex:1,minWidth:0}}>
        {showLangSelect
          ?<select value={lang} onChange={e=>{setLang(e.target.value);setState("idle");setDone(false);setStep(-1);setResult(null);}}
              style={{padding:"6px 32px 6px 10px",borderRadius:6,background:T.panel,border:`1px solid ${T.border}`,color:T.txt,fontSize:12,fontFamily:F.body,outline:"none",appearance:"none",backgroundImage:`url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='7' viewBox='0 0 10 7'%3E%3Cpath d='M1 1l4 4 4-4' stroke='%23888' stroke-width='1.5' fill='none'/%3E%3C/svg%3E")`,backgroundRepeat:"no-repeat",backgroundPosition:"right 10px center",minWidth:148}}>
              {LANGS.map(l=><option key={l} value={l}>{l}</option>)}
            </select>
           :<LangChip lang={lang} T={T}/>} 
      </div>
      <div style={{display:"flex",alignItems:"center",gap:10,flexShrink:0}}>
        {!isCustom&&!hideTimer&&tabSw>0&&<div style={{padding:"4px 10px",borderRadius:5,background:T.redBg,border:`1px solid ${T.red}33`}}><span style={{fontSize:10,color:T.red,fontWeight:700,fontFamily:F.mono}}>⚠ {tabSw} switch{tabSw>1?"es":""}</span></div>}
        {!isCustom&&!hideTimer&&<div style={{display:"flex",alignItems:"center",gap:6,padding:"6px 14px",borderRadius:7,background:timerOn?(secs<300?T.redBg:T.panel):T.panel,border:`1px solid ${timerOn?(secs<300?T.red+"55":T.border):T.border}`}}>
          <span style={{fontSize:12}}>⏱</span><span style={{fontSize:14,fontWeight:700,color:timerOn?tc:T.txt3,fontFamily:F.mono}}>{fmt(secs)}</span>
        </div>}
        <span style={{fontSize:10,color:T.txt4,fontFamily:F.mono}}>⌘↵</span>
      </div>
    </div>

    {apiErr&&<div style={{padding:"8px 12px",background:T.redBg,borderBottom:`1px solid ${T.red}33`,fontSize:12,color:T.red,fontFamily:F.body}}>{apiErr}</div>}

    {state!=="idle"&&<div style={{display:"flex",alignItems:"center",padding:"0 20px",background:T.panel,borderBottom:`1px solid ${T.border}`,height:40,flexShrink:0}}>
      {PIPE.map((s,i)=>{const d=done||i<step,a=!done&&i===step;return <div key={i} style={{display:"flex",alignItems:"center"}}>
        <div style={{display:"flex",alignItems:"center",gap:6,padding:"0 9px",color:d?T.green:a?T.accent:T.txt4,fontSize:11,fontFamily:F.body,fontWeight:a?700:400}}>
          {d?<span style={{color:T.green,fontSize:10}}>✓</span>:a?<span style={{display:"inline-block",width:9,height:9,border:`1.5px solid ${T.accent}`,borderTopColor:"transparent",borderRadius:"50%",animation:"spin .7s linear infinite"}}/>:<span style={{display:"inline-block",width:9,height:9,border:`1.5px solid ${T.border}`,borderRadius:"50%"}}/>}
          {s.label}
        </div>
        {i<PIPE.length-1&&<div style={{width:12,height:1,background:T.border}}/>}
      </div>;})}
      {done&&<span style={{marginLeft:"auto"}}><Chip color={result?.tests_passed?T.green:T.amber} T={T} dot>{result?.tests_passed?"Verified":"Needs review"}</Chip></span>}
    </div>}

    <div style={{flex:1,display:"grid",gridTemplateColumns:state==="idle"?"1fr":"1fr 1fr",overflow:"hidden"}}>
      <div style={{borderRight:state==="idle"?"none":`1px solid ${T.border}`,display:"flex",flexDirection:"column",overflow:"hidden"}}>
        <div style={{padding:"7px 14px",background:T.panel,borderBottom:`1px solid ${T.border}`,display:"flex",alignItems:"center",justifyContent:"space-between",flexShrink:0}}>
          <div style={{display:"flex",alignItems:"center",gap:8}}>
            <span style={{fontSize:11,color:T.txt3,fontFamily:F.mono}}>editor</span>
            <span style={{color:T.txt4}}>·</span>
            <span style={{fontSize:11,color:T.txt4,fontFamily:F.mono}}>solution.{lang==="Java"?"java":lang==="Python"?"py":lang==="C++"?"cpp":lang==="JavaScript"?"js":"c"}</span>
          </div>
          <div style={{display:"flex",gap:6}}>
            {testCases.length>0&&<Btn v="amber" sz="sm" T={T} onClick={runTests} disabled={tcRun}>{tcRun?<><Spin T={T} size={10}/>Running…</>:"▶ Run Tests"}</Btn>}
            {state==="idle"&&<><Btn v="ghost" sz="sm" T={T} onClick={()=>setCode(initialCode||"")}>↺ Reset</Btn><Btn v="primary" sz="sm" T={T} onClick={runDebug}>🔍 Debug</Btn></>}
            {state==="running"&&!done&&<Btn v="ghost" sz="sm" T={T} disabled>Analysing…</Btn>}
            {done&&<><Btn v="success" sz="sm" T={T} onClick={applyFix}>✓ Apply Fix</Btn><Btn v="ghost" sz="sm" T={T} onClick={()=>{setState("idle");setStep(-1);setDone(false);setResult(null);}}>↺ Re-run</Btn></>}
          </div>
        </div>
        <div style={{flex:1,overflow:"hidden",background:T.editorBg,position:"relative"}}>
          <CodeEditor value={code} onChange={setCode} lang={lang} T={T}/>
        </div>
        {tcRes.length>0&&<div style={{borderTop:`1px solid ${T.border}`,background:T.panel,padding:"10px 14px",maxHeight:220,overflow:"auto",flexShrink:0}}>
          <div style={{fontSize:10,fontWeight:700,color:T.txt3,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:8}}>Test Results</div>
          {tcRes.map((tc,i)=><div key={i} style={{display:"flex",alignItems:"center",gap:10,marginBottom:5,padding:"6px 10px",borderRadius:5,background:tc.passed?T.greenBg:T.redBg,border:`1px solid ${tc.passed?T.green+"28":T.red+"28"}`}}>
            <span style={{color:tc.passed?T.green:T.red,fontSize:12,flexShrink:0,fontFamily:F.mono}}>{tc.passed?"✓":"✗"}</span>
            <span style={{fontSize:12,fontFamily:F.mono,color:T.txt3,flex:1}}>Input: {tc.input}</span>
            <span style={{fontSize:12,fontFamily:F.mono,color:T.txt2}}>Expected: {tc.expected}</span>
            <span style={{fontSize:12,fontFamily:F.mono,color:tc.passed?T.green:T.red}}>Got: {tc.got}</span>
          </div>)}
        </div>}
        {hints.length>0&&<div style={{borderTop:`1px solid ${T.border}`,background:T.panel,padding:"9px 14px",flexShrink:0}}>
          <div style={{display:"flex",alignItems:"center",justifyContent:"space-between",marginBottom:hint>=0?8:0}}>
            <span style={{fontSize:11,color:T.txt3}}>💡 Hints ({hints.length})</span>
            <div style={{display:"flex",gap:5}}>{hints.map((_,i)=><Btn key={i} v={i<=hint?"accent":"ghost"} sz="sm" T={T} onClick={()=>setHint(i)}>Hint {i+1}</Btn>)}</div>
          </div>
          {hint>=0&&<div style={{padding:"8px 10px",borderRadius:5,background:T.amberBg,border:`1px solid ${T.amber}33`,fontSize:12,color:T.txt2,lineHeight:1.6,fontFamily:F.body}}>{hints[hint]}</div>}
        </div>}
      </div>

      {state!=="idle"&&<div style={{display:"flex",flexDirection:"column",overflow:"hidden"}}>
        {state==="running"&&!done&&<div style={{flex:1,display:"flex",flexDirection:"column",alignItems:"center",justifyContent:"center",gap:14}}>
          <Spin T={T} size={36}/>
          <div style={{fontSize:13,color:T.txt2,fontFamily:F.body}}>{PIPE[step]?.label||"Initialising"}…</div>
          <div style={{fontSize:11,color:T.txt4,fontFamily:F.mono}}>Step {step+1} / {PIPE.length}</div>
          <div style={{fontSize:11,color:T.txt3,fontFamily:F.body,marginTop:8,textAlign:"center",lineHeight:1.6}}>AI is analyzing your code. This may take up to 2 minutes…<br/><span style={{fontFamily:F.mono,color:T.txt4}}>Elapsed: {Math.floor(elapsed/60)}:{String(elapsed%60).padStart(2,"0")}</span></div>
        </div>}

        {done&&<div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}}>
          <div style={{padding:"10px 18px",background:result?.tests_passed?T.greenBg:T.amberBg,borderBottom:`1px solid ${result?.tests_passed?T.green:T.amber}25`,display:"flex",alignItems:"center",justifyContent:"space-between",flexShrink:0}}>
            <div style={{display:"flex",alignItems:"center",gap:8}}><span style={{color:result?.tests_passed?T.green:T.amber,fontSize:14}}>{result?.tests_passed?"✓":"⚠"}</span><span style={{fontSize:13,fontWeight:600,color:result?.tests_passed?T.green:T.amber,fontFamily:F.body}}>{result?.tests_passed?"Fix verified — ready to apply":"Debug completed — review before applying"}</span></div>
            <div style={{display:"flex",alignItems:"center",gap:8}}>
              <Btn v="success" sz="sm" T={T} onClick={applyFix}>✓ Apply Fix</Btn>
            </div>
          </div>
          <div style={{display:"flex",borderBottom:`1px solid ${T.border}`,background:T.panel,padding:"0 14px",flexShrink:0}}>
            {[["diff","Patch Diff"],["explanation","Explanation"],["tests",`Tests (${(result?.test_results||[]).filter(t=>t.passed).length}/${(result?.test_results||[]).length||0})`],["discussion",`Discussion (${disc.length})`]].map(([id,lbl])=><div key={id} onClick={()=>setTab(id)} style={{padding:"9px 11px",cursor:"pointer",fontSize:12,fontWeight:tab===id?700:400,color:tab===id?T.accent:T.txt3,borderBottom:`2px solid ${tab===id?T.accent:"transparent"}`,marginBottom:-1,transition:"all .1s",fontFamily:F.body}}>{lbl}</div>)}
          </div>
          <div style={{flex:1,overflow:"auto",padding:14}}>
            {tab==="diff"&&<div style={{background:T.editorBg,borderRadius:8,border:`1px solid ${T.border}`,overflow:"hidden"}}>
              <div style={{padding:"7px 12px",background:T.panel,borderBottom:`1px solid ${T.border}`,display:"flex",justifyContent:"space-between"}}>
                <span style={{fontSize:11,color:T.txt3,fontFamily:F.mono}}>patch.diff</span>
                <div style={{display:"flex",gap:10}}><span style={{fontSize:11,color:T.red,fontFamily:F.mono}}>−2</span><span style={{fontSize:11,color:T.green,fontFamily:F.mono}}>+2</span></div>
              </div>
              {result?.fixed_code
                ?<div style={{padding:12,fontSize:12,fontFamily:F.mono,color:T.editorTxt,whiteSpace:"pre-wrap"}}>{result.fixed_code}</div>
                :<div style={{padding:"24px 16px",textAlign:"center",color:T.txt4,fontSize:13,fontFamily:F.body}}>No diff available — run the debugger to see the fix.</div>}
            </div>}
            {tab==="explanation"&&<div style={{display:"flex",flexDirection:"column",gap:10}}>
              {[{l:"Root Cause",c:T.red,t:result?.root_cause||result?.execution_result?.error||"No root cause identified."},{l:"Fix Applied",c:T.green,t:result?.explanation||"No explanation returned."},{l:"Concept Learned",c:T.accent,t:result?.concept_learned||"Review the fix to understand the underlying concept."}].map(s=><div key={s.l} style={{padding:"12px 14px",borderRadius:6,background:T.panel,border:`1px solid ${T.border}`,borderLeft:`3px solid ${s.c}`}}>
                <div style={{fontSize:9,fontWeight:700,color:s.c,marginBottom:5,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono}}>{s.l}</div>
                <div style={{fontSize:12,color:T.txt2,lineHeight:1.7,fontFamily:F.body}}>{s.t}</div>
              </div>)}
            </div>}
            {tab==="tests"&&<div style={{display:"flex",flexDirection:"column",gap:6}}>
              {(result?.test_results||[]).map((t,i)=><div key={i} style={{display:"flex",alignItems:"center",gap:12,padding:"9px 12px",borderRadius:6,background:t.passed?T.greenBg:T.redBg,border:`1px solid ${t.passed?T.green+"28":T.red+"28"}`}}>
                <span style={{color:t.passed?T.green:T.red,fontSize:12,flexShrink:0}}>{t.passed?"✓":"✗"}</span>
                <span style={{fontSize:11,fontFamily:F.mono,color:T.txt3,flex:1}}>{t.input||""}</span>
                <span style={{fontSize:11,fontFamily:F.mono}}><span style={{color:T.txt4}}>exp </span><span style={{color:T.txt2}}>{t.expected||""}</span></span>
                <span style={{fontSize:11,fontFamily:F.mono}}><span style={{color:T.txt4}}>got </span><span style={{color:t.passed?T.green:T.red}}>{t.got||""}</span></span>
              </div>)}
              {!(result?.test_results||[]).length&&<div style={{fontSize:12,color:T.txt3,fontFamily:F.body}}>No test results returned.</div>}
            </div>}
            {tab==="discussion"&&<div style={{display:"flex",flexDirection:"column",gap:10}}>
              <div style={{display:"flex",gap:8}}>
                <input value={msg} onChange={e=>setMsg(e.target.value)} onKeyDown={e=>{if(e.key==="Enter"&&!e.shiftKey&&msg.trim()){setDisc(d=>[{u:"You",t:"just now",txt:msg},...d]);setMsg("");}}} placeholder="Share your approach…" style={{flex:1,padding:"8px 12px",borderRadius:6,background:T.panel,border:`1px solid ${T.border}`,color:T.txt,fontSize:12,outline:"none"}}/>
                <Btn v="primary" sz="sm" T={T} onClick={()=>{if(msg.trim()){setDisc(d=>[{u:"You",t:"just now",txt:msg},...d]);setMsg("");}}}>Post</Btn>
              </div>
              {disc.length===0&&<div style={{textAlign:"center",padding:"32px 0",color:T.txt4,fontSize:12,fontFamily:F.body}}>No comments yet — start the discussion!</div>}
              {disc.map((d,i)=><div key={i} style={{padding:"12px 14px",borderRadius:6,background:T.panel,border:`1px solid ${T.border}`}}>
                <div style={{display:"flex",justifyContent:"space-between",marginBottom:5}}><span style={{fontSize:12,fontWeight:600,color:T.txt,fontFamily:F.body}}>{d.u}</span><span style={{fontSize:10,color:T.txt3,fontFamily:F.mono}}>{d.t}</span></div>
                <div style={{fontSize:12,color:T.txt2,lineHeight:1.6,fontFamily:F.body}}>{d.txt}</div>
              </div>)}
            </div>}
          </div>
        </div>}
      </div>}
    </div>

  </div>;
}

/* ═══ STUDENT PAGES ═════════════════════════════════════════ */
function CustomDebugPage({T,panelOpen}){
  const [problemDesc,setProblemDesc]=useState("");
  const [testCases,setTestCases]=useState([{input:"",expected_output:""}]);
  const [panelW,setPanelW]=useState(320);
  const wRef=useRef(panelW);
  useEffect(()=>{wRef.current=panelW;},[panelW]);
  const onDrag=useCallback(delta=>{setPanelW(Math.max(200,Math.min(600,wRef.current+delta)));},[]);
  const addTC=()=>setTestCases(tc=>[...tc,{input:"",expected_output:""}]);
  const removeTC=i=>setTestCases(tc=>tc.filter((_,j)=>j!==i));
  const updateTC=(i,k,v)=>setTestCases(tc=>tc.map((t,j)=>j===i?{...t,[k]:v}:t));
  return <div style={{flex:1,display:"flex",overflow:"hidden"}} className="fadeUp">
      {/* Left panel: fully hidden when collapsed, draggable when open */}
      <div style={{width:panelOpen?panelW:0,minWidth:panelOpen?200:0,flexShrink:0,borderRight:panelOpen?`1px solid ${T.border}`:"none",display:"flex",flexDirection:"column",overflow:"hidden",background:T.surface,transition:panelOpen?"none":"width .25s ease, min-width .25s ease"}}>
        {panelOpen&&<>
        <div style={{padding:"10px 14px",borderBottom:`1px solid ${T.border}`,flexShrink:0}}>
          <span style={{fontSize:12,fontWeight:700,color:T.txt2,fontFamily:F.body,textTransform:"uppercase",letterSpacing:".05em"}}>Problem Description</span>
        </div>
        <div style={{padding:"10px 14px"}}>
          <textarea value={problemDesc} onChange={e=>setProblemDesc(e.target.value)} placeholder="Describe what the code should do (e.g. 'Sort an array of integers in ascending order')…" rows={6}
            style={{width:"100%",background:T.panel,border:`1px solid ${T.border}`,borderRadius:6,padding:"10px 12px",fontSize:14,fontFamily:F.body,color:T.txt,resize:"vertical",outline:"none",lineHeight:1.6,boxSizing:"border-box"}}/>
        </div>
        <div style={{padding:"8px 14px",borderTop:`1px solid ${T.border}`,borderBottom:`1px solid ${T.border}`,display:"flex",alignItems:"center",justifyContent:"space-between"}}>
          <span style={{fontSize:12,fontWeight:700,color:T.txt2,fontFamily:F.body,textTransform:"uppercase",letterSpacing:".05em"}}>Test Cases</span>
          <Btn v="ghost" sz="sm" T={T} onClick={addTC}>+ Add</Btn>
        </div>
        <div style={{flex:1,overflow:"auto",padding:"10px 14px",display:"flex",flexDirection:"column",gap:12}}>
          {testCases.map((tc,i)=><div key={i} style={{background:T.panel,border:`1px solid ${T.border}`,borderRadius:8,padding:"10px 12px"}}>
            <div style={{display:"flex",justifyContent:"space-between",alignItems:"center",marginBottom:7}}>
              <span style={{fontSize:11,fontWeight:700,color:T.txt3,fontFamily:F.mono}}>Test {i+1}</span>
              {testCases.length>1&&<span onClick={()=>removeTC(i)} style={{fontSize:11,color:T.red,cursor:"pointer",fontFamily:F.mono}}>remove</span>}
            </div>
            <textarea value={tc.input} onChange={e=>updateTC(i,"input",e.target.value)} placeholder="Input (e.g. 5 2 4 6 8 10)" rows={2}
              style={{width:"100%",background:T.card,border:`1px solid ${T.border}`,borderRadius:4,padding:"7px 10px",fontSize:13,fontFamily:F.mono,color:T.txt,outline:"none",marginBottom:6,boxSizing:"border-box",resize:"vertical",lineHeight:1.4}}/>
            <textarea value={tc.expected_output} onChange={e=>updateTC(i,"expected_output",e.target.value)} placeholder="Expected output (e.g. 5)" rows={2}
              style={{width:"100%",background:T.card,border:`1px solid ${T.border}`,borderRadius:4,padding:"7px 10px",fontSize:13,fontFamily:F.mono,color:T.txt,outline:"none",boxSizing:"border-box",resize:"vertical",lineHeight:1.4}}/>
          </div>)}
          {testCases.length===0&&<div style={{padding:14,textAlign:"center",color:T.txt4,fontSize:12,fontFamily:F.body}}>No test cases yet. Click "+ Add" above.</div>}
        </div>
        </>}
      </div>
      {panelOpen&&<DragHandle T={T} onDrag={onDrag}/>}
      {/* Right panel: the code editor + debug engine */}
      <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden",minWidth:0}}>
        <DebugEngine T={T}
          initialCode={`# Paste your buggy code here\ndef your_function():\n    # TODO: write your code\n    pass\n`}
          showLangSelect testCases={testCases} hints={[]} problemDesc={problemDesc} isCustom/>
      </div>
  </div>;
}

function ProblemsPage({T,onDebug}){
  const [filter,setFilter]=useState("All");
  const [search,setSearch]=useState("");
  const [problems,setProblems]=useState([]);
  const [loading,setLoading]=useState(true);
  useEffect(()=>{api.get("/problems").then(r=>{
    if(r?.problems)setProblems(r.problems.map(p=>({...p,rate:p.fixRate||p.rate||0,mins:p.timeLimit||p.mins||30,tags:p.tags||[],constraints:p.constraints||""})));
    setLoading(false);
  }).catch(()=>setLoading(false));},[]);
  const shown=problems.filter(p=>(filter==="All"||p.lang===filter)&&(!search||p.title.toLowerCase().includes(search.toLowerCase())));
  return <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}} className="fadeUp">
    <PageHdr title="Problem Set" sub={`${problems.length} predefined problems`} T={T} action={<>
      <SearchBar value={search} onChange={setSearch} placeholder="Search problems…" T={T}/>
      <FilterTabs options={["All","Python","Java","C","C++"]} active={filter} onChange={setFilter} T={T}/>
    </>}/>
    <div style={{flex:1,overflow:"auto"}}>
      {loading?<div style={{padding:40,textAlign:"center",color:T.txt3,fontSize:13,fontFamily:F.body}}>Loading problems…</div>
      :<table>
        <THead cols={["#","Problem","Language","Difficulty","Time","Action"]} T={T}/>
        <tbody>
          {shown.map((p,i)=><TRow key={p.id} T={T}>
            <TD sx={{fontSize:12,color:T.txt4,fontFamily:F.mono}}>{i+1}</TD>
            <TD sx={{maxWidth:300}}>
              <div style={{fontSize:13,fontWeight:600,color:T.txt,marginBottom:3,fontFamily:F.body}}>{p.title}</div>
              <div style={{fontSize:11,color:T.txt3,overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap",maxWidth:280}}>{p.desc}</div>
              {(p.tags||[]).length>0&&<div style={{display:"flex",gap:4,marginTop:5,flexWrap:"wrap"}}>{(p.tags||[]).map(t=><span key={t} style={{fontSize:9,color:T.txt3,background:T.panel,border:`1px solid ${T.border}`,padding:"1px 5px",borderRadius:3,fontFamily:F.mono}}>{t}</span>)}</div>}
            </TD>
            <TD><LangChip lang={p.lang} T={T}/></TD>
            <TD><DiffChip diff={p.diff} T={T}/></TD>
            <TD sx={{fontSize:12,color:T.txt2,fontFamily:F.mono}}>{p.mins}m</TD>
            <TD><Btn v="outline" sz="sm" T={T} onClick={()=>onDebug(p)}>Solve →</Btn></TD>
          </TRow>)}
        </tbody>
      </table>}
    </div>
  </div>;
}

function PredefinedDebugPage({T,problem,onBack}){
  const dk=T.id==="dark";
  const p=problem||{id:1,title:"Unknown",lang:"Python",diff:"Easy",buggy:"",testCases:[],hints:[],desc:"",constraints:"",mins:30};
  const tcs=p.testCases||[];
  const totalSecs=(p.mins||p.timeLimit||30)*60;
  const [secs,setSecs]=useState(totalSecs);
  const [tabSw,setTabSw]=useState(0);
  const [sideOpen,setSideOpen]=useState(true);
  const [sideW,setSideW]=useState(300);
  const swRef=useRef(sideW);
  useEffect(()=>{swRef.current=sideW;},[sideW]);
  const onSideDrag=useCallback(delta=>{setSideW(Math.max(200,Math.min(600,swRef.current+delta)));},[]);
  const tickRef=useRef(null);
  useEffect(()=>{tickRef.current=setInterval(()=>setSecs(s=>{if(s<=0){clearInterval(tickRef.current);return 0;}return s-1;}),1000);return()=>clearInterval(tickRef.current);},[]);
  useEffect(()=>{const h=()=>{if(document.hidden)setTabSw(w=>w+1);};document.addEventListener("visibilitychange",h);return()=>document.removeEventListener("visibilitychange",h);},[]);
  const fmt=s=>{const m=Math.floor(s/60);const ss=s%60;return `${String(m).padStart(2,"0")}:${String(ss).padStart(2,"0")}`;};
  const tc=secs<300?T.red:secs<600?T.amber:T.green;
  return <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}} className="fadeUp">
    <div style={{padding:"8px 20px",background:T.surface,borderBottom:`1px solid ${T.border}`,display:"flex",alignItems:"center",gap:10,flexShrink:0}}>
      <Btn v="ghost" sz="sm" T={T} onClick={onBack}>← Problems</Btn>
      <Btn v="ghost" sz="sm" T={T} onClick={()=>setSideOpen(o=>!o)} style={{fontSize:12,padding:"4px 8px"}}>{sideOpen?"◀ Hide Info":"▶ Show Info"}</Btn>
      <div style={{width:1,height:18,background:T.border}}/>
      <span style={{fontSize:14,fontWeight:700,color:T.txt,fontFamily:F.body,whiteSpace:"nowrap",overflow:"hidden",textOverflow:"ellipsis",minWidth:0}}>{p.title}</span>
      <DiffChip diff={p.diff} T={T}/>
      <LangChip lang={p.lang} T={T}/>
      <div style={{marginLeft:"auto",display:"flex",alignItems:"center",gap:8,flexShrink:0}}>
        {tabSw>0&&<div style={{padding:"4px 10px",borderRadius:5,background:T.redBg,border:`1px solid ${T.red}33`}}><span style={{fontSize:10,color:T.red,fontWeight:700,fontFamily:F.mono}}>⚠ {tabSw} switch{tabSw>1?"es":""}</span></div>}
        <div style={{display:"flex",alignItems:"center",gap:6,padding:"5px 12px",borderRadius:7,background:secs<300?T.redBg:T.panel,border:`1px solid ${secs<300?T.red+"55":T.border}`}}>
          <span style={{fontSize:12}}>⏱</span><span style={{fontSize:13,fontWeight:700,color:tc,fontFamily:F.mono}}>{fmt(secs)}</span>
        </div>
      </div>
    </div>
    <div style={{flex:1,display:"flex",overflow:"hidden"}}>
      <div style={{width:sideOpen?sideW:0,flexShrink:0,borderRight:sideOpen?`1px solid ${T.border}`:"none",background:T.surface,overflow:sideOpen?"auto":"hidden",padding:sideOpen?"16px 18px":"0",display:"flex",flexDirection:"column",gap:18,transition:sideOpen?"none":"width .25s ease, padding .25s ease, opacity .2s ease",opacity:sideOpen?1:0}}>
        <div>
          <div style={{fontSize:10,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:8}}>Description</div>
          <div style={{fontSize:13,color:T.txt2,lineHeight:1.7,fontFamily:F.body}}>{p.desc||"No description available."}</div>
        </div>
        {tcs.length>0&&<div>
          <div style={{fontSize:10,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:8}}>Test Cases</div>
          <div style={{display:"flex",flexDirection:"column",gap:8}}>
            {tcs.map((tc,i)=><div key={i} style={{background:T.panel,border:`1px solid ${T.border}`,borderRadius:7,padding:"8px 10px"}}>
              <div style={{fontSize:10,fontWeight:700,color:T.accent,fontFamily:F.mono,marginBottom:5}}>#{i+1}</div>
              <div style={{fontSize:11,color:T.txt3,fontFamily:F.mono,marginBottom:3}}>
                <span style={{color:T.txt4}}>Input: </span>
                <span style={{color:T.txt2}}>{tc.input||"—"}</span>
              </div>
              <div style={{fontSize:11,color:T.txt3,fontFamily:F.mono}}>
                <span style={{color:T.txt4}}>Expected: </span>
                <span style={{color:dk?T.green:T.green}}>{tc.expected_output||tc.expected||"—"}</span>
              </div>
            </div>)}
          </div>
        </div>}
        {p.constraints&&<div>
          <div style={{fontSize:10,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:8}}>Constraints</div>
          <div style={{fontSize:12,color:T.txt3,lineHeight:1.6,fontFamily:F.mono}}>{p.constraints}</div>
        </div>}
        {(p.hints||[]).length>0&&<div>
          <div style={{fontSize:10,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:8}}>Hints</div>
          <div style={{display:"flex",flexDirection:"column",gap:6}}>
            {p.hints.map((h,i)=><div key={i} style={{fontSize:12,color:T.amber,background:T.amberBg,border:`1px solid ${T.amber}22`,borderRadius:5,padding:"6px 9px",fontFamily:F.body,lineHeight:1.5}}>
              <span style={{fontWeight:700,fontSize:10,fontFamily:F.mono,marginRight:6}}>#{i+1}</span>{h}
            </div>)}
          </div>
        </div>}
      </div>
      {sideOpen&&<DragHandle T={T} onDrag={onSideDrag}/>}
      <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden",minWidth:0}}>
        <DebugEngine T={T} initialCode={p.buggy} initialLang={p.lang} testCases={tcs} hints={[]} showLangSelect={false} problemId={p.id} problemDesc={p.desc||""} hideTimer/>
      </div>
    </div>
  </div>;
}

/* ═══ PROFILE PAGE ═════════════════════════════════════════ */
function ProfilePage({T}){
  const dk=T.id==="dark";
  const [prof,setProf]=useState(null);
  const [loading,setLoading]=useState(true);
  const [name,setName]=useState("");
  const [email,setEmail]=useState("");
  const [curPw,setCurPw]=useState("");
  const [newPw,setNewPw]=useState("");
  const [confirmPw,setConfirmPw]=useState("");
  const [showCurPw,setShowCurPw]=useState(false);
  const [showNewPw,setShowNewPw]=useState(false);
  const [msg,setMsg]=useState("");
  const [err,setErr]=useState("");
  const [pwMsg,setPwMsg]=useState("");
  const [pwErr,setPwErr]=useState("");
  const [saving,setSaving]=useState(false);
  const [savingPw,setSavingPw]=useState(false);

  useEffect(()=>{
    api.get("/profile").then(r=>{
      if(r&&!r._error){
        setProf(r);setName(r.name||"");setEmail(r.email||"");
      }
      setLoading(false);
    }).catch(()=>setLoading(false));
  },[]);

  const saveProfile=async()=>{
    setMsg("");setErr("");
    if(!name.trim()){setErr("Name cannot be empty.");return;}
    if(!email.trim()||!email.includes("@")){setErr("Please enter a valid email address.");return;}
    setSaving(true);
    const res=await api.put("/profile",{name:name.trim(),email:email.trim()});
    setSaving(false);
    if(res&&res.ok){
      setProf(res);setMsg("Profile updated successfully.");
    }else{
      setErr(res?.detail||"Failed to update profile.");
    }
  };

  const changePw=async()=>{
    setPwMsg("");setPwErr("");
    if(!curPw){setPwErr("Please enter your current password.");return;}
    if(!newPw||newPw.length<4){setPwErr("New password must be at least 4 characters.");return;}
    if(newPw!==confirmPw){setPwErr("New passwords do not match.");return;}
    setSavingPw(true);
    const res=await api.put("/profile",{current_password:curPw,new_password:newPw});
    setSavingPw(false);
    if(res&&res.ok){
      setPwMsg("Password changed successfully.");setCurPw("");setNewPw("");setConfirmPw("");
    }else{
      setPwErr(res?.detail||"Failed to change password.");
    }
  };

  if(loading)return <div style={{padding:40,textAlign:"center",color:T.txt3,fontSize:13,fontFamily:F.body}}>Loading profile…</div>;
  if(!prof)return <div style={{padding:40,textAlign:"center",color:T.red,fontSize:13,fontFamily:F.body}}>Failed to load profile.</div>;

  const isStudent=prof.role==="student";

  const StatCard=({label,value,color})=><div style={{padding:"14px 16px",borderRadius:8,background:T.panel,border:`1px solid ${T.border}`,flex:"1 1 140px",minWidth:120}}>
    <div style={{fontSize:9,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:6}}>{label}</div>
    <div style={{fontSize:20,fontWeight:700,color:color||T.txt,fontFamily:F.disp}}>{value}</div>
  </div>;

  const eyeIcon=(show,toggle)=><span onClick={toggle} style={{position:"absolute",right:10,top:"50%",transform:"translateY(-50%)",cursor:"pointer",fontSize:14,color:T.txt2,userSelect:"none"}}>{show?"🙈":"👁"}</span>;

  return <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}} className="fadeUp">
    <PageHdr title="Profile" sub="Manage your account settings" T={T}/>
    <div style={{flex:1,overflow:"auto",padding:24}}>
      <div style={{maxWidth:680,margin:"0 auto",display:"flex",flexDirection:"column",gap:24}}>

        {/* ── Account Info Header ── */}
        <div style={{display:"flex",alignItems:"center",gap:16,padding:"20px 24px",borderRadius:10,background:T.surface,border:`1px solid ${T.border}`}}>
          <div style={{width:52,height:52,borderRadius:12,background:T.accentDk,border:`2px solid ${T.accent}55`,display:"flex",alignItems:"center",justifyContent:"center",fontSize:22,fontWeight:700,color:T.accent,fontFamily:F.disp,flexShrink:0}}>{(prof.name||"?")[0].toUpperCase()}</div>
          <div style={{flex:1,minWidth:0}}>
            <div style={{fontSize:18,fontWeight:700,color:T.txt,fontFamily:F.body}}>{prof.name}</div>
            <div style={{fontSize:12,color:T.txt3,fontFamily:F.mono,marginTop:2}}>{prof.email}</div>
          </div>
          <div style={{display:"flex",flexDirection:"column",alignItems:"flex-end",gap:4}}>
            <span style={{fontSize:10,fontWeight:700,color:T.accent,textTransform:"uppercase",letterSpacing:".1em",fontFamily:F.mono,padding:"3px 8px",borderRadius:4,background:T.accentLo,border:`1px solid ${T.accent}33`}}>{prof.role}</span>
            {prof.batch&&<span style={{fontSize:10,color:T.txt3,fontFamily:F.mono}}>{prof.batch}</span>}
            {prof.joined&&<span style={{fontSize:10,color:T.txt4,fontFamily:F.mono}}>Joined {prof.joined}</span>}
          </div>
        </div>

        {/* ── Stats (read-only) ── */}
        {isStudent&&<div>
          <div style={{fontSize:10,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:10}}>Statistics</div>
          <div style={{display:"flex",gap:12,flexWrap:"wrap"}}>
            <StatCard label="Score" value={prof.score} color={T.accent}/>
            <StatCard label="Solved" value={prof.solved} color={T.green}/>
            <StatCard label="Streak" value={`${prof.streak}d`} color={T.amber}/>
            <StatCard label="Submissions" value={prof.submissions_count} color={T.cyan}/>
          </div>
        </div>}

        {/* ── Edit Profile ── */}
        <div style={{padding:"20px 24px",borderRadius:10,background:T.surface,border:`1px solid ${T.border}`}}>
          <div style={{fontSize:10,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:14}}>Edit Profile</div>
          <div style={{display:"flex",flexDirection:"column",gap:12}}>
            <Input label="Full Name" value={name} onChange={setName} placeholder="Your name" T={T} required/>
            <Input label="Email" value={email} onChange={setEmail} placeholder="you@example.com" T={T} required/>
            <Input label="Role" value={prof.role} T={T} readOnly/>
            <Input label="Batch / Section" value={prof.batch||"—"} T={T} readOnly/>
          </div>
          {err&&<div style={{marginTop:10,padding:"8px 12px",borderRadius:6,background:T.redBg,border:`1px solid ${T.red}33`,fontSize:12,color:T.red,fontFamily:F.body}}>{err}</div>}
          {msg&&<div style={{marginTop:10,padding:"8px 12px",borderRadius:6,background:T.greenBg,border:`1px solid ${T.green}33`,fontSize:12,color:T.green,fontFamily:F.body}}>{msg}</div>}
          <div style={{marginTop:14}}><Btn v="primary" sz="md" T={T} onClick={saveProfile} disabled={saving}>{saving?"Saving…":"Save Changes"}</Btn></div>
        </div>

        {/* ── Change Password ── */}
        <div style={{padding:"20px 24px",borderRadius:10,background:T.surface,border:`1px solid ${T.border}`}}>
          <div style={{fontSize:10,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:14}}>Change Password</div>
          <div style={{display:"flex",flexDirection:"column",gap:12}}>
            <div style={{position:"relative"}}>
              <Input label="Current Password" value={curPw} onChange={setCurPw} type={showCurPw?"text":"password"} placeholder="Enter current password" T={T} required/>
              {eyeIcon(showCurPw,()=>setShowCurPw(s=>!s))}
            </div>
            <div style={{position:"relative"}}>
              <Input label="New Password" value={newPw} onChange={setNewPw} type={showNewPw?"text":"password"} placeholder="Enter new password" T={T} required/>
              {eyeIcon(showNewPw,()=>setShowNewPw(s=>!s))}
            </div>
            <Input label="Confirm New Password" value={confirmPw} onChange={setConfirmPw} type="password" placeholder="Re-enter new password" T={T} required/>
          </div>
          {pwErr&&<div style={{marginTop:10,padding:"8px 12px",borderRadius:6,background:T.redBg,border:`1px solid ${T.red}33`,fontSize:12,color:T.red,fontFamily:F.body}}>{pwErr}</div>}
          {pwMsg&&<div style={{marginTop:10,padding:"8px 12px",borderRadius:6,background:T.greenBg,border:`1px solid ${T.green}33`,fontSize:12,color:T.green,fontFamily:F.body}}>{pwMsg}</div>}
          <div style={{marginTop:14}}><Btn v="amber" sz="md" T={T} onClick={changePw} disabled={savingPw}>{savingPw?"Changing…":"Change Password"}</Btn></div>
        </div>

      </div>
    </div>
  </div>;
}

function StudentHistoryPage({T}){
  const [filter,setFilter]=useState("All");
  const [rows,setRows]=useState([]);
  const [loading,setLoading]=useState(true);
  useEffect(()=>{api.get("/my-history").then(r=>{if(r?.submissions)setRows(r.submissions);setLoading(false);}).catch(()=>setLoading(false));},[]);
  const shown=rows.filter(r=>filter==="All"||(filter==="Verified"&&(r.status==="verified"||r.status==="passed"))||(filter==="Failed"&&(r.status==="rejected"||r.status==="failed")));
  return <div style={{flex:1,overflow:"auto"}} className="fadeUp">
    <PageHdr title="My History" sub={`${rows.length} submissions`} T={T}
      action={<FilterTabs options={["All","Verified","Failed"]} active={filter} onChange={setFilter} T={T}/>}/>
    <div style={{padding:22}}>
      {loading?<div style={{padding:40,textAlign:"center",color:T.txt3,fontSize:13,fontFamily:F.body}}>Loading submissions…</div>
      :rows.length===0?<div style={{padding:40,textAlign:"center",color:T.txt3,fontSize:13,fontFamily:F.body}}>No submissions yet. Debug some code first!</div>
      :<div style={{background:T.card,border:`1px solid ${T.border}`,borderRadius:10,overflow:"hidden"}}>
        <table>
          <THead cols={["Problem","Language","Status","Attempts","Date"]} T={T}/>
          <tbody>
            {shown.map(r=><TRow key={r.id} T={T}>
              <TD sx={{fontSize:13,fontWeight:600,color:T.txt,fontFamily:F.body}}>{r.problem||"Custom Code"}</TD>
              <TD><LangChip lang={r.lang||"Python"} T={T}/></TD>
              <TD><Chip color={(r.status==="verified"||r.status==="passed")?T.green:T.red} T={T} dot>{(r.status==="verified"||r.status==="passed")?"Fixed":"Failed"}</Chip></TD>
              <TD sx={{fontSize:12,fontFamily:F.mono,color:T.txt2}}>{r.att||1}x</TD>
              <TD sx={{fontSize:11,fontFamily:F.mono,color:T.txt3}}>{r.date}</TD>
            </TRow>)}
          </tbody>
        </table>
      </div>}
    </div>
  </div>;
}

/* ═══ INSTRUCTOR PAGES ══════════════════════════════════════ */

/* 1 · Dashboard */
function InstructorDashboard({T}){
  const dk=T.id==="dark";
  const [students,setStudents]=useState([]);
  const [subs,setSubs]=useState([]);
  const [problems,setProblems]=useState([]);
  useEffect(()=>{
    api.get("/students").then(r=>{if(r?.students)setStudents(r.students);});
    api.get("/submissions").then(r=>{if(r?.submissions)setSubs(r.submissions);});
    api.get("/problems").then(r=>{if(r?.problems)setProblems(r.problems);});
  },[]);
  const active=students.filter(s=>s.status==="active").length;
  return <div style={{flex:1,overflow:"auto"}} className="fadeUp">
    <PageHdr title="Instructor Dashboard" sub="Platform overview · live stats" T={T}/>
    <div style={{padding:22,display:"flex",flexDirection:"column",gap:20}}>
      <div style={{display:"grid",gridTemplateColumns:"repeat(4,1fr)",gap:14}}>
        <StatCard label="Total Students" value={students.length}    sub="Registered"                       color={T.accent}  T={T}/>
        <StatCard label="Active Students" value={active}       sub={`${students.length-active} blocked`}    color={T.green}   T={T}/>
        <StatCard label="Submissions"     value={subs.length}  sub="All time"                         color={T.cyan}    T={T}/>
        <StatCard label="Problems Defined" value={problems.length}   sub="Active"                           color={T.purple}  T={T}/>
      </div>
      <div style={{background:T.card,border:`1px solid ${T.border}`,borderRadius:10,overflow:"hidden"}}>
        <div style={{padding:"13px 18px",borderBottom:`1px solid ${T.border}`}}>
          <span style={{fontFamily:dk?F.disp:F.body,fontSize:dk?15:13,fontWeight:700,color:T.txt,letterSpacing:dk?".04em":"normal"}}>{dk?"RECENT SUBMISSIONS":"Recent Submissions"}</span>
        </div>
        <table>
          <THead cols={["Student","Problem","Language","Status","Date"]} T={T}/>
          <tbody>{subs.slice(0,5).map(r=><TRow key={r.id} T={T}>
            <TD sx={{fontSize:13,fontWeight:500,color:T.txt,fontFamily:F.body}}>{r.student||r.student_email||"Unknown"}</TD>
            <TD sx={{fontSize:12,color:T.txt2,maxWidth:220}}><div style={{overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap"}}>{r.problem||"Custom Code"}</div></TD>
            <TD><LangChip lang={r.lang||"Python"} T={T}/></TD>
            <TD><Chip color={(r.status==="verified"||r.status==="passed")?T.green:T.red} T={T} dot>{(r.status==="verified"||r.status==="passed")?"Verified":"Failed"}</Chip></TD>
            <TD sx={{fontSize:11,color:T.txt3,fontFamily:F.mono}}>{r.date}</TD>
          </TRow>)}</tbody>
        </table>
      </div>
    </div>
  </div>;
}

/* 2 · Manage Students */
function ManageStudentsPage({T}){
  const [students,setStudents]=useState([]);
  const [loading,setLoading]=useState(true);
  const [toast,setToast]=useState(null);
  const [addModal,setAddModal]=useState(false);
  const [viewModal,setViewModal]=useState(null);
  const [newS,setNewS]=useState({name:"",email:"",batch:"CSE-A"});
  const [search,setSearch]=useState("");
  const [filter,setFilter]=useState("All");

  useEffect(()=>{api.get("/students").then(r=>{if(r?.students)setStudents(r.students);setLoading(false);}).catch(()=>setLoading(false));},[]);
  const [problemCount,setProblemCount]=useState(4);
  useEffect(()=>{api.get("/problems").then(r=>{if(r?.problems)setProblemCount(r.problems.length);});},[]);

  const showToast=(msg,type="success")=>{setToast({msg,type});setTimeout(()=>setToast(null),2500);};
  const toggleBlock=async id=>{
    await api.put(`/students/${id}/toggle-block`);
    const st=students.find(s=>s.id===id);
    setStudents(s=>s.map(x=>x.id===id?{...x,status:x.status==="active"?"blocked":"active"}:x));
    showToast(`${st.name} ${st.status==="active"?"blocked":"unblocked"}`,st.status==="active"?"warn":"success");
  };
  const deleteStudent=async id=>{
    const st=students.find(s=>s.id===id);
    if(!window.confirm(`Delete ${st.name}? This cannot be undone.`))return;
    await api.del(`/students/${id}`);
    setStudents(s=>s.filter(x=>x.id!==id));
    showToast(`${st.name} removed`,"error");
  };
  const addStudent=async()=>{
    if(!newS.name||!newS.email){showToast("Fill required fields","error");return;}
    const res=await api.post("/students",newS);
    const created=res||{};
    setStudents(s=>[...s,{name:newS.name,email:newS.email,batch:newS.batch,...created,score:created.score||0,solved:created.solved||0,streak:created.streak||0,status:created.status||"active",joined:created.joined||new Date().toLocaleDateString("en-US",{month:"short",year:"numeric"}),submissions:created.submissions||0}]);
    setAddModal(false);setNewS({name:"",email:"",batch:"CSE-A"});
    showToast(`${newS.name} added`);
  };

  const shown=students.filter(s=>(filter==="All"||(filter==="Active"&&s.status==="active")||(filter==="Blocked"&&s.status==="blocked"))&&(!search||s.name.toLowerCase().includes(search.toLowerCase())||s.email.toLowerCase().includes(search.toLowerCase())));

  return <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}} className="fadeUp">
    <PageHdr title="Manage Students" sub={`${students.length} total · ${students.filter(s=>s.status==="active").length} active · ${students.filter(s=>s.status==="blocked").length} blocked`} T={T}
      action={<>
        <SearchBar value={search} onChange={setSearch} placeholder="Search students…" T={T}/>
        <FilterTabs options={["All","Active","Blocked"]} active={filter} onChange={setFilter} T={T}/>
        <Btn v="primary" sz="sm" T={T} onClick={()=>setAddModal(true)}>+ Add Student</Btn>
      </>}/>

    <div style={{flex:1,overflow:"auto"}}>
      <table>
        <THead cols={["Student","Email","Batch","Score","Solved","Streak","Status","Actions"]} T={T}/>
        <tbody>
          {shown.map(s=><TRow key={s.id} T={T}>
            <TD>
              <div style={{display:"flex",alignItems:"center",gap:9}}>
                <div style={{width:30,height:30,borderRadius:"50%",background:T.accentDk,border:`2px solid ${T.accent}44`,display:"flex",alignItems:"center",justifyContent:"center",fontSize:13,fontWeight:700,color:T.accent,fontFamily:F.disp,flexShrink:0}}>{s.name[0]}</div>
                <div>
                  <div style={{fontSize:13,fontWeight:600,color:T.txt,fontFamily:F.body}}>{s.name}</div>
                  <div style={{fontSize:10,color:T.txt3}}>Joined {s.joined}</div>
                </div>
              </div>
            </TD>
            <TD sx={{fontSize:12,color:T.txt2,fontFamily:F.mono}}>{s.email}</TD>
            <TD><Chip color={T.cyan} T={T}>{s.batch}</Chip></TD>
            <TD sx={{fontSize:15,fontWeight:800,color:T.accent,fontFamily:F.mono}}>{s.score}</TD>
            <TD sx={{fontSize:13,color:T.txt2,fontFamily:F.mono}}>{s.solved}/{problemCount}</TD>
            <TD sx={{fontSize:13,color:s.streak>3?T.amber:T.txt3,fontFamily:F.mono}}>{s.streak}🔥</TD>
            <TD><StatusChip status={s.status} T={T}/></TD>
            <TD>
              <div style={{display:"flex",gap:6}}>
                <Btn v="ghost" sz="sm" T={T} onClick={()=>setViewModal(s)}>View</Btn>
                <Btn v={s.status==="active"?"danger":"success"} sz="sm" T={T} onClick={()=>toggleBlock(s.id)}>{s.status==="active"?"Block":"Unblock"}</Btn>
                <Btn v="danger" sz="sm" T={T} onClick={()=>deleteStudent(s.id)}>Delete</Btn>
              </div>
            </TD>
          </TRow>)}
        </tbody>
      </table>
    </div>

    {/* Add Student Modal */}
    <Modal open={addModal} onClose={()=>setAddModal(false)} title="Add New Student" T={T} w={480}>
      <div style={{display:"flex",flexDirection:"column",gap:14}}>
        <Input label="Full Name" value={newS.name} onChange={v=>setNewS({...newS,name:v})} placeholder="Ravi Kumar" T={T} required/>
        <Input label="Institutional Email" value={newS.email} onChange={v=>setNewS({...newS,email:v})} placeholder="student@pvp.edu" T={T} required/>
        <Sel label="Batch" value={newS.batch} onChange={v=>setNewS({...newS,batch:v})} options={["CSE-A","CSE-B","CSE-C","CSE-D"]} T={T}/>
        <div style={{display:"flex",gap:10,marginTop:8}}>
          <Btn v="primary" T={T} onClick={addStudent} full>Add Student</Btn>
          <Btn v="ghost" T={T} onClick={()=>setAddModal(false)} full>Cancel</Btn>
        </div>
      </div>
    </Modal>

    {/* View Student Modal */}
    <Modal open={!!viewModal} onClose={()=>setViewModal(null)} title={viewModal?.name||""} T={T} w={480}>
      {viewModal&&<div style={{display:"flex",flexDirection:"column",gap:14}}>
        <div style={{display:"grid",gridTemplateColumns:"1fr 1fr",gap:10}}>
          {[["Email",viewModal.email],["Batch",viewModal.batch],["Joined",viewModal.joined],["Status",viewModal.status],["Score",viewModal.score],["Solved",`${viewModal.solved}/${problemCount}`],["Streak",`${viewModal.streak} days`],["Submissions",viewModal.submissions]].map(([l,v])=><div key={l} style={{padding:"10px 14px",borderRadius:7,background:T.panel,border:`1px solid ${T.border}`}}>
            <div style={{fontSize:9,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:4}}>{l}</div>
            <div style={{fontSize:13,fontWeight:600,color:T.txt,fontFamily:F.body}}>{String(v)}</div>
          </div>)}
        </div>
        <div style={{display:"flex",gap:10}}>
          <Btn v={viewModal.status==="active"?"danger":"success"} T={T} onClick={()=>{toggleBlock(viewModal.id);setViewModal(null);}} full>{viewModal.status==="active"?"Block Student":"Unblock Student"}</Btn>
          <Btn v="ghost" T={T} onClick={()=>setViewModal(null)} full>Close</Btn>
        </div>
      </div>}
    </Modal>

    {toast&&<Toast msg={toast.msg} type={toast.type} T={T}/>}
  </div>;
}

/* 3 · Active Students */
function ActiveStudentsPage({T}){
  const [allStudents,setAllStudents]=useState([]);
  const [problems,setProblems]=useState([]);
  useEffect(()=>{
    api.get("/students").then(r=>{if(r?.students)setAllStudents(r.students);});
    api.get("/problems").then(r=>{if(r?.problems)setProblems(r.problems);});
  },[]);
  const active=allStudents.filter(s=>s.status==="active");
  const [search,setSearch]=useState("");
  const shown=active.filter(s=>!search||(s.name||"").toLowerCase().includes(search.toLowerCase()));
  const accentCycle=[T.accent,T.cyan,T.green,T.amber,T.purple];
  return <div style={{flex:1,overflow:"auto"}} className="fadeUp">
    <PageHdr title="Active Students" sub={`${active.length} students currently unblocked`} T={T}
      action={<SearchBar value={search} onChange={setSearch} T={T}/>}/>
    <div style={{padding:22}}>
      <div style={{display:"grid",gridTemplateColumns:"repeat(auto-fill,minmax(260px,1fr))",gap:14}}>
        {shown.map((s,i)=><div key={s.id} style={{background:T.card,border:`1px solid ${T.border}`,borderRadius:10,padding:18,borderTop:`3px solid ${accentCycle[i%5]}`}}>
          <div style={{display:"flex",alignItems:"center",gap:11,marginBottom:14}}>
            <div style={{width:38,height:38,borderRadius:"50%",background:T.accentDk,border:`2px solid ${T.accent}44`,display:"flex",alignItems:"center",justifyContent:"center",fontSize:16,fontWeight:700,color:T.accent,fontFamily:F.disp,flexShrink:0}}>{(s.name||"?")[0]}</div>
            <div>
              <div style={{fontSize:14,fontWeight:700,color:T.txt,fontFamily:F.body}}>{s.name}</div>
              <div style={{fontSize:10,color:T.txt3,fontFamily:F.mono}}>{s.email}</div>
            </div>
          </div>
          <div style={{display:"grid",gridTemplateColumns:"1fr 1fr 1fr",gap:8,marginBottom:14}}>
            {[{l:"Score",v:s.score||0,c:T.accent},{l:"Solved",v:`${s.solved||0}/${problems.length||4}`,c:T.green},{l:"Streak",v:`${s.streak||0}d`,c:T.amber}].map(({l,v,c})=><div key={l} style={{textAlign:"center"}}>
              <div style={{fontSize:15,fontWeight:800,color:c,fontFamily:F.mono}}>{v}</div>
              <div style={{fontSize:9,color:T.txt4,letterSpacing:".08em",textTransform:"uppercase",fontFamily:F.mono}}>{l}</div>
            </div>)}
          </div>
          <div style={{display:"flex",alignItems:"center",justifyContent:"space-between"}}>
            <Chip color={T.cyan} T={T}>{s.batch||"N/A"}</Chip>
            <Chip color={T.green} T={T} dot>Active</Chip>
          </div>
        </div>)}
      </div>
    </div>
  </div>;
}

/* 4 · Problem Management */
function ProblemMgmtPage({T}){
  const [problems,setProblems]=useState([]);
  const [loading,setLoading]=useState(true);
  const [modal,setModal]=useState(false);
  const [editId,setEditId]=useState(null);
  const [toast,setToast]=useState(null);
  const empty={title:"",desc:"",lang:"Python",diff:"Easy",mins:30,constraints:"",buggy:"",testCases:[{input:"",expected:""}],hints:[""]};
  const [form,setForm]=useState(empty);
  const showToast=(msg,type="success")=>{setToast({msg,type});setTimeout(()=>setToast(null),2500);};

  useEffect(()=>{api.get("/problems").then(r=>{if(r?.problems)setProblems(r.problems.map(p=>({...p,rate:p.fixRate||p.rate||0,mins:p.timeLimit||p.mins||30,tags:p.tags||[],constraints:p.constraints||""})));setLoading(false);}).catch(()=>setLoading(false));},[]);

  const openAdd=()=>{setForm(empty);setEditId(null);setModal(true);};
  const openEdit=p=>{setForm({...p,testCases:p.testCases?.length?p.testCases.map(tc=>({input:tc.input||"",expected:tc.expected_output||tc.expected||""})):[{input:"",expected:""}],hints:p.hints?.length?p.hints:[""]});setEditId(p.id);setModal(true);};
  const closeModal=()=>{setModal(false);setEditId(null);};

  const save=async()=>{
    if(!form.title||!form.desc){showToast("Fill required fields","error");return;}
    if(editId){
      await api.put(`/problems/${editId}`,form);
      setProblems(ps=>ps.map(p=>p.id===editId?{...p,...form}:p));
      showToast("Problem updated");
    }else{
      const res=await api.post("/problems",form);
      const created=res||{};
      setProblems(ps=>[...ps,{...form,subs:0,rate:0,tags:[],...created}]);
      showToast("Problem created");
    }
    closeModal();
  };

  const del=async id=>{
    const p=problems.find(x=>x.id===id);
    if(!window.confirm(`Delete "${p.title}"?`))return;
    await api.del(`/problems/${id}`);
    setProblems(ps=>ps.filter(x=>x.id!==id));
    showToast("Problem deleted","error");
  };

  const addTC=()=>setForm(f=>({...f,testCases:[...f.testCases,{input:"",expected:""}]}));
  const removeTC=i=>setForm(f=>({...f,testCases:f.testCases.filter((_,j)=>j!==i)}));
  const updateTC=(i,field,val)=>setForm(f=>({...f,testCases:f.testCases.map((tc,j)=>j===i?{...tc,[field]:val}:tc)}));
  const addHint=()=>setForm(f=>({...f,hints:[...f.hints,""]}));
  const removeHint=i=>setForm(f=>({...f,hints:f.hints.filter((_,j)=>j!==i)}));
  const updateHint=(i,val)=>setForm(f=>({...f,hints:f.hints.map((h,j)=>j===i?val:h)}));

  return <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}} className="fadeUp">
    <PageHdr title="Problem Management" sub={`${problems.length} problems defined`} T={T}
      action={<Btn v="primary" T={T} onClick={openAdd}>+ New Problem</Btn>}/>
    <div style={{flex:1,overflow:"auto"}}>
      <table>
        <THead cols={["Title","Language","Difficulty","Time","Constraints","Subs","Fix Rate","Actions"]} T={T}/>
        <tbody>
          {problems.map(p=><TRow key={p.id} T={T}>
            <TD sx={{maxWidth:280}}>
              <div style={{fontSize:13,fontWeight:600,color:T.txt,fontFamily:F.body,marginBottom:3}}>{p.title}</div>
              <div style={{fontSize:11,color:T.txt3,overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap",maxWidth:260}}>{p.desc}</div>
            </TD>
            <TD><LangChip lang={p.lang} T={T}/></TD>
            <TD><DiffChip diff={p.diff} T={T}/></TD>
            <TD sx={{fontSize:12,fontFamily:F.mono,color:T.txt2}}>{p.mins}m</TD>
            <TD sx={{fontSize:11,fontFamily:F.mono,color:T.txt3,maxWidth:160}}><div style={{overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap"}}>{p.constraints||"—"}</div></TD>
            <TD sx={{fontSize:12,fontFamily:F.mono,color:T.txt2}}>{p.subs}</TD>
            <TD><div style={{display:"flex",alignItems:"center",gap:7}}>
              <div style={{width:40,height:4,borderRadius:2,background:T.border,overflow:"hidden"}}><div style={{width:`${p.rate}%`,height:"100%",background:p.rate>=70?T.green:p.rate>=50?T.amber:T.red,borderRadius:2}}/></div>
              <span style={{fontSize:11,fontFamily:F.mono,color:p.rate>=70?T.green:p.rate>=50?T.amber:T.red}}>{p.rate}%</span>
            </div></TD>
            <TD><div style={{display:"flex",gap:6}}>
              <Btn v="outline" sz="sm" T={T} onClick={()=>openEdit(p)}>Edit</Btn>
              <Btn v="danger" sz="sm" T={T} onClick={()=>del(p.id)}>Delete</Btn>
            </div></TD>
          </TRow>)}
        </tbody>
      </table>
    </div>

    <Modal open={modal} onClose={closeModal} title={editId?"Edit Problem":"New Problem"} T={T} w={680}>
      <div style={{display:"flex",flexDirection:"column",gap:14}}>
        <Input label="Problem Title" value={form.title} onChange={v=>setForm({...form,title:v})} placeholder="e.g. Binary Search Boundary Error" T={T} required/>
        <Textarea label="Description" value={form.desc} onChange={v=>setForm({...form,desc:v})} placeholder="Describe the bug the student needs to fix…" rows={3} T={T}/>
        <Textarea label="Constraints" value={form.constraints} onChange={v=>setForm({...form,constraints:v})} placeholder="1 ≤ n ≤ 10⁵, time limit 2s…" rows={2} T={T}/>
        <div style={{display:"grid",gridTemplateColumns:"1fr 1fr 1fr",gap:12}}>
          <Sel label="Language" value={form.lang} onChange={v=>setForm({...form,lang:v})} options={[...LANGS,"All"]} T={T}/>
          <Sel label="Difficulty Level" value={form.diff} onChange={v=>setForm({...form,diff:v})} options={["Easy","Medium","Hard"]} T={T}/>
          <Input label="Time Limit (min)" value={String(form.mins)} onChange={v=>setForm({...form,mins:Number(v)||30})} type="number" T={T}/>
        </div>
        <Textarea label="Buggy Code Snippet" value={form.buggy} onChange={v=>setForm({...form,buggy:v})} placeholder="Paste the code with intentional bug(s)…" rows={5} mono T={T}/>
        {/* Test Cases */}
        <div>
          <div style={{display:"flex",alignItems:"center",justifyContent:"space-between",marginBottom:8}}>
            <div style={{fontSize:9,fontWeight:700,color:T.txt3,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono}}>Test Cases</div>
            <Btn v="accent" sz="sm" T={T} onClick={addTC}>+ Add</Btn>
          </div>
          {form.testCases.map((tc,i)=><div key={i} style={{display:"grid",gridTemplateColumns:"1fr 1fr auto",gap:8,marginBottom:8,alignItems:"end"}}>
            <Input label={i===0?"Input":""} value={tc.input} onChange={v=>updateTC(i,"input",v)} placeholder="e.g. [1,3,5], 3" mono T={T}/>
            <Input label={i===0?"Expected Output":""} value={tc.expected} onChange={v=>updateTC(i,"expected",v)} placeholder="e.g. 1" mono T={T}/>
            {form.testCases.length>1&&<Btn v="danger" sz="sm" T={T} onClick={()=>removeTC(i)} style={{marginTop:i===0?22:0}}>✕</Btn>}
          </div>)}
        </div>
        {/* Hints */}
        <div>
          <div style={{display:"flex",alignItems:"center",justifyContent:"space-between",marginBottom:8}}>
            <div style={{fontSize:9,fontWeight:700,color:T.txt3,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono}}>Hints (Progressive)</div>
            <Btn v="accent" sz="sm" T={T} onClick={addHint}>+ Add</Btn>
          </div>
          {form.hints.map((h,i)=><div key={i} style={{display:"grid",gridTemplateColumns:"1fr auto",gap:8,marginBottom:8,alignItems:"center"}}>
            <Input label="" value={h} onChange={v=>updateHint(i,v)} placeholder={`Hint ${i+1}…`} T={T}/>
            {form.hints.length>1&&<Btn v="danger" sz="sm" T={T} onClick={()=>removeHint(i)}>✕</Btn>}
          </div>)}
        </div>
        <div style={{display:"flex",gap:10,paddingTop:4}}>
          <Btn v="primary" T={T} onClick={save} full>{editId?"Save Changes":"Create Problem"}</Btn>
          <Btn v="ghost" T={T} onClick={closeModal} full>Cancel</Btn>
        </div>
      </div>
    </Modal>

    {toast&&<Toast msg={toast.msg} type={toast.type} T={T}/>}
  </div>;
}

/* 5 · All Submissions */
function AllSubmissionsPage({T}){
  const [filter,setFilter]=useState("All");
  const [search,setSearch]=useState("");
  const [langF,setLangF]=useState("All");
  const [rows,setRows]=useState([]);
  const [loading,setLoading]=useState(true);
  useEffect(()=>{api.get("/submissions").then(r=>{if(r?.submissions)setRows(r.submissions);setLoading(false);}).catch(()=>setLoading(false));},[]);
  const shown=rows.filter(r=>(filter==="All"||(filter==="Verified"&&(r.status==="verified"||r.status==="passed"))||(filter==="Failed"&&(r.status==="rejected"||r.status==="failed")))&&(langF==="All"||r.lang===langF)&&(!search||((r.student||"").toLowerCase().includes(search.toLowerCase()))||((r.problem||"").toLowerCase().includes(search.toLowerCase()))));
  return <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}} className="fadeUp">
    <PageHdr title="All Submissions" sub={`${rows.length} total submissions`} T={T}
      action={<>
        <SearchBar value={search} onChange={setSearch} placeholder="Student or problem…" T={T}/>
        <FilterTabs options={["All","Verified","Failed"]} active={filter} onChange={setFilter} T={T}/>
        <FilterTabs options={["All","Python","Java","C","C++"]} active={langF} onChange={setLangF} T={T}/>
      </>}/>
    <div style={{flex:1,overflow:"auto"}}>
      {loading?<div style={{padding:40,textAlign:"center",color:T.txt3,fontSize:13,fontFamily:F.body}}>Loading submissions…</div>
      :<table>
        <THead cols={["Student","Problem","Language","Status","Attempts","Date"]} T={T}/>
        <tbody>
          {shown.map(r=><TRow key={r.id} T={T}>
            <TD sx={{fontSize:13,fontWeight:600,color:T.txt,fontFamily:F.body}}>{r.student||r.student_email||"Unknown"}</TD>
            <TD sx={{fontSize:12,color:T.txt2,maxWidth:240}}><div style={{overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap"}}>{r.problem||"Custom Code"}</div></TD>
            <TD><LangChip lang={r.lang||"Python"} T={T}/></TD>
            <TD><Chip color={(r.status==="verified"||r.status==="passed")?T.green:T.red} T={T} dot>{(r.status==="verified"||r.status==="passed")?"Verified":"Failed"}</Chip></TD>
            <TD sx={{fontSize:12,fontFamily:F.mono,color:T.txt2}}>{r.att||1}x</TD>
            <TD sx={{fontSize:11,fontFamily:F.mono,color:T.txt3}}>{r.date}</TD>
          </TRow>)}
        </tbody>
      </table>}
    </div>
  </div>;
}

/* 6 · Performance Tracker */
function PerformancePage({T}){
  const dk=T.id==="dark";
  const [students,setStudents]=useState([]);
  const [subs,setSubs]=useState([]);
  const [problems,setProblems]=useState([]);
  useEffect(()=>{
    api.get("/students").then(r=>{if(r?.students)setStudents(r.students);});
    api.get("/submissions").then(r=>{if(r?.submissions)setSubs(r.submissions);});
    api.get("/problems").then(r=>{if(r?.problems)setProblems(r.problems);});
  },[]);
  const sorted=[...students].sort((a,b)=>(b.score||0)-(a.score||0));
  const avgScore=students.length?Math.round(students.reduce((s,x)=>s+(x.score||0),0)/students.length):0;
  const avgSolved=students.length?Math.round(students.reduce((s,x)=>s+(x.solved||0),0)/students.length*10)/10:0;
  const top=sorted[0];
  const avgStreak=students.length?(students.reduce((s,x)=>s+(x.streak||0),0)/students.length).toFixed(1):0;
  return <div style={{flex:1,overflow:"auto"}} className="fadeUp">
    <PageHdr title="Performance Tracker" sub="Track individual student progress across all problems" T={T}/>
    <div style={{padding:22,display:"flex",flexDirection:"column",gap:20}}>
      <div style={{display:"grid",gridTemplateColumns:"repeat(4,1fr)",gap:14}}>
        <StatCard label="Avg Score"   value={avgScore}  sub="Across all students"   color={T.accent} T={T}/>
        <StatCard label="Avg Solved" value={avgSolved} sub="Problems per student"        color={T.green}  T={T}/>
        <StatCard label="Top Student" value={top?.name?.split(" ")[0]||"-"} sub={`${top?.score||0} pts · ${top?.solved||0} solved`}    color={T.amber}  T={T}/>
        <StatCard label="Avg Streak"  value={`${avgStreak}d`} sub="Active learning"        color={T.purple} T={T}/>
      </div>

      {/* Student ranking table */}
      <div style={{background:T.card,border:`1px solid ${T.border}`,borderRadius:10,overflow:"hidden"}}>
        <div style={{padding:"13px 18px",borderBottom:`1px solid ${T.border}`}}>
          <span style={{fontFamily:dk?F.disp:F.body,fontSize:dk?15:13,fontWeight:700,color:T.txt,letterSpacing:dk?".04em":"normal"}}>{dk?"STUDENT PERFORMANCE":"Student Performance"}</span>
        </div>
        <table>
          <THead cols={["Rank","Student","Batch","Score","Solved","Fix Rate","Streak","Progress"]} T={T}/>
          <tbody>
            {sorted.map((s,i)=><TRow key={s.id} T={T}>
              <TD sx={{fontSize:14,fontWeight:700,color:i<3?[T.amber,T.accent,T.green][i]:T.txt3,fontFamily:F.mono}}>{i<3?["1","2","3"][i]:`#${i+1}`}</TD>
              <TD>
                <div style={{display:"flex",alignItems:"center",gap:8}}>
                  <div style={{width:28,height:28,borderRadius:"50%",background:T.accentDk,border:`2px solid ${T.accent}44`,display:"flex",alignItems:"center",justifyContent:"center",fontSize:12,fontWeight:700,color:T.accent,fontFamily:F.disp}}>{(s.name||"?")[0]}</div>
                  <div>
                    <div style={{fontSize:13,fontWeight:600,color:T.txt,fontFamily:F.body}}>{s.name}</div>
                    <div style={{fontSize:10,color:T.txt3,fontFamily:F.mono}}>{s.email}</div>
                  </div>
                </div>
              </TD>
              <TD><Chip color={T.cyan} T={T}>{s.batch||"N/A"}</Chip></TD>
              <TD sx={{fontSize:15,fontWeight:800,color:T.accent,fontFamily:F.mono}}>{s.score||0}</TD>
              <TD sx={{fontSize:13,color:T.txt2,fontFamily:F.mono}}>{s.solved||0}/{problems.length||4}</TD>
              <TD>
                <div style={{display:"flex",alignItems:"center",gap:7}}>
                  <div style={{width:44,height:4,borderRadius:2,background:T.border,overflow:"hidden"}}><div style={{width:`${problems.length?Math.round((s.solved||0)/problems.length*100):0}%`,height:"100%",background:T.green,borderRadius:2}}/></div>
                  <span style={{fontSize:11,fontFamily:F.mono,color:T.green}}>{problems.length?Math.round((s.solved||0)/problems.length*100):0}%</span>
                </div>
              </TD>
              <TD sx={{fontSize:13,color:(s.streak||0)>3?T.amber:T.txt3,fontFamily:F.mono}}>{s.streak||0}d</TD>
              <TD>
                <div style={{display:"flex",gap:3}}>
                  {Array.from({length:problems.length||4}).map((_,j)=><div key={j} style={{width:10,height:20,borderRadius:2,background:j<(s.solved||0)?T.accent:T.border}}/>)}
                </div>
              </TD>
            </TRow>)}
          </tbody>
        </table>
      </div>

      {/* Per-problem breakdown */}
      <div style={{background:T.card,border:`1px solid ${T.border}`,borderRadius:10,overflow:"hidden"}}>
        <div style={{padding:"13px 18px",borderBottom:`1px solid ${T.border}`}}>
          <span style={{fontFamily:dk?F.disp:F.body,fontSize:dk?15:13,fontWeight:700,color:T.txt,letterSpacing:dk?".04em":"normal"}}>{dk?"PROBLEM BREAKDOWN":"Problem Breakdown"}</span>
        </div>
        <div style={{padding:"16px 20px",display:"flex",flexDirection:"column",gap:16}}>
          {problems.map(p=>{
            const pSubs=subs.filter(s=>s.problem_id?s.problem_id===p.id:(s.problem||"")===p.title);
            const pct=pSubs.length?Math.round(pSubs.filter(s=>s.status==="verified"||s.status==="passed").length/pSubs.length*100):0;
            return <div key={p.id}>
              <div style={{display:"flex",justifyContent:"space-between",marginBottom:6}}>
                <div style={{display:"flex",alignItems:"center",gap:8}}>
                  <span style={{fontSize:13,fontWeight:600,color:T.txt,fontFamily:F.body}}>{p.title}</span>
                  <LangChip lang={p.lang} T={T}/><DiffChip diff={p.diff} T={T}/>
                </div>
                <div style={{display:"flex",alignItems:"center",gap:12}}>
                  <span style={{fontSize:11,color:T.txt3}}>{pSubs.length} attempts</span>
                  <span style={{fontSize:13,fontWeight:700,fontFamily:F.mono,color:pct>=70?T.green:pct>=40?T.amber:T.red}}>{pct}% fix rate</span>
                </div>
              </div>
              <div style={{height:6,background:T.border,borderRadius:3,overflow:"hidden"}}>
                <div style={{width:`${pct}%`,height:"100%",borderRadius:3,background:pct>=70?T.green:pct>=40?T.amber:T.red,transition:"width .6s ease"}}/>
              </div>
            </div>;
          })}
        </div>
      </div>
    </div>
  </div>;
}

/* 7 · Problem Solved Students */
function SolvedStudentsPage({T}){
  const dk=T.id==="dark";
  const [sel,setSel]=useState("all");
  const [students,setStudents]=useState([]);
  const [allSubs,setAllSubs]=useState([]);
  const [problems,setProblems]=useState([]);
  useEffect(()=>{
    api.get("/students").then(r=>{if(r?.students)setStudents(r.students);});
    api.get("/submissions").then(r=>{if(r?.submissions)setAllSubs(r.submissions);});
    api.get("/problems").then(r=>{if(r?.problems)setProblems(r.problems);});
  },[]);
  const filteredSubs=sel==="all"?allSubs:allSubs.filter(s=>s.problem===sel);
  const solved=filteredSubs.filter(s=>s.status==="verified"||s.status==="passed");
  const uniqueSolvers=[...new Set(solved.map(s=>s.student||s.student_email))];
  const solverDetails=uniqueSolvers.map(name=>{
    const st=students.find(s=>s.name===name||s.email===name);
    const subsList=solved.filter(s=>(s.student||s.student_email)===name);
    return st?{...st,solvedCount:subsList.length,lastDate:subsList[0]?.date,conf:subsList[0]?.conf}:{name,email:name,batch:"N/A",score:0,solvedCount:subsList.length,lastDate:subsList[0]?.date,conf:subsList[0]?.conf,id:name};
  });

  return <div style={{flex:1,overflow:"auto"}} className="fadeUp">
    <PageHdr title="Problem Solved" sub="Students who successfully fixed problems" T={T}
      action={<select value={sel} onChange={e=>setSel(e.target.value)} style={{padding:"7px 32px 7px 12px",borderRadius:6,background:T.panel,border:`1px solid ${T.border}`,color:T.txt,fontSize:12,fontFamily:F.body,outline:"none",appearance:"none",backgroundImage:`url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='7' viewBox='0 0 10 7'%3E%3Cpath d='M1 1l4 4 4-4' stroke='%23888' stroke-width='1.5' fill='none'/%3E%3C/svg%3E")`,backgroundRepeat:"no-repeat",backgroundPosition:"right 10px center"}}>
        <option value="all">All Problems</option>
        {problems.map(p=><option key={p.id} value={p.title}>{p.title}</option>)}
      </select>}/>

    <div style={{padding:22,display:"flex",flexDirection:"column",gap:20}}>
      {/* Summary */}
      <div style={{display:"flex",gap:12,flexWrap:"wrap"}}>
        {[{v:solverDetails.length,l:"Students solved",c:T.accent,bg:T.accentLo,border:T.accent+"33"},{v:solved.length,l:"Verified submissions",c:T.green,bg:T.greenBg,border:T.green+"33"},{v:Math.max(0,students.filter(s=>s.status==="active").length-solverDetails.length),l:"Yet to solve",c:T.amber,bg:T.amberBg,border:T.amber+"33"}].map(({v,l,c,bg,border})=><div key={l} style={{padding:"10px 18px",borderRadius:8,background:bg,border:`1px solid ${border}`,display:"flex",alignItems:"center",gap:10}}>
          <span style={{fontSize:22,fontWeight:800,color:c,fontFamily:F.mono}}>{v}</span>
          <span style={{fontSize:12,color:T.txt2,fontFamily:F.body}}>{l}</span>
        </div>)}
      </div>

      {/* Per-problem groups (when "all" selected) */}
      {sel==="all"?<div style={{display:"flex",flexDirection:"column",gap:16}}>
        {problems.map(p=>{
          const pSolvers=allSubs.filter(s=>s.problem===p.title&&(s.status==="verified"||s.status==="passed"));
          return <div key={p.id} style={{background:T.card,border:`1px solid ${T.border}`,borderRadius:10,overflow:"hidden"}}>
            <div style={{padding:"12px 18px",borderBottom:`1px solid ${T.border}`,display:"flex",alignItems:"center",justifyContent:"space-between"}}>
              <div style={{display:"flex",alignItems:"center",gap:10}}>
                <span style={{fontSize:13,fontWeight:700,color:T.txt,fontFamily:F.body}}>{p.title}</span>
                <LangChip lang={p.lang} T={T}/><DiffChip diff={p.diff||"Easy"} T={T}/>
              </div>
              <Chip color={T.green} T={T}>{pSolvers.length} solved</Chip>
            </div>
            {pSolvers.length===0
              ?<div style={{padding:"18px",textAlign:"center",color:T.txt4,fontSize:12,fontFamily:F.body}}>No verified solutions yet</div>
              :<div style={{display:"flex",flexWrap:"wrap",gap:10,padding:14}}>
                {pSolvers.map((sub,i)=><div key={i} style={{display:"flex",alignItems:"center",gap:8,padding:"8px 14px",borderRadius:8,background:T.panel,border:`1px solid ${T.border}`}}>
                  <div style={{width:26,height:26,borderRadius:"50%",background:T.accentDk,display:"flex",alignItems:"center",justifyContent:"center",fontSize:11,fontWeight:700,color:T.accent,fontFamily:F.disp}}>{(sub.student||"?")[0]}</div>
                  <div>
                    <div style={{fontSize:12,fontWeight:600,color:T.txt,fontFamily:F.body}}>{sub.student||sub.student_email}</div>
                    <div style={{fontSize:9,color:T.txt3,fontFamily:F.mono}}>{sub.date} · {sub.conf||0}% conf</div>
                  </div>
                  <Chip color={T.green} T={T} dot>Fixed</Chip>
                </div>)}
              </div>}
          </div>;
        })}
      </div>
      /* Specific problem view */
      :<div style={{background:T.card,border:`1px solid ${T.border}`,borderRadius:10,overflow:"hidden"}}>
        <table>
          <THead cols={["Student","Email","Batch","Score","Confidence","Solved On"]} T={T}/>
          <tbody>
            {solverDetails.map(s=><TRow key={s.id} T={T}>
              <TD>
                <div style={{display:"flex",alignItems:"center",gap:9}}>
                  <div style={{width:28,height:28,borderRadius:"50%",background:T.accentDk,display:"flex",alignItems:"center",justifyContent:"center",fontSize:12,fontWeight:700,color:T.accent,fontFamily:F.disp}}>{s.name[0]}</div>
                  <div style={{fontSize:13,fontWeight:600,color:T.txt,fontFamily:F.body}}>{s.name}</div>
                </div>
              </TD>
              <TD sx={{fontSize:12,color:T.txt2,fontFamily:F.mono}}>{s.email}</TD>
              <TD><Chip color={T.cyan} T={T}>{s.batch}</Chip></TD>
              <TD sx={{fontSize:14,fontWeight:800,color:T.accent,fontFamily:F.mono}}>{s.score}</TD>
              <TD sx={{fontSize:13,fontFamily:F.mono,color:T.green}}>{s.conf}%</TD>
              <TD sx={{fontSize:11,fontFamily:F.mono,color:T.txt3}}>{s.lastDate}</TD>
            </TRow>)}
          </tbody>
        </table>
      </div>}
    </div>
  </div>;
}

/* ═══ ROOT APP ══════════════════════════════════════════════ */
const PAGE_LABELS={
  "custom-debug":"Custom Debugger","problems":"Problem Set","history":"My History",
  "dashboard":"Dashboard","students":"Manage Students","active-students":"Active Students",
  "problems-mgmt":"Problem Management","submissions":"All Submissions",
  "performance":"Performance Tracker","solved-students":"Problem Solved","profile":"Profile",
};

export default function App(){
  const [dark,setDark]=useState(()=>{try{const v=localStorage.getItem("dm_theme");return v===null?true:v==="true";}catch{return true;}});
  const T=dark?D:L;
  const [screen,setScreen]=useState("login"); // login | forgot | reset | app
  const [role,setRole]=useState("student");
  const [user,setUser]=useState(null);
  const [page,setPage]=useState(()=>{try{return localStorage.getItem("dm_page")||"custom-debug";}catch{return "custom-debug";}});
  const [activeProblem,setActiveProblem]=useState(null);
  const [loading,setLoading]=useState(true);
  const [panelOpen,setPanelOpen]=useState(true);
  const [sidebarOpen,setSidebarOpen]=useState(()=>{try{const v=localStorage.getItem("dm_sidebar");return v===null?true:v==="true";}catch{return true;}});
  useEffect(()=>{try{localStorage.setItem("dm_theme",dark);}catch{}},[dark]);
  useEffect(()=>{try{localStorage.setItem("dm_sidebar",sidebarOpen);}catch{}},[sidebarOpen]);

  const login=(r,e,name)=>{
    setRole(r);
    setUser({name:name||e,email:e});
    const sPages=["custom-debug","problems","history"];
    const iPages=["dashboard","students","active-students","problems-mgmt","submissions","performance","solved-students"];
    const valid=r==="instructor"?iPages:sPages;
    const def=r==="instructor"?"dashboard":"custom-debug";
    const saved=localStorage.getItem("dm_page");
    const pg=saved&&valid.includes(saved)?saved:def;
    setPage(pg);try{localStorage.setItem("dm_page",pg);}catch{}
    setScreen("app");
  };

  // Restore session on page reload if token exists in localStorage
  useEffect(()=>{
    const t=localStorage.getItem("dm_tok");
    if(!t){setLoading(false);return;}
    api.get("/auth/me").then(r=>{
      if(r&&r.email&&!r._error){login(r.role,r.email,r.name);}
      else{localStorage.removeItem("dm_tok");}
    }).catch(()=>{localStorage.removeItem("dm_tok");}).finally(()=>setLoading(false));
  },[]);

  const changePage=p=>{setPage(p);try{localStorage.setItem("dm_page",p);}catch{}if(p!=="problems")setActiveProblem(null);};

  const renderPage=()=>{
    if(page==="custom-debug")     return <CustomDebugPage T={T} panelOpen={panelOpen}/>;
    if(page==="problems")         return activeProblem
                                    ?<PredefinedDebugPage T={T} problem={activeProblem} onBack={()=>setActiveProblem(null)}/>
                                    :<ProblemsPage T={T} onDebug={p=>setActiveProblem(p)}/>;
    if(page==="history")          return <StudentHistoryPage T={T}/>;
    if(page==="dashboard")        return <InstructorDashboard T={T}/>;
    if(page==="students")         return <ManageStudentsPage T={T}/>;
    if(page==="active-students")  return <ActiveStudentsPage T={T}/>;
    if(page==="problems-mgmt")    return <ProblemMgmtPage T={T}/>;
    if(page==="submissions")      return <AllSubmissionsPage T={T}/>;
    if(page==="performance")      return <PerformancePage T={T}/>;
    if(page==="solved-students")  return <SolvedStudentsPage T={T}/>;
    if(page==="profile")          return <ProfilePage T={T}/>;
    return null;
  };

  const isCustomDebug=page==="custom-debug";
  const crumb=[PAGE_LABELS[page]||page,page==="problems"&&activeProblem?activeProblem.title:null].filter(Boolean);

  if(loading) return <div style={{width:"100vw",height:"100vh",display:"flex",alignItems:"center",justifyContent:"center",background:T.bg,color:T.accent,fontFamily:F.body,fontSize:18}}>Loading...</div>;

  return <>
    <style>{css(T)}</style>
    {screen==="login"  && <div style={{width:"100vw",height:"100vh",overflowY:"auto"}}><LoginPage  onLogin={login} dark={dark} setDark={setDark} T={T} goForgot={()=>setScreen("forgot")}/></div>}
    {screen==="forgot" && <div style={{width:"100vw",height:"100vh",overflowY:"auto"}}><ForgotPage T={T} goBack={()=>setScreen("login")} goReset={()=>setScreen("reset")}/></div>}
    {screen==="reset"  && <div style={{width:"100vw",height:"100vh",overflowY:"auto"}}><ResetPage  T={T} goBack={()=>setScreen("login")}/></div>}
    {screen==="app"    && <div style={{display:"flex",width:"100vw",height:"100vh",background:T.bg,overflow:"hidden"}}>
      <div style={{width:sidebarOpen?224:0,flexShrink:0,overflow:"hidden",transition:"width .2s ease"}}>
        <Sidebar role={role} page={page} setPage={changePage} user={user} T={T}
          onLogout={()=>{setScreen("login");setUser(null);try{localStorage.removeItem("dm_tok");localStorage.removeItem("dm_page");}catch{}}}
          onLogo={()=>changePage(role==="instructor"?"dashboard":"custom-debug")}/>
      </div>
      <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden",minWidth:0}}>
        <Topbar T={T} dark={dark} setDark={setDark} crumb={crumb}
          showPanelToggle={isCustomDebug} panelOpen={panelOpen} setPanelOpen={setPanelOpen}
          sidebarOpen={sidebarOpen} setSidebarOpen={setSidebarOpen}/>
        <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}}>{renderPage()}</div>
      </div>
    </div>}
  </>;
}
