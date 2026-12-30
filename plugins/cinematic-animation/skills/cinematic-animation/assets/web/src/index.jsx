import React, {useLayoutEffect} from 'react';
import {AbsoluteFill, Composition, registerRoot, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import * as THREE from 'three';
import defaultScene from '../../examples/harbor.json';

const rad = (v) => v.map(x => x * Math.PI / 180);
const mix = (a,b,t) => a.map((x,i)=>x+(b[i]-x)*t);
const col = (v) => new THREE.Color(...v);
const defaultProps = {width:480,height:270,fps:defaultScene.fps,frames:Math.round(defaultScene.fps*defaultScene.shots[0].duration),shot:defaultScene.shots[0]};
function Camera({spec,t}){
  const {camera, size} = useThree();
  const pos = mix(spec.from,spec.to,t), target=mix(spec.target,spec.targetEnd??spec.target,t);
  useLayoutEffect(()=>{
    camera.up.set(0,0,1); camera.position.set(...pos);
    camera.fov=2*Math.atan(18/spec.lens/(size.width/size.height))*180/Math.PI;
    camera.lookAt(...target); camera.updateProjectionMatrix();
  },[camera,pos.join(','),target.join(','),spec.lens,size.width,size.height]);
  return null;
}
// Share a tileable data field across meshes. UV phase stays attached during motion.
let grain;
function textureSet(m,size){
  if(!m.variation)return {};
  if(!grain){
    const N=256,data=new Uint8Array(4*N*N);
    let seed=719;
    const random=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
    const values=new Float32Array(N*N);
    for(let step=4;step<=128;step*=2){
      const grid=Float32Array.from({length:step*step},random);
      const at=(x,y)=>grid[(y%step)*step+(x%step)];
      const blend=t=>t*t*(3-2*t);
      for(let y=0;y<N;y++)for(let x=0;x<N;x++){
        const a=x*step/N,b=y*step/N,i=Math.floor(a),j=Math.floor(b);
        const u=blend(a-i),v=blend(b-j);
        values[y*N+x]+=((1-v)*((1-u)*at(i,j)+u*at(i+1,j))+v*((1-u)*at(i,j+1)+u*at(i+1,j+1))-.5)/Math.sqrt(step);
      }
    }
    for(let k=0;k<N*N;k++){
      const f=Math.min(1,Math.max(0,.5+values[k]*1.6));
      data.set([255*f,255*(1-f),255*f,255],k*4);
    }
    grain=new THREE.DataTexture(data,N,N);
    grain.wrapS=grain.wrapT=THREE.RepeatWrapping;
    grain.generateMipmaps=true;
    grain.minFilter=THREE.LinearMipmapLinearFilter;
    grain.magFilter=THREE.LinearFilter;
    grain.needsUpdate=true;
  }
  const rate=(m.noiseScale??12)/16;
  const strength=m.variation;
  return {bumpMap:grain,bumpScale:(m.bump??0)*strength,
    onBeforeCompile:shader=>{
      shader.uniforms.surfaceField={value:grain};
      shader.uniforms.amount={value:strength};
      shader.uniforms.tile={value:new THREE.Vector2(size[0]*rate,size[1]*rate)};
      shader.fragmentShader='uniform sampler2D surfaceField; uniform float amount; uniform vec2 tile;\n'+shader.fragmentShader
        .replace('#include <color_fragment>','#include <color_fragment>\nfloat stain=texture2D(surfaceField,vBumpMapUv*tile).r-.5; diffuseColor.rgb*=1.+amount*(.83*stain-.17);')
        .replace('#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor-.44*amount*stain,.03,1.);');
    }};
}
function Sun({l}) {
  const ext=l.shadowExtent??30, center=l.shadowCenter??[0,0,0];
  const target=React.useMemo(()=>new THREE.Object3D(),[]);
  target.position.set(...center);
  const sun=new THREE.Vector3(0,0,2*ext).applyEuler(new THREE.Euler(...rad(l.sunRotation),'ZYX')).add(target.position);
  return <>
    <primitive object={target}/>
    <directionalLight position={sun.toArray()} target={target} color={col(l.sunColor)} intensity={l.sunStrength}
      castShadow shadow-mapSize={[2048,2048]} shadow-bias={-0.00016} shadow-normalBias={ext/800}
      shadow-camera-left={-ext} shadow-camera-right={ext} shadow-camera-top={ext} shadow-camera-bottom={-ext}
      shadow-camera-near={.01} shadow-camera-far={ext*4}/>
  </>;
}
function ObjectMesh({spec,t}) {
  const m=spec.material, p=mix(spec.position,spec.moveTo??spec.position,t), r=rad(mix(spec.rotation??[0,0,0],spec.rotateTo??spec.rotation??[0,0,0],t));
  const upright=['cylinder','cone'].includes(spec.shape);
  return <group position={p} rotation={r} scale={spec.size}>
    <mesh rotation={upright?[Math.PI/2,0,0]:[0,0,0]} castShadow receiveShadow>
      {spec.shape==='box'&&<boxGeometry args={[1,1,1]}/>}
      {spec.shape==='plane'&&<planeGeometry args={[1,1]}/>}
      {spec.shape==='sphere'&&<sphereGeometry args={[.5,32,16]}/>}
      {spec.shape==='cylinder'&&<cylinderGeometry args={[.5,.5,1,32]}/>}
      {spec.shape==='cone'&&<coneGeometry args={[.5,1,32]}/>}
      <meshStandardMaterial {...textureSet(m,spec.size)} color={col(m.color)} roughness={m.roughness} metalness={m.metallic} emissive={col(m.color)} emissiveIntensity={m.emission??0} side={THREE.DoubleSide}/>
    </mesh>
  </group>;
}
function Scene({shot}) {
  const frame=useCurrentFrame(), {durationInFrames}=useVideoConfig(), t=frame/Math.max(1,durationInFrames-1), l=shot.lighting;
  const {gl}=useThree();
  gl.toneMappingExposure=2**(l.exposure??0);
  return <>
    <color attach="background" args={[col(l.world)]}/>
    {(l.fog??0)>0&&<fogExp2 attach="fog" args={[col(l.world), l.fog]}/>}
    <Camera spec={shot.camera} t={t}/>
    <ambientLight color={col(l.world)} intensity={l.worldStrength}/>
    <Sun l={l}/>
    {l.points.map((p,i)=><pointLight key={i} castShadow={p.castShadow??false} shadow-mapSize={[512,512]} shadow-normalBias={.014} shadow-bias={-.0003} position={p.position} color={col(p.color)} intensity={p.power/(4*Math.PI)} decay={2}/>)}
    {shot.objects.map(o=><ObjectMesh key={o.id} spec={o} t={t}/>)}
  </>;
}
function Shot({shot}) {
  const {width,height}=useVideoConfig();
  return <AbsoluteFill><ThreeCanvas width={width} height={height} shadows gl={{antialias:true,alpha:false,preserveDrawingBuffer:true}}><Scene shot={shot}/></ThreeCanvas></AbsoluteFill>;
}
function Root(){
  return <Composition id="CinematicShot" component={Shot} durationInFrames={defaultProps.frames} fps={defaultProps.fps} width={defaultProps.width} height={defaultProps.height} defaultProps={defaultProps} calculateMetadata={({props})=>({durationInFrames:props.frames,width:props.width,height:props.height,fps:props.fps})}/>;
}
registerRoot(Root);
