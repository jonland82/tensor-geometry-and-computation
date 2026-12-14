// Perspective projection, depth sorting and cached spherical textures. No WebGL required.
function researchMap(nodes, select, preview, compare) {
  const scene = document.querySelector('#scene'), canvas = scene.querySelector('canvas');
  const ctx = canvas.getContext('2d'), markers = document.querySelector('#markers');
  const orbit = document.querySelector('#orbit'), tip = document.querySelector('#hint');
  const defaultZoom = 0.765;
  let yaw=0, pitch=0, zoom=defaultZoom, panX=0, panY=0, w=0, h=0, unit, frame, lastTime;
  let selection, visible=[], lines=[], hovered, hoveredLine, spin=false, moved=false, pinched=false;
  const fingers = new Map();
  const clamp = (n,a,b)=>Math.min(b,Math.max(a,n));
  let seed=19;
  const rand=()=> (seed=seed*16807%2147483647)/2147483647;
  const stars=Array.from({length:1450},()=>[rand()*2.6-1.3,rand()*2.6-1.3,rand()*1.7-.85,rand()]);
  const TAU=2*Math.PI;
  function texture(color, midtone) {
    const surface=document.createElement('canvas');
    surface.width=surface.height=256;
    const c=surface.getContext('2d');
    const gradient=c.createRadialGradient(85,60,0,122,115,153);
    ['#ffffff',color,'#121938',color].forEach((v,i)=>gradient.addColorStop([0,.4,.86,1][i],v));
    if(midtone)gradient.addColorStop(.64,midtone);
    c.beginPath();c.arc(128,128,126,0,TAU);c.clip();
    c.fillStyle=gradient;c.fillRect(0,0,256,256);
    c.translate(128,128);c.rotate(-.55);
    // Latitude circles projected onto the front half of a sphere.
    for(let j=-15;j<=15;j++){
      const y=j*8, r=Math.sqrt(126*126-y*y);
      c.beginPath();
      for(let x=-r;x<=r;x+=1) c.lineTo(x,y*.95+Math.sqrt(Math.max(0,r*r-x*x))*.31);
      c.strokeStyle='#ffffff56';c.lineWidth=1.1;c.stroke();
    }
    for(let i=0;i<5300;i++){
      const x=rand()*252-126,y=rand()*252-126;
      c.fillStyle=rand()<.5?'#ffffff35':'#00052522';
      c.fillRect(x,y,1+rand()*2,1+rand()*2);
    }
    c.strokeStyle=color;c.lineWidth=8;c.shadowBlur=20;c.shadowColor=color;
    c.beginPath();c.arc(0,0,126,0,TAU);c.stroke();
    return surface;
  }
  const textures=groups.map(([,color,midtone])=>texture(color,midtone));
  for(const n of nodes){
    const but=document.createElement('button');
    but.className='node'+(n.file?'':' reference');
    but.setAttribute('aria-label',n.title);
    but.style.setProperty('--color',groups[n.group][1]);
    const cap=document.createElement('span');
    if(n.file){
      const num=document.createElement('b');num.textContent='0'+n.id;
      cap.append(num);
    }
    const name=document.createElement('em');
    name.textContent=n.label;
    cap.append(name);
    but.append(cap);markers.append(but);n.button=but;n.cap=cap;
    but.onclick=e=>{ if(!moved||!e.detail) select(n); };
    but.onpointerenter=e=>{
      if(e.pointerType!='mouse'||fingers.size)return;
      hoveredLine=null;hovered=n; tip.textContent=preview(n);invalidate();
    };
    but.onpointerleave=()=>{hovered=null;invalidate()};
  }
  function resize(){
    w=scene.clientWidth;h=scene.clientHeight;if(!w||!h)return;
    const dpr=Math.min(2,window.devicePixelRatio||1);
    canvas.width=w*dpr;canvas.height=h*dpr;ctx.setTransform(dpr,0,0,dpr,0,0);
    unit=Math.min(w,h*1.25);
    measure();
    invalidate();
  }
  new ResizeObserver(resize).observe(scene);
  function project(x,y,z){
    const u=x*Math.cos(yaw)+z*Math.sin(yaw), v=z*Math.cos(yaw)-x*Math.sin(yaw);
    const a=y*Math.cos(pitch)-v*Math.sin(pitch), b=v*Math.cos(pitch)+y*Math.sin(pitch);
    const scale=zoom*2.35/(2.35-b);
    return {x:w/2+panX+u*scale*unit, y:h/2+panY+a*scale*unit, z:b, scale};
  }
  function point(n){
    const [x,y,z]=n.pos;
    const tight=w<620||h<480;
    const depth=z*.72, correct=1-depth/2.35;
    const width=Math.max(w-96,w*.86), height=Math.max(h-(tight?116:175),h*.58);
    const p=project((x-.5)*width/unit*correct,(y-.5)*height/unit*correct,depth);
    const size=clamp(unit*.024,12,24);
    p.r=n.file?size*clamp(p.scale,.76,1.6)*(n===selection?1.46:1):5*clamp(p.scale,.8,1.45);
    return p;
  }
  function disk(x,y,r,color){
    ctx.fillStyle=color; ctx.beginPath();ctx.arc(x,y,r,0,TAU);ctx.fill();
  }
  function halo(x,y,r,color,alpha){
    const g=ctx.createRadialGradient(x,y,0,x,y,r);
    g.addColorStop(0,color+alpha);g.addColorStop(.42,color+'15');g.addColorStop(1,color+'00');
    disk(x,y,r,g);
  }
  function background(){
    ctx.clearRect(0,0,w,h);
    for(const [x,y,z,a] of stars){
      const p=project(x,y,z);
      if(p.x<0||p.x>w||p.y<0||p.y>h)continue;
      ctx.globalAlpha=.09+a**4*.52;
      ctx.fillStyle='#b7dbff';
      const s=(.55+a**6*1.15)*clamp(p.scale,.6,1.8);
      ctx.fillRect(p.x,p.y,s,s);
    }
    ctx.globalAlpha=1;
    // Inclined reference plane with three elliptical distance rings and tick marks.
    const plane=(t,r)=>project(r*Math.cos(t),r*(.45*Math.sin(t)-.18*Math.cos(t)),r*.85*Math.sin(t));
    for(const r of [.30,.48,.65]){
      ctx.beginPath();
      for(let i=0;i<=240;i++){
        const p=plane(i*TAU/240,r);ctx.lineTo(p.x,p.y);
      }
      ctx.lineWidth=.7;ctx.strokeStyle='#7492b129';ctx.stroke();
      if(r===.48){
        ctx.beginPath();
        for(let i=0;i<180;i++){
          const t=i*TAU/180, p=plane(t,r), q=plane(t,r+(i%5?.005:.012));
          ctx.moveTo(p.x,p.y);ctx.lineTo(q.x,q.y);
        }
        ctx.strokeStyle='#7799bf40';ctx.stroke();
      }
    }
  }
  function edge(line){
    const {a,b,weight,cite}=line;
    const p=a.p, q=b.p, color=groups[a.group][1], end=groups[b.group][1];
    const hit=hovered||selection, active=hoveredLine?hoveredLine===line:a===hit||b===hit;
    const dx=q.x-p.x,dy=q.y-p.y;
    const bend=cite?(b.file && a.id>b.id ? -.14 : .08):-.085;
    const mx=(q.x+p.x)/2+bend*dy, my=(q.y+p.y)/2-bend*dx;
    const grad=ctx.createLinearGradient(p.x,p.y,q.x,q.y);
    grad.addColorStop(0,color);grad.addColorStop(1,end);
    ctx.save();
    ctx.strokeStyle=grad;
    ctx.lineWidth=cite?(active?1.4:1):.7+weight**3*2.5;
    ctx.globalAlpha=active?.94: hovered?.18: cite?.43:.55;
    if(cite)ctx.setLineDash([3,5]);
    if(active){ctx.shadowBlur=7;ctx.shadowColor=groups[hit.group][1];}
    const path=line.path=new Path2D();
    path.moveTo(p.x,p.y);path.quadraticCurveTo(mx,my,q.x,q.y);ctx.stroke(path);
    if(cite){
      const t=.73, u=1-t;
      ctx.translate(u*u*p.x+2*t*u*mx+t*t*q.x,u*u*p.y+2*t*u*my+t*t*q.y);
      ctx.rotate(Math.atan2(u*(my-p.y)+t*(q.y-my),u*(mx-p.x)+t*(q.x-mx)));
      ctx.fillStyle=end;ctx.beginPath();ctx.moveTo(4,0);ctx.lineTo(-3,-2.7);ctx.lineTo(-3,2.7);ctx.fill();
    }
    ctx.restore();
  }
  function drawNode(n){
    const {x,y,r}=n.p, color=groups[n.group][1], active=n===selection, over=hovered===n;
    ctx.save();ctx.translate(x,y);
    if(n.file){
      halo(0,0,r*4.6,color,active?'77':'50');
      ctx.shadowColor=color;ctx.shadowBlur=r*.75;
      ctx.drawImage(textures[n.group],-r,-r,r*2,r*2);
      ctx.shadowBlur=0;
      ctx.rotate(-.42);
      ctx.beginPath();ctx.ellipse(0,0,r*1.58,r*.35,0,-.19,Math.PI+.21);
      ctx.strokeStyle=color+'ca';ctx.lineWidth=1.1;ctx.stroke();
      disk(r*1.56,0,1.8,'#efffff');
    }else{
      halo(0,0,17,color,'55');ctx.rotate(Math.PI/4);
      ctx.fillStyle='#263850';ctx.fillRect(-r*.75,-r*.75,r*1.5,r*1.5);
      ctx.lineWidth=1.25;ctx.strokeStyle=color;ctx.strokeRect(-r*.75,-r*.75,r*1.5,r*1.5);
      ctx.fillStyle='#c7dcf5';ctx.fillRect(-1.5,-1.5,3,3);
    }
    if(active||over){
      const R=r*(n.file?1.42:1.8)+3;
      ctx.lineWidth=1;ctx.strokeStyle=color+'97';
      ctx.beginPath();ctx.arc(0,0,R,0,TAU);ctx.stroke();
      if(active){
        ctx.setLineDash([1,4]);ctx.strokeStyle=color;
        ctx.beginPath();ctx.arc(0,0,R+5,0,TAU);ctx.stroke();
        for(let i=0;i<4;i++){ctx.rotate(Math.PI/2);disk(0,R+5,2,color);}
      }
    }
    ctx.restore();
  }
  // Keep the closest papers readable. Hide a label if all four positions collide.
  function labels(sorted){
    const tight=w<620||h<480;
    const boxes=sorted.filter(n=>n.file||!tight).map(n=>[n.p.x,n.p.y,n.p.r+4,n.p.r+4]);
    for(const n of sorted){
      const {x,y,r}=n.p, b=n.button;
      const primary=n===selection||n===hovered;
      const hit=Math.max(13,r+4);
      b.style.cssText='--color:'+groups[n.group][1]+';width:'+2*hit+'px;height:'+2*hit+'px;left:'+(x-hit)+'px;top:'+(y-hit)+'px;z-index:'+(primary?5:n.file?3:1);
      if(!primary&&!n.file&&(!showLabels||tight&&zoom<1.2)){
        n.cap.hidden=true;continue;
      }
      const W=n.width/2+4,H=n.height/2+2, offset=primary?r*1.42+8:r+6;
      let found=false;
      for(const [dx,dy] of [[0,offset+H],[0,-offset-H],[offset+W,0],[-offset-W,0]]){
        const cx=clamp(x+dx, W+4,w-W-4),cy=y+dy;
        if(!primary&&(cy-H<50||cy+H>h-50||Math.abs(cx-x-dx)>W||
          boxes.some(([a,b,c,d])=>Math.abs(a-cx)<c+W&&Math.abs(b-cy)<d+H)))continue;
        if(primary&&cy+H>h-48&&dy>0)continue;
        boxes.push([cx,cy,W,H]);n.cap.style.left=(cx-x+hit)+'px';n.cap.style.top=(cy-y+hit)+'px';
        found=true;break;
      }
      n.cap.hidden=!found;
    }
  }
  function invalidate(){if(!frame)frame=requestAnimationFrame(draw)}
  function draw(now){
    frame=0;
    if(scene.hidden||!w||!h)return;
    if(spin&&!hovered&&!fingers.size){yaw+=Math.min(.05,(now-lastTime)/1000||0)*.14;invalidate();}
    lastTime=now;
    background();
    for(const n of visible)n.p=point(n);
    const ordered=[...visible].sort((a,b)=>a.p.z-b.p.z);
    lines.forEach(edge);ordered.forEach(drawNode);
    const rank=n=>n===hovered?4:n===selection?3:n.file?2:1;
    labels(ordered.reverse().sort((a,b)=>rank(b)-rank(a)));
    tip.hidden=!hovered&&!hoveredLine;
    canvas.style.cursor=hoveredLine?'pointer':'';
    if(hovered){
      const {x,y,r}=hovered.p;
      tip.style.left=clamp(x,tip.offsetWidth/2+8,w-tip.offsetWidth/2-8)+'px';
      tip.style.top=(y<120?y+r+57:y-1.6*r-17-tip.offsetHeight)+'px';
    }
  }
  let showLabels=true;
  function measure(){
    const short=['Conservation','Speed limits','Maxwell waves','Decisions','Inference','Learning','Comparison'];
    for(const n of visible){
      n.cap.hidden=false;
      if(n.file)n.cap.lastChild.textContent=w<620?short[n.id-1]:n.label;
    }
    for(const n of visible){n.width=n.cap.offsetWidth;n.height=n.cap.offsetHeight;}
  }
  function update(current,show,edges,labels){
    hovered=hoveredLine=null;selection=current;visible=show;lines=edges;showLabels=labels;
    for(const n of nodes){
      n.button.hidden=!visible.includes(n);
      n.button.setAttribute('aria-pressed',n===current);
    }
    measure();invalidate();
  }
  function auto(on){spin=on;orbit.setAttribute('aria-pressed',on);invalidate()}
  function scale(factor){
    const old=zoom;zoom=clamp(zoom*factor,.52,3.1);
    panX*=zoom/old;panY*=zoom/old;invalidate();
  }
  function reset(){auto(false);zoom=defaultZoom;yaw=pitch=panX=panY=0;invalidate()}
  function locate(n){
    if(!w||!h){reset();return}
    const p=point(n);
    if(p.x<60||p.x>w-60||p.y<90||p.y>h-90)reset();
  }
  function rotate(dx,dy){
    yaw+=dx;pitch=clamp(pitch-dy,-1.45,1.45);invalidate();
  }
  document.querySelector('#plus').onclick=()=>scale(1.2);
  document.querySelector('#minus').onclick=()=>scale(1/1.2);
  document.querySelector('#reset').onclick=reset;
  orbit.onclick=()=>auto(!spin);
  scene.addEventListener('wheel',e=>{e.preventDefault();scale(Math.exp(-clamp(e.deltaY,-140,140)*.0017))},{passive:false});
  scene.oncontextmenu=e=>e.preventDefault();
  function hitLine(e){
    const bounds=canvas.getBoundingClientRect();
    const x=e.clientX-bounds.left,y=e.clientY-bounds.top;
    ctx.save();ctx.resetTransform();ctx.lineWidth=10;
    const result=lines.find(l=>l.path&&ctx.isPointInStroke(l.path,x,y));
    ctx.restore();
    return result;
  }
  canvas.onpointermove=e=>{
    if(fingers.size||spin||e.pointerType!=='mouse')return;
    const line=hitLine(e);
    if(line){
      const {a,b,cite,weight}=line;
      tip.textContent=cite?a.label+' cites '+b.label:a.label+' × '+b.label+' · '+weight.toFixed(2);
      tip.hidden=false;
      tip.style.left=clamp(e.offsetX,tip.offsetWidth/2+8,w-tip.offsetWidth/2-8)+'px';
      tip.style.top=(e.offsetY<80?e.offsetY+22:e.offsetY-tip.offsetHeight-14)+'px';
    }
    if(hoveredLine!==line){hoveredLine=line;invalidate()}
  };
  canvas.onpointerleave=()=>{hoveredLine=null;invalidate()};
  canvas.onclick=e=>{
    if(moved)return;
    const line=hitLine(e);
    if(line){
      if(line.b.file)compare(line.a,line.b);
      else select(line.b);
    }
  };
  scene.onpointerdown=e=>{
    if(!fingers.size){moved=false;pinched=false}
    fingers.set(e.pointerId,[e.clientX,e.clientY]);pinched=fingers.size>1;
    e.target.setPointerCapture(e.pointerId);
    auto(false);hovered=hoveredLine=null;scene.classList.add('dragging');
  };
  const distance=()=>{const [p,q]=fingers.values();return Math.hypot(p[0]-q[0],p[1]-q[1])||1};
  scene.onpointermove=e=>{
    const p=fingers.get(e.pointerId);if(!p)return;
    const dx=e.clientX-p[0],dy=e.clientY-p[1];
    if(!moved&&!pinched&&Math.hypot(dx,dy)<4)return;
    moved=true;
    const old=pinched&&fingers.size===2?distance():0;
    fingers.set(e.pointerId,[e.clientX,e.clientY]);
    if(old)scale(distance()/old);
    else if(e.shiftKey||e.buttons===2){panX+=dx;panY+=dy;invalidate()}
    else rotate(dx*.006,dy*.006);
  };
  scene.onpointerup=scene.onpointercancel=e=>{
    fingers.delete(e.pointerId);
    if(!fingers.size){
      scene.classList.remove('dragging');
      setTimeout(()=>{moved=false},0);
    }
  };
  canvas.onkeydown=e=>{
    const v={ArrowLeft:[-.1,0],ArrowRight:[.1,0],ArrowUp:[0,-.1],ArrowDown:[0,.1]}[e.key];
    if(v){e.preventDefault();auto(false);rotate(...v)}
  };
  return {update,reset,locate,resize,scale,auto};
}
