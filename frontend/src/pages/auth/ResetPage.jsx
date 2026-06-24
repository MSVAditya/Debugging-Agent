import{useState}from"react";
import{F}from"../../config/theme";
import{api}from"../../api/client";
import{Logo}from"../../components/Logo";
import Input from"../../components/ui/Input";
import Btn from"../../components/ui/Btn";
import Spin from"../../components/ui/Spin";

export default function ResetPage({T,goBack}){
  const dk=T.id==="dark";
  const [code,setCode]=useState("");const [pw,setPw]=useState("");const [pw2,setPw2]=useState("");
  const [done,setDone]=useState(false);const [loading,setLoading]=useState(false);const [err,setErr]=useState("");
  const submit=async()=>{if(pw!==pw2){setErr("Passwords don't match");return;}if(pw.length<6){setErr("Min 6 characters");return;}setLoading(true);setErr("");const res=await api.post("/auth/reset-password",{code,password:pw});setLoading(false);if(res&&!res._error&&res.message){setDone(true);}else{setErr(res?._error?res.detail:"Invalid or expired reset code.");}};
  return <div style={{minHeight:"100vh",display:"flex",alignItems:"center",justifyContent:"center",background:T.bg,padding:20}}>
    <div style={{width:"100%",maxWidth:440,background:T.surface,border:`1px solid ${T.border}`,borderRadius:16,padding:40,boxShadow:`0 16px 48px ${T.shadow}`}}>
      <div style={{display:"flex",justifyContent:"center",marginBottom:24}}><Logo sz={44} T={T}/></div>
      {!done?<>
        <h2 style={{fontFamily:dk?F.disp:F.body,fontSize:dk?24:20,fontWeight:700,color:T.txt,marginBottom:8,textAlign:"center"}}>{dk?"RESET PASSWORD":"Reset Password"}</h2>
        <p style={{fontSize:13,color:T.txt3,textAlign:"center",marginBottom:24,fontFamily:F.body}}>Enter the code from your email and choose a new password.</p>
        <Input label="Reset Code" value={code} onChange={setCode} placeholder="6-digit code" mono T={T} sx={{marginBottom:12}} required/>
        <Input label="New Password" value={pw} onChange={setPw} type="password" T={T} sx={{marginBottom:12}} required/>
        <Input label="Confirm Password" value={pw2} onChange={setPw2} type="password" T={T} sx={{marginBottom:20}} required/>
        {err&&<div style={{padding:"8px 12px",borderRadius:6,background:T.redBg,border:`1px solid ${T.red}30`,fontSize:12,color:T.red,marginBottom:14,fontFamily:F.body}}>{err}</div>}
        <Btn v="primary" sz="lg" T={T} onClick={submit} full disabled={loading}>{loading?<><Spin T={T} size={14}/>Updating…</>:"Reset Password"}</Btn>
        <div style={{textAlign:"center",marginTop:16}}><span onClick={goBack} style={{fontSize:12,color:T.accent,cursor:"pointer",fontFamily:F.body}}>← Back to sign in</span></div>
      </>:<div style={{textAlign:"center"}}>
        <div style={{fontSize:48,marginBottom:16}}>✅</div>
        <h2 style={{fontFamily:dk?F.disp:F.body,fontSize:dk?22:18,fontWeight:700,color:T.green,marginBottom:10}}>Password Updated!</h2>
        <p style={{fontSize:13,color:T.txt3,marginBottom:24,fontFamily:F.body}}>Your password has been reset successfully.</p>
        <Btn v="primary" T={T} onClick={goBack} full>Back to Sign In</Btn>
      </div>}
    </div>
  </div>;
}
