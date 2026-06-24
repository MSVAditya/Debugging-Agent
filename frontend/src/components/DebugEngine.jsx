import { useState, useEffect, useRef } from "react";
import { F } from "../config/theme";
import { LANGS, PIPE } from "../config/constants";
import { api } from "../api/client";
import { LangChip } from "./ui/Chip";
import { Chip } from "./ui/Chip";
import { Btn } from "./ui/Btn";
import { Spin } from "./ui/Spin";
import { CodeEditor } from "./CodeEditor";

export function DebugEngine({T,initialCode="",initialLang="Python",testCases=[],hints=[],showLangSelect,onApplyFix,problemId,problemDesc="",onTestCasesChange,onProblemDescChange,isCustom,hideTimer}){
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
    // Detect AI total failure (unchanged code with very low confidence)
    const conf=debugRes.confidence||0;
    const fixedSame=debugRes.fixed_code&&debugRes.fixed_code.trim()===code.trim();
    if(conf<=30&&fixedSame){
      setApiErr("AI could not produce a verified fix for this code. The analysis below may still contain useful insights.");
    }else if(conf<=30){
      setApiErr("AI analysis had low confidence. Results may be incomplete — review carefully.");
    }else if(conf<=50&&!debugRes.tests_passed){
      setApiErr("AI produced an unverified fix — it may not pass all tests. Review carefully before applying.");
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
        {done&&<span style={{marginLeft:"auto"}}><Chip color={result?.tests_passed?T.green:result?.success===false?T.red:T.amber} T={T} dot>{result?.tests_passed?"Verified":result?.success===false?"Unverified":"Needs review"}</Chip></span>}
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
          <div style={{padding:"10px 18px",background:result?.tests_passed?T.greenBg:result?.success===false?T.redBg:T.amberBg,borderBottom:`1px solid ${result?.tests_passed?T.green:result?.success===false?T.red:T.amber}25`,display:"flex",alignItems:"center",justifyContent:"space-between",flexShrink:0}}>
            <div style={{display:"flex",alignItems:"center",gap:8}}><span style={{color:result?.tests_passed?T.green:result?.success===false?T.red:T.amber,fontSize:14}}>{result?.tests_passed?"✓":result?.success===false?"✗":"⚠"}</span><span style={{fontSize:13,fontWeight:600,color:result?.tests_passed?T.green:result?.success===false?T.red:T.amber,fontFamily:F.body}}>{result?.tests_passed?"Fix verified — ready to apply":result?.success===false?"Fix could not be verified — review carefully":"Debug completed — review before applying"}</span></div>
            <div style={{display:"flex",alignItems:"center",gap:8}}>
              <Btn v="success" sz="sm" T={T} onClick={applyFix}>✓ Apply Fix</Btn>
            </div>
          </div>
          <div style={{display:"flex",borderBottom:`1px solid ${T.border}`,background:T.panel,padding:"0 14px",flexShrink:0}}>
            {[["diff","Patch Diff"],["explanation","Explanation"],["tests",`Tests (${(result?.test_results||[]).filter(t=>t.passed).length}/${(result?.test_results||[]).length||0})`],["discussion",`Discussion (${disc.length})`]].map(([id,lbl])=><div key={id} onClick={()=>setTab(id)} style={{padding:"9px 11px",cursor:"pointer",fontSize:12,fontWeight:tab===id?700:400,color:tab===id?T.accent:T.txt3,borderBottom:`2px solid ${tab===id?T.accent:"transparent"}`,marginBottom:-1,transition:"all .1s",fontFamily:F.body}}>{lbl}</div>)}
          </div>
          <div style={{flex:1,overflow:"auto",padding:14}}>
            {tab==="diff"&&(()=>{
              // Compute real line-by-line diff using LCS
              const origLines=(code||"").split("\n");
              const fixLines=(result?.fixed_code||"").split("\n");
              const diffLines=[];
              if(result?.fixed_code){
                // LCS table
                const m=origLines.length,n=fixLines.length;
                const dp=Array.from({length:m+1},()=>new Uint16Array(n+1));
                for(let i=1;i<=m;i++)for(let j=1;j<=n;j++)dp[i][j]=origLines[i-1]===fixLines[j-1]?dp[i-1][j-1]+1:Math.max(dp[i-1][j],dp[i][j-1]);
                // Backtrack to build diff
                let i=m,j=n;const raw=[];
                while(i>0||j>0){
                  if(i>0&&j>0&&origLines[i-1]===fixLines[j-1]){raw.push({t:" ",l:origLines[i-1]});i--;j--;}
                  else if(j>0&&(i===0||dp[i][j-1]>=dp[i-1][j])){raw.push({t:"+",l:fixLines[j-1]});j--;}
                  else{raw.push({t:"-",l:origLines[i-1]});i--;}
                }
                raw.reverse().forEach(r=>diffLines.push(r));
              }
              const removed=diffLines.filter(d=>d.t==="-").length;
              const added=diffLines.filter(d=>d.t==="+").length;
              return <div style={{background:T.editorBg,borderRadius:8,border:`1px solid ${T.border}`,overflow:"hidden"}}>
                <div style={{padding:"7px 12px",background:T.panel,borderBottom:`1px solid ${T.border}`,display:"flex",justifyContent:"space-between"}}>
                  <span style={{fontSize:11,color:T.txt3,fontFamily:F.mono}}>patch.diff</span>
                  <div style={{display:"flex",gap:10}}><span style={{fontSize:11,color:T.red,fontFamily:F.mono}}>−{removed}</span><span style={{fontSize:11,color:T.green,fontFamily:F.mono}}>+{added}</span></div>
                </div>
                {diffLines.length>0
                  ?<div style={{padding:0,fontSize:12,fontFamily:F.mono,overflowX:"auto"}}>
                    {diffLines.map((d,i)=><div key={i} style={{
                      padding:"1px 12px",
                      background:d.t==="-"?(T.red+"14"):d.t==="+"?(T.green+"14"):"transparent",
                      color:d.t==="-"?T.red:d.t==="+"?T.green:T.editorTxt,
                      borderLeft:d.t==="-"?`3px solid ${T.red}`:d.t==="+"?`3px solid ${T.green}`:"3px solid transparent",
                      whiteSpace:"pre",minHeight:20,lineHeight:"20px",
                    }}>{d.t==="+"?"+":d.t==="-"?"−":" "} {d.l}</div>)}
                  </div>
                  :<div style={{padding:"24px 16px",textAlign:"center",color:T.txt4,fontSize:13,fontFamily:F.body}}>No diff available — run the debugger to see the fix.</div>}
              </div>;
            })()}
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
export default DebugEngine;
