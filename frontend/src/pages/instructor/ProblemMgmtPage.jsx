import{useState,useEffect}from"react";
import{F}from"../../config/theme";
import{LANGS}from"../../config/constants";
import{api}from"../../api/client";
import PageHdr from"../../components/ui/PageHdr";
import{THead,TRow,TD}from"../../components/ui/Table";
import{LangChip,DiffChip}from"../../components/ui/Chip";
import Btn from"../../components/ui/Btn";
import Modal from"../../components/ui/Modal";
import Input from"../../components/ui/Input";
import Textarea from"../../components/ui/Textarea";
import Sel from"../../components/ui/Sel";
import Toast from"../../components/ui/Toast";

export default function ProblemMgmtPage({T}){
  const [problems,setProblems]=useState([]);
  const [loading,setLoading]=useState(true);
  const [modal,setModal]=useState(false);
  const [editId,setEditId]=useState(null);
  const [toast,setToast]=useState(null);
  const empty={title:"",desc:"",lang:"Python",diff:"Easy",mins:30,constraints:"",buggy:"",testCases:[{input:"",expected:""}],hints:[""]};
  const [form,setForm]=useState(empty);
  const showToast=(msg,type="success")=>{setToast({msg,type});setTimeout(()=>setToast(null),2500);};

  useEffect(()=>{api.get("/problems").then(r=>{if(r?.problems)setProblems(r.problems.map(p=>({...p,rate:p.fixRate||p.rate||0,mins:p.timeLimit||p.mins||30,tags:p.tags||[],constraints:p.constraints||""})));setLoading(false);}).catch(()=>setLoading(false));},[]);

  const openAdd=()=>{setForm(empty);setEditId(null);setModal(true);};
  const openEdit=p=>{setForm({...p,testCases:p.testCases?.length?p.testCases.map(tc=>({input:tc.input||"",expected:tc.expected_output||tc.expected||""})):[{input:"",expected:""}],hints:p.hints?.length?p.hints:[""]});setEditId(p.id);setModal(true);};
  const closeModal=()=>{setModal(false);setEditId(null);};

  const save=async()=>{
    if(!form.title||!form.desc){showToast("Fill required fields","error");return;}
    if(editId){
      await api.put(`/problems/${editId}`,form);
      setProblems(ps=>ps.map(p=>p.id===editId?{...p,...form}:p));
      showToast("Problem updated");
    }else{
      const res=await api.post("/problems",form);
      const created=res||{};
      setProblems(ps=>[...ps,{...form,subs:0,rate:0,tags:[],...created}]);
      showToast("Problem created");
    }
    closeModal();
  };

  const del=async id=>{
    const p=problems.find(x=>x.id===id);
    if(!window.confirm(`Delete "${p.title}"?`))return;
    await api.del(`/problems/${id}`);
    setProblems(ps=>ps.filter(x=>x.id!==id));
    showToast("Problem deleted","error");
  };

  const addTC=()=>setForm(f=>({...f,testCases:[...f.testCases,{input:"",expected:""}]}));
  const removeTC=i=>setForm(f=>({...f,testCases:f.testCases.filter((_,j)=>j!==i)}));
  const updateTC=(i,field,val)=>setForm(f=>({...f,testCases:f.testCases.map((tc,j)=>j===i?{...tc,[field]:val}:tc)}));
  const addHint=()=>setForm(f=>({...f,hints:[...f.hints,""]}));
  const removeHint=i=>setForm(f=>({...f,hints:f.hints.filter((_,j)=>j!==i)}));
  const updateHint=(i,val)=>setForm(f=>({...f,hints:f.hints.map((h,j)=>j===i?val:h)}));

  return <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}} className="fadeUp">
    <PageHdr title="Problem Management" sub={`${problems.length} problems defined`} T={T}
      action={<Btn v="primary" T={T} onClick={openAdd}>+ New Problem</Btn>}/>
    <div style={{flex:1,overflow:"auto"}}>
      <table>
        <THead cols={["Title","Language","Difficulty","Time","Constraints","Subs","Fix Rate","Actions"]} T={T}/>
        <tbody>
          {problems.map(p=><TRow key={p.id} T={T}>
            <TD sx={{maxWidth:280}}>
              <div style={{fontSize:13,fontWeight:600,color:T.txt,fontFamily:F.body,marginBottom:3}}>{p.title}</div>
              <div style={{fontSize:11,color:T.txt3,overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap",maxWidth:260}}>{p.desc}</div>
            </TD>
            <TD><LangChip lang={p.lang} T={T}/></TD>
            <TD><DiffChip diff={p.diff} T={T}/></TD>
            <TD sx={{fontSize:12,fontFamily:F.mono,color:T.txt2}}>{p.mins}m</TD>
            <TD sx={{fontSize:11,fontFamily:F.mono,color:T.txt3,maxWidth:160}}><div style={{overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap"}}>{p.constraints||"—"}</div></TD>
            <TD sx={{fontSize:12,fontFamily:F.mono,color:T.txt2}}>{p.subs}</TD>
            <TD><div style={{display:"flex",alignItems:"center",gap:7}}>
              <div style={{width:40,height:4,borderRadius:2,background:T.border,overflow:"hidden"}}><div style={{width:`${p.rate}%`,height:"100%",background:p.rate>=70?T.green:p.rate>=50?T.amber:T.red,borderRadius:2}}/></div>
              <span style={{fontSize:11,fontFamily:F.mono,color:p.rate>=70?T.green:p.rate>=50?T.amber:T.red}}>{p.rate}%</span>
            </div></TD>
            <TD><div style={{display:"flex",gap:6}}>
              <Btn v="outline" sz="sm" T={T} onClick={()=>openEdit(p)}>Edit</Btn>
              <Btn v="danger" sz="sm" T={T} onClick={()=>del(p.id)}>Delete</Btn>
            </div></TD>
          </TRow>)}
        </tbody>
      </table>
    </div>

    <Modal open={modal} onClose={closeModal} title={editId?"Edit Problem":"New Problem"} T={T} w={680}>
      <div style={{display:"flex",flexDirection:"column",gap:14}}>
        <Input label="Problem Title" value={form.title} onChange={v=>setForm({...form,title:v})} placeholder="e.g. Binary Search Boundary Error" T={T} required/>
        <Textarea label="Description" value={form.desc} onChange={v=>setForm({...form,desc:v})} placeholder="Describe the bug the student needs to fix…" rows={3} T={T}/>
        <Textarea label="Constraints" value={form.constraints} onChange={v=>setForm({...form,constraints:v})} placeholder="1 ≤ n ≤ 10⁵, time limit 2s…" rows={2} T={T}/>
        <div style={{display:"grid",gridTemplateColumns:"1fr 1fr 1fr",gap:12}}>
          <Sel label="Language" value={form.lang} onChange={v=>setForm({...form,lang:v})} options={[...LANGS,"All"]} T={T}/>
          <Sel label="Difficulty Level" value={form.diff} onChange={v=>setForm({...form,diff:v})} options={["Easy","Medium","Hard"]} T={T}/>
          <Input label="Time Limit (min)" value={String(form.mins)} onChange={v=>setForm({...form,mins:Number(v)||30})} type="number" T={T}/>
        </div>
        <Textarea label="Buggy Code Snippet" value={form.buggy} onChange={v=>setForm({...form,buggy:v})} placeholder="Paste the code with intentional bug(s)…" rows={5} mono T={T}/>
        {/* Test Cases */}
        <div>
          <div style={{display:"flex",alignItems:"center",justifyContent:"space-between",marginBottom:8}}>
            <div style={{fontSize:9,fontWeight:700,color:T.txt3,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono}}>Test Cases</div>
            <Btn v="accent" sz="sm" T={T} onClick={addTC}>+ Add</Btn>
          </div>
          {form.testCases.map((tc,i)=><div key={i} style={{display:"grid",gridTemplateColumns:"1fr 1fr auto",gap:8,marginBottom:8,alignItems:"end"}}>
            <Input label={i===0?"Input":""} value={tc.input} onChange={v=>updateTC(i,"input",v)} placeholder="e.g. [1,3,5], 3" mono T={T}/>
            <Input label={i===0?"Expected Output":""} value={tc.expected} onChange={v=>updateTC(i,"expected",v)} placeholder="e.g. 1" mono T={T}/>
            {form.testCases.length>1&&<Btn v="danger" sz="sm" T={T} onClick={()=>removeTC(i)} style={{marginTop:i===0?22:0}}>✕</Btn>}
          </div>)}
        </div>
        {/* Hints */}
        <div>
          <div style={{display:"flex",alignItems:"center",justifyContent:"space-between",marginBottom:8}}>
            <div style={{fontSize:9,fontWeight:700,color:T.txt3,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono}}>Hints (Progressive)</div>
            <Btn v="accent" sz="sm" T={T} onClick={addHint}>+ Add</Btn>
          </div>
          {form.hints.map((h,i)=><div key={i} style={{display:"grid",gridTemplateColumns:"1fr auto",gap:8,marginBottom:8,alignItems:"center"}}>
            <Input label="" value={h} onChange={v=>updateHint(i,v)} placeholder={`Hint ${i+1}…`} T={T}/>
            {form.hints.length>1&&<Btn v="danger" sz="sm" T={T} onClick={()=>removeHint(i)}>✕</Btn>}
          </div>)}
        </div>
        <div style={{display:"flex",gap:10,paddingTop:4}}>
          <Btn v="primary" T={T} onClick={save} full>{editId?"Save Changes":"Create Problem"}</Btn>
          <Btn v="ghost" T={T} onClick={closeModal} full>Cancel</Btn>
        </div>
      </div>
    </Modal>

    {toast&&<Toast msg={toast.msg} type={toast.type} T={T}/>}
  </div>;
}
