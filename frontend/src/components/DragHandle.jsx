import { useCallback } from "react";

export function DragHandle({T,onDrag}){
  const handleMouseDown=useCallback(e=>{
    e.preventDefault();
    const startX=e.clientX;
    const onMove=ev=>{onDrag(ev.clientX-startX);};
    const onUp=()=>{document.removeEventListener("mousemove",onMove);document.removeEventListener("mouseup",onUp);document.body.style.cursor="";document.body.style.userSelect="";};
    document.body.style.cursor="col-resize";document.body.style.userSelect="none";
    document.addEventListener("mousemove",onMove);document.addEventListener("mouseup",onUp);
  },[onDrag]);
  return <div onMouseDown={handleMouseDown} style={{width:6,flexShrink:0,cursor:"col-resize",background:"transparent",display:"flex",alignItems:"center",justifyContent:"center",transition:"background .15s"}}
    onMouseEnter={e=>e.currentTarget.style.background=T.border}
    onMouseLeave={e=>e.currentTarget.style.background="transparent"}>
    <div style={{width:2,height:32,borderRadius:1,background:T.txt4,opacity:.5}}/>
  </div>;
}
export default DragHandle;
