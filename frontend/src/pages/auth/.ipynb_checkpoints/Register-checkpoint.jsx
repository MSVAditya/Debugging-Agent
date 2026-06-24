import{useState}from"react";
import{F}from"../../config/theme";
import{registerUser}from"../../api/authApi";
import{Logo,LogoFull}from"../../components/Logo";
import Spin from"../../components/ui/Spin";

export default function RegisterPage({onRegisterSuccess,dark,setDark,T,goLogin}){
  const dk=T.id==="dark";
  const [name,setName]=useState("");
  const [email,setEmail]=useState("");
  const [password,setPassword]=useState("");
  const [batch,setBatch]=useState("");
  const [loading,setLoading]=useState(false);
  const [foc,setFoc]=useState(null);
  const [err,setErr]=useState("");
  const [showPw,setShowPw]=useState(false);

  const validateEmail=(email)=>{
    return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
  };

  const submit=async()=>{
    setLoading(true);
    setErr("");
    
    // Validation
    if(!name.trim()||!email.trim()||!password.trim()||!batch.trim()){
      setErr("All fields are required");
      setLoading(false);
      return;
    }
    
    if(!validateEmail(email)){
      setErr("Please enter a valid email address");
      setLoading(false);
      return;
    }
    
    if(password.length<6){
      setErr("Password must be at least 6 characters long");
      setLoading(false);
      return;
    }
    
    const res=await registerUser({name,email,password,batch});
    if(res?.message==="Registration successful"){
      setLoading(false);
      onRegisterSuccess();
      return;
    }
    setLoading(false);
    if(res===null)setErr("Registration failed. Backend may be offline.");
    else if(res?._error)setErr(res.detail||"Registration failed.");
    else setErr("Registration failed. Please try again.");
  };

  return <div style={{minHeight:"100vh",display:"flex",background:T.bg}}>
    {/* Brand panel */}
    <div style={{width:"44%",background:T.surface,borderRight:`1px solid ${T.border}`,padding:"52px 48px",display:"flex",flexDirection:"column",justifyContent:"space-between",position:"relative",overflow:"hidden"}}>
      {dk&&<div style={{position:"absolute",inset:0,opacity:.04,backgroundImage:"linear-gradient(#89E900 1px,transparent 1px),linear-gradient(90deg,#89E900 1px,transparent 1px)",backgroundSize:"28px 28px",pointerEvents:"none"}}/>}
      <div style={{position:"relative"}}>
        <div style={{display:"flex",alignItems:"center",justifyContent:"space-between",marginBottom:44}}>
          <LogoFull sz={34} T={T}/>
          <div onClick={()=>setDark(d=>!d)} style={{width:36,height:36,borderRadius:8,background:T.panel,border:`1px solid ${T.border}`,display:"flex",alignItems:"center",justifyContent:"center",cursor:"pointer",fontSize:14}}>{dk?"☀️":"🌙"}</div>
        </div>
        <div style={{display:"inline-flex",alignItems:"center",gap:6,background:T.accentLo,border:`1px solid ${T.accent}33`,borderRadius:100,padding:"4px 14px",marginBottom:20}}>
          <div style={{width:6,height:6,borderRadius:"50%",background:T.green}}/>
          <span style={{fontSize:11,color:T.accent,fontWeight:600}}>Enterprise Educational Platform</span>
        </div>
        <h2 style={{fontFamily:F.disp,fontSize:dk?38:28,fontWeight:700,color:T.txt,lineHeight:1.15,marginBottom:18,letterSpacing:dk?".05em":".01em"}}>
          {dk?<>CREATE YOUR<br/>ACCOUNT<br/><span style={{color:T.accent}}>JOIN TODAY</span></>:<>Create your account<br/>and start debugging</>}
        </h2>
        <p style={{fontSize:13,color:T.txt2,lineHeight:1.8,marginBottom:28,fontFamily:F.body}}>Join thousands of students learning debugging through AI-powered guidance and hands-on practice.</p>
        {["Get personalized AI debugging help","Track your learning progress","Access real coding problems","Learn from detailed explanations","Join a community of learners"].map(t=><div key={t} style={{display:"flex",alignItems:"center",gap:10,marginBottom:10}}>
          <span style={{color:T.accent,fontSize:11,flexShrink:0,fontFamily:F.mono}}>▸</span>
          <span style={{fontSize:13,color:T.txt2,fontFamily:F.body}}>{t}</span>
        </div>)}
      </div>
      <div>
        <div style={{height:1,background:T.border,marginBottom:16}}/>
        <div style={{display:"flex",gap:28}}>
          {[["1000+","Students"],["50+","Problems"],["24/7","AI Help"]].map(([v,l])=><div key={l}><div style={{fontSize:20,fontWeight:800,color:T.accent,fontFamily:F.mono}}>{v}</div><div style={{fontSize:11,color:T.txt3,fontFamily:F.body}}>{l}</div></div>)}
        </div>
      </div>
    </div>
    {/* Form panel */}
    <div style={{flex:1,display:"flex",alignItems:"center",justifyContent:"center",padding:40}}>
      <div style={{width:"100%",maxWidth:390}}>
        <h1 style={{fontFamily:dk?F.disp:F.body,fontSize:dk?28:22,fontWeight:700,color:T.txt,marginBottom:6,letterSpacing:dk?".04em":"normal"}}>{dk?"CREATE ACCOUNT":"Create your account"}</h1>
        <p style={{fontSize:13,color:T.txt3,marginBottom:28,fontFamily:F.body}}>Fill in your details to get started.</p>
        
        <div style={{marginBottom:12}}>
          <div style={{fontSize:9,fontWeight:700,color:T.txt3,marginBottom:6,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono}}>Full Name *</div>
          <input value={name} onChange={e=>setName(e.target.value)} onFocus={()=>setFoc("n")} onBlur={()=>setFoc(null)} style={{width:"100%",padding:"10px 12px",borderRadius:7,background:T.panel,border:`1.5px solid ${foc==="n"?T.accent:T.border}`,color:T.txt,fontSize:13,fontFamily:F.body,outline:"none",transition:"all .12s",boxShadow:foc==="n"?`0 0 0 3px ${T.accentLo}`:"none"}}/>
        </div>
        
        <div style={{marginBottom:12}}>
          <div style={{fontSize:9,fontWeight:700,color:T.txt3,marginBottom:6,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono}}>Email *</div>
          <input type="email" value={email} onChange={e=>setEmail(e.target.value)} onFocus={()=>setFoc("e")} onBlur={()=>setFoc(null)} style={{width:"100%",padding:"10px 12px",borderRadius:7,background:T.panel,border:`1.5px solid ${foc==="e"?T.accent:T.border}`,color:T.txt,fontSize:13,fontFamily:F.body,outline:"none",transition:"all .12s",boxShadow:foc==="e"?`0 0 0 3px ${T.accentLo}`:"none"}}/>
        </div>
        
        <div style={{marginBottom:12}}>
          <div style={{fontSize:9,fontWeight:700,color:T.txt3,marginBottom:6,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono}}>Password *</div>
          <div style={{position:"relative"}}>
            <input type={showPw?"text":"password"} value={password} onChange={e=>setPassword(e.target.value)} onFocus={()=>setFoc("p")} onBlur={()=>setFoc(null)} style={{width:"100%",padding:"10px 38px 10px 12px",borderRadius:7,background:T.panel,border:`1.5px solid ${foc==="p"?T.accent:T.border}`,color:T.txt,fontSize:13,fontFamily:F.body,outline:"none",transition:"all .12s",boxShadow:foc==="p"?`0 0 0 3px ${T.accentLo}`:"none"}}/>
            <div onClick={()=>setShowPw(v=>!v)} style={{position:"absolute",right:10,top:"50%",transform:"translateY(-50%)",cursor:"pointer",color:T.txt2,display:"flex",alignItems:"center",justifyContent:"center",width:22,height:22}} title={showPw?"Hide password":"Show password"}>
              {showPw
                ? <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94"/><path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19"/><path d="M1 1l22 22"/><path d="M14.12 14.12a3 3 0 1 1-4.24-4.24"/></svg>
                : <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>}
            </div>
          </div>
        </div>
        
        <div style={{marginBottom:20}}>
          <div style={{fontSize:9,fontWeight:700,color:T.txt3,marginBottom:6,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono}}>Batch *</div>
          <input value={batch} onChange={e=>setBatch(e.target.value)} onFocus={()=>setFoc("b")} onBlur={()=>setFoc(null)} placeholder="e.g., CSE-A" style={{width:"100%",padding:"10px 12px",borderRadius:7,background:T.panel,border:`1.5px solid ${foc==="b"?T.accent:T.border}`,color:T.txt,fontSize:13,fontFamily:F.body,outline:"none",transition:"all .12s",boxShadow:foc==="b"?`0 0 0 3px ${T.accentLo}`:"none"}}/>
        </div>
        
        <button onClick={submit} disabled={loading} style={{width:"100%",padding:"11px",fontFamily:F.body,fontSize:14,fontWeight:700,border:"none",borderRadius:7,cursor:loading?"not-allowed":"pointer",transition:"all .12s",display:"flex",alignItems:"center",justifyContent:"center",gap:8,background:loading?T.accentDk:T.accent,color:dk?"#111":"#fff"}}>
          {loading?<><Spin T={T} size={14}/>Creating account…</>:"Create Account →"}
        </button>
        
        {err&&<div style={{marginTop:10,padding:"8px 10px",borderRadius:6,background:T.redBg,border:`1px solid ${T.red}33`,fontSize:12,color:T.red,fontFamily:F.body}}>{err}</div>}
        
        <div style={{marginTop:22,textAlign:"center"}}>
          <span style={{fontSize:13,color:T.txt3,fontFamily:F.body}}>Already have an account? </span>
          <span onClick={goLogin} style={{fontSize:13,color:T.accent,cursor:"pointer",fontFamily:F.body,fontWeight:600}}>Sign in</span>
        </div>
      </div>
    </div>
  </div>;
}
