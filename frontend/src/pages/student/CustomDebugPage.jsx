import{useState,useEffect,useRef,useCallback}from"react";
import{F}from"../../config/theme";
import Btn from"../../components/ui/Btn";
import DragHandle from"../../components/DragHandle";
import DebugEngine from"../../components/DebugEngine";

export default function CustomDebugPage({T,panelOpen}){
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
