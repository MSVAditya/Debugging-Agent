import{useState}from"react";
import{F}from"../../config/theme";
import{api}from"../../api/client";
import{Logo,LogoFull}from"../../components/Logo";
import Spin from"../../components/ui/Spin";

export default function LoginPage({onLogin,dark,setDark,T,goForgot,goRegister}){
  const dk=T.id==="dark";
  const [email,setEmail]=useState("");
  const [pw,setPw]=useState("");
  const [loading,setLoading]=useState(false);
  const [foc,setFoc]=useState(null);
  const [err,setErr]=useState("");
  const [showPw,setShowPw]=useState(false);
  const submit=async()=>{
    setLoading(true);
    setErr("");
    const res=await api.post("/auth/login",{email,password:pw});
    if(res?.access_token){try{localStorage.setItem("dm_tok",res.access_token);}catch{}onLogin(res.role,email,res.name||"User");setLoading(false);return;}
    setLoading(false);
    if(res===null)setErr("Login failed. Backend may be offline.");
    else if(res?._error)setErr(res.detail||"Invalid email or password.");
    else setErr("Login failed. Check credentials.");
  };
  return <div style={{minHeight:"100vh",display:"flex",background:T.bg}}>
    {/* Brand panel */}
    <div style={{width:"44%",background:T.surface,borderRight:`1px solid ${T.border}`,padding:"52px 48px",display:"flex",flexDirection:"column",justifyContent:"space-between",position:"relative",overflow:"hidden"}}>
      {<div style={{position:"absolute",inset:0,opacity:.04,backgroundImage:`linear-gradient(${T.accent} 1px,transparent 1px),linear-gradient(90deg,${T.accent} 1px,transparent 1px)`,backgroundSize:"28px 28px",pointerEvents:"none"}}/>}
      <div style={{position:"relative"}}>
        <div style={{display:"flex",alignItems:"center",justifyContent:"space-between",marginBottom:44}}>
          <LogoFull sz={34} T={T}/>
          <div onClick={()=>setDark(d=>!d)} style={{width:36,height:36,borderRadius:8,background:T.panel,border:`1px solid ${T.border}`,display:"flex",alignItems:"center",justifyContent:"center",cursor:"pointer",fontSize:14}}>{dk?"☀️":"🌙"}</div>
        </div>
        <div style={{display:"inline-flex",alignItems:"center",gap:6,background:T.accentLo,border:`1px solid ${T.accent}33`,borderRadius:100,padding:"4px 14px",marginBottom:20}}>
          <div style={{width:6,height:6,borderRadius:"50%",background:T.green}}/>
          <span style={{fontSize:11,color:T.accent,fontWeight:600}}>Enterprise Educational Platform</span>
        </div>
        <h2 style={{fontFamily:F.disp,fontSize:34,fontWeight:700,color:T.txt,lineHeight:1.15,marginBottom:18,letterSpacing:".04em",textTransform:"uppercase"}}>
          AI-POWERED<br/>DEBUGGING<br/><span style={{color:T.accent}}>EDUCATION</span>
        </h2>
        <p style={{fontSize:13,color:T.txt2,lineHeight:1.8,marginBottom:28,fontFamily:F.body}}>The agent analyses code, generates a verified fix, and explains the concept — students learn, not just copy.</p>
        {["Python · Java · C · C++ · JavaScript","Custom code + predefined problem debugger","Test case runner with AI fix verification","Instructor: full problem & student management","Real-time performance tracking & analytics"].map(t=><div key={t} style={{display:"flex",alignItems:"center",gap:10,marginBottom:10}}>
          <span style={{color:T.accent,fontSize:11,flexShrink:0,fontFamily:F.mono}}>▸</span>
          <span style={{fontSize:13,color:T.txt2,fontFamily:F.body}}>{t}</span>
        </div>)}
      </div>
      <div>
        <div style={{height:1,background:T.border,marginBottom:16}}/>
        <div style={{display:"flex",gap:28}}>
          {[["5","Languages"],["40+","Bug examples"],["3-step","AI pipeline"]].map(([v,l])=><div key={l}><div style={{fontSize:20,fontWeight:800,color:T.accent,fontFamily:F.mono}}>{v}</div><div style={{fontSize:11,color:T.txt3,fontFamily:F.body}}>{l}</div></div>)}
        </div>
      </div>
    </div>
    {/* Form panel */}
    <div style={{flex:1,display:"flex",alignItems:"center",justifyContent:"center",padding:40}}>
      <div style={{width:"100%",maxWidth:390}}>
        <h1 style={{fontFamily:F.disp,fontSize:26,fontWeight:700,color:T.txt,marginBottom:6,letterSpacing:".04em",textTransform:"uppercase"}}>SIGN IN</h1>
        <p style={{fontSize:13,color:T.txt3,marginBottom:28,fontFamily:F.body}}>Enter your institutional credentials to continue.</p>
        <div style={{marginBottom:12}}>
          <div style={{fontSize:9,fontWeight:700,color:T.txt3,marginBottom:6,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono}}>Email *</div>
          <input value={email} onChange={e=>setEmail(e.target.value)} onFocus={()=>setFoc("e")} onBlur={()=>setFoc(null)} style={{width:"100%",padding:"10px 12px",borderRadius:7,background:T.panel,border:`1.5px solid ${foc==="e"?T.accent:T.border}`,color:T.txt,fontSize:13,fontFamily:F.body,outline:"none",transition:"all .12s",boxShadow:foc==="e"?`0 0 0 3px ${T.accentLo}`:"none"}}/>
        </div>
        <div style={{marginBottom:8}}>
          <div style={{fontSize:9,fontWeight:700,color:T.txt3,marginBottom:6,letterSpacing:".1em",textTransform:"uppercase",fontFamily:F.mono}}>Password *</div>
          <div style={{position:"relative"}}>
            <input type={showPw?"text":"password"} value={pw} onChange={e=>setPw(e.target.value)} onFocus={()=>setFoc("p")} onBlur={()=>setFoc(null)} style={{width:"100%",padding:"10px 38px 10px 12px",borderRadius:7,background:T.panel,border:`1.5px solid ${foc==="p"?T.accent:T.border}`,color:T.txt,fontSize:13,fontFamily:F.body,outline:"none",transition:"all .12s",boxShadow:foc==="p"?`0 0 0 3px ${T.accentLo}`:"none"}}/>
            <div onClick={()=>setShowPw(v=>!v)} style={{position:"absolute",right:10,top:"50%",transform:"translateY(-50%)",cursor:"pointer",color:T.txt2,display:"flex",alignItems:"center",justifyContent:"center",width:22,height:22}} title={showPw?"Hide password":"Show password"}>
              {showPw
                ? <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94"/><path d="M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19"/><path d="M1 1l22 22"/><path d="M14.12 14.12a3 3 0 1 1-4.24-4.24"/></svg>
                : <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>}
            </div>
          </div>
        </div>
        <div style={{textAlign:"right",marginBottom:20}}><span onClick={goForgot} style={{fontSize:12,color:T.accent,cursor:"pointer",fontFamily:F.body}}>Forgot password?</span></div>
        <button onClick={submit} disabled={loading} style={{width:"100%",padding:"11px",fontFamily:F.body,fontSize:14,fontWeight:700,border:"none",borderRadius:7,cursor:loading?"not-allowed":"pointer",transition:"all .12s",display:"flex",alignItems:"center",justifyContent:"center",gap:8,background:loading?T.accentDk:T.accent,color:dk?"#111":"#fff"}}>
          {loading?<><Spin T={T} size={14}/>Signing in…</>:"Sign in →"}
        </button>
        {err&&<div style={{marginTop:10,padding:"8px 10px",borderRadius:6,background:T.redBg,border:`1px solid ${T.red}33`,fontSize:12,color:T.red,fontFamily:F.body}}>{err}</div>}
        <div style={{marginTop:22,textAlign:"center"}}>
          <span style={{fontSize:13,color:T.txt3,fontFamily:F.body}}>Don't have an account? </span>
          <span onClick={goRegister} style={{fontSize:13,color:T.accent,cursor:"pointer",fontFamily:F.body,fontWeight:600}}>Register</span>
        </div>
      </div>
    </div>
  </div>;
}
