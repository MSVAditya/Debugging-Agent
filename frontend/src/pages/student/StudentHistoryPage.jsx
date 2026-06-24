import{useState,useEffect}from"react";
import{F}from"../../config/theme";
import{api}from"../../api/client";
import PageHdr from"../../components/ui/PageHdr";
import FilterTabs from"../../components/ui/FilterTabs";
import{THead,TRow,TD}from"../../components/ui/Table";
import{LangChip,Chip}from"../../components/ui/Chip";

export default function StudentHistoryPage({T}){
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
