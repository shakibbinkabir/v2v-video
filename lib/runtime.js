window.__timelines=window.__timelines||{};const tl=gsap.timeline({paused:true});
// Every element starts in its "from" state, so nothing shows finished before it animates.
const based=new Set();const ft=(s,f,t,a)=>{if(!based.has(s)){based.add(s);gsap.set(s,f)}tl.fromTo(s,f,{...t,immediateRender:false},a)};
const on=(s,a,b)=>{gsap.set(s,{autoAlpha:0});tl.set(s,{autoAlpha:1},a);if(b!==undefined)tl.set(s,{autoAlpha:0},b)};
// Paper moves like stop-motion: small jumps, eight a second, never a smooth slide.
gsap.set("#note",{rotation:-3});
function show(s,a,b,i){gsap.set(s,{autoAlpha:a<=0?1:0});if(a>0){tl.set(s,{autoAlpha:1},a);const r=[-3,-2,-3.6][i%3];tl.set("#note",{rotation:r-1.4,y:-9},a);tl.set("#note",{rotation:r+.7,y:4},a+.12);tl.set("#note",{rotation:r,y:0},a+.24)}tl.set(s,{autoAlpha:0},b)}
function draw(s,a,d,gap){gsap.utils.toArray(s).forEach((e,i)=>{gsap.set(e,{opacity:0});tl.set(e,{opacity:1},a+i*gap);ft(e,{strokeDashoffset:1},{strokeDashoffset:0,duration:d,ease:"power2.inOut"},a+i*gap)})}
function wiggle(s,a,b){let i=0;for(let t=a;t<b;t+=.375)tl.set(s,{rotation:[-4,-2.6,-3.4][i++%3]},t)}
on("#end",END);ft("#end .v2v",{scale:.9},{scale:1,duration:.4,ease:"steps(4)"},END);on("#end .cr",END+.3);on("#end .by",END+.6);on("#end .partner",END+.6);on("#end b",END+1);
