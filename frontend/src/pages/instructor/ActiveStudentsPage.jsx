import{useState,useEffect}from"react";
import{F}from"../../config/theme";
import{api}from"../../api/client";
import PageHdr from"../../components/ui/PageHdr";
import SearchBar from"../../components/ui/SearchBar";
import{Chip}from"../../components/ui/Chip";

export default function ActiveStudentsPage({T}){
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
