/* ===== MEP: finished wiring devices on the walls + electrical / plumbing layers (unit A coordinates; unit B mirrors with the interior) ===== */
(function(){
  const D=window.MEPDATA;if(!D)return;
  const SC=D.scale||96;
  const COL={light:'#FFD54A',fan:'#FFD54A',switch:'#FF8A3D',socket:'#3D8BFF',ac:'#27D3E0',ded:'#FF4D4D',tv:'#B46BFF',tel:'#B46BFF',intercom:'#B46BFF',bell:'#B46BFF',db:'#E8E8E8'};
  const CC={light:'#FFD54A',socket:'#3D8BFF',ded:'#FF4D4D',ac:'#27D3E0'};
  const mats={};const mat=(c,x)=>{const k=c+(x?'x':'');return mats[k]||(mats[k]=new THREE.MeshBasicMaterial({color:c,depthTest:!x,transparent:!!x,opacity:x?.9:1}))};
  const std=(c,r)=>{const k='s'+c+r;return mats[k]||(mats[k]=new THREE.MeshStandardMaterial({color:c,roughness:r,metalness:0}))};
  const WHITE=std('#F4F3EF',.35),MOD=std('#FBFBF9',.3),DARK=std('#2A2A2A',.6),GREY=std('#C9CCD0',.5),RED=std('#E0342B',.4);
  const Wp=(x,y)=>W([x,y]);
  /* ---------- finished plates (always visible, like the real finishing) ---------- */
  const plates=new THREE.Group();plates.name='mepPlates';const hits=[];
  function wallPos(q,out){if(q._ok)return[q._x+q._nx*out,q._z+q._nz*out];const P2=Wp(q.x,q.y),nx=q.nx||0,nz=q.ny||0,back=1.5/SC-out;return[P2[0]-nx*back,P2[1]-nz*back]}
  function plateOf(q){
    const g=new THREE.Group();const ct=q.content||[];
    if(q.kind==='db'){g.add(mesh(BXG(.38,.5,.02),WHITE,0,0,.01));g.add(mesh(BXG(.34,.012,.004),GREY,0,.12,.022));g.add(mesh(BXG(.07,.012,.004),GREY,.13,-.05,.022))}
    else if(q.kind==='tel'){g.add(mesh(BXG(.3,.3,.016),WHITE,0,0,.008));g.add(mesh(BXG(.26,.01,.004),GREY,0,.1,.018))}
    else if(q.kind==='intercom'){g.add(mesh(BXG(.1,.2,.035),WHITE,0,0,.018));g.add(mesh(BXG(.06,.04,.004),DARK,0,.05,.037))}
    else if(q.kind==='fan'){g.add(mesh(BXG(.2,.2,.03),WHITE,0,0,.015));for(let i=-3;i<=3;i++)g.add(mesh(BXG(.16,.008,.004),GREY,0,i*.022,.032))}
    else if(q.kind==='light'){if(q.h>2.6)return null;g.add(mesh(new THREE.CylinderGeometry(.06,.06,.05,16).rotateX(Math.PI/2),std('#FFF6D8',.2),0,0,.025))}
    else{
      const cap=q.cap||3,w=cap*.026+.04;g.add(mesh(BXG(w,.086,.009),WHITE,0,0,.0045));
      let x=-cap*.026/2;const put=(n,fn)=>{fn(x+n*.013);x+=n*.026};
      ct.forEach(k=>{
        if(k==='switch'||k==='sw20'||k==='sw45')put(1,cx=>{g.add(mesh(BXG(.023,.05,.006),MOD,cx,0,.012));if(k!=='switch')g.add(mesh(BXG(.006,.006,.003),RED,cx,.017,.016))});
        else if(k==='socket16'||k==='socket20'||k==='ip55')put(2,cx=>{g.add(mesh(new THREE.CylinderGeometry(.021,.021,.006,20).rotateX(Math.PI/2),k==='ip55'?GREY:MOD,cx,0,.012));[-.0095,.0095].forEach(dx=>g.add(mesh(new THREE.CylinderGeometry(.0025,.0025,.004,8).rotateX(Math.PI/2),DARK,cx+dx,0,.0155)))});
        else put(1,cx=>{g.add(mesh(BXG(.023,.05,.005),MOD,cx,0,.011));g.add(mesh(new THREE.CylinderGeometry(.005,.005,.003,10).rotateX(Math.PI/2),DARK,cx,-.008,.0145))})});
      for(let i=0;i<(q.blanks||0);i++)put(1,cx=>g.add(mesh(BXG(.023,.05,.003),MOD,cx,0,.0105)))}
    const [px,pz]=wallPos(q,.001);g.position.set(px,q.h,pz);g.rotation.y=Math.atan2(q.nx||0,q.ny||1);
    g.userData.q=q;g.traverse(o=>{if(o.isMesh){o.userData.mep=q;o.castShadow=false;o.receiveShadow=false;hits.push(o)}});return g}
  function mesh(geo,m,x,y,z){const o=new THREE.Mesh(geo,m);o.position.set(x,y,z);return o}
  D.points.forEach(q=>{if(q.kind==='light'&&!(q.h<=2.6))return;const g=plateOf(q);if(g)plates.add(g)});

  /* ---------- snap every plate onto the real wall surface (raycast against the built walls) ---------- */
  const sray=new THREE.Raycaster();
  function isFurn(o){for(let x=o;x&&x!==intr;x=x.parent){if(x.userData&&x.userData.furn!==undefined)return true;if(x===plates||x===grp)return true}return false}
  function isFurn2(o){for(let x=o;x&&x!==intr;x=x.parent)if(x===plates||x===grp)return true;return false}
  function visChain(o){for(let x=o;x&&x!==intr;x=x.parent)if(x.visible===false)return false;return true}
  function snapPlates(){
    if(typeof intr==='undefined')return;intr.updateMatrixWorld(true);
    const walls=[],block=[];intr.traverse(o=>{if(!o.isMesh||!visChain(o))return;if(o.userData.wall)walls.push(o);else if(!isFurn2(o))block.push(o)});
    const V=THREE.Vector3;
    plates.children.forEach(g=>{const q=g.userData.q;if(!q)return;
      const tryAt=(P2,nx,nz,offs)=>{const tx=-nz,tz=nx;
      const half=q.kind==='db'?.24:q.kind==='tel'?.17:((q.cap||3)*.026+.04)/2+.03;
      for(const s of offs){
        const o=intr.localToWorld(new V(P2[0]+nx*.45+tx*s,q.h,P2[1]+nz*.45+tz*s));
        const t=intr.localToWorld(new V(P2[0]-nx*.6+tx*s,q.h,P2[1]-nz*.6+tz*s));
        sray.set(o,t.clone().sub(o).normalize());sray.far=1.05;
        const h=sray.intersectObjects(walls,false)[0];if(!h||!h.face){q._why='nowall '+walls.length;continue}
        const nW=h.face.normal.clone().transformDirection(h.object.matrixWorld);
        const lp=intr.worldToLocal(h.point.clone()),ln=intr.worldToLocal(h.point.clone().add(nW)).sub(lp);ln.y=0;if(ln.length()<.5)continue;ln.normalize();
        if(ln.x*nx+ln.z*nz<.8){q._why='dir '+(ln.x*nx+ln.z*nz).toFixed(2);continue}
        // the whole plate must sit on wall (no opening beside it) and nothing may stand in front of it
        let ok=true;const tl=new V(-ln.z,0,ln.x);
        for(const e of [-half,half])for(const dy of [-.06,.06]){
          const pL=lp.clone().addScaledVector(tl,e).addScaledVector(ln,.25);pL.y=q.h+dy;
          const oW=intr.localToWorld(pL.clone()),tW=intr.localToWorld(pL.clone().addScaledVector(ln,-.5));
          sray.set(oW,tW.sub(oW).normalize());sray.far=.4;const hw=sray.intersectObjects(walls,false)[0];
          if(!hw||Math.abs(hw.distance-.25)>.05){ok=false;q._why='edge '+(hw?hw.distance.toFixed(3):'none');break}}
        if(!ok)continue;
        const behind=q.kind==='ded'||/hood/i.test(q.label); // appliance outlets sit behind the appliance, as on site
        if(!behind)for(const e of [-half,0,half]){
          const pL=lp.clone().addScaledVector(tl,e).addScaledVector(ln,.01);pL.y=q.h;
          const oW=intr.localToWorld(pL.clone()),tW=intr.localToWorld(pL.clone().addScaledVector(ln,1));
          sray.set(oW,tW.sub(oW).normalize());sray.far=q.kind==='switch'?.7:.5;
          const hb=sray.intersectObjects(block.concat(walls),false)[0];if(hb){ok=false;q._why='block '+hb.distance.toFixed(2)+' '+(hb.object.material.color?hb.object.material.color.getHexString():'');break}}
        if(!ok)continue;
        return{lp,ln}}
      return null};
      const offs=[0];for(const d of [.15,.3,.45,.6,.8,1,1.25,1.5,1.8])offs.push(d,-d);
      let best=tryAt(Wp(q.x,q.y),q.nx||0,q.ny||0,offs);
      if(!best&&q.kind!=='db'){ // fallback: nearest clear spot on any other wall of the same room
        const R=P.rooms.find(r=>r.k===q.room);if(R){const p=R.p,cands=[];let A2=0;for(let i=0;i<p.length;i++){const a=p[i],b=p[(i+1)%p.length];A2+=a[0]*b[1]-b[0]*a[1]}
          for(let i=0;i<p.length;i++){const a=p[i],b=p[(i+1)%p.length],L=Math.hypot(b[0]-a[0],b[1]-a[1]);if(L<40)continue;
            let nx=-(b[1]-a[1])/L,nz=(b[0]-a[0])/L;if(A2<0){nx=-nx;nz=-nz}
            for(let t=.1;t<.95;t+=.1){const x=a[0]+(b[0]-a[0])*t,y=a[1]+(b[1]-a[1])*t;cands.push({x,y,nx,nz,d:Math.hypot(x-q.x,y-q.y)})}}
          cands.sort((u,v)=>u.d-v.d);for(const c of cands){best=tryAt(Wp(c.x+c.nx*1.5,c.y+c.nz*1.5),c.nx,c.nz,[0]);if(best)break}}}
      if(!best){g.visible=false;q._ok=false;return}
      g.visible=true;q._ok=true;g.position.set(best.lp.x+best.ln.x*.001,q.h,best.lp.z+best.ln.z*.001);g.rotation.y=Math.atan2(best.ln.x,best.ln.z);
      q._x=best.lp.x;q._z=best.lp.z;q._nx=best.ln.x;q._nz=best.ln.z});
    if(cur){const k=cur;show(k,true)}}
  // keep the plates inside the interior group (it is cleared on every rebuild)
  setInterval(()=>{if(typeof intr!=='undefined'&&plates.parent!==intr){intr.add(plates);if(grp&&grp.parent!==intr)intr.add(grp);setTimeout(snapPlates,60);fixLabels()}},400);
  // in walk mode show tags only for the room you are standing in (no clutter through walls)
  setInterval(()=>{if(!grp||cur!=='elec')return;let rk=null;try{rk=(mode==='walk'&&roomSel)?roomSel.k:null}catch(e){}
    const cp=camera.position,wp=new THREE.Vector3();grp.children.forEach(o=>{if(o.userData.room){o.visible=!rk||o.userData.room===rk;if(o.visible&&o.isSprite){o.getWorldPosition(wp);if(wp.distanceTo(cp)<.9)o.visible=false}}})},250);
  setInterval(()=>{let rk=null;try{rk=(mode==='walk'&&roomSel)?roomSel.k:null}catch(e){}
    plates.children.forEach(g=>{const q=g.userData.q;if(!q||q._ok!==true)return;if(q.room==='ft'||q.room==='rt')g.visible=rk===q.room})},300);
  /* ---------- tags ---------- */
  function label(text,c){
    const cv=document.createElement('canvas'),x=cv.getContext('2d');x.font='600 34px Inter,Arial,sans-serif';
    const w=Math.ceil(x.measureText(text).width)+28;cv.width=w;cv.height=54;
    x.fillStyle='rgba(18,22,28,.86)';x.beginPath();x.roundRect?x.roundRect(0,0,w,54,12):x.rect(0,0,w,54);x.fill();
    x.fillStyle=c;x.fillRect(0,0,8,54);x.fillStyle='#fff';x.font='600 34px Inter,Arial,sans-serif';x.textBaseline='middle';x.fillText(text,18,28);
    const t=new THREE.CanvasTexture(cv);t.minFilter=THREE.LinearFilter;
    const s=new THREE.Sprite(new THREE.SpriteMaterial({map:t,depthTest:true,transparent:true}));s.renderOrder=1000;
    s.userData.w=w/54*.11;s.scale.set(s.userData.w,.11,1);return s}
  function fixLabels(){if(!grp)return;const f=(typeof intr!=='undefined'&&intr.scale.x<0)?-1:1;grp.traverse(o=>{if(o.isSprite)o.scale.x=f*o.userData.w})}
  let grp=null,cur=null,conduits=true;
  function seg(g,a,b,r,c,solid){const va=new THREE.Vector3(...a),vb=new THREE.Vector3(...b),L=va.distanceTo(vb);if(L<0.01)return;
    const m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,L,6,1),mat(c,!solid));m.renderOrder=999;m.position.copy(va).add(vb).multiplyScalar(.5);
    m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),vb.clone().sub(va).normalize());if(INF)m.userData.info=INF;g.add(m)}
  let INF=null;
  function knot(g,x,y,z,r,c,info){const m=new THREE.Mesh(new THREE.SphereGeometry(r,10,8),mat(c,1));m.renderOrder=1000;m.position.set(x,y,z);m.userData.info=info;g.add(m);return m}
  function manh(g,p,q,y,r,c,elb){const A=Wp(p[0],p[1]),B=Wp(q[0],q[1]);seg(g,[A[0],y,A[1]],[B[0],y,A[1]],r,c);seg(g,[B[0],y,A[1]],[B[0],y,B[1]],r,c);
    if(elb&&Math.abs(A[0]-B[0])>.04&&Math.abs(A[1]-B[1])>.04)knot(g,B[0],y,A[1],r*1.9,c,{t:elb,d:'Change of direction'})}
  function buildElec(){
    const g=new THREE.Group();const CEIL=P.ceiling-0.025;
    const top=q=>{if(q.kind==='light'&&q.h>2.6){const P2=Wp(q.x,q.y);return[P2[0],P2[1]]}if(!q._ok)return null;return[q._x+q._nx*.006,q._z+q._nz*.006]};
    D.points.forEach(q=>{const c=COL[q.kind]||'#fff';
      if(q.kind==='light'&&q.h>2.6){const P2=Wp(q.x,q.y);const m=new THREE.Mesh(new THREE.CylinderGeometry(.07,.07,.02,16),mat(c));m.position.set(P2[0],CEIL-.005,P2[1]);g.add(m);return}
      if(q._ok!==true)return;
      const [px,pz]=wallPos(q,.007);
      const ring=new THREE.Mesh(BXG(q.kind==='db'?.44:(q.cap||3)*.026+.07,q.kind==='db'?.56:.12,.003),mat(c));ring.position.set(px,q.h,pz);ring.rotation.y=Math.atan2(q._nx,q._nz);ring.userData.room=q.room;
      ring.material.polygonOffset=true;ring.material.polygonOffsetFactor=1;g.add(ring);
      if(q.tag){const s=label(q.tag+(q.cap?' · '+q.cap+'M':''),c);const [lx,lz]=wallPos(q,.05);s.position.set(lx,q.h+(q.kind==='db'?.36:.13),lz);s.userData.mep=q;s.userData.room=q.room;g.add(s)}
      // vertical chase in the wall: box -> slab
      if(conduits){const t=top(q);const c0=(D.apt.circuits||[]).find(c=>c.id===q.c)||{};INF=q.c?{t:`${q.tag||''} wall chase · circuit ${q.c}`,d:`Wire 3 × ${c0.wire} mm²${q.kind==='switch'?' + switched returns':''}`,s:`Conduit ${c0.conduit} mm · box at ${q.h.toFixed(2)} m`}:{t:(q.tag||'')+' low-voltage conduit',d:'TV coax / SAT / CAT6 in 20 mm conduit to the media box',s:''};seg(g,[t[0],q.h+(q.kind==='db'?.25:.05),t[1]],[t[0],CEIL,t[1]],.009,c,1);INF=null}});
    if(conduits){
      // slab conduits: each circuit runs from the DB to its boxes (nearest-next order), drawn on the ceiling
      const db=D.points.find(q=>q.kind==='db');const dbT=db&&db._ok?[db._x,db._z]:Wp(D.DB[0],D.DB[1]);
      const circ={};D.points.forEach(q=>{if(q.c&&(q._ok||(q.kind==='light'&&q.h>2.6)))(circ[q.c]=circ[q.c]||[]).push(q)});
      const K=id=>id[0]==='L'?'light':id[0]==='P'?'socket':id[0]==='A'?'ac':'ded';
      const CI={};(D.apt.circuits||[]).forEach(c=>CI[c.id]=c);
      Object.keys(circ).sort().forEach((id,ci)=>{const col=CC[K(id)];const c0=CI[id]||{};INF={t:`Circuit ${id} · ${c0.name||''}`,d:`Wire 3 × ${c0.wire} mm² (phase red, neutral black, earth yellow/green)${id[0]==='L'?' + switched return from the switch':''}`,s:`MCB ${c0.breaker} A · corrugated conduit ${c0.conduit} mm laid straight in the slab between boxes, down the wall in a chase`};const y=CEIL-.012-(ci%6)*.012;
        let cur=dbT;const left=circ[id].map(q=>({q,t:top(q)})).filter(o=>o.t);
        while(left.length){let bi=0,bd=1e9;left.forEach((o,i)=>{const d=Math.abs(o.t[0]-cur[0])+Math.abs(o.t[1]-cur[1]);if(d<bd){bd=d;bi=i}});
          const o=left.splice(bi,1)[0];seg(g,[cur[0],y,cur[1]],[o.t[0],y,o.t[1]],.008,col,1);
          seg(g,[o.t[0],y,o.t[1]],[o.t[0],CEIL,o.t[1]],.008,col,1);cur=o.t}});INF={t:'Apartment feeder',d:'Riser → DB: L + N + E single-core in 32 mm conduit (size per floor on the Elec Building sheet)',s:'Fed from the apartment meter at the entrance'};
      // feeder: riser in the core -> DB
      const rs=Wp(D.RISER[0],D.RISER[1]);seg(g,[rs[0],CEIL,rs[1]],[dbT[0],CEIL,dbT[1]],.018,'#E8E8E8',1);
      seg(g,[dbT[0],db?db.h+.25:1.85,dbT[1]],[dbT[0],CEIL,dbT[1]],.018,'#E8E8E8',1);seg(g,[rs[0],0,rs[1]],[rs[0],P.ceiling,rs[1]],.05,'#9AA3AD',1);INF=null}
    return g}
  function buildPlumb(){
    const g=new THREE.Group();const PL=D.apt.plumbing,G=PL.geo,FT=PL.fittings||[];
    const list=w=>FT.filter(x=>x.where===w).map(x=>`${(+x.qty).toFixed(x.qty%1?1:0)} × ${x.item} ${x.size}`).join('<br>');
    const W3=p=>{const q=Wp(p[0],p[2]);return[q[0],p[1],q[1]]};
    const STY={main:['#2F7BFF',.016],cold:['#2F7BFF',.011],hot:['#FF4040',.011]};
    const DST={50:['#B9BDC2',.026],75:['#9EA3A8',.038],110:['#8B6B4A',.056]};
    const ELB=r=>r.svc==='drain'?`UPVC elbow 87° ${r.dia} mm`:`PPR elbow 90° ${r.dia} mm`;
    G.routes.forEach(r=>{const [c,rad]=r.svc==='drain'?DST[r.dia]:STY[r.svc];
      INF={t:r.svc==='drain'?`Drain · UPVC ${r.dia} mm`:r.svc==='hot'?'Hot water · PPR 20 mm PN25':r.svc==='main'?'Cold main · PPR 25 mm PN20':'Cold water · PPR 20 mm PN20',d:`${r.fixture}`,s:r.info};
      const P3=r.pts.map(W3);for(let i=0;i<P3.length-1;i++)seg(g,P3[i],P3[i+1],rad,c,1);
      for(let i=1;i<P3.length-1;i++)knot(g,P3[i][0],P3[i][1],P3[i][2],rad*1.55,c,{t:ELB(r),d:r.fixture,s:'Change of direction'}).material=mat(c);INF=null});
    // wall outlets: angle valve / mixer stub, sticking out of the wall
    const chrome=mat('#D8DCE0');
    G.outlets.forEach(o=>{if(o.svc==='hotsrc')return;const P2=Wp(o.x,o.y);const col=o.svc==='hot'?'#FF4040':'#2F7BFF';
      const v=new THREE.Mesh(new THREE.CylinderGeometry(.016,.016,.07,10),chrome);v.position.set(P2[0]+o.nx*.035,o.h,P2[1]+o.ny*.035);v.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),new THREE.Vector3(o.nx,0,o.ny));
      const cap=new THREE.Mesh(new THREE.CylinderGeometry(.02,.02,.012,12),mat(col));cap.position.set(P2[0]+o.nx*.07,o.h,P2[1]+o.ny*.07);cap.quaternion.copy(v.quaternion);
      const info={t:`${o.fixture}`,d:list(o.fixture),s:`${o.item} · ${o.svc} outlet at ${o.h.toFixed(2)} m`};v.userData.info=info;cap.userData.info=info;g.add(v,cap)});
    // manifolds: access panel with the concealed stop valves at 1.00 m
    Object.entries(G.manifolds).forEach(([k,m])=>{const P2=Wp(m.x,m.y);const ang=Math.atan2(m.nx,m.ny);
      const pn=new THREE.Mesh(BXG(.3,.22,.012),mat('#EDE7DC'));pn.position.set(P2[0]+m.nx*.006,1.0,P2[1]+m.ny*.006);pn.rotation.y=ang;
      const info={t:`${({wc:'Guest WC',kit:'Kitchen',bath:'Bathroom'})[k]} manifold – stop valves (محابس دفن)`,d:list(({wc:'Guest WC',kit:'Kitchen',bath:'Bathroom'})[k]+' manifold'),s:'Behind a 30 × 20 cm access cover at 1.00 m'};pn.userData.info=info;g.add(pn);
      [-.07,.07].forEach((dx,i)=>{const h=new THREE.Mesh(BXG(.05,.012,.03),mat(i?'#FF4040':'#2F7BFF'));h.position.set(P2[0]+m.nx*.03+(-m.ny)*dx,1.0,P2[1]+m.ny*.03+m.nx*dx);h.rotation.y=ang;h.userData.info=info;g.add(h)})});
    // apartment inlet valve + riser in the core
    {const I=G.inlet,P2=Wp(I.x,I.y);const v=knot(g,P2[0]-.04,I.h,P2[1],.035,'#C9A46A',{t:'Apartment inlet (محبس رئيسي)',d:list('Apartment inlet'),s:'From this apartment’s own meter and pump at ground'});v.material=mat('#C9A46A');
     const R=Wp(G.wriser[0],G.wriser[1]);INF={t:'This apartment’s water riser · PPR 25 mm PN20',d:'From its own meter and 0.5 HP pump at ground level',s:'In the stair-core shaft'};seg(g,[R[0],0,R[1]],[R[0],P.ceiling,R[1]],.016,'#2F7BFF',1);INF=null}
    // floor traps
    Object.entries(G.traps).forEach(([k,t])=>{const P2=Wp(t[0],t[1]);const nm=`Floor drain (gully trap) – ${({wc:'Guest WC',kit:'Kitchen',bath:'Bathroom'})[k]}`;
      const m=new THREE.Mesh(BXG(.15,.012,.15),mat('#8E959C'));m.position.set(P2[0],.008,P2[1]);m.userData.info={t:nm,d:list(nm),s:'Grating flush with the floor tiles'};g.add(m)});
    // stacks (this apartment’s own) – floor to ceiling here, continuing down to ground and up as a vent
    Object.entries(G.stacks).forEach(([k,s])=>{const P2=Wp(s[0],s[1]);INF={t:`Stack ${k} – this apartment’s own · UPVC 110 mm`,d:'Down to the ground → 110 mm pipe to the inspection chamber on this side (2 chambers, one each side) → 160 mm to the public sewer',s:'Above: 75 mm vent through the roof with a cowl · cleanout at the base · 2 clamps per floor'};
      seg(g,[P2[0],0,P2[1]],[P2[0],P.ceiling,P2[1]],.056,'#8B6B4A',1);INF=null});
    // water heaters on the wall (body 1.95–2.55 m)
    Object.values(G.heaters).forEach(H=>{const big=H.room==='bath',r=big?.2:.17,P2=Wp(H.x,H.y);
      const m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,big?.6:.5,24),std('#F2F2F0',.35));m.position.set(P2[0]+H.nx*(r+.01),2.25,P2[1]+H.ny*(r+.01));
      m.userData.info={t:H.name,d:list(H.name),s:'Cold in / hot out at the bottom · 20 A outlet + 20 A switch beside it at 1.80 m'};g.add(m)});
    return g}
  /* ---------- tooltip: hover (desktop) or tap (phone) a plate / tag ---------- */
  const tip=document.createElement('div');tip.className='ui mep-tip';tip.hidden=true;document.body.appendChild(tip);
  const ray=new THREE.Raycaster(),v2=new THREE.Vector2();
  const RN={liv:'Reception',hall:'Hallway',kit:'Kitchen',wc:'Guest WC',b1:'Bedroom 1',b2:'Bedroom 2',bath:'Bathroom',b3:'Master bedroom',ft:'Front terrace',rt:'Rear terrace'};
  function pick(e){
    if(!cur){tip.hidden=true;return false}
    const r=renderer.domElement.getBoundingClientRect();v2.set((e.clientX-r.left)/r.width*2-1,-(e.clientY-r.top)/r.height*2+1);ray.setFromCamera(v2,camera);
    const list=(cur==='elec'?hits:[]).concat(grp?grp.children.filter(o=>o.visible&&(o.isSprite||o.userData.info)):[]);ray.params.Line={threshold:.05};const h=ray.intersectObjects(list,false)[0];
    if(h&&h.object.userData.info){const I=h.object.userData.info;tip.innerHTML=`<b>${I.t}</b><span style="font-size:12px">${I.d||''}</span><small>${I.s||''}</small>`;
      tip.style.left=Math.min(e.clientX+14,innerWidth-290)+'px';tip.style.top=Math.max(8,e.clientY-10)+'px';tip.hidden=false;return true}
    if(!h||!h.object.userData.mep){tip.hidden=true;return false}
    const q=h.object.userData.mep;
    tip.innerHTML=`<b>${q.tag||''} · ${RN[q.room]||q.room}</b><span dir="rtl">${q.txt||q.label}</span><small>${q.label}<br>Height ${q.h.toFixed(2)} m to box centre${q.c?' · circuit '+q.c:''}</small>`;
    tip.style.left=Math.min(e.clientX+14,innerWidth-250)+'px';tip.style.top=Math.max(8,e.clientY-10)+'px';tip.hidden=false;return true}
  renderer.domElement.addEventListener('pointermove',e=>{if(e.pointerType==='mouse')pick(e)});
  renderer.domElement.addEventListener('pointerup',e=>{if(e.pointerType!=='mouse')pick(e)});
  function show(kind,keep){
    if(grp){grp.parent&&grp.parent.remove(grp);grp=null}
    if(!keep)cur=cur===kind?null:kind;
    tip.hidden=true;
    ['tElec','tPlumb'].forEach(id=>{const b=document.getElementById(id),on=(id==='tElec')===(cur==='elec')&&!!cur;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on)});
    const lg=document.getElementById('mepLegend');
    if(!cur){lg.hidden=true;return}
    grp=cur==='elec'?buildElec():buildPlumb();grp.traverse(o=>{o.castShadow=false;o.receiveShadow=false});intr.add(grp);fixLabels();
    const a=D.apt,c=a.counts,bx=a.boxes;
    lg.innerHTML=cur==='elec'?
      `<b>Electrical · per apartment</b><span><i style="background:#FF8A3D"></i>Switch boxes by each door · 1.30 m · ${c['1-way switch piece 16 A']} switches</span><span><i style="background:#3D8BFF"></i>Socket box on every wall · 0.40 m (kitchen 1.10, bath 1.40) · ${c['Schuko socket 16 A with shutters']} sockets</span><span><i style="background:#27D3E0"></i>AC 20 A + 45 A isolator · 2.30 m · ${c['AC outlet 20 A + 25 A isolator']}</span><span><i style="background:#FF4D4D"></i>Dedicated 20 A (fridge, washer, dishwasher, oven, heaters 1.80 m) · ${c['Dedicated outlet 16/20 A (with DP switch for heaters)']}</span><span><i style="background:#B46BFF"></i>TV · SAT · DATA 0.40 m · intercom 1.50 m</span><span><i style="background:#E8E8E8"></i>DB 24-way flush in the hallway · 1.60 m</span><span class="mep-sum">Wires: lighting 1.5 mm² · sockets 2.5 mm² · AC, oven, heaters 4 mm² · feeder per floor in Excel</span><span class="mep-sum">Frames: ${bx.single||0}× 3M · ${bx.quad||0}× 4M · ${bx.six||0}× 6M · blanks (سدادات) ${c['Blank module (سدادة)']}</span><span class="mep-hint">Hover or tap a box or a wire to see its contents, wire size and breaker</span><label class="mep-chk"><input type="checkbox" id="mepCond" ${conduits?'checked':''}> Show wiring routes (conduits)</label><a href="mep/R151_MEP_Takeoff.xlsx" download>Download Excel take-off</a>`:
      `<b>Plumbing · per apartment</b><span><i style="background:#2F7BFF"></i>Cold PPR 25/20 mm ${a.plumbing.cold_m} m</span><span><i style="background:#FF4040"></i>Hot PPR 20 mm ${a.plumbing.hot_m} m · 2 wall heaters</span><span><i style="background:#B9BDC2"></i>UPVC 50 mm ${a.plumbing.d50_m} m · 75 mm ${a.plumbing.d75_m} m</span><span><i style="background:#8B6B4A"></i>UPVC 110 mm ${a.plumbing.d110_m} m + own 2 stacks</span><span><i style="background:#C9A46A"></i>Manifolds, valves and fittings (balls = elbows)</span><span class="mep-hint">Hover or tap a pipe, fitting or fixture to see its size and every piece it needs</span><a href="mep/R151_MEP_Takeoff.xlsx" download>Download Excel take-off</a>`;
    {const t=lg.querySelector('b');if(t){t.style.cursor='pointer';t.insertAdjacentHTML('beforeend',' <span class="mep-tg">▾</span>');if(innerWidth<640&&!lg.dataset.open)lg.classList.add('min');t.onclick=()=>{lg.classList.toggle('min');lg.dataset.open=lg.classList.contains('min')?'':'1'}}}
    const cb=document.getElementById('mepCond');if(cb)cb.onchange=()=>{conduits=cb.checked;show(cur,true)};
    lg.hidden=false}
  document.getElementById('tExit').onclick=()=>{if(cur)show(cur);goBuilding()};document.getElementById('tElec').onclick=()=>show('elec');document.getElementById('tPlumb').onclick=()=>show('plumb');
  window.__mep={show,off:()=>{if(cur)show(cur)},plates};
})();
