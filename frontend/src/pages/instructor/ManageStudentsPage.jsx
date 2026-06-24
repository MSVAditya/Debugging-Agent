import{useState,useEffect}from"react";
import{F}from"../../config/theme";
import{api}from"../../api/client";
import PageHdr from"../../components/ui/PageHdr";
import SearchBar from"../../components/ui/SearchBar";
import FilterTabs from"../../components/ui/FilterTabs";
import{THead,TRow,TD}from"../../components/ui/Table";
import{Chip,StatusChip}from"../../components/ui/Chip";
import Btn from"../../components/ui/Btn";
import Modal from"../../components/ui/Modal";
import Input from"../../components/ui/Input";
import Sel from"../../components/ui/Sel";
import Toast from"../../components/ui/Toast";

export default function ManageStudentsPage({T}){
  const [students,setStudents]=useState([]);
  const [loading,setLoading]=useState(true);
  const [toast,setToast]=useState(null);
  const [addModal,setAddModal]=useState(false);
  const [viewModal,setViewModal]=useState(null);
  const [newS,setNewS]=useState({name:"",email:"",batch:"CSE-A"});
  const [search,setSearch]=useState("");
  const [filter,setFilter]=useState("All");

  useEffect(()=>{api.get("/students").then(r=>{if(r?.students)setStudents(r.students);setLoading(false);}).catch(()=>setLoading(false));},[]);
  const [problemCount,setProblemCount]=useState(4);
  useEffect(()=>{api.get("/problems").then(r=>{if(r?.problems)setProblemCount(r.problems.length);});},[]);

  const showToast=(msg,type="success")=>{setToast({msg,type});setTimeout(()=>setToast(null),2500);};
  const toggleBlock=async id=>{
    await api.put(`/students/${id}/toggle-block`);
    const st=students.find(s=>s.id===id);
    setStudents(s=>s.map(x=>x.id===id?{...x,status:x.status==="active"?"blocked":"active"}:x));
    showToast(`${st.name} ${st.status==="active"?"blocked":"unblocked"}`,st.status==="active"?"warn":"success");
  };
  const deleteStudent=async id=>{
    const st=students.find(s=>s.id===id);
    if(!window.confirm(`Delete ${st.name}? This cannot be undone.`))return;
    await api.del(`/students/${id}`);
    setStudents(s=>s.filter(x=>x.id!==id));
    showToast(`${st.name} removed`,"error");
  };
  const addStudent=async()=>{
    if(!newS.name||!newS.email){showToast("Fill required fields","error");return;}
    const res=await api.post("/students",newS);
    const created=res||{};
    setStudents(s=>[...s,{name:newS.name,email:newS.email,batch:newS.batch,...created,score:created.score||0,solved:created.solved||0,streak:created.streak||0,status:created.status||"active",joined:created.joined||new Date().toLocaleDateString("en-US",{month:"short",year:"numeric"}),submissions:created.submissions||0}]);
    setAddModal(false);setNewS({name:"",email:"",batch:"CSE-A"});
    showToast(`${newS.name} added`);
  };

  const shown=students.filter(s=>(filter==="All"||(filter==="Active"&&s.status==="active")||(filter==="Blocked"&&s.status==="blocked"))&&(!search||s.name.toLowerCase().includes(search.toLowerCase())||s.email.toLowerCase().includes(search.toLowerCase())));

  return <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}} className="fadeUp">
    <PageHdr title="Manage Students" sub={`${students.length} total · ${students.filter(s=>s.status==="active").length} active · ${students.filter(s=>s.status==="blocked").length} blocked`} T={T}
      action={<>
        <SearchBar value={search} onChange={setSearch} placeholder="Search students…" T={T}/>
        <FilterTabs options={["All","Active","Blocked"]} active={filter} onChange={setFilter} T={T}/>
        <Btn v="primary" sz="sm" T={T} onClick={()=>setAddModal(true)}>+ Add Student</Btn>
      </>}/>

    <div style={{flex:1,overflow:"auto"}}>
      <table>
        <THead cols={["Student","Email","Batch","Score","Solved","Streak","Status","Actions"]} T={T}/>
        <tbody>
          {shown.map(s=><TRow key={s.id} T={T}>
            <TD>
              <div style={{display:"flex",alignItems:"center",gap:9}}>
                <div style={{width:30,height:30,borderRadius:"50%",background:T.accentDk,border:`2px solid ${T.accent}44`,display:"flex",alignItems:"center",justifyContent:"center",fontSize:13,fontWeight:700,color:T.accent,fontFamily:F.disp,flexShrink:0}}>{s.name[0]}</div>
                <div>
                  <div style={{fontSize:13,fontWeight:600,color:T.txt,fontFamily:F.body}}>{s.name}</div>
                  <div style={{fontSize:10,color:T.txt3}}>Joined {s.joined}</div>
                </div>
              </div>
            </TD>
            <TD sx={{fontSize:12,color:T.txt2,fontFamily:F.mono}}>{s.email}</TD>
            <TD><Chip color={T.cyan} T={T}>{s.batch}</Chip></TD>
            <TD sx={{fontSize:15,fontWeight:800,color:T.accent,fontFamily:F.mono}}>{s.score}</TD>
            <TD sx={{fontSize:13,color:T.txt2,fontFamily:F.mono}}>{s.solved}/{problemCount}</TD>
            <TD sx={{fontSize:13,color:s.streak>3?T.amber:T.txt3,fontFamily:F.mono}}>{s.streak}🔥</TD>
            <TD><StatusChip status={s.status} T={T}/></TD>
            <TD>
              <div style={{display:"flex",gap:6}}>
                <Btn v="ghost" sz="sm" T={T} onClick={()=>setViewModal(s)}>View</Btn>
                <Btn v={s.status==="active"?"danger":"success"} sz="sm" T={T} onClick={()=>toggleBlock(s.id)}>{s.status==="active"?"Block":"Unblock"}</Btn>
                <Btn v="danger" sz="sm" T={T} onClick={()=>deleteStudent(s.id)}>Delete</Btn>
              </div>
            </TD>
          </TRow>)}
        </tbody>
      </table>
    </div>

    {/* Add Student Modal */}
    <Modal open={addModal} onClose={()=>setAddModal(false)} title="Add New Student" T={T} w={480}>
      <div style={{display:"flex",flexDirection:"column",gap:14}}>
        <Input label="Full Name" value={newS.name} onChange={v=>setNewS({...newS,name:v})} placeholder="Ravi Kumar" T={T} required/>
        <Input label="Institutional Email" value={newS.email} onChange={v=>setNewS({...newS,email:v})} placeholder="student@pvp.edu" T={T} required/>
        <Input label="Batch" value={newS.batch} onChange={v=>setNewS({...newS,batch:v})} placeholder="CSE-A" T={T} required/>
        <div style={{display:"flex",gap:10,marginTop:8}}>
          <Btn v="primary" T={T} onClick={addStudent} full>Add Student</Btn>
          <Btn v="ghost" T={T} onClick={()=>setAddModal(false)} full>Cancel</Btn>
        </div>
      </div>
    </Modal>

    {/* View Student Modal */}
    <Modal open={!!viewModal} onClose={()=>setViewModal(null)} title={viewModal?.name||""} T={T} w={480}>
      {viewModal&&<div style={{display:"flex",flexDirection:"column",gap:14}}>
        <div style={{display:"grid",gridTemplateColumns:"1fr 1fr",gap:10}}>
          {[["Email",viewModal.email],["Batch",viewModal.batch],["Joined",viewModal.joined],["Status",viewModal.status],["Score",viewModal.score],["Solved",`${viewModal.solved}/${problemCount}`],["Streak",`${viewModal.streak} days`],["Submissions",viewModal.submissions]].map(([l,v])=><div key={l} style={{padding:"10px 14px",borderRadius:7,background:T.panel,border:`1px solid ${T.border}`}}>
            <div style={{fontSize:9,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:4}}>{l}</div>
            <div style={{fontSize:13,fontWeight:600,color:T.txt,fontFamily:F.body}}>{String(v)}</div>
          </div>)}
        </div>
        <div style={{display:"flex",gap:10}}>
          <Btn v={viewModal.status==="active"?"danger":"success"} T={T} onClick={()=>{toggleBlock(viewModal.id);setViewModal(null);}} full>{viewModal.status==="active"?"Block Student":"Unblock Student"}</Btn>
          <Btn v="ghost" T={T} onClick={()=>setViewModal(null)} full>Close</Btn>
        </div>
      </div>}
    </Modal>

    {toast&&<Toast msg={toast.msg} type={toast.type} T={T}/>}
  </div>;
}
