export function SearchBar({value,onChange,placeholder="Search…",T}){
  return <div style={{position:"relative"}}>
    <span style={{position:"absolute",left:9,top:"50%",transform:"translateY(-50%)",fontSize:13,color:T.txt3,pointerEvents:"none"}}>⌕</span>
    <input value={value} onChange={e=>onChange(e.target.value)} placeholder={placeholder}
      style={{padding:"6px 12px 6px 28px",borderRadius:6,background:T.panel,border:`1px solid ${T.border}`,color:T.txt,fontSize:12,outline:"none",width:190}}/>
  </div>;
}
export default SearchBar;
