(async()=>{const R=[];window.REPORT=R;
for(const e of document.querySelectorAll('span.m')){try{katex.render(e.textContent,e,{displayMode:e.dataset.d==='1',throwOnError:true,strict:'ignore'})}catch(x){R.push('matematik: '+x.message)}}
await Promise.all([300,400,500,600].map(w=>document.fonts.load(w+' 12px "IBM Plex Sans"','ğüşıöç')));await document.fonts.ready;
const nf=v=>typeof v==='number'?v.toLocaleString(D.lang==='tr'?'tr-TR':D.lang==='fr'?'fr-FR':'en-US'):v;
for(let i=0;i<D.charts.length;i++){const c=D.charts[i],el=document.getElementById('ch'+i),w=el.clientWidth,h=el.clientHeight;
 try{
  if(c.kind==='carbon'){const Ch=Charts[c.chart];if(!Ch){R.push('Carbon grafik adı yok: '+c.chart);continue}
   const key=(c.options&&c.options.data&&c.options.data.groupMapsTo)||'group';const gs=[...new Set(c.data.map(d=>d[key]))],sc={};gs.forEach((g,k)=>sc[g]=D.pal[k%D.pal.length]);
   if(gs.length>D.pal.length)R.push('grafikte '+gs.length+' grup var; en çok '+D.pal.length);
   new Ch(el,{data:c.data,options:Object.assign({color:{scale:sc},legend:{enabled:gs.length>1,clickable:false}},c.options,{animations:false,toolbar:{enabled:false},theme:'white',width:w+'px',height:h+'px',resizable:false,locale:{number:nf}})});
  }else{const cfg={background:null,font:'IBM Plex Sans',axis:{labelFontSize:12.5,labelPadding:6,titleFontSize:12,titleFontWeight:600,labelColor:'#525252',titleColor:'#161616',gridColor:'#e0e0e0',domainColor:'#8d8d8d',tickColor:'#8d8d8d'},legend:{labelFontSize:12.5,titleFontSize:12,labelColor:'#161616'},text:{font:'IBM Plex Sans',fontSize:12.5},header:{labelFont:'IBM Plex Sans',titleFont:'IBM Plex Sans'},range:{category:D.pal,ordinal:[D.th.a20,D.th.a40,D.th.a60,D.th.a80],ramp:[D.th.a10,D.th.a30,D.th.a60,D.th.a90],heatmap:[D.th.a10,D.th.a30,D.th.a60,D.th.a90]},mark:{color:D.th.a60},view:{stroke:null}};
   const sp=Object.assign({width:w,height:h,autosize:{type:'fit',contains:'padding'}},c.spec);sp.config=Object.assign(cfg,c.spec.config||{});
   const loc=D.comma?{decimal:',',thousands:D.lang==='tr'?'.':'\u202f',grouping:[3],currency:['','']}:null;if(loc)vega.formatLocale?vega.formatLocale(loc):0;
   const v=new vega.View(vega.parse(vegaLite.compile(sp).spec),{renderer:'svg',container:el});await v.runAsync();}
 }catch(x){R.push('grafik '+(i+1)+': '+x.message)}}
await new Promise(r=>setTimeout(r,D.charts.length?900:80));
D.charts.forEach((c,i)=>{const s=document.querySelector('#ch'+i+' svg');if(!s||!s.querySelector('path,rect,circle'))R.push('grafik '+(i+1)+' boş çizildi')});
// taşma denetimi
for(const s of document.querySelectorAll('svg.fig')){const b=s.getBoundingClientRect();for(const t of s.querySelectorAll('text')){const q=t.getBoundingClientRect();if(q.left<b.left-1.5||q.right>b.right+1.5||q.top<b.top-1.5||q.bottom>b.bottom+1.5)R.push('figür yazısı taşıyor: "'+t.textContent+'"')}
 const T=[...s.querySelectorAll('text')].map(t=>[t,t.getBoundingClientRect()]);for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length;j++){const a=T[i][1],c=T[j][1];const ox=Math.min(a.right,c.right)-Math.max(a.left,c.left),oy=Math.min(a.bottom,c.bottom)-Math.max(a.top,c.top);if(ox>1.5&&oy>4.5)R.push('figür yazıları çakışıyor: "'+T[i][0].textContent+'" / "'+T[j][0].textContent+'"')}}
for(const m of document.querySelectorAll('.main,.item>div,.sol>div,.step>div,.two>div,.cover-top,.cover-bottom>*,td'))if(m.scrollWidth>m.clientWidth+2&&getComputedStyle(m).display!=='inline')R.push('taşan içerik: "'+m.textContent.trim().slice(0,60)+'"');
const cb=document.querySelector('.cover-bottom');if(cb.scrollHeight>cb.clientHeight+2)R.push('kapak alt bölümü taşıyor: hedefleri kısalt');
const hw=document.querySelector('.hero.wide'),h1=document.querySelector('h1');if(hw&&hw.getBoundingClientRect().bottom>h1.getBoundingClientRect().top)R.push('kapak figürü başlıkla çakışıyor: figürü alçalt');
window.READY=true})().catch(e=>{window.REPORT.push('render: '+e.message);window.READY=true});
