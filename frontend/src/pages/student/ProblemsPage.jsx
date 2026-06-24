import{useState,useEffect}from"react";
import{F}from"../../config/theme";
import{api}from"../../api/client";
import PageHdr from"../../components/ui/PageHdr";
import SearchBar from"../../components/ui/SearchBar";
import FilterTabs from"../../components/ui/FilterTabs";
import{THead,TRow,TD}from"../../components/ui/Table";
import{LangChip,DiffChip}from"../../components/ui/Chip";
import Btn from"../../components/ui/Btn";

export default function ProblemsPage({T,onDebug}){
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
