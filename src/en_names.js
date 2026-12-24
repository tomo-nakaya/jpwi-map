// Romanised place names for the English page (put into en/index.html by src/build_en.py; data from src/build_romaji.py)
const PE='Hokkaido Aomori Iwate Miyagi Akita Yamagata Fukushima Ibaraki Tochigi Gunma Saitama Chiba Tokyo Kanagawa Niigata Toyama Ishikawa Fukui Yamanashi Nagano Gifu Shizuoka Aichi Mie Shiga Kyoto Osaka Hyogo Nara Wakayama Tottori Shimane Okayama Hiroshima Yamaguchi Tokushima Kagawa Ehime Kochi Fukuoka Saga Nagasaki Kumamoto Oita Miyazaki Kagoshima Okinawa'.split(' ');
const jp=t=>/[\u3040-\u30ff\u3400-\u9fff々]/.test(t),ja=s=>`<p class="sub" lang="ja">${esc(s)}</p>`;
// Spelling differences that should not matter: case, accents, hyphens, long vowels, m/n before b, p, m
const key=s=>s.normalize('NFKD').toLowerCase().replace(/[^a-z0-9]/g,'').replace(/ou|oo|oh(?![aiueoy])/g,'o').replace(/uu/g,'u').replace(/m(?=[bpm])/g,'n');
const STOP=/^(city|ward|town|village|prefecture|pref|japan|shi|ku|cho|machi|mura|son|gun|to|fu|ken|\d[\d-]*|\d+-?chome)$/;
let CE={},CK=[],TE,tep;
{const lookJa=look,sh={};
look=async pc=>{const k=pc.slice(0,3),[d,e]=await Promise.all([lookJa(pc),sh[k]??=getJSON('e'+k,`data/en/lookup/${k}.json`).catch(()=>null)]);return d&&{...d,e:e?.[pc]}};}
const muni=c=>`${CE[c[0]]??c[2]}, ${PE[PF.indexOf(c[1])]}`;
// Words of a municipality and its prefecture, each with and without its ending (Sendai-shi, Sendai)
const parts=(m,p)=>[...m.split(', '),p].map(w=>[...new Set([key(w),key(w.replace(/-(shi|ku|cho|machi|mura|son)$/,''))])]);
const hits=(P,k)=>{let r=9;P.forEach((f,i)=>{if(f.includes(k))r=Math.min(r,i?1:0);else if(f[0].startsWith(k))r=Math.min(r,i?3:2);else if(k.length>3&&f[0].includes(k))r=Math.min(r,4)});return r};
const words=t=>(/,/.test(t)?t.split(','):t.trim().split(/\s+/)).map(w=>/,/.test(t)?w.trim().split(/\s+/).filter((x,i)=>!STOP.test(x.toLowerCase())).join(' '):w).filter(w=>w&&!STOP.test(w.toLowerCase())).map(key).filter(Boolean);
function suggestEn(t){
  const w=words(t),all=w.join('');if(!w.length)return{a:[],one:null};
  const c=[];for(const[x,P]of CK){let r=w.map(k=>hits(P,k)),s=r.includes(9)?hits(P,all):r.includes(0)?Math.max(...r)>1?2:0:Math.max(...r);if(s<9)c.push([s,x])}c.sort((a,b)=>a[0]-b[0]);
  // A town name may be the first or the last words typed; the others must fit its municipality or prefecture
  const cut=[];for(let i=w.length;i>0;i--){cut.push([w.slice(0,i).join(''),w.slice(i)]);if(i<w.length)cut.push([w.slice(i).join(''),w.slice(0,i)])}
  const v=[];for(const g of TE||[]){const q=cut.filter(([,o])=>o.every(k=>hits(g.P,k)<9));if(!q.length)continue;
    for(const x of g.t){let s=9;for(const[k]of q){const n=x[2];s=Math.min(s,n===k||x[3]===k?0:n.startsWith(k)?1:k.length>3&&n.includes(k)?2:9)}if(s<9)v.push([s,g,x])}}
  v.sort((a,b)=>a[0]-b[0]);
  const C=l=>l.map(([,x])=>[muni(x),()=>showCity(x)]),T=l=>l.map(([,g,x])=>[`${x[1]}, ${g.m}, ${PE[g.p-1]} (〒\u2060${fmt(x[0]).replace('-','\u2011')})`,()=>show(x[0],true,true,x[1])]);
  const a=[...C(c.filter(x=>x[0]<3)),...T(v.filter(x=>!x[0])),...C(c.filter(x=>x[0]>2)),...T(v.filter(x=>x[0]))],e=c.filter(x=>!x[0]),z=v.filter(x=>!x[0]);
  return{a,one:e.length===1?C(e)[0]:!c.length&&z.length===1?T(z)[0]:c.length===1&&!z.length?C(c)[0]:a.length===1?a[0]:null};
}
const townsEn=()=>tep??=getJSON('townsEn','data/en/towns.json').then(d=>{TE=(d||[]).map(([p,m,s])=>({p,m,P:parts(m,PE[p-1]),t:s.split('|').map(x=>{const n=x.slice(7);return[x.slice(0,7),n,key(n),key(n.replace(/(cho|machi)$/,''))]})}))}).catch(e=>{tep=null;throw e});
Object.assign(X,{
  init:async()=>{CE=await getJSON('citiesEn','data/en/cities.json')||{};CK=CT.map(c=>[c,parts(CE[c[0]]??'',PE[PF.indexOf(c[1])])])},
  full:muni,head:c=>`<h2>${esc(muni(c))}</h2>`+ja(full(c)),
  where:d=>(d.e?esc(d.e.replaceAll('; ',' / '))+', '+PE[d.a[0]-1]+'</p>':'</p>')+ja(PF[d.a[0]-1]+d.a[1]+(d.a[2]==='以下に掲載がない場合'?'':' '+(d.a[2]??'').replaceAll(';','、'))).replace(/<\/p>$/,''),
  known:(d,t)=>d.a?.[2]?.split(';').includes(t)||d.e?.split(', ')[0].split('; ').includes(t),
  load:t=>jp(t)?towns():townsEn(),ready:t=>jp(t)?!!TW:!!TE,suggest:t=>jp(t)?suggest(t):suggestEn(t)});
