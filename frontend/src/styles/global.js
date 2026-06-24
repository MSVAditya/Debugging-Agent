/* ═══ GLOBAL CSS ════════════════════════════════════════════ */
export const css=T=>`
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@400;600;700;800&family=DM+Sans:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');
*{box-sizing:border-box;margin:0;padding:0;}
html,body,#root{width:100%;height:100%;}body{overflow:hidden;}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes fadeUp{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.5}}
.fadeUp{animation:fadeUp .35s ease both;}
::-webkit-scrollbar{width:4px;height:4px;}
::-webkit-scrollbar-track{background:${T.surface};}
::-webkit-scrollbar-thumb{background:${T.scrollbar};border-radius:2px;}
input,button,textarea,select{font-family:inherit;}
button{cursor:pointer;outline:none;}
textarea{resize:vertical;}
table{border-collapse:collapse;width:100%;}
`;
