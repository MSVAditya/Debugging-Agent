import{useState,useEffect}from"react";
import{F}from"../../config/theme";
import{api}from"../../api/client";
import PageHdr from"../../components/ui/PageHdr";
import Input from"../../components/ui/Input";
import Btn from"../../components/ui/Btn";

export default function ProfilePage({T}){
  const dk=T.id==="dark";
  const [prof,setProf]=useState(null);
  const [loading,setLoading]=useState(true);
  const [name,setName]=useState("");
  const [email,setEmail]=useState("");
  const [curPw,setCurPw]=useState("");
  const [newPw,setNewPw]=useState("");
  const [confirmPw,setConfirmPw]=useState("");
  const [showCurPw,setShowCurPw]=useState(false);
  const [showNewPw,setShowNewPw]=useState(false);
  const [msg,setMsg]=useState("");
  const [err,setErr]=useState("");
  const [pwMsg,setPwMsg]=useState("");
  const [pwErr,setPwErr]=useState("");
  const [saving,setSaving]=useState(false);
  const [savingPw,setSavingPw]=useState(false);

  useEffect(()=>{
    api.get("/profile").then(r=>{
      if(r&&!r._error){
        setProf(r);setName(r.name||"");setEmail(r.email||"");
      }
      setLoading(false);
    }).catch(()=>setLoading(false));
  },[]);

  const saveProfile=async()=>{
    setMsg("");setErr("");
    if(!name.trim()){setErr("Name cannot be empty.");return;}
    if(!email.trim()||!email.includes("@")){setErr("Please enter a valid email address.");return;}
    setSaving(true);
    const res=await api.put("/profile",{name:name.trim(),email:email.trim()});
    setSaving(false);
    if(res&&res.ok){
      setProf(res);setMsg("Profile updated successfully.");
    }else{
      setErr(res?.detail||"Failed to update profile.");
    }
  };

  const changePw=async()=>{
    setPwMsg("");setPwErr("");
    if(!curPw){setPwErr("Please enter your current password.");return;}
    if(!newPw||newPw.length<4){setPwErr("New password must be at least 4 characters.");return;}
    if(newPw!==confirmPw){setPwErr("New passwords do not match.");return;}
    setSavingPw(true);
    const res=await api.put("/profile",{current_password:curPw,new_password:newPw});
    setSavingPw(false);
    if(res&&res.ok){
      setPwMsg("Password changed successfully.");setCurPw("");setNewPw("");setConfirmPw("");
    }else{
      setPwErr(res?.detail||"Failed to change password.");
    }
  };

  if(loading)return <div style={{padding:40,textAlign:"center",color:T.txt3,fontSize:13,fontFamily:F.body}}>Loading profile…</div>;
  if(!prof)return <div style={{padding:40,textAlign:"center",color:T.red,fontSize:13,fontFamily:F.body}}>Failed to load profile.</div>;

  const isStudent=prof.role==="student";

  // LOCAL StatCard — different from module-level StatCard (no sub, no T prop)
  const StatCard=({label,value,color})=><div style={{padding:"14px 16px",borderRadius:8,background:T.panel,border:`1px solid ${T.border}`,flex:"1 1 140px",minWidth:120}}>
    <div style={{fontSize:9,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:6}}>{label}</div>
    <div style={{fontSize:20,fontWeight:700,color:color||T.txt,fontFamily:F.disp}}>{value}</div>
  </div>;

  const eyeIcon=(show,toggle)=><span onClick={toggle} style={{position:"absolute",right:10,top:"50%",transform:"translateY(-50%)",cursor:"pointer",fontSize:14,color:T.txt2,userSelect:"none"}}>{show?"🙈":"👁"}</span>;

  return <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}} className="fadeUp">
    <PageHdr title="Profile" sub="Manage your account settings" T={T}/>
    <div style={{flex:1,overflow:"auto",padding:24}}>
      <div style={{maxWidth:680,margin:"0 auto",display:"flex",flexDirection:"column",gap:24}}>

        {/* ── Account Info Header ── */}
        <div style={{display:"flex",alignItems:"center",gap:16,padding:"20px 24px",borderRadius:10,background:T.surface,border:`1px solid ${T.border}`}}>
          <div style={{width:52,height:52,borderRadius:12,background:T.accentDk,border:`2px solid ${T.accent}55`,display:"flex",alignItems:"center",justifyContent:"center",fontSize:22,fontWeight:700,color:T.accent,fontFamily:F.disp,flexShrink:0}}>{(prof.name||"?")[0].toUpperCase()}</div>
          <div style={{flex:1,minWidth:0}}>
            <div style={{fontSize:18,fontWeight:700,color:T.txt,fontFamily:F.body}}>{prof.name}</div>
            <div style={{fontSize:12,color:T.txt3,fontFamily:F.mono,marginTop:2}}>{prof.email}</div>
          </div>
          <div style={{display:"flex",flexDirection:"column",alignItems:"flex-end",gap:4}}>
            <span style={{fontSize:10,fontWeight:700,color:T.accent,textTransform:"uppercase",letterSpacing:".1em",fontFamily:F.mono,padding:"3px 8px",borderRadius:4,background:T.accentLo,border:`1px solid ${T.accent}33`}}>{prof.role}</span>
            {prof.batch&&<span style={{fontSize:10,color:T.txt3,fontFamily:F.mono}}>{prof.batch}</span>}
            {prof.joined&&<span style={{fontSize:10,color:T.txt4,fontFamily:F.mono}}>Joined {prof.joined}</span>}
          </div>
        </div>

        {/* ── Stats (read-only) ── */}
        {isStudent&&<div>
          <div style={{fontSize:10,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:10}}>Statistics</div>
          <div style={{display:"flex",gap:12,flexWrap:"wrap"}}>
            <StatCard label="Score" value={prof.score} color={T.accent}/>
            <StatCard label="Solved" value={prof.solved} color={T.green}/>
            <StatCard label="Streak" value={`${prof.streak}d`} color={T.amber}/>
            <StatCard label="Submissions" value={prof.submissions_count} color={T.cyan}/>
          </div>
        </div>}

        {/* ── Edit Profile ── */}
        <div style={{padding:"20px 24px",borderRadius:10,background:T.surface,border:`1px solid ${T.border}`}}>
          <div style={{fontSize:10,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:14}}>Edit Profile</div>
          <div style={{display:"flex",flexDirection:"column",gap:12}}>
            <Input label="Full Name" value={name} onChange={setName} placeholder="Your name" T={T} required/>
            <Input label="Email" value={email} onChange={setEmail} placeholder="you@example.com" T={T} required/>
            <Input label="Role" value={prof.role} T={T} readOnly/>
            <Input label="Batch / Section" value={prof.batch||"—"} T={T} readOnly/>
          </div>
          {err&&<div style={{marginTop:10,padding:"8px 12px",borderRadius:6,background:T.redBg,border:`1px solid ${T.red}33`,fontSize:12,color:T.red,fontFamily:F.body}}>{err}</div>}
          {msg&&<div style={{marginTop:10,padding:"8px 12px",borderRadius:6,background:T.greenBg,border:`1px solid ${T.green}33`,fontSize:12,color:T.green,fontFamily:F.body}}>{msg}</div>}
          <div style={{marginTop:14}}><Btn v="primary" sz="md" T={T} onClick={saveProfile} disabled={saving}>{saving?"Saving…":"Save Changes"}</Btn></div>
        </div>

        {/* ── Change Password ── */}
        <div style={{padding:"20px 24px",borderRadius:10,background:T.surface,border:`1px solid ${T.border}`}}>
          <div style={{fontSize:10,fontWeight:700,color:T.txt4,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono,marginBottom:14}}>Change Password</div>
          <div style={{display:"flex",flexDirection:"column",gap:12}}>
            <div style={{position:"relative"}}>
              <Input label="Current Password" value={curPw} onChange={setCurPw} type={showCurPw?"text":"password"} placeholder="Enter current password" T={T} required/>
              {eyeIcon(showCurPw,()=>setShowCurPw(s=>!s))}
            </div>
            <div style={{position:"relative"}}>
              <Input label="New Password" value={newPw} onChange={setNewPw} type={showNewPw?"text":"password"} placeholder="Enter new password" T={T} required/>
              {eyeIcon(showNewPw,()=>setShowNewPw(s=>!s))}
            </div>
            <Input label="Confirm New Password" value={confirmPw} onChange={setConfirmPw} type="password" placeholder="Re-enter new password" T={T} required/>
          </div>
          {pwErr&&<div style={{marginTop:10,padding:"8px 12px",borderRadius:6,background:T.redBg,border:`1px solid ${T.red}33`,fontSize:12,color:T.red,fontFamily:F.body}}>{pwErr}</div>}
          {pwMsg&&<div style={{marginTop:10,padding:"8px 12px",borderRadius:6,background:T.greenBg,border:`1px solid ${T.green}33`,fontSize:12,color:T.green,fontFamily:F.body}}>{pwMsg}</div>}
          <div style={{marginTop:14}}><Btn v="amber" sz="md" T={T} onClick={changePw} disabled={savingPw}>{savingPw?"Changing…":"Change Password"}</Btn></div>
        </div>

      </div>
    </div>
  </div>;
}
