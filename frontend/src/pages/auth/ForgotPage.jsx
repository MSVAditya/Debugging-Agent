import{useState}from"react";
import{F}from"../../config/theme";
import{api}from"../../api/client";
import{Logo}from"../../components/Logo";
import Input from"../../components/ui/Input";
import Btn from"../../components/ui/Btn";
import Spin from"../../components/ui/Spin";

export default function ForgotPage({T,goBack,goReset}){
  const dk=T.id==="dark";
  const [email,setEmail]=useState("");const [sent,setSent]=useState(false);const [loading,setLoading]=useState(false);const [err,setErr]=useState("");
  const submit=async()=>{if(!email)return;setLoading(true);setErr("");const res=await api.post("/auth/forgot-password",{email});setLoading(false);if(res&&res.message){setSent(true);}else{setErr("Failed to send reset link. Backend may be offline.");}};
  return <div style={{minHeight:"100vh",display:"flex",alignItems:"center",justifyContent:"center",background:T.bg,padding:20}}>
    <div style={{width:"100%",maxWidth:440,background:T.surface,border:`1px solid ${T.border}`,borderRadius:16,padding:40,boxShadow:`0 16px 48px ${T.shadow}`}}>
      <div style={{display:"flex",justifyContent:"center",marginBottom:24}}><Logo sz={44} T={T}/></div>
      {!sent?<>
        <h2 style={{fontFamily:dk?F.disp:F.body,fontSize:dk?24:20,fontWeight:700,color:T.txt,marginBottom:8,textAlign:"center"}}>{dk?"FORGOT PASSWORD":"Forgot Password"}</h2>
        <p style={{fontSize:13,color:T.txt3,textAlign:"center",marginBottom:28,lineHeight:1.6,fontFamily:F.body}}>Enter your institutional email — we'll send a reset link.</p>
        <Input label="Email Address" value={email} onChange={setEmail} placeholder="you@institution.edu" T={T} required sx={{marginBottom:14}}/>
        {err&&<div style={{padding:"8px 12px",borderRadius:6,background:T.redBg,border:`1px solid ${T.red}30`,fontSize:12,color:T.red,marginBottom:14,fontFamily:F.body}}>{err}</div>}
        <Btn v="primary" sz="lg" T={T} onClick={submit} full disabled={loading}>{loading?<><Spin T={T} size={14}/>Sending…</>:"Send Reset Link"}</Btn>
        <div style={{textAlign:"center",marginTop:16}}><span onClick={goBack} style={{fontSize:12,color:T.accent,cursor:"pointer",fontFamily:F.body}}>← Back to sign in</span></div>
      </>:<div style={{textAlign:"center"}}>
        <div style={{fontSize:48,marginBottom:16}}>📧</div>
        <h2 style={{fontFamily:dk?F.disp:F.body,fontSize:dk?22:18,fontWeight:700,color:T.txt,marginBottom:10}}>{dk?"CHECK YOUR EMAIL":"Check Your Email"}</h2>
        <p style={{fontSize:13,color:T.txt3,lineHeight:1.7,marginBottom:24,fontFamily:F.body}}>Reset link sent to <strong style={{color:T.txt}}>{email}</strong>. Expires in 30 min.</p>
        <Btn v="primary" T={T} onClick={goReset} full>Enter Reset Code</Btn>
        <div style={{marginTop:14}}><span onClick={goBack} style={{fontSize:12,color:T.accent,cursor:"pointer",fontFamily:F.body}}>← Back to sign in</span></div>
      </div>}
    </div>
  </div>;
}
