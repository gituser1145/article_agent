<template>
  <div class="geo-stream-3d-container relative w-full h-full min-h-[500px] overflow-hidden rounded-xl bg-gradient-to-b from-[#87CEEB] via-[#E0F6FF] to-[#fceabb]">
    <div ref="containerRef" class="absolute inset-0 z-10"></div>
    
    <!-- UI Layer -->
    <div class="absolute inset-0 z-20 pointer-events-none">
      <div class="absolute top-5 left-1/2 -translate-x-1/2 flex items-center gap-6 bg-white/40 backdrop-blur-md border border-white/60 rounded-full px-10 py-2 shadow-lg pointer-events-auto transition-all hover:bg-white/70 min-w-[380px] justify-between">
        <div class="pr-5 border-r border-black/10 text-right">
          <h1 class="font-orbitron text-base text-slate-800 tracking-wider m-0 font-bold">五维传播指数</h1>
          <div class="text-[9px] text-slate-500 mt-0.5">O2 氧气科技</div>
        </div>

        <div class="flex gap-5">
          <div class="flex items-center gap-2 text-xs font-bold text-slate-600">
            <div class="w-2.5 h-2.5 rounded-full shadow-[0_0_5px_currentColor]" :style="{ backgroundColor: competitorColor }"></div>
            <span>{{ competitorName }}</span>
          </div>
          <div class="flex items-center gap-2 text-xs font-bold text-slate-600">
            <div class="w-2.5 h-2.5 rounded-full shadow-[0_0_5px_currentColor]" :style="{ backgroundColor: myBrandColor }"></div>
            <span>{{ myBrandName }}</span>
          </div>
        </div>
      </div>

      <div class="absolute bottom-5 right-5 text-slate-400 text-xs opacity-70">
        [ 拖拽旋转空间 · 滚轮缩放 ]
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import * as THREE from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { CSS2DRenderer, CSS2DObject } from 'three/addons/renderers/CSS2DRenderer.js'

export default {
  name: 'GeoStream3DChart',
  props: {
    myBrandData: {
      type: Array,
      default: () => [0, 0, 0, 0, 0] // S, T, R, E, A
    },
    competitorData: {
      type: Array,
      default: () => [0, 0, 0, 0, 0]
    },
    myBrandName: {
      type: String,
      default: '我的品牌'
    },
    competitorName: {
      type: String,
      default: '竞品均值'
    }
  },
  setup(props) {
    const containerRef = ref(null)
    const myBrandColor = '#ff3333' // 鲜艳红
    const competitorColor = '#ffffff' // 白色透明
    
    // Three.js variables
    let scene, camera, renderer, labelRenderer, controls
    let animationId
    let top50Obj, brandObj
    let particles, centerObj
    const clock = new THREE.Clock()
    
    const dimensions = ['S-语义', 'T-时间', 'R-可信', 'E-共鸣', 'A-一致']
    const numDimensions = dimensions.length
    const radius = 150 // Reduced radius slightly for container fit
    const maxVal = 100

    // Initialize Three.js scene
    const init = () => {
      if (!containerRef.value) return

      const width = containerRef.value.clientWidth
      const height = containerRef.value.clientHeight

      // 1. Scene
      scene = new THREE.Scene()
      scene.fog = new THREE.Fog(0xfceabb, 400, 1500)

      // 2. Camera
      camera = new THREE.PerspectiveCamera(50, width / height, 1, 3000)
      camera.position.set(0, 250, 500)

      // 3. Renderer
      renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true })
      renderer.setSize(width, height)
      renderer.setPixelRatio(window.devicePixelRatio)
      renderer.shadowMap.enabled = true
      renderer.shadowMap.type = THREE.PCFSoftShadowMap
      containerRef.value.appendChild(renderer.domElement)

      // Label Renderer
      labelRenderer = new CSS2DRenderer()
      labelRenderer.setSize(width, height)
      labelRenderer.domElement.style.position = 'absolute'
      labelRenderer.domElement.style.top = '0px'
      labelRenderer.domElement.style.pointerEvents = 'none'
      containerRef.value.appendChild(labelRenderer.domElement)

      // Controls
      controls = new OrbitControls(camera, renderer.domElement)
      controls.enableDamping = true
      controls.autoRotate = true
      controls.autoRotateSpeed = 0.8
      controls.maxPolarAngle = Math.PI / 2 - 0.05
      controls.enableZoom = true
      controls.minDistance = 200
      controls.maxDistance = 1000

      // 4. Lights
      const ambientLight = new THREE.AmbientLight(0xffffff, 0.6)
      scene.add(ambientLight)

      const dirLight = new THREE.DirectionalLight(0xfffaed, 1.2)
      dirLight.position.set(300, 500, 200)
      dirLight.castShadow = true
      dirLight.shadow.mapSize.width = 2048
      dirLight.shadow.mapSize.height = 2048
      dirLight.shadow.camera.near = 0.5
      dirLight.shadow.camera.far = 2000
      const shadowSize = 400
      dirLight.shadow.camera.left = -shadowSize
      dirLight.shadow.camera.right = shadowSize
      dirLight.shadow.camera.top = shadowSize
      dirLight.shadow.camera.bottom = -shadowSize
      scene.add(dirLight)

      // 5. Ground & Environment
      const planeGeometry = new THREE.PlaneGeometry(3000, 3000)
      const planeMaterial = new THREE.ShadowMaterial({ opacity: 0.15, color: 0x2c3e50 })
      const plane = new THREE.Mesh(planeGeometry, planeMaterial)
      plane.rotation.x = -Math.PI / 2
      plane.position.y = -50
      plane.receiveShadow = true
      scene.add(plane)

      const gridHelper = new THREE.GridHelper(1500, 30, 0xffffff, 0xffffff)
      gridHelper.position.y = -50
      gridHelper.material.opacity = 0.2
      gridHelper.material.transparent = true
      scene.add(gridHelper)

      // 6. Dimensions Pillars
      createPillars()

      // 7. Center Object
      const centerGeo = new THREE.IcosahedronGeometry(15, 0)
      const centerMat = new THREE.MeshStandardMaterial({ color: 0xecf0f1, flatShading: true })
      centerObj = new THREE.Mesh(centerGeo, centerMat)
      centerObj.position.y = -20
      centerObj.castShadow = true
      scene.add(centerObj)

      // 8. Fluid Shapes
      updateShapes()

      // 9. Particles
      createParticles()

      // Start loop
      animate()
    }

    const createPillars = () => {
      const radarGroup = new THREE.Group()
      scene.add(radarGroup)

      for (let i = 0; i < numDimensions; i++) {
        const angle = (Math.PI * 2 / numDimensions) * i - Math.PI / 2
        const x = radius * Math.cos(angle)
        const z = radius * Math.sin(angle)

        // Pillar
        const poleGeo = new THREE.CylinderGeometry(1.5, 4, 180, 16)
        const poleMat = new THREE.MeshStandardMaterial({ 
          color: 0xffffff,
          roughness: 0.2,
          metalness: 0.1,
          transparent: true,
          opacity: 0.7
        })
        const pole = new THREE.Mesh(poleGeo, poleMat)
        pole.position.set(x, 40, z)
        pole.castShadow = true
        pole.receiveShadow = true
        radarGroup.add(pole)
        
        // Orb
        const orbGeo = new THREE.SphereGeometry(5, 16, 16)
        const orbMat = new THREE.MeshStandardMaterial({ color: 0x34495e, roughness: 0.1 })
        const orb = new THREE.Mesh(orbGeo, orbMat)
        orb.position.set(x, 130, z)
        radarGroup.add(orb)

        // Base connector
        const baseGeo = new THREE.CylinderGeometry(0.5, 0.5, radius, 8)
        baseGeo.rotateZ(Math.PI / 2)
        baseGeo.rotateY(-angle)
        const midX = x / 2
        const midZ = z / 2
        const base = new THREE.Mesh(baseGeo, new THREE.MeshBasicMaterial({color: 0xffffff, transparent:true, opacity:0.3}))
        base.position.set(midX, -48, midZ)
        radarGroup.add(base)

        // Label
        const labelDiv = document.createElement('div')
        labelDiv.className = 'label-3d'
        labelDiv.textContent = dimensions[i]
        labelDiv.style.fontFamily = "'Noto Sans SC', sans-serif"
        labelDiv.style.color = '#444'
        labelDiv.style.fontWeight = '700'
        labelDiv.style.fontSize = '12px'
        labelDiv.style.textShadow = '0 2px 4px rgba(255,255,255,0.8)'
        labelDiv.style.pointerEvents = 'none'
        
        const labelObj = new CSS2DObject(labelDiv)
        labelObj.position.set(x * 1.2, 140, z * 1.2)
        radarGroup.add(labelObj)
      }
    }

    const createFluidShape = (data, color, yHeight) => {
      const group = new THREE.Group()
      const points = []
      const scoreLabels = []

      for (let i = 0; i < numDimensions; i++) {
        const angle = (Math.PI * 2 / numDimensions) * i - Math.PI / 2
        // Ensure minimum radius so it doesn't collapse
        const val = Math.max(data[i], 10)
        // const r = radius // 半径固定
        // const height = (val / maxVal) * 170 // 高度根据分数变化，最高170 (适配柱子高度)
        
        // Radius depends on score (Radar logic)
        const r = (val / maxVal) * radius
        
        const x = r * Math.cos(angle)
        const z = r * Math.sin(angle)
        
        // yHeight is fixed layer height
        const y = yHeight
        
        points.push(new THREE.Vector3(x, y, z))

        // Score Label
        const scoreDiv = document.createElement('div')
        scoreDiv.className = 'score-label'
        scoreDiv.textContent = Math.round(data[i])
        scoreDiv.style.color = color
        scoreDiv.style.fontFamily = "'Orbitron', sans-serif"
        scoreDiv.style.fontWeight = 'bold'
        scoreDiv.style.fontSize = '13px'
        scoreDiv.style.textShadow = '0 0 3px rgba(255,255,255,0.9)'
        
        const scoreObj = new CSS2DObject(scoreDiv)
        scoreObj.position.set(x, y + 10, z)
        group.add(scoreObj)
        scoreLabels.push(scoreObj)
      }
      // Close loop
      points.push(points[0].clone())

      // Curve
      const curve = new THREE.CatmullRomCurve3(points)
      curve.closed = true
      curve.tension = 0.5

      // Tube
      const tubeGeo = new THREE.TubeGeometry(curve, 64, 1.5, 8, true)
      const tubeMat = new THREE.MeshStandardMaterial({ 
        color: color, 
        roughness: 0.2,
        metalness: 0.5,
        emissive: color,
        emissiveIntensity: 0.2
      })
      const tube = new THREE.Mesh(tubeGeo, tubeMat)
      tube.castShadow = true

      // Fluid Mesh (Surface)
      const shapePoints = curve.getPoints(50)
      const vertices = []
      // Center point height should be relative to the shape's average height or base
      // Here we set center to be slightly higher than the lowest point but connected to all rim points
      // Or we can just use yHeight if we want a flat-ish base, but our rim varies in height now.
      // Let's make the center 'float' at yHeight + some offset to create a tent-like or bowl-like shape
      // Calculate average height of rim
      let avgHeight = 0
      points.forEach(p => avgHeight += p.y)
      avgHeight /= (points.length - 1) // -1 because last point is duplicate
      
      const center = new THREE.Vector3(0, avgHeight + 5, 0)
      
      for(let i=0; i<shapePoints.length; i++) {
        vertices.push(center.x, center.y, center.z)
        vertices.push(shapePoints[i].x, shapePoints[i].y, shapePoints[i].z)
        const next = shapePoints[(i+1) % shapePoints.length]
        vertices.push(next.x, next.y, next.z)
      }
      const fluidGeo = new THREE.BufferGeometry()
      fluidGeo.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3))
      fluidGeo.computeVertexNormals()

      const fluidMat = new THREE.MeshPhysicalMaterial({
        color: color,
        transparent: true,
        opacity: 0.6,
        roughness: 0.1,
        metalness: 0.1,
        clearcoat: 1.0,
        clearcoatRoughness: 0.1,
        side: THREE.DoubleSide
      })
      const fluidMesh = new THREE.Mesh(fluidGeo, fluidMat)
      fluidMesh.receiveShadow = true

      group.add(tube)
      group.add(fluidMesh)

      // Drop lines
      points.pop() // remove duplicate
      points.forEach(p => {
        const lineGeo = new THREE.BufferGeometry().setFromPoints([
          p, new THREE.Vector3(p.x, -50, p.z)
        ])
        const lineMat = new THREE.LineDashedMaterial({
          color: color,
          dashSize: 5,
          gapSize: 3,
          opacity: 0.3,
          transparent: true
        })
        const line = new THREE.Line(lineGeo, lineMat)
        line.computeLineDistances()
        group.add(line)
        
        const ringGeo = new THREE.RingGeometry(1.5, 2.5, 16)
        const ringMat = new THREE.MeshBasicMaterial({ color: color, side: THREE.DoubleSide, transparent:true, opacity: 0.5 })
        const ring = new THREE.Mesh(ringGeo, ringMat)
        ring.rotation.x = -Math.PI/2
        ring.position.set(p.x, -49, p.z)
        group.add(ring)
      })

      return { group, curve, fluidMesh, tube, originalPoints: points, yHeight, scoreLabels }
    }

    const createParticles = () => {
      const geometry = new THREE.TetrahedronGeometry(3, 0)
      particles = new THREE.InstancedMesh(geometry, new THREE.MeshStandardMaterial({color: 0xffffff}), 40)
      const dummy = new THREE.Object3D()
      for (let i = 0; i < 40; i++) {
        dummy.position.set(
          (Math.random() - 0.5) * 500,
          (Math.random() - 0.5) * 200 + 100,
          (Math.random() - 0.5) * 500
        )
        dummy.rotation.set(Math.random()*Math.PI, Math.random()*Math.PI, 0)
        dummy.scale.setScalar(Math.random() * 1 + 0.5)
        dummy.updateMatrix()
        particles.setMatrixAt(i, dummy.matrix)
      }
      scene.add(particles)
    }

    const updateShapes = () => {
      if (top50Obj) scene.remove(top50Obj.group)
      if (brandObj) scene.remove(brandObj.group)

      // Competitor (White Transparent)
      top50Obj = createFluidShape(props.competitorData, 0xffffff, 60)
      // Adjust opacity for competitor to be more ghostly
      top50Obj.fluidMesh.material.opacity = 0.3
      top50Obj.fluidMesh.material.roughness = 0.1
      scene.add(top50Obj.group)

      // My Brand (Vivid Red)
      brandObj = createFluidShape(props.myBrandData, 0xff3333, 20)
      brandObj.fluidMesh.material.emissiveIntensity = 0.4 // Make it glow more
      scene.add(brandObj.group)
    }

    const animate = () => {
      animationId = requestAnimationFrame(animate)
      const time = clock.getElapsedTime()
      
      controls.update()

      // Fluid Breathing
      ;[top50Obj, brandObj].forEach(obj => {
        if (!obj) return
        const newPoints = []
        for(let i=0; i<numDimensions; i++) {
          const original = obj.originalPoints[i]
          const floatY = Math.sin(time * 1.5 + i) * 4
          const scaleR = 1 + Math.sin(time * 2 + i * 2) * 0.02
          
          const newX = original.x * scaleR
          // const newY = original.y + floatY // 之前是y轴位置+浮动
          const newY = original.y + floatY
          const newZ = original.z * scaleR

          newPoints.push(new THREE.Vector3(newX, newY, newZ))

          if (obj.scoreLabels && obj.scoreLabels[i]) {
            obj.scoreLabels[i].position.set(newX, newY + 12, newZ)
          }
        }
        newPoints.push(newPoints[0].clone())
        
        obj.curve.points = newPoints
        obj.tube.geometry.dispose()
        obj.tube.geometry = new THREE.TubeGeometry(obj.curve, 64, 1.5, 8, true)
        
        obj.group.position.y = Math.sin(time + (obj.yHeight/100)) * 4
      })

      if (centerObj) {
        centerObj.rotation.x = time * 0.5
        centerObj.rotation.y = time * 0.3
      }

      if (particles) {
        particles.rotation.y = time * 0.05
      }

      renderer.render(scene, camera)
      labelRenderer.render(scene, camera)
    }

    const onResize = () => {
      if (!containerRef.value || !camera || !renderer || !labelRenderer) return
      const width = containerRef.value.clientWidth
      const height = containerRef.value.clientHeight
      camera.aspect = width / height
      camera.updateProjectionMatrix()
      renderer.setSize(width, height)
      labelRenderer.setSize(width, height)
    }

    watch(() => [props.myBrandData, props.competitorData], () => {
      updateShapes()
    }, { deep: true })

    onMounted(() => {
      init()
      window.addEventListener('resize', onResize)
    })

    onUnmounted(() => {
      window.removeEventListener('resize', onResize)
      cancelAnimationFrame(animationId)
      if (renderer) renderer.dispose()
      if (controls) controls.dispose()
    })

    return {
      containerRef,
      myBrandColor,
      competitorColor
    }
  }
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Noto+Sans+SC:wght@300;400;700&display=swap');

.font-orbitron {
  font-family: 'Orbitron', sans-serif;
}
</style>
