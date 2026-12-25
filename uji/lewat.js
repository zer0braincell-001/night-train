()=>{ const o=[]; K.r.render=()=>{}; const B=()=>document.getElementById('brake').onclick?document.getElementById('brake').onclick():document.getElementById('brake').click(); const awal={...S};
 const satu=(rem,laju,lepas,paks)=>{ window.PAKSA=[paks,paks,paks]; S.mode='intro'; S.late=false; document.getElementById('go').click(); 
  Object.assign(S,{mode:'run',late:false,ev:[],trAt:1e9,tr:null,stand:null,fly:null,naik:3,pax:3,dist:S.len-320,v:laju,F:1,P:laju>5?12:3,t:40}); if(S.brake)B(); const c=G.coin; let i=0,ps=[],lewat=0;
  const m=()=>{ui();const t=document.getElementById('msg').textContent.trim(); if(t&&ps[ps.length-1]!==t)ps.push(t)};
  for(;i<30*200&&S.mode==='run';i++){ S.F=Math.max(S.F,.6); const left=S.len-S.dist; if(left<rem&&!S.brake) B(); if(S.late&&lepas&&i%20===0) B(); lewat=S.dist-S.len; step(1/30); m(); }
  S.pr&&(S.pr.mon=[],S.pr.kl=[]); for(let j=0;j<330&&S.mode==='peron';j++){step(1/30);m()}
  o.push(JSON.stringify({rem,laju,lepas,paks,dt:(i/30)|0,lewat:lewat|0,dapat:G.coin-c,mode:S.mode,ps:ps.slice(-5)})); };
  satu(175,11.5,0,0); satu(120,11.5,0,1); satu(60,11.5,0,2); satu(-999,11.5,0,0); satu(-999,11.5,1,1); satu(-999,3,1,2); return o.join('\n') }
