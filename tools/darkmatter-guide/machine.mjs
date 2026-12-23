// Geometry and CSS motion for the revision comparator in reviews/darkmatter.html.
import { k, G } from "./kit.mjs";
import { REVS, FROM, at } from "./model.mjs";
export const W=600,H=640;
const X=i=>-52+26*i, RISE=58;
const BASE={x:-96,y:-64,w:196,d:134,r:8};
export const P=k.fitProjection([...k.boxCorners(BASE,-79,-62),[56,-14,137],[56,14,137],[57,-46,110],[-52,46,110],[-52,-14,138]],W,H,{pad:16,azimuth:37});
const pt=p=>k.iso(p,P), S=k.solidSvg, L=k.lineSvg, D=k.dotsSvg;
const {sinA,cosA,sinE,cosE}=k.cameraOf(P);
const area=q=>q.reduce((s,[a,b],i)=>{const[c,d]=q[(i+1)%q.length];return s+a*d-b*c},0);
// Prism of any polygon along x (poly in y,z) or y (poly in x,z); near face is the +axis face.
function prism(axis,poly,a0,a1,{tone='mid',front,cls='',inner=''}={}){
  const w=(u,z,a)=>axis==='x'?[a,u,z]:[u,a,z];
  const ccw=area(poly)>0; const sides=[],tops=[],edges=[];
  poly.forEach(([u,z],i)=>{const[u2,z2]=poly[(i+1)%poly.length];let n=[z2-z,u-u2];if(!ccw)n=[-n[0],-n[1]];
    const view=n[0]*(axis==='x'?sinA:cosA)*cosE+n[1]*sinE; if(view<=1e-6)return;
    const q=k.pathOf([w(u,z,a0),w(u2,z2,a0),w(u2,z2,a1),w(u,z,a1)].map(pt),true);
    (n[1]>Math.abs(n[0])?tops:sides).push(q);edges.push(q)});
  const face=k.pathOf(poly.map(([u,z])=>pt(w(u,z,a1))),true);
  const sideShade=axis==='x'?3:0, faceShade=axis==='x'?0:3;
  return `<g class="iso-solid ${cls}"><path class="iso-fill" d="${edges.join('')+face}"/>`+
   (sides.length?`<path class="iso-shade" data-shade="${sideShade}" d="${sides.join('')}"/>`:'')+(tops.length?`<path class="iso-top" d="${tops.join('')}"/>`:'')+
   `<path class="iso-shade ${front||''}" data-shade="${faceShade}" d="${face}"/>${inner}<path class="iso-line iso-edge" data-tone="${tone}" d="${edges.join('')+face}"/></g>`;
}
const rect=(u0,u1,z0,z1)=>[[u0,z0],[u1,z0],[u1,z1],[u0,z1]];
const round=(u0,u1,z0,z1,r,n=4)=>k.ringOf({x:u0,y:z0,w:u1-u0,d:z1-z0,r},n);
const box=(x0,x1,y0,y1,z0,z1,o={},r=.8,b=.4)=>S(k.slabOf({x:x0,y:y0,w:x1-x0,d:y1-y0,r},z0,z1-z0,P,3,b),{tone:'mid',...o});
const poly3=(pts,close=true)=>k.pathOf(pts.map(pt),close);
const fx=(x,q)=>poly3(q.map(([y,z])=>[x,y,z])), fy=(y,q)=>poly3(q.map(([x,z])=>[x,y,z]));
const screw=(x,y,z)=>L(k.ring(x,y,1.7,z,P,14),{tone:'lo'})+D([pt([x,y,z])],{size:.6});
const F=(o,a)=>G.frameAlong(o,a);

function base(){const o=[`<path class="iso-halo" d="${k.haloOf(BASE,-79,12,P)}"/>`];
  for(const[x,y]of[...k.corners(BASE,16)].sort((a,b)=>k.depthOf([...a,0],P)-k.depthOf([...b,0],P))){o.push(S(k.cylinder(x,y,8,-79,1.6,P,28),{tone:'lo'}),S(k.cylinder(x,y,6,-77.4,3.4,P,28),{tone:'mid'}))}
  o.push(S(k.slabOf(BASE,-74,12,P,8,1.4),{tone:'mid'}),L(k.planOutline(k.insetPlan(BASE,4.5),-62,P),{tone:'lo'}));
  for(const[x,y]of k.corners(BASE,10))o.push(screw(x,y,-62));
  const st={x:-80,y:57,w:150,d:6.5,r:1};o.push(S(k.slabOf(st,-62,.7,P,3),{tone:'lo',crease:'none'}));
  const t=k.topTicks(-76,66,2.6,5,57.4,-61.3,[1.8,3.6],P);o.push(L(t.minor,{tone:'lo'}),L(t.major,{tone:'mid'}));
  const lp={x:80.5,y:-40,w:12,d:46,r:1.4};o.push(S(k.slabOf(lp,-62,.8,P,4),{tone:'mid'}),L(k.planOutline(k.insetPlan(lp,1.6),-61.2,P),{tone:'faint'}));
  for(const[a,l]of[[83.8,32],[86.5,25],[89.2,29]])o.push(L(k.lineOnTop([a,0],[a,-l],-61.2,P),{tone:'lo',free:true}));
  o.push(D([pt([86.5,3.4,-61.2]),pt([86.5,-37.4,-61.2])],{size:.55}));
  o.push(S(k.slabOf({x:-77,y:-50,w:154,d:100,r:2.5},-62,4,P,4,.8),{tone:'mid'}));
  for(const x of[-58,-20,20,58])o.push(D([pt([x,48,-58])],{size:.5}));
  return o.join('')}

const seg=(i)=>{const a=i===0?-72:X(i-1)+2.4,b=i===5?72:X(i)-2.4;return [a,b]};
function segment(i){const[a,b]=seg(i);let s=box(a,b,-36,36,-58,0,{tone:'mid',crease:'lo'},.3,0);
  // felt wipers beside each slot, and screws on the deck
  if(i<5)s+=L(k.lineOnTop([b-1.6,-36],[b-1.6,36],0,P),{tone:'faint'});
  if(i>0)s+=L(k.lineOnTop([a+1.6,-36],[a+1.6,36],0,P),{tone:'faint'});
  s+=[-31,31].map(y=>screw((a+b)/2,y,0)).join('');
  if(i===5){ // front of the cabinet: louvred door, lock, name plate
    s+=prism('x',round(-31,31,-53,-7,2.5),72,73.6,{});
    s+=L(fx(73.6,round(-28.6,28.6,-50.6,-9.4,1.6)),{tone:'faint'});
    for(let j=0;j<6;j++)s+=L(fx(73.6,round(-24,4,-46+j*4.2,-44+j*4.2,.95)),{tone:'lo'});
    s+=prism('x',round(-24,24,-19.5,-12,1),73.6,74.3,{tone:'mid'})+`<g class="plate-name">${k.faceTextSvg(k.sideMatrix([74.3,0],-17.2,P,'right'),'REV COMPARATOR',{size:4,anchor:'middle'})}</g>`+D([pt([74.3,21.8,-15.7]),pt([74.3,-21.8,-15.7])],{size:.5});
    const f=F([73.6,16,-35],[1,0,0]);s+=S(G.disc(0,1.4,4.6,f,P),{tone:'mid'})+S(G.disc(1.4,4.4,3.1,f,P),{tone:'mid'})+L(k.segment([78,16,-37],[78,16,-33],P),{tone:'hi',free:true});
    for(const z of[-44,-16])s+=prism('x',round(-34.6,-31.4,z-4,z+4,.6),72,74,{tone:'mid'})+D([pt([74,-33,z-2]),pt([74,-33,z+2])],{size:.45});
  } return s}

function side(){ // near wall of the cabinet, two record drawers, index scale and guide rail
  let s=box(-72,72,36,45,-58,0,{tone:'mid',crease:'lo'},.6,.5);
  for(const[a,b]of[[-66,-2],[2,66]]){
    s+=prism('y',round(a,b,-53,-31,1.2),45,46.6,{})+prism('y',round(a,b,-28,-6,1.2),45,46.6,{});
    for(const z of[-42,-17]){const c=(a+b)/2;
      s+=L(fy(46.6,round(a+2.4,b-2.4,z-8.4,z+8.4,.8)),{tone:'faint'});
      s+=prism('y',round(c-11,c+11,z,z+6,.7),46.6,47.3,{tone:'mid'})+L(fy(47.3,rect(c-9,c+9,z+1.2,z+4.8)),{tone:'lo'})+D([pt([c-10,47.3,z+3]),pt([c+10,47.3,z+3])],{size:.45});
      s+=[c-7,c+5].map(x=>box(x,x+2,46.6,49.4,z-5.6,z-3.6,{tone:'mid'},.3,0)).join('')+box(c-9,c+9,49.4,51.4,z-6,z-3.2,{tone:'mid'},.9,.3);
      s+=D([pt([a+4.5,46.6,z-6.2]),pt([b-4.5,46.6,z-6.2])],{size:.45});}}
  s+=box(-70,70,38.5,42.5,0,2,{tone:'mid'},.5,.3);
  const marks=[];for(let x=-65;x<=65;x+=2.6)marks.push(poly3([[x,45,0],[x,43.4,0]],false));
  s+=L(marks.join(''),{tone:'lo'})+L([0,1,2,3,4].map(i=>poly3([[X(i),45,0],[X(i),42.6,0]],false)).join(''),{tone:'hi'});
  for(const x of[-71,67])s+=box(x,x+4,37.5,43.5,0,5.5,{tone:'mid'},.7,.3)+D([pt([x+2,40.5,5.5])],{size:.5});
  return s}
function far(){let s=box(-72,72,-45,-36,-58,0,{tone:'mid',crease:'lo'},.6,.5)+box(-70,70,-42.5,-38.5,0,2,{tone:'mid'},.5,.3);
  for(const x of[-71,67])s+=box(x,x+4,-43.5,-37.5,0,5.5,{tone:'mid'},.7,.3)+D([pt([x+2,-40.5,5.5])],{size:.5});return s}

const NOTCH=[0,0,0,7,3];
export const ORDER=Object.keys(FROM).sort();
const C=5, cy=j=>30-C*j-C/2, cz=i=>-51+C*i+C/2;
function plate(i){const x=X(i),f=x+1.6,n=NOTCH[i],T=18;
  const ring=[[-35,-58],[35,-58],[35,T-1.5],[33.5,T],...(n?[[25.6,T],[25.6,T-n],[18.4,T-n],[18.4,T]]:[]),[-33.5,T],[-35,T-1.5]];
  const m=at(i);let s=prism('x',ring,x-1.6,f,{tone:'mid',front:'plate-face'});
  s+=`<path class="recess" d="${fx(f,rect(-30,30,-51,9))}"/>`;
  let g='';for(let j=1;j<12;j++){g+=poly3([[f,30-C*j,-51],[f,30-C*j,9]],false)+poly3([[f,-30,-51+C*j],[f,30,-51+C*j]],false)}
  s+=L(g,{tone:'faint'})+L(fx(f,rect(-30,30,-51,9)),{tone:'lo'});
  s+=L(ORDER.map((a,j)=>m.mods.includes(a)?fx(f,rect(cy(j)-1,cy(j)+1,cz(j)-1,cz(j)+1)):'').join(''),{tone:'mid'});
  const rec=new Set(m.recip.map(e=>e.join()));
  const pins=m.edges.map(e=>({e,r:ORDER.indexOf(e[0]),c:ORDER.indexOf(e[1])})).sort((a,b)=>b.c-a.c||a.r-b.r);
  for(const{e,r,c}of pins)s+=prism('x',rect(cy(c)-1.7,cy(c)+1.7,cz(r)-1.7,cz(r)+1.7),f,f+1.5,{tone:rec.has(e.join())?'lit':'mid',cls:rec.has(e.join())?'pin cyc':'pin'});
  s+=k.faceTextSvg(k.sideMatrix([f,-1],11.2,P,'right'),REVS[i],{size:5,tone:'hi',anchor:'middle'});
  s+=D([pt([f,-32.5,14.6]),pt([f,32.5,14.6]),pt([f,-32.5,-54.6]),pt([f,32.5,-54.6])],{size:.6});
  if(n)s+=L(fx(f,rect(17,27,T-n-1.2,T)).replace('Z',''),{tone:'hi',free:true}).replace(/<path/,'<path class="hide"').slice(0,0);
  return `<g class="pl p${i+1}">${s}</g>`}

const post=y=>S(k.cylinder(0,y,4,9,3.2,P,28),{tone:'mid'})+S(k.cylinder(0,y,2.5,12.2,89.8,P,24),{tone:'mid',crease:'none',inner:L([24,26,84,86].map(z=>k.sideArc(0,y,2.5,z,P,14)).join(''),{tone:'faint'})})+S(k.cylinder(0,y,3.6,98,4,P,24),{tone:'mid'});
const shoe=y=>box(-10,10,y-4.5,y+4.5,2,9,{tone:'mid'},1.4,.5)+[-7.4,7.4].map(x=>D([pt([x,y-2.4,9]),pt([x,y+2.4,9])],{size:.5})).join('');
function gantryNear(){let s='';
  s+='@BLADE@@UP@@BLIND@';
  s+=prism('x',round(-33,33,84,91.6,2.6,5),1.9,8.2,{tone:'mid'})+L(fx(8.2,rect(-27,27,85.4,86.6)),{tone:'lo'})+D([-29.5,29.5].map(y=>pt([8.2,y,88])),{size:.6});
  const kn=F([5,33,87.8],[0,1,0]);s+=S(G.disc(0,1.4,2,kn,P),{tone:'mid'})+S(G.disc(1.4,4.6,3.3,kn,P),{tone:'mid'})+L(G.ribsOf(kn,1.4,4.6,3.3,20,P),{tone:'lo'});
  s+='</g>'+shoe(40.5);
  { const f=F([0,45,5.6],[0,1,0]);s+=S(G.disc(0,1.6,1.4,f,P),{tone:'mid'})+S(G.disc(1.6,5,2.8,f,P),{tone:'mid'})+L(G.ribsOf(f,1.6,5,2.8,16,P),{tone:'lo'});}
  s+=post(40.5)+'@UP@';
  s+=box(-5,5,-47,47,92,100,{tone:'mid',crease:'lo'},1.4,.6);
  s+=L(fx(5,round(-30,-12,94.6,97.4,1.2)),{tone:'lo'})+L(fx(5,round(12,30,94.6,97.4,1.2)),{tone:'lo'})+D([-43,-36,36,43].map(y=>pt([5,y,96])),{size:.6})+[-42,42].map(y=>screw(0,y,100)).join('');
  s+=box(-3.6,3.6,16.5,27.5,100,104.5,{tone:'mid'},.8,.4)+D([pt([2.3,18,104.5]),pt([2.3,26,104.5])],{size:.45});
  s+='@STEM@';
  s+=box(-3,5,-7,7,100,119,{tone:'mid'},.8,.4);
  const f=F([5,0,113],[1,0,0]);
  s+=S(G.disc(0,4.2,14,f,P,{bevel:.7}),{tone:'hi',crease:'lo'})+L(G.circleOf(f,4.2,12.6,P,64),{tone:'lo'});
  const q=(a,r)=>pt([9.2,-Math.sin(a)*r,113+Math.cos(a)*r]);let mi='',ma='',hi='';
  for(let v=0;v<=8;v+=.5){const a=(-120+30*v)*Math.PI/180;const p=k.pathOf([q(a,11.9),q(a,11.9-(v%1?1.5:[0,3,7].includes(v)?3:2.2))]);if([0,3,7].includes(v))hi+=p;else if(v%1)mi+=p;else ma+=p}
  s+=L(G.circleOf(f,4.2,11.9,P,64),{tone:'faint'})+L(mi,{tone:'lo'})+L(ma,{tone:'mid'})+L(hi,{tone:'hi'});
  s+=S(G.disc(-0,3,2.2,F([7,-13.6,113],[0,-1,0]),P),{tone:'mid'});
  const o=pt([9.3,0,113]),u=pt([9.3,-1,113]),v=pt([9.3,0,112]);const M=[u[0]-o[0],u[1]-o[1],v[0]-o[0],v[1]-o[1],o[0],o[1]].map(n=>+n.toFixed(4));
  s+=`<g transform="matrix(${M.join(' ')})"><g class="needle"><path class="iso-line" data-tone="lit" data-free="" d="M0 3.4L0 -10.4"/></g></g>`+S(G.disc(4.2,5.2,1.5,f,P),{tone:'mid'})+'</g>';
  const blade=`<g class="lift"><g class="seat">${prism('x',[[19,76],[25,76],[25,110],[19,110]],-1.3,1.3,{tone:'lit',cls:'blade',inner:L([79,81,83,85,87,89].map(z=>poly3([[1.3,19,z],[1.3,25,z]],false)).join(''),{tone:'lo'})})}</g></g>`;
  const stem=`<g class="lift"><g class="seat">${prism('x',rect(20,24,104,111.6),-1.2,1.2,{tone:'lit',cls:'blade'})}${box(-2.2,2.2,12,26,111.6,114.4,{tone:'mid'},.8,.3)}</g></g>`;
  // blind: unit-height pleats, scaled in the plate's plane
  const bo=pt([3.6,31,84]),bu=pt([3.6,30,84]),bv=pt([3.6,31,83]);const B=[bu[0]-bo[0],bu[1]-bo[1],bv[0]-bo[0],bv[1]-bo[1],bo[0],bo[1]].map(n=>+n.toFixed(4));
  let pl='';for(let z=4;z<71;z+=4)pl+=`M0 ${z}L62 ${z}`;
  const blind=`<g transform="matrix(${B.join(' ')})"><g class="roll"><path class="blind-cloth" d="M0 0L62 0L62 71L0 71Z"/>${L(pl,{tone:'mid'})}<path class="iso-line" data-tone="hi" d="M0 0L62 0L62 71L0 71Z"/></g></g><g class="drop">${prism('x',round(-30.5,30.5,80.4,83.4,1.2),2.6,5.4,{tone:'mid'})}${prism('x',round(-5,5,81,82.8,.6),5.4,7,{tone:'mid'})}</g>`;
  return s.replaceAll('@UP@',`<g transform="translate(0 ${(-k.screenRise(10,P)).toFixed(2)})">`).replace('@BLADE@',blade).replace('@BLIND@',blind).replace('@STEM@',stem)}
const farG=()=>shoe(-40.5)+post(-40.5);

let body=base()+far()+`<g class="gan">${farG()}</g>`;
for(let i=0;i<5;i++)body+=segment(i)+plate(i);
body+=segment(5)+side()+`<g class="gan">${gantryNear()}</g>`;
export const solids=(body.match(/class="iso-solid/g)||[]).length;
// The library sanitizer keeps class but drops data-*, so tones become classes.
const cl=s=>s.replace(/<(path|g|text|circle)\b([^>]*)>/g,(m,t,a)=>{let c=[];
  a=a.replace(/ class="([^"]*)"/,(_,v)=>(c.push(v.trim()),'')).replace(/ data-tone="(\w+)"/,(_,v)=>(c.push('t-'+v),'')).replace(/ data-shade="(\d)"/,(_,v)=>(c.push('s'+v),'')).replace(/ data-seamless(="")?/,()=>(c.push('smooth'),'')).replace(/ data-lit(="")?/,'').replace(/ (font-size|text-anchor)="[^"]*"/g,'');
  return `<${t}${c.length?` class="${c.join(' ')}"`:''}${a}>`});
export const svg=cl(body).replace(/ class="(pin|blade|iso-solid)? +/g,(m)=>m).replace(/iso-solid "/g,'iso-solid"');
const mv=v=>{const o=pt([0,0,0]),p=pt(v);return `translate(${(p[0]-o[0]).toFixed(2)}px,${(p[1]-o[1]).toFixed(2)}px)`};
const depth=[0,0,0,7,3], dflt=4;
const pose=(sel,i)=>`${sel}{--gan:${mv([X(i),0,0])};--seat:${mv([0,0,-depth[i]])};--turn:${-120+30*depth[i]}deg;--lift:lift${i};--r1:none;--r2:none;--r3:none;--r4:none;--r5:none;--d1:.2s;--d2:.2s;--d3:.2s;--d4:.2s;--d5:.2s;--r${i+1}:${mv([0,0,RISE])};--d${i+1}:.85s}`;
export const css=`
${pose('.bench',dflt)}
${[0,1,2,3,4].map(i=>pose(`.bench:has(.r${i+1}[open])`,i)).join('\n')}
.pl{transition:transform .4s cubic-bezier(.32,.72,0,1)}
${[1,2,3,4,5].map(i=>`.p${i}{transform:var(--r${i});transition-delay:var(--d${i})}`).join('')}
.gan{transform:var(--gan);transition:transform .5s cubic-bezier(.45,.05,.2,1) .35s}
.seat{transform:var(--seat);transition:transform .25s ease .5s}
.lift{animation:var(--lift) 1.65s ease both}
${[0,1,2,3,4].map(i=>`@keyframes lift${i}{0%,100%{transform:none}14%,78%{transform:${mv([0,0,9])}}}`).join('')}
.needle{transform:rotate(var(--turn));transition:transform .45s cubic-bezier(.3,1.5,.6,1) 1.25s}
.roll{transform:scaleY(.01);opacity:0;transition:transform .7s cubic-bezier(.32,.72,0,1),opacity .1s linear .5s}
.drop{transition:transform .7s cubic-bezier(.32,.72,0,1)}
.bench:has(.scan[open]) .roll{transform:scaleY(1);opacity:1;transition-delay:0s}
.bench:has(.scan[open]) .drop{transform:${mv([0,0,-66.2])}}
`;
export const poses={X};
if(process.argv[1].endsWith('machine.mjs'))console.log('solids',solids,'bytes',svg.length);
