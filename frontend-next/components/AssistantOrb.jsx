import { Canvas, useFrame } from '@react-three/fiber'
import { useRef, useState } from 'react'
import { Mesh } from 'three'

function OrbScene(){
  const meshRef = useRef()
  const matRef = useRef()
  const [hovered, setHover] = useState(false)

  useFrame((state, delta) => {
    if(meshRef.current){
      meshRef.current.rotation.y += 0.3 * delta
      meshRef.current.rotation.x = 0.2 * Math.sin(state.clock.elapsedTime * 0.2)
    }
    if(matRef.current){
      // pulsate emissive intensity
      const pulse = 0.9 + Math.abs(Math.sin(state.clock.elapsedTime * 2)) * 0.6
      matRef.current.emissiveIntensity = hovered ? pulse * 1.6 : pulse
    }
  })

  return (
    <mesh ref={meshRef} rotation={[0.6, 0.2, 0]} onPointerOver={()=>setHover(true)} onPointerOut={()=>setHover(false)}>
      <sphereGeometry args={[0.9, 96, 96]} />
      <meshStandardMaterial ref={matRef} emissive={'#35ffd6'} emissiveIntensity={0.9} roughness={0.08} metalness={0.9} toneMapped={false} />
    </mesh>
  )
}

export default function AssistantOrb(){
  return (
    <div className="w-44 h-44 rounded-xl p-1 bg-gradient-to-br from-slate-900/20 to-slate-900/10 backdrop-blur-md shadow-[0_10px_30px_rgba(0,0,0,0.5)]">
      <Canvas camera={{ position: [0, 0, 4], fov: 50 }} style={{borderRadius:12}}>
        <ambientLight intensity={0.9} />
        <directionalLight position={[5, 5, 5]} intensity={0.6} />
        <pointLight intensity={0.8} color={'#8efcff'} position={[-3, -2, 2]} />
        <OrbScene />
      </Canvas>
    </div>
  )
}
