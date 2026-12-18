/* Gira 90° las guadañas del Arañoide sobre el eje del mango para que la hoja quede horizontal (y en espejo del lado derecho).
   Se aplica una sola vez a modelos/aranoide_guadanas.glb: volver a correrlo las giraría otra vez.
   uso: node rotar_guadanas.js 90 entrada.glb salida.glb plano */
const {NodeIO}=require("@gltf-transform/core");const {ALL_EXTENSIONS}=require("@gltf-transform/extensions");
const ang=parseFloat(process.argv[2]), src=process.argv[3], dst=process.argv[4], plano=process.argv[5]==="plano";
(async()=>{const M=require("meshoptimizer").MeshoptDecoder;await M.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({"meshopt.decoder":M});
const d=await io.read(src);const r=d.getRoot();
for(const g of r.listNodes().filter(n=>/_guadana$/.test(n.getName()))){
  const mad=g.listChildren().find(c=>/madera/.test(c.getName()));
  const pos=mad.getMesh().listPrimitives()[0].getAttribute("POSITION"); const t=mad.getTranslation(), s=mad.getScale();
  // eje del mango: PCA de los vértices (en el marco de la guadaña)
  const P=[];const e=[0,0,0];for(let i=0;i<pos.getCount();i++){pos.getElement(i,e);P.push([e[0]*s[0]+t[0],e[1]*s[1]+t[1],e[2]*s[2]+t[2]]);}
  const c=[0,1,2].map(k=>P.reduce((a,p)=>a+p[k],0)/P.length);
  let v=[1,0.3,0];for(let it=0;it<50;it++){const w=[0,0,0];for(const p of P){const q=[p[0]-c[0],p[1]-c[1],p[2]-c[2]];const dd=q[0]*v[0]+q[1]*v[1]+q[2]*v[2];for(let k=0;k<3;k++)w[k]+=dd*q[k];}const n=Math.hypot(...w);v=w.map(x=>x/n);}
  const a=(/_der_/.test(g.getName())?-ang:ang)*Math.PI/180, sn=Math.sin(a/2), q=[v[0]*sn,v[1]*sn,v[2]*sn,Math.cos(a/2)];
  // rotar alrededor del eje que pasa por c: T = c - R c
  const R=(p)=>{const [x,y,z,w]=q;const uv=[y*p[2]-z*p[1],z*p[0]-x*p[2],x*p[1]-y*p[0]];const uuv=[y*uv[2]-z*uv[1],z*uv[0]-x*uv[2],x*uv[1]-y*uv[0]];return [p[0]+2*(w*uv[0]+uuv[0]),p[1]+2*(w*uv[1]+uuv[1]),p[2]+2*(w*uv[2]+uuv[2])];};
  const Rc=R(c); g.setRotation(q); g.setTranslation([c[0]-Rc[0],c[1]-Rc[1],c[2]-Rc[2]]);
  console.log(g.getName(),"eje",v.map(x=>x.toFixed(2)).join(","),"centro",c.map(x=>x.toFixed(2)).join(","));
}
if(plano){for(const e of r.listExtensionsUsed()) if(e.extensionName=="EXT_meshopt_compression") e.dispose();const {dequantize}=require("@gltf-transform/functions");await d.transform(dequantize());}
await io.write(dst,d);})()
