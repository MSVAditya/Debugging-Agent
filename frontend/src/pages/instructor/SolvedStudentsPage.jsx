import{useState,useEffect}from"react";
import{F}from"../../config/theme";
import{api}from"../../api/client";
import PageHdr from"../../components/ui/PageHdr";
import{THead,TRow,TD}from"../../components/ui/Table";
import{LangChip,DiffChip,Chip}from"../../components/ui/Chip";

export default function SolvedStudentsPage({T}){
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
