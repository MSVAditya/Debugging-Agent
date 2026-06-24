import{useState,useEffect}from"react";
import{F}from"../../config/theme";
import{api}from"../../api/client";
import PageHdr from"../../components/ui/PageHdr";
import StatCard from"../../components/ui/StatCard";
import{THead,TRow,TD}from"../../components/ui/Table";
import{LangChip,Chip}from"../../components/ui/Chip";

export default function InstructorDashboard({T}){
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
