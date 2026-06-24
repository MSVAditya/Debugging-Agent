import{useState,useEffect}from"react";
import{F}from"../../config/theme";
import{api}from"../../api/client";
import PageHdr from"../../components/ui/PageHdr";
import StatCard from"../../components/ui/StatCard";
import{THead,TRow,TD}from"../../components/ui/Table";
import{LangChip,DiffChip,Chip}from"../../components/ui/Chip";

export default function PerformancePage({T}){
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
