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
  function paintTrailMask(out,w,h,width,height,trail,now) {
    out.fill(0);
    for(const point of trail) {
      const age=(now-point.t)/800;
      if(age<0||age>=1)continue;
      const radius=point.radius+age*4;
      const cx=point.x/width*w,cy=point.y/height*h;
      const rx=radius/width*w,ry=radius/height*h;
      for(let y=Math.max(1,Math.floor(cy-ry));y<Math.min(h-1,cy+ry+1);y++) {
        for(let x=Math.max(1,Math.floor(cx-rx));x<Math.min(w-1,cx+rx+1);x++) {
          const d=((x-cx)/rx)**2+((y-cy)/ry)**2;
          if(d<1){const v=(1-d)**2*(1-age)**1.3,i=y*w+x;out[i]=Math.max(out[i],v);}
        }
      }
    }
  }
  if(typeof module!=='undefined'&&module.exports) module.exports={WaterSurface,paintTrailMask};
  if(typeof window==='undefined'||typeof document==='undefined') return;
  if(!window.matchMedia('(hover: hover) and (pointer: fine)').matches) return;
  const reduced=window.matchMedia('(prefers-reduced-motion: reduce)');
  if(reduced.matches) return;

  const canvas=document.createElement('canvas');
  canvas.id='water-flow'; canvas.setAttribute('aria-hidden','true');
  canvas.style.cssText='position:fixed;inset:0;width:100%;height:100%;pointer-events:none;z-index:30;opacity:.82;contain:strict;';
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
  let surface,pixels,mask,width=0,height=0,dpr=1,raf=0,lastFrame=0,activeUntil=0;
  let lastPointer=null,trail=[];
  function resize() {
    width=window.innerWidth; height=window.innerHeight;
    dpr=Math.min(window.devicePixelRatio||1,1.5);
    canvas.width=Math.round(width*dpr);canvas.height=Math.round(height*dpr);
    ctx.setTransform(dpr,0,0,dpr,0,0);
    const gw=Math.max(48,Math.min(260,Math.round(width/6)));
    const gh=Math.max(32,Math.min(180,Math.round(height/6)));
    surface=new WaterSurface(gw,gh);fieldCanvas.width=gw;fieldCanvas.height=gh;
    pixels=fieldCtx.createImageData(gw,gh);mask=new Float32Array(gw*gh);trail=[];lastPointer=null;
  }
  function stop() {
    cancelAnimationFrame(raf);raf=0;activeUntil=0;trail=[];lastPointer=null;
    if(surface){surface.now.fill(0);surface.prev.fill(0);surface.next.fill(0);}
    ctx.clearRect(0,0,width,height);
  }
  function paintState(){toggle.textContent=enabled?'水流动效：开':'水流动效：关';toggle.setAttribute('aria-pressed',String(enabled));}
  function wake(now){activeUntil=now+950;if(!raf){lastFrame=0;raf=requestAnimationFrame(frame);}}
  function pointer(event) {
    if(!enabled||document.hidden||reduced.matches||event.pointerType==='touch')return;
    const now=performance.now(),x=event.clientX,y=event.clientY;
    if(!lastPointer||now-lastPointer.t>180){lastPointer={x,y,t:now};return;}
    const dx=x-lastPointer.x,dy=y-lastPointer.y,dist=Math.hypot(dx,dy);
    if(dist<1)return;
    if(dist>180){lastPointer={x,y,t:now};return;}
    const speed=Math.min(2.5,dist/Math.max(8,now-lastPointer.t));
    const steps=Math.min(32,Math.max(1,Math.ceil(dist/3.5)));
    for(let s=1;s<=steps;s++) {
      const px=lastPointer.x+dx*s/steps,py=lastPointer.y+dy*s/steps;
      surface.drop(px/width*surface.w,py/height*surface.h,.12+speed*.14,1.6);
      trail.push({x:px,y:py,t:now,radius:10+Math.min(speed,2)*2.5});
    }
    if(trail.length>180)trail.splice(0,trail.length-180);
    lastPointer={x,y,t:now};wake(now);
  }
  function frame(now) {
    raf=0;
    if(!enabled||document.hidden||reduced.matches){stop();return;}
    if(lastFrame&&now-lastFrame<24){raf=requestAnimationFrame(frame);return;}
    lastFrame=now;
    ctx.clearRect(0,0,width,height);surface.step();
    const {w,h,now:a}=surface,bits=pixels.data;bits.fill(0);
    trail=trail.filter(point=>now-point.t<800);
    paintTrailMask(mask,w,h,width,height,trail,now);
    for(let y=1;y<h-1;y++)for(let x=1;x<w-1;x++){
      const i=y*w+x,j=i*4,body=mask[i];
      if(body<.005)continue;
      const nx=(mask[i+1]-mask[i-1])*2.4+(a[i+1]-a[i-1])*.55;
      const ny=(mask[i+w]-mask[i-w])*2.4+(a[i+w]-a[i-w])*.55;
      const light=nx*-.7+ny*-.6;
      const edge=Math.pow(Math.max(0,1-body),1.8)*body;
      const glint=Math.pow(Math.min(1,Math.max(0,light)*2.1),2.5);
      // A clear surface: pale reflection on one side, a slight cool shadow on the other.
      const shine=light>0;
      bits[j]=shine?255:113;bits[j+1]=shine?253:142;bits[j+2]=shine?246:144;
      bits[j+3]=Math.min(120,(body*.025+edge*.18+glint*.38+Math.abs(light)*.09)*255);
    }
    fieldCtx.putImageData(pixels,0,0);ctx.imageSmoothingEnabled=true;
    ctx.drawImage(fieldCanvas,0,0,width,height);
    if(now<activeUntil||trail.length)raf=requestAnimationFrame(frame);else stop();
  }
  toggle.addEventListener('click',()=>{enabled=!enabled;paintState();if(!enabled)stop();try{localStorage.setItem('3d-water-flow',enabled?'on':'off');}catch{}});
  window.addEventListener('pointermove',pointer,{passive:true});
  window.addEventListener('resize',()=>{stop();resize();},{passive:true});
  window.addEventListener('blur',stop);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stop();});
  reduced.addEventListener('change',()=>{if(reduced.matches){stop();canvas.hidden=true;toggle.hidden=true;}else{canvas.hidden=false;toggle.hidden=false;}});
  resize();paintState();
})();
