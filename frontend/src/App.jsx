import{useState,useEffect}from"react";
import{D,L,F}from"./config/theme";
import{PAGE_LABELS}from"./config/constants";
import{api,refreshTokenIfNeeded}from"./api/client";
import{css}from"./styles/global";
import Sidebar from"./components/layout/Sidebar";
import Topbar from"./components/layout/Topbar";
import LoginPage from"./pages/auth/LoginPage";
import ForgotPage from"./pages/auth/ForgotPage";
import ResetPage from"./pages/auth/ResetPage";
import RegisterPage from"./pages/auth/RegisterPage";
import CustomDebugPage from"./pages/student/CustomDebugPage";
import ProblemsPage from"./pages/student/ProblemsPage";
import PredefinedDebugPage from"./pages/student/PredefinedDebugPage";
import StudentHistoryPage from"./pages/student/StudentHistoryPage";
import ProfilePage from"./pages/student/ProfilePage";
import InstructorDashboard from"./pages/instructor/InstructorDashboard";
import ManageStudentsPage from"./pages/instructor/ManageStudentsPage";
import ActiveStudentsPage from"./pages/instructor/ActiveStudentsPage";
import ProblemMgmtPage from"./pages/instructor/ProblemMgmtPage";
import AllSubmissionsPage from"./pages/instructor/AllSubmissionsPage"; // kept for direct URL access
import PerformancePage from"./pages/instructor/PerformancePage";
import SolvedStudentsPage from"./pages/instructor/SolvedStudentsPage";

export default function App(){
  const [dark,setDark]=useState(()=>{try{const v=localStorage.getItem("dm_theme");return v===null?true:v==="true";}catch{return true;}});
  const T=dark?D:L;
  const [screen,setScreen]=useState("login"); // login | register | forgot | reset | app
  const [role,setRole]=useState("student");
  const [user,setUser]=useState(null);
  const [page,setPage]=useState(()=>{try{return localStorage.getItem("dm_page")||"custom-debug";}catch{return "custom-debug";}});
  const [activeProblem,setActiveProblem]=useState(null);
  const [loading,setLoading]=useState(true);
  const [panelOpen,setPanelOpen]=useState(true);
  const [sidebarOpen,setSidebarOpen]=useState(()=>{try{const v=localStorage.getItem("dm_sidebar");return v===null?true:v==="true";}catch{return true;}});
  useEffect(()=>{try{localStorage.setItem("dm_theme",dark);}catch{}},[dark]);
  useEffect(()=>{try{localStorage.setItem("dm_sidebar",sidebarOpen);}catch{}},[sidebarOpen]);

  const login=(r,e,name)=>{
    setRole(r);
    setUser({name:name||e,email:e});
    const sPages=["custom-debug","problems","history"];
    const iPages=["dashboard","students","active-students","problems-mgmt","performance","solved-students"];
    const valid=r==="instructor"?iPages:sPages;
    const def=r==="instructor"?"dashboard":"custom-debug";
    const saved=localStorage.getItem("dm_page");
    const pg=saved&&valid.includes(saved)?saved:def;
    setPage(pg);try{localStorage.setItem("dm_page",pg);}catch{}
    setScreen("app");
  };

  // Restore session on page reload if token exists in localStorage
  useEffect(()=>{
    const t=localStorage.getItem("dm_tok");
    if(!t){setLoading(false);return;}
    api.get("/auth/me").then(r=>{
      if(r&&r.email&&!r._error){login(r.role,r.email,r.name);}
      else{localStorage.removeItem("dm_tok");}
    }).catch(()=>{localStorage.removeItem("dm_tok");}).finally(()=>setLoading(false));
  },[]);

  // Auto-refresh JWT token before it expires (check every 5 minutes)
  useEffect(()=>{
    if(screen!=="app")return;
    const id=setInterval(()=>{
      refreshTokenIfNeeded().then(ok=>{
        if(ok)console.log("[Auth] Token refreshed");
      });
    },5*60*1000);
    refreshTokenIfNeeded(); // also check immediately on login
    return()=>clearInterval(id);
  },[screen]);

  const changePage=p=>{const sV=["custom-debug","problems","history","profile"];const iV=["dashboard","students","active-students","problems-mgmt","performance","solved-students","profile"];if(!(role==="instructor"?iV:sV).includes(p))return;setPage(p);try{localStorage.setItem("dm_page",p);}catch{}if(p!=="problems")setActiveProblem(null);};

  const renderPage=()=>{
    if(page==="custom-debug")     return <CustomDebugPage T={T} panelOpen={panelOpen}/>;
    if(page==="problems")         return activeProblem
                                    ?<PredefinedDebugPage T={T} problem={activeProblem} onBack={()=>setActiveProblem(null)}/>
                                    :<ProblemsPage T={T} onDebug={p=>setActiveProblem(p)}/>;
    if(page==="history")          return <StudentHistoryPage T={T}/>;
    if(page==="dashboard")        return <InstructorDashboard T={T}/>;
    if(page==="students")         return <ManageStudentsPage T={T}/>;
    if(page==="active-students")  return <ActiveStudentsPage T={T}/>;
    if(page==="problems-mgmt")    return <ProblemMgmtPage T={T}/>;
    if(page==="submissions")      return <AllSubmissionsPage T={T}/>;
    if(page==="performance")      return <PerformancePage T={T}/>;
    if(page==="solved-students")  return <SolvedStudentsPage T={T}/>;
    if(page==="profile")          return <ProfilePage T={T}/>;
    return null;
  };

  const isCustomDebug=page==="custom-debug";
  const crumb=[PAGE_LABELS[page]||page,page==="problems"&&activeProblem?activeProblem.title:null].filter(Boolean);

  if(loading) return <div style={{width:"100vw",height:"100vh",display:"flex",alignItems:"center",justifyContent:"center",background:T.bg,color:T.accent,fontFamily:F.body,fontSize:18}}>Loading...</div>;

  return <>
    <style>{css(T)}</style>
    {screen==="login"  && <div style={{width:"100vw",height:"100vh",overflowY:"auto"}}><LoginPage  onLogin={login} dark={dark} setDark={setDark} T={T} goForgot={()=>setScreen("forgot")} goRegister={()=>setScreen("register")}/></div>}
    {screen==="register"&& <div style={{width:"100vw",height:"100vh",overflowY:"auto"}}><RegisterPage onRegisterSuccess={()=>setScreen("login")} dark={dark} setDark={setDark} T={T} goLogin={()=>setScreen("login")}/></div>}
    {screen==="forgot" && <div style={{width:"100vw",height:"100vh",overflowY:"auto"}}><ForgotPage T={T} goBack={()=>setScreen("login")} goReset={()=>setScreen("reset")}/></div>}
    {screen==="reset"  && <div style={{width:"100vw",height:"100vh",overflowY:"auto"}}><ResetPage  T={T} goBack={()=>setScreen("login")}/></div>}
    {screen==="app"    && <div style={{display:"flex",width:"100vw",height:"100vh",background:T.bg,overflow:"hidden"}}>
      <div style={{width:sidebarOpen?224:0,flexShrink:0,overflow:"hidden",transition:"width .2s ease"}}>
        <Sidebar role={role} page={page} setPage={changePage} user={user} T={T}
          onLogout={()=>{setScreen("login");setUser(null);try{localStorage.removeItem("dm_tok");localStorage.removeItem("dm_page");}catch{}}}
          onLogo={()=>changePage(role==="instructor"?"dashboard":"custom-debug")}/>
      </div>
      <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden",minWidth:0}}>
        <Topbar T={T} dark={dark} setDark={setDark} crumb={crumb}
          showPanelToggle={isCustomDebug} panelOpen={panelOpen} setPanelOpen={setPanelOpen}
          sidebarOpen={sidebarOpen} setSidebarOpen={setSidebarOpen}/>
        <div style={{flex:1,display:"flex",flexDirection:"column",overflow:"hidden"}}>{renderPage()}</div>
      </div>
    </div>}
  </>;
}
