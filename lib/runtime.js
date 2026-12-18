window.__timelines=window.__timelines||{};const tl=gsap.timeline({paused:true});
// Every element starts in its "from" state, so nothing shows finished before it animates.
const based=new Set();const ft=(s,f,t,a)=>{if(!based.has(s)){based.add(s);gsap.set(s,f)}tl.fromTo(s,f,{...t,immediateRender:false},a)};
const on=(s,a,b)=>{gsap.set(s,{autoAlpha:0});tl.set(s,{autoAlpha:1},a);if(b!==undefined)tl.set(s,{autoAlpha:0},b)};
function show(s,a,b){if(a<=0)gsap.set(s,{autoAlpha:1});else{gsap.set(s,{autoAlpha:0});tl.set(s,{autoAlpha:1},a);ft(s,{y:22},{y:0,duration:.25,ease:"power3.out"},a)}tl.set(s,{autoAlpha:0},b)}
function draw(s,a,d,gap){gsap.utils.toArray(s).forEach((e,i)=>{gsap.set(e,{opacity:0});tl.set(e,{opacity:1},a+i*gap);ft(e,{strokeDashoffset:1},{strokeDashoffset:0,duration:d,ease:"power2.inOut"},a+i*gap)})}
function travel(q,a,d){const w=document.querySelector(q+" .way"),L=w.getTotalLength(),o=document.querySelector(q+" .dot");const m={_p:0,get p(){return this._p},set p(v){this._p=v;const z=w.getPointAtLength(L*v);o.setAttribute("cx",z.x);o.setAttribute("cy",z.y)}};ft(m,{p:0},{p:1,duration:d,ease:"power2.inOut"},a)}
ft("#bar",{scaleX:0},{scaleX:1,duration:END,ease:"none"},0);
for(const [a,d,z] of PUSH)ft("#push",{scale:1},{scale:z,duration:d,ease:"none"},a);
on("#end",END);ft("#end img",{scale:.86},{scale:1,duration:.6,ease:"power3.out"},END);ft("#end h1",{y:30,autoAlpha:0},{y:0,autoAlpha:1,duration:.4,ease:"power3.out"},END+.2);ft("#end p",{autoAlpha:0},{autoAlpha:1,duration:.35},END+.45);ft("#end a",{scale:.8,autoAlpha:0,xPercent:-50,x:0},{scale:1,autoAlpha:1,xPercent:-50,x:0,duration:.4,ease:"back.out(1.7)"},END+.7);
// The logo's bars, driven by the recorded voice. Drawn from the timeline's time, so every render is identical.
const cv=document.querySelector("#wave"),g=cv.getContext("2d");function bars(t){g.clearRect(0,0,1080,330);const f=t*30;for(let i=0;i<36;i++){const d=Math.abs(i-17.5),k=f-d*.55,a=ENV[Math.max(0,Math.floor(k))]||0,b=ENV[Math.max(0,Math.floor(k)+1)]||0,v=(a+(b-a)*(k-Math.floor(k)))*(1-d/24),h=14+v*270;g.fillStyle=(i===17||i===18)?COL[0]:COL[1];g.beginPath();g.roundRect(i*30+8,165-h/2,15,h,5);g.fill()}}
const ck={_t:0,get t(){return this._t},set t(v){this._t=v;bars(v)}};ft(ck,{t:0},{t:TOTAL,duration:TOTAL,ease:"none"},0);bars(0);
