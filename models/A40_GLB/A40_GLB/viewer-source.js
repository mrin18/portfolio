import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const canvas=document.querySelector('canvas'),status=document.querySelector('#status');
const r=new T.WebGLRenderer({canvas,antialias:true,alpha:true});
r.setPixelRatio(Math.min(window.devicePixelRatio,2));
r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=.92;
const sc=new T.Scene(),cam=new T.PerspectiveCamera(26,1,.12,540);
const pm=new T.PMREMGenerator(r), env=new RoomEnvironment();
sc.environment=pm.fromScene(env,.04).texture;sc.environmentIntensity=.63;pm.dispose();env.dispose();
for(const [x,y,z,i] of [[-40,45,45,1.46],[45,-12,20,.7],[15,48,-50,2.05],[-30,-25,-20,.8]]){
 const sun=new T.DirectionalLight(0xfff9f0,i);sun.position.set(x,y,z);sc.add(sun);
}
const ctrl=new OrbitControls(cam,canvas);ctrl.minDistance=16;ctrl.maxDistance=310;ctrl.enablePan=false;
const btns=[...document.querySelectorAll('button')];
let model,mode=0;
function draw(){if(model)r.render(sc,cam)}
ctrl.addEventListener('change',draw);
function show(i){
 if(!model)return;mode=i;
 model.getObjectByName('Case').visible=i<2;
 model.getObjectByName('Display').visible=i<2;
 model.getObjectByName('Automatic').visible=i!=3;
 const radius=i<2?129:87;
 ctrl.target.set(0,0,-3.8);
 const dir=new T.Vector3(...[[-.29,-.35,1],[-.21,-.25,-1],[.18,-.26,-1],[0,0,-1]][i]);
 cam.position.copy(ctrl.target).add(dir.normalize().multiplyScalar(radius/Math.min(1,cam.aspect*1.09)));
 btns.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));ctrl.update();draw();
}
function resize(){const w=canvas.clientWidth,h=canvas.clientHeight;cam.aspect=w/h;cam.updateProjectionMatrix();r.setSize(w,h,false);show(mode)}
btns.forEach((b,i)=>b.onclick=()=>show(i));
window.addEventListener('resize',resize);resize();
new GLTFLoader().load('./A40_Assembly.glb',g=>{
 model=g.scene;model.scale.setScalar(1000);sc.add(model);
 model.traverse(o=>{if(o.isMesh&&o.material.transparent){o.material.depthWrite=false;o.renderOrder=4;}});
 status.hidden=true;show(0);document.body.dataset.loaded='yes';
},undefined,e=>{status.innerText='Serve this folder over HTTP to load the watch.';console.error(e)});
