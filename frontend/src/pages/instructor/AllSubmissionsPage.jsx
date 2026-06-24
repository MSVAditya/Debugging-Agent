import{useState,useEffect}from"react";
import{F}from"../../config/theme";
import{api}from"../../api/client";
import PageHdr from"../../components/ui/PageHdr";
import SearchBar from"../../components/ui/SearchBar";
import FilterTabs from"../../components/ui/FilterTabs";
import{THead,TRow,TD}from"../../components/ui/Table";
import{LangChip,Chip}from"../../components/ui/Chip";

export default function AllSubmissionsPage({T}){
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
