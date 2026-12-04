import { Suspense, useEffect, useMemo, useRef, useState } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import * as THREE from 'three'

const VIOLET = '#7C3AED'
const AMBER = '#F59E0B'
const PARTICLE_COUNT = 80

function hasWebGL(): boolean {
  try {
    const canvas = document.createElement('canvas')
    return !!(canvas.getContext('webgl2') || canvas.getContext('webgl'))
  } catch {
    return false
  }
}

function prefersReducedMotion(): boolean {
  return window.matchMedia?.('(prefers-reduced-motion: reduce)').matches ?? false
}

/** Random points uniformly distributed inside a sphere. */
function randomSpherePositions(count: number, radius: number): Float32Array {
  const positions = new Float32Array(count * 3)
  for (let i = 0; i < count; i++) {
    const u = Math.random()
    const v = Math.random()
    const theta = 2 * Math.PI * u
    const phi = Math.acos(2 * v - 1)
    const r = radius * Math.cbrt(Math.random())
    positions[i * 3] = r * Math.sin(phi) * Math.cos(theta)
    positions[i * 3 + 1] = r * Math.sin(phi) * Math.sin(theta)
    positions[i * 3 + 2] = r * Math.cos(phi)
  }
  return positions
}

function Scene({ animate }: { animate: boolean }) {
  const mesh = useRef<THREE.LineSegments>(null)
  const ring = useRef<THREE.Mesh>(null)
  const dust = useRef<THREE.Points>(null)

  // Icosahedron (detail 1) rendered as its wireframe edges.
  const wireframe = useMemo(() => new THREE.WireframeGeometry(new THREE.IcosahedronGeometry(1.6, 1)), [])
  const particlePositions = useMemo(() => randomSpherePositions(PARTICLE_COUNT, 3.2), [])

  useEffect(() => () => wireframe.dispose(), [wireframe])

  useFrame(() => {
    if (!animate) return
    if (mesh.current) {
      mesh.current.rotation.x += 0.003
      mesh.current.rotation.y += 0.002
    }
    if (ring.current) ring.current.rotation.z += 0.001
    if (dust.current) dust.current.rotation.y -= 0.0006
  })

  return (
    <>
      <lineSegments ref={mesh} geometry={wireframe}>
        <lineBasicMaterial color={VIOLET} transparent opacity={0.8} />
      </lineSegments>

      {/* Outer glow ring */}
      <mesh ref={ring} rotation={[Math.PI / 2.4, 0.2, 0]}>
        <torusGeometry args={[2.35, 0.012, 16, 160]} />
        <meshBasicMaterial color={VIOLET} transparent opacity={0.3} />
      </mesh>

      {/* Particle dust */}
      <points ref={dust}>
        <bufferGeometry>
          <bufferAttribute attach="attributes-position" args={[particlePositions, 3]} />
        </bufferGeometry>
        <pointsMaterial color={AMBER} size={0.02} sizeAttenuation transparent opacity={0.9} />
      </points>
    </>
  )
}

function StaticFallback() {
  return (
    <div className="mesh-fallback" aria-hidden="true">
      <div className="mesh-fallback__orb" />
    </div>
  )
}

/** Hero visual: slowly rotating wireframe icosahedron with a glow ring and amber dust. */
export default function HeroMesh() {
  const [webgl] = useState(hasWebGL)
  const [animate] = useState(() => !prefersReducedMotion())

  if (!webgl) return <StaticFallback />

  return (
    <Suspense fallback={<div />}>
      <Canvas
        style={{ background: 'transparent' }}
        gl={{ alpha: true, antialias: true }}
        camera={{ position: [0, 0, 6], fov: 50 }}
        dpr={[1, 2]}
        aria-label="Rotating wireframe icosahedron"
      >
        <Scene animate={animate} />
      </Canvas>
    </Suspense>
  )
}
