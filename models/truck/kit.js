// Runs the truck builder that lives inside Christopher's own driving game (Hollow Creek 11, "Rock & Mud", Studio 2) without the game,
// and writes every group of triangles apart, finer than the game itself draws it.   node kit.js <kit source> <out folder> <station step>
const fs=require('fs');global.window=global;global.self=global;global.KIT_SEATS=[];
const [,,src,out,lod]=process.argv;let code=fs.readFileSync(src,'utf8');
const sw=(a,b)=>{if(code.split(a).length!==2)throw Error('the kit has changed: '+a.slice(0,80));code=code.replace(a,()=>b);};
// every small part remembers which function made it
sw("if(deg>0)mb.smooth(deg,o);hdPut(dst,mb);return mb;}","if(deg>0)mb.smooth(deg,o);const n0=dst.p.length/9;hdPut(dst,mb);(dst.PARTS=dst.PARTS||[]).push([n0,dst.p.length/9,(new Error().stack.split('\\n')[2]||'').trim().replace(/^at /,'').split(' ')[0]]);return mb;}");
// the snorkel follows the windscreen pillar more closely, so that the door under it can open
sw("P=[[X(1.35),k1.yB-.08,z0],[X(1.62),k2.yB+.02,z0-.005]];","P=[[X(1.20),k1.yB-.09,z0-.01],[X(1.37),k1.yB+.015,z0-.045]];");
sw("P.push([X(u),k.P[10][1]+.01,k.P[10][0]+.08]);}","P.push([X(u),k.P[10][1]+.052,k.P[10][0]+.018]);}");
const F=new Function(code+';\nreturn {K:window.KIT,secKeys,hdSideGlass,get HDK(){return HDK;}};')(),K=F.K;
K.setHD(true);K.setAlt('2');K.keepEngine(true);const T=K.studioBuild('crawler',+lod||.1);
const J={groups:{},parts:{}};const put=(n,s)=>{if(!s||!s.p||!s.p.length)return;if(s.PARTS)J.parts[n]=s.PARTS;const a=(x,e)=>fs.writeFileSync(out+'/'+n+'.'+e,Buffer.from(new Float32Array(x).buffer));a(s.p,'p');a(s.n,'n');a(s.c,'c');a(s.m,'m');J.groups[n]=s.m.length/3;};
put('body',T.body);for(const [n,s] of Object.entries(T.hd))put('hd_'+n,s);put('under',T.under);put('hood',T.hood);if(T.bay)for(const n of ['bay','liner','engine'])put('bay_'+n,T.bay[n]);put('wheel',T.wheel);put('brake',T.brake);
const D=T.D,h=F.HDK;J.MAT=K.MAT;J.SM=K.SM;J.uC=D.uC;J.dy=D.dy;J.L=D.L;J.uFa=D.uFa;J.uRa=D.uRa;J.R=D.look.tyre.R;J.tw=D.look.track/2;J.Hr=D.Hr;J.seats=self.KIT_SEATS;
const span=(a,b,d)=>{const o=[];for(let i=0;a+i*d<=b+1e-9;i++)o.push(+(a+i*d).toFixed(5));return o;};
J.u=span(0,D.L,.005);J.belt=J.u.map(D.belt);J.sill=J.u.map(D.sill);J.clad=J.u.map(D.cladY);J.P=J.u.map(u=>F.secKeys(D,u).P);J.rings=J.u.map(u=>h.ringAt(u).p);J.ur=span(4.45,D.L,.001);J.ringsR=J.ur.map(u=>h.ringAt(u).p);J.glass=F.hdSideGlass();
fs.writeFileSync(out+'/truck.json',JSON.stringify(J));console.log(JSON.stringify(J.groups),T.ms|0,'ms');
