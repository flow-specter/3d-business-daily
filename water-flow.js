/* Pointer-driven water surface. No dependencies, tracking, or network requests. */
(() => {
  'use strict';
  class WaterSurface {
    constructor(w, h) {
      this.w=w; this.h=h; this.now=new Float32Array(w*h);
      this.prev=new Float32Array(w*h); this.next=new Float32Array(w*h);
    }
    drop(x,y,power=1,radius=3) {
      const r=Math.ceil(radius);
      for(let j=Math.max(1,Math.floor(y)-r);j<Math.min(this.h-1,y+r);j++) {
        for(let i=Math.max(1,Math.floor(x)-r);i<Math.min(this.w-1,x+r);i++) {
          const d=((i-x)**2+(j-y)**2)/(radius*radius);
          if(d<1) this.now[j*this.w+i]+=Math.cos(d*Math.PI/2)*power;
        }
      }
    }
    step() {
      const {w,h,now:a,prev:b,next:c}=this;
      c.fill(0);
      for(let y=1;y<h-1;y++) for(let x=1;x<w-1;x++) {
        const i=y*w+x;
        c[i]=(2*a[i]-b[i]+.21*(a[i-1]+a[i+1]+a[i-w]+a[i+w]-4*a[i]))*.978;
      }
      this.prev=a; this.now=c; this.next=b;
    }
  }
  if(typeof module!=='undefined'&&module.exports) module.exports={WaterSurface};
  if(typeof window==='undefined'||typeof document==='undefined') return;
  if(!window.matchMedia('(hover: hover) and (pointer: fine)').matches) return;
  const reduced=window.matchMedia('(prefers-reduced-motion: reduce)');
  if(reduced.matches) return;

  const canvas=document.createElement('canvas');
  canvas.id='water-flow'; canvas.setAttribute('aria-hidden','true');
  canvas.style.cssText='position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:30;opacity:.62;contain:strict;';
  const ctx=canvas.getContext('2d',{alpha:true});
  if(!ctx) return;
  const fieldCanvas=document.createElement('canvas'),fieldCtx=fieldCanvas.getContext('2d');
  if(!fieldCtx) return;
  const style=document.createElement('style');
  style.textContent='#water-flow-toggle{position:fixed;left:14px;bottom:14px;z-index:31;border:1px solid #d9d2c6;border-radius:18px;padding:7px 12px;min-height:36px;background:#f4f0e8ed;color:#42483f;font:11px/1.5 system-ui;cursor:pointer}#water-flow-toggle:hover{border-color:#9d4b21}#water-flow-toggle:focus-visible{outline:2px solid #9d4b21;outline-offset:3px}@media print,(prefers-reduced-motion:reduce){#water-flow,#water-flow-toggle{display:none!important}}';
  document.head.append(style); document.body.append(canvas);
  const toggle=document.createElement('button'); toggle.id='water-flow-toggle';toggle.type='button';
  toggle.setAttribute('aria-label','切换鼠标水流效果');document.body.append(toggle);
  let enabled=true;
  try {enabled=localStorage.getItem('3d-water-flow')!=='off';} catch {}
  let surface,pixels,width=0,height=0,dpr=1,raf=0,lastFrame=0,activeUntil=0;
  let lastPointer=null,particles=[],ripples=[];
  const palette=[[195,115,59],[127,139,119],[241,179,118]];
  function resize() {
    width=window.innerWidth; height=window.innerHeight;
    dpr=Math.min(window.devicePixelRatio||1,1.5);
    canvas.width=Math.round(width*dpr);canvas.height=Math.round(height*dpr);
    ctx.setTransform(dpr,0,0,dpr,0,0);
    const gw=Math.max(36,Math.min(156,Math.round(width/12)));
    const gh=Math.max(24,Math.min(112,Math.round(height/12)));
    surface=new WaterSurface(gw,gh);fieldCanvas.width=gw;fieldCanvas.height=gh;
    pixels=fieldCtx.createImageData(gw,gh); particles=[];ripples=[];lastPointer=null;
  }
  function stop() {
    cancelAnimationFrame(raf);raf=0;activeUntil=0;particles=[];ripples=[];lastPointer=null;
    if(surface){surface.now.fill(0);surface.prev.fill(0);surface.next.fill(0);}
    ctx.clearRect(0,0,width,height);
  }
  function paintState(){toggle.textContent=enabled?'水流动效：开':'水流动效：关';toggle.setAttribute('aria-pressed',String(enabled));}
  function wake(now){activeUntil=now+2700;if(!raf){lastFrame=0;raf=requestAnimationFrame(frame);}}
  function pointer(event) {
    if(!enabled||document.hidden||reduced.matches||event.pointerType==='touch')return;
    const now=performance.now(),x=event.clientX,y=event.clientY;
    if(!lastPointer||now-lastPointer.t>180){lastPointer={x,y,t:now};return;}
    const dx=x-lastPointer.x,dy=y-lastPointer.y,dist=Math.hypot(dx,dy);
    if(dist<1)return;
    if(dist>180){lastPointer={x,y,t:now};return;}
    const speed=Math.min(2.5,dist/Math.max(8,now-lastPointer.t));
    const steps=Math.min(12,Math.max(1,Math.ceil(dist/8)));
    for(let s=1;s<=steps;s++) {
      const px=lastPointer.x+dx*s/steps,py=lastPointer.y+dy*s/steps;
      surface.drop(px/width*surface.w,py/height*surface.h,.18+speed*.24,2.3);
      for(let k=0;k<2;k++) {
        const side=k===0?-1:1,offset=3+Math.random()*10;
        const xx=px-dy/dist*offset*side,yy=py+dx/dist*offset*side;
        particles.push({x:xx,y:yy,vx:dx*.12,vy:dy*.12,age:0,life:.8+Math.random()*.6,phase:Math.random()*6.28,side,color:palette[(k+s)%3],points:[[xx,yy]]});
      }
    }
    if(ripples.length<10&&speed>.45&&Math.random()<.22)ripples.push({x,y,age:0,r:3+speed*4});
    if(particles.length>200)particles.splice(0,particles.length-200);
    lastPointer={x,y,t:now};wake(now);
  }
  function frame(now) {
    raf=0;
    if(!enabled||document.hidden||reduced.matches){stop();return;}
    if(lastFrame&&now-lastFrame<24){raf=requestAnimationFrame(frame);return;}
    const dt=lastFrame?Math.min((now-lastFrame)/1000,.04):.024;lastFrame=now;
    ctx.clearRect(0,0,width,height);surface.step();
    const {w,h,now:a}=surface,bits=pixels.data;bits.fill(0);
    for(let y=1;y<h-1;y++)for(let x=1;x<w-1;x++){
      const i=y*w+x,j=i*4,slope=(a[i+1]-a[i-1])*.8+(a[i+w]-a[i-w])*.5;
      const strength=Math.min(36,Math.abs(slope)*110);
      const c=slope>0?palette[2]:palette[1];bits[j]=c[0];bits[j+1]=c[1];bits[j+2]=c[2];bits[j+3]=strength;
    }
    fieldCtx.putImageData(pixels,0,0);ctx.imageSmoothingEnabled=true;
    ctx.drawImage(fieldCanvas,0,0,width,height);
    for(const p of particles){
      p.age+=dt;
      const x=Math.max(1,Math.min(w-2,Math.round(p.x/width*w))),y=Math.max(1,Math.min(h-2,Math.round(p.y/height*h))),i=y*w+x;
      const curl=Math.sin(p.age*5+p.phase)*p.side;
      p.vx=(p.vx+(a[i+w]-a[i-w])*2+curl*.14)*.94;
      p.vy=(p.vy-(a[i+1]-a[i-1])*2-curl*.1)*.94;
      p.x+=p.vx*dt*45;p.y+=p.vy*dt*45;
      p.points.push([p.x,p.y]);if(p.points.length>15)p.points.shift();
      const alpha=Math.pow(Math.max(0,1-p.age/p.life),1.5)*.5;
      ctx.strokeStyle=`rgba(${p.color.join(',')},${alpha})`;ctx.lineWidth=.6+alpha;
      ctx.lineCap='round';ctx.lineJoin='round';ctx.beginPath();ctx.moveTo(...p.points[0]);
      for(let k=1;k<p.points.length-1;k++){const q=p.points[k],n=p.points[k+1];ctx.quadraticCurveTo(q[0],q[1],(q[0]+n[0])/2,(q[1]+n[1])/2);}
      ctx.stroke();
    }
    particles=particles.filter(p=>p.age<p.life);
    for(const r of ripples){r.age+=dt;const alpha=Math.max(0,1-r.age/.9)*.17;ctx.strokeStyle=`rgba(178,116,69,${alpha})`;ctx.lineWidth=.7;ctx.beginPath();ctx.ellipse(r.x,r.y,r.r+r.age*40,(r.r+r.age*40)*.55,-.3,0,Math.PI*2);ctx.stroke();}
    ripples=ripples.filter(r=>r.age<.9);
    if(now<activeUntil||particles.length||ripples.length)raf=requestAnimationFrame(frame);else stop();
  }
  toggle.addEventListener('click',()=>{enabled=!enabled;paintState();if(!enabled)stop();try{localStorage.setItem('3d-water-flow',enabled?'on':'off');}catch{}});
  window.addEventListener('pointermove',pointer,{passive:true});
  window.addEventListener('resize',()=>{stop();resize();},{passive:true});
  window.addEventListener('blur',stop);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
  reduced.addEventListener('change',()=>{if(reduced.matches){stop();canvas.hidden=true;toggle.hidden=true;}else{canvas.hidden=false;toggle.hidden=false;}});
  resize();paintState();
})();
