import{useState,useEffect,useRef,useCallback}from"react";
import{F}from"../../config/theme";
import Btn from"../../components/ui/Btn";
import{DiffChip,LangChip}from"../../components/ui/Chip";
import DragHandle from"../../components/DragHandle";
import DebugEngine from"../../components/DebugEngine";

export default function PredefinedDebugPage({T,problem,onBack}){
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
