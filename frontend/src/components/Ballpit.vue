<script setup>
import { gsap } from 'gsap';
import { Observer } from 'gsap/Observer';
import {
  ACESFilmicToneMapping,
  AmbientLight,
  Clock,
  Color,
  InstancedMesh,
  MathUtils,
  MeshPhysicalMaterial,
  Object3D,
  PerspectiveCamera,
  Plane,
  PMREMGenerator,
  PointLight,
  Raycaster,
  Scene,
  ShaderChunk,
  SphereGeometry,
  SRGBColorSpace,
  Vector2,
  Vector3,
  WebGLRenderer
} from 'three';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { defineProps, onMounted, onUnmounted, ref } from 'vue';

gsap.registerPlugin(Observer);

const props = defineProps({
  className: {
    type: String,
    default: ''
  },
  followCursor: {
    type: Boolean,
    default: true
  },
  count: {
    type: Number,
    default: 200
  },
  colors: {
    type: Array,
    default: () => [0, 0, 0]
  },
  ambientColor: {
    type: Number,
    default: 0xffffff
  },
  ambientIntensity: {
    type: Number,
    default: 1
  },
  lightIntensity: {
    type: Number,
    default: 200
  },
  materialParams: {
    type: Object,
    default: () => ({
      metalness: 0.5,
      roughness: 0.5,
      clearcoat: 1,
      clearcoatRoughness: 0.15
    })
  },
  minSize: {
    type: Number,
    default: 0.5
  },
  maxSize: {
    type: Number,
    default: 1
  },
  size0: {
    type: Number,
    default: 1
  },
  gravity: {
    type: Number,
    default: 0.5
  },
  friction: {
    type: Number,
    default: 0.9975
  },
  wallBounce: {
    type: Number,
    default: 0.95
  },
  maxVelocity: {
    type: Number,
    default: 0.15
  },
  maxX: {
    type: Number,
    default: 5
  },
  maxY: {
    type: Number,
    default: 5
  },
  maxZ: {
    type: Number,
    default: 2
  },
  controlSphere0: {
    type: Boolean,
    default: false
  }
});

const canvasRef = ref(null);
const spheresInstanceRef = ref(null);

class ThreeBase {
  constructor(config) {
    this.config = { ...config };
    this.postprocessing = null;
    this.resizeObserver = null;
    this.intersectionObserver = null;
    this.resizeTimer = null;
    this.animationFrameId = 0;
    this.clock = new Clock();
    this.animationState = { elapsed: 0, delta: 0 };
    this.isAnimating = false;
    this.isVisible = false;
    this.size = {
      width: 0,
      height: 0,
      wWidth: 0,
      wHeight: 0,
      ratio: 0,
      pixelRatio: 0
    };
    this.render = this._render.bind(this);
    this.onBeforeRender = () => {};
    this.onAfterRender = () => {};
    this.onAfterResize = () => {};
    this.isDisposed = false;

    this._initCamera();
    this._initScene();
    this._initRenderer();
    this.resize();
    this._initObservers();
  }

  _initCamera() {
    this.camera = new PerspectiveCamera();
    this.cameraFov = this.camera.fov;
  }

  _initScene() {
    this.scene = new Scene();
  }

  _initRenderer() {
    if (this.config.canvas) {
      this.canvas = this.config.canvas;
    } else if (this.config.id) {
      const elem = document.getElementById(this.config.id);
      if (elem instanceof HTMLCanvasElement) {
        this.canvas = elem;
      } else {
        console.error('Three: Missing canvas or id parameter');
        return;
      }
    } else {
      console.error('Three: Missing canvas or id parameter');
      return;
    }
    this.canvas.style.display = 'block';
    const rendererOptions = {
      canvas: this.canvas,
      powerPreference: 'high-performance',
      ...(this.config.rendererOptions ?? {})
    };
    this.renderer = new WebGLRenderer(rendererOptions);
    this.renderer.outputColorSpace = SRGBColorSpace;
  }

  _initObservers() {
    if (!(this.config.size instanceof Object)) {
      window.addEventListener('resize', this._onResize.bind(this));
      if (this.config.size === 'parent' && this.canvas.parentNode) {
        this.resizeObserver = new ResizeObserver(this._onResize.bind(this));
        this.resizeObserver.observe(this.canvas.parentNode);
      }
    }
    this.intersectionObserver = new IntersectionObserver(this._onIntersection.bind(this), {
      root: null,
      rootMargin: '0px',
      threshold: 0
    });
    this.intersectionObserver.observe(this.canvas);
    document.addEventListener('visibilitychange', this._onVisibilityChange.bind(this));
  }

  _onResize() {
    if (this.resizeTimer) clearTimeout(this.resizeTimer);
    this.resizeTimer = setTimeout(this.resize.bind(this), 100);
  }

  resize() {
    let w, h;
    if (this.config.size instanceof Object) {
      w = this.config.size.width;
      h = this.config.size.height;
    } else if (this.config.size === 'parent' && this.canvas.parentNode) {
      w = this.canvas.parentNode.offsetWidth;
      h = this.canvas.parentNode.offsetHeight;
    } else {
      w = window.innerWidth;
      h = window.innerHeight;
    }
    this.size.width = w;
    this.size.height = h;
    this.size.ratio = w / h;
    this._updateCamera();
    this._updateRenderer();
    this.onAfterResize(this.size);
  }

  _updateCamera() {
    this.camera.aspect = this.size.width / this.size.height;
    if (this.camera.isPerspectiveCamera && this.cameraFov) {
      if (this.cameraMinAspect && this.camera.aspect < this.cameraMinAspect) {
        this._adjustFov(this.cameraMinAspect);
      } else if (this.cameraMaxAspect && this.camera.aspect > this.cameraMaxAspect) {
        this._adjustFov(this.cameraMaxAspect);
      } else {
        this.camera.fov = this.cameraFov;
      }
    }
    this.camera.updateProjectionMatrix();
    this.updateWorldSize();
  }

  _adjustFov(aspect) {
    const tanFov = Math.tan(MathUtils.degToRad(this.cameraFov / 2));
    const newTan = tanFov / (this.camera.aspect / aspect);
    this.camera.fov = 2 * MathUtils.radToDeg(Math.atan(newTan));
  }

  updateWorldSize() {
    if (this.camera.isPerspectiveCamera) {
      const fovRad = (this.camera.fov * Math.PI) / 180;
      this.size.wHeight = 2 * Math.tan(fovRad / 2) * this.camera.position.length();
      this.size.wWidth = this.size.wHeight * this.camera.aspect;
    }
  }

  _updateRenderer() {
    this.renderer.setSize(this.size.width, this.size.height);
    if (this.postprocessing) {
      this.postprocessing.setSize(this.size.width, this.size.height);
    }
    let pr = window.devicePixelRatio;
    if (this.maxPixelRatio && pr > this.maxPixelRatio) {
      pr = this.maxPixelRatio;
    } else if (this.minPixelRatio && pr < this.minPixelRatio) {
      pr = this.minPixelRatio;
    }
    this.renderer.setPixelRatio(pr);
    this.size.pixelRatio = pr;
  }

  _onIntersection(entries) {
    this.isAnimating = entries[0].isIntersecting;
    if (this.isAnimating) {
      this._startAnimation();
    } else {
      this._stopAnimation();
    }
  }

  _onVisibilityChange() {
    if (this.isAnimating) {
      if (document.hidden) {
        this._stopAnimation();
      } else {
        this._startAnimation();
      }
    }
  }

  _startAnimation() {
    if (this.isVisible) return;
    const animateFrame = () => {
      this.animationFrameId = requestAnimationFrame(animateFrame);
      this.animationState.delta = this.clock.getDelta();
      this.animationState.elapsed += this.animationState.delta;
      this.onBeforeRender(this.animationState);
      this.render();
      this.onAfterRender(this.animationState);
    };
    this.isVisible = true;
    this.clock.start();
    animateFrame();
  }

  _stopAnimation() {
    if (this.isVisible) {
      cancelAnimationFrame(this.animationFrameId);
      this.isVisible = false;
      this.clock.stop();
    }
  }

  _render() {
    this.renderer.render(this.scene, this.camera);
  }

  clear() {
    this.scene.traverse(obj => {
      if (obj.isMesh && obj.material && obj.geometry) {
        if (typeof obj.material === 'object' && obj.material !== null) {
          Object.keys(obj.material).forEach(key => {
            const value = obj.material[key];
            if (value !== null && typeof value === 'object' && typeof value.dispose === 'function') {
              value.dispose();
            }
          });
          obj.material.dispose();
          obj.geometry.dispose();
        }
      }
    });
    this.scene.clear();
  }

  dispose() {
    window.removeEventListener('resize', this._onResize.bind(this));
    if (this.resizeObserver) this.resizeObserver.disconnect();
    if (this.intersectionObserver) this.intersectionObserver.disconnect();
    document.removeEventListener('visibilitychange', this._onVisibilityChange.bind(this));
    this._stopAnimation();
    this.clear();
    if (this.postprocessing) this.postprocessing.dispose();
    this.renderer.dispose();
    this.isDisposed = true;
  }
}

class Physics {
  constructor(config) {
    this.config = config;
    this.center = new Vector3();
    this.positionData = new Float32Array(config.count * 3);
    this.velocityData = new Float32Array(config.count * 3);
    this.sizeData = new Float32Array(config.count);

    for (let i = 0; i < config.count; i++) {
      const base = i * 3;
      this.positionData[base] = (Math.random() - 0.5) * config.maxX * 2;
      this.positionData[base + 1] = (Math.random() - 0.5) * config.maxY * 2;
      this.positionData[base + 2] = (Math.random() - 0.5) * config.maxZ * 2;
      this.velocityData[base] = (Math.random() - 0.5) * 0.1;
      this.velocityData[base + 1] = (Math.random() - 0.5) * 0.1;
      this.velocityData[base + 2] = (Math.random() - 0.5) * 0.1;
      this.sizeData[i] = i === 0 ? config.size0 : config.minSize + Math.random() * (config.maxSize - config.minSize);
    }
  }

  update(deltaInfo) {
    const config = this.config;
    const dt = Math.min(deltaInfo.delta, 0.1);
    const pos = new Vector3();
    const vel = new Vector3();

    for (let i = 0; i < config.count; i++) {
      const base = i * 3;
      const radius = this.sizeData[i];
      pos.fromArray(this.positionData, base);
      vel.fromArray(this.velocityData, base);

      if (i === 0 && config.controlSphere0) {
        const target = this.center.clone().sub(pos).multiplyScalar(0.1);
        vel.add(target);
      } else {
        vel.y -= config.gravity * dt;
      }

      vel.multiplyScalar(config.friction);
      const speed = vel.length();
      if (speed > config.maxVelocity) {
        vel.normalize().multiplyScalar(config.maxVelocity);
      }

      pos.add(vel.clone().multiplyScalar(dt * 60));

      // Collision detection
      for (let j = i + 1; j < config.count; j++) {
        const otherBase = j * 3;
        const otherRadius = this.sizeData[j];
        const otherPos = new Vector3().fromArray(this.positionData, otherBase);
        const otherVel = new Vector3().fromArray(this.velocityData, otherBase);

        const diff = pos.clone().sub(otherPos);
        const dist = diff.length();
        const minDist = radius + otherRadius;

        if (dist < minDist && dist > 0) {
          const normal = diff.normalize();
          const overlap = minDist - dist;
          const separation = normal.clone().multiplyScalar(overlap * 0.5);

          pos.add(separation);
          otherPos.sub(separation);

          const relVel = vel.clone().sub(otherVel);
          const velAlongNormal = relVel.dot(normal);

          if (velAlongNormal < 0) {
            const impulse = normal.clone().multiplyScalar(velAlongNormal);
            vel.sub(impulse);
            otherVel.add(impulse);
          }

          otherPos.toArray(this.positionData, otherBase);
          otherVel.toArray(this.velocityData, otherBase);
        }
      }

      // Boundary checks
      if (Math.abs(pos.x) + radius > config.maxX) {
        pos.x = Math.sign(pos.x) * (config.maxX - radius);
        vel.x = -vel.x * config.wallBounce;
      }
      if (config.gravity === 0) {
        if (Math.abs(pos.y) + radius > config.maxY) {
          pos.y = Math.sign(pos.y) * (config.maxY - radius);
          vel.y = -vel.y * config.wallBounce;
        }
      } else if (pos.y - radius < -config.maxY) {
        pos.y = -config.maxY + radius;
        vel.y = -vel.y * config.wallBounce;
      }
      const maxBoundary = Math.max(config.maxZ, config.maxSize);
      if (Math.abs(pos.z) + radius > maxBoundary) {
        pos.z = Math.sign(pos.z) * (config.maxZ - radius);
        vel.z = -vel.z * config.wallBounce;
      }

      pos.toArray(this.positionData, base);
      vel.toArray(this.velocityData, base);
    }
  }
}

class CustomMaterial extends MeshPhysicalMaterial {
  constructor(params) {
    super(params);
    this.uniforms = {
      thicknessDistortion: { value: 0.1 },
      thicknessAmbient: { value: 0 },
      thicknessAttenuation: { value: 0.1 },
      thicknessPower: { value: 2 },
      thicknessScale: { value: 10 }
    };
    this.defines = { USE_UV: '' };
    this.onBeforeCompile = shader => {
      Object.assign(shader.uniforms, this.uniforms);
      shader.fragmentShader =
        `
        uniform float thicknessPower;
        uniform float thicknessScale;
        uniform float thicknessDistortion;
        uniform float thicknessAmbient;
        uniform float thicknessAttenuation;
        ` + shader.fragmentShader;
      shader.fragmentShader = shader.fragmentShader.replace(
        'void main() {',
        `
        void RE_Direct_Scattering(const in IncidentLight directLight, const in vec2 uv, const in vec3 geometryPosition, const in vec3 geometryNormal, const in vec3 geometryViewDir, const in vec3 geometryClearcoatNormal, inout ReflectedLight reflectedLight) {
          vec3 scatteringHalf = normalize(directLight.direction + (geometryNormal * thicknessDistortion));
          float scatteringDot = pow(saturate(dot(geometryViewDir, -scatteringHalf)), thicknessPower) * thicknessScale;
          #ifdef USE_COLOR
            vec3 scatteringIllu = (scatteringDot + thicknessAmbient) * vColor;
          #else
            vec3 scatteringIllu = (scatteringDot + thicknessAmbient) * diffuse;
          #endif
          reflectedLight.directDiffuse += scatteringIllu * thicknessAttenuation * directLight.color;
        }

        void main() {
        `
      );
      const lightsChunk = ShaderChunk.lights_fragment_begin.replace(
        /RE_Direct\( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight \);/g,
        `
          RE_Direct( directLight, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, material, reflectedLight );
          RE_Direct_Scattering(directLight, vUv, geometryPosition, geometryNormal, geometryViewDir, geometryClearcoatNormal, reflectedLight);
        `
      );
      shader.fragmentShader = shader.fragmentShader.replace('#include <lights_fragment_begin>', lightsChunk);
    };
  }
}

const tempObject = new Object3D();
let globalPointerActive = false;
const pointerPosition = new Vector2();
const pointerMap = new Map();

function createPointerData(options) {
  const defaultData = {
    position: new Vector2(),
    nPosition: new Vector2(),
    hover: false,
    onEnter: () => {},
    onMove: () => {},
    onClick: () => {},
    onLeave: () => {},
    ...options
  };

  if (!pointerMap.has(options.domElement)) {
    pointerMap.set(options.domElement, defaultData);
    if (!globalPointerActive) {
      document.body.addEventListener('pointermove', onPointerMove);
      document.body.addEventListener('pointerleave', onPointerLeave);
      document.body.addEventListener('click', onPointerClick);
      globalPointerActive = true;
    }
  }

  defaultData.dispose = () => {
    pointerMap.delete(options.domElement);
    if (pointerMap.size === 0) {
      document.body.removeEventListener('pointermove', onPointerMove);
      document.body.removeEventListener('pointerleave', onPointerLeave);
      document.body.removeEventListener('click', onPointerClick);
      globalPointerActive = false;
    }
  };

  return defaultData;
}

function onPointerMove(e) {
  pointerPosition.set(e.clientX, e.clientY);
  for (const [elem, data] of pointerMap) {
    const rect = elem.getBoundingClientRect();
    if (isInside(rect)) {
      updatePointerData(data, rect);
      if (!data.hover) {
        data.hover = true;
        data.onEnter(data);
      }
      data.onMove(data);
    } else if (data.hover) {
      data.hover = false;
      data.onLeave(data);
    }
  }
}

function onPointerClick(e) {
  pointerPosition.set(e.clientX, e.clientY);
  for (const [elem, data] of pointerMap) {
    const rect = elem.getBoundingClientRect();
    updatePointerData(data, rect);
    if (isInside(rect)) data.onClick(data);
  }
}

function onPointerLeave() {
  for (const data of pointerMap.values()) {
    if (data.hover) {
      data.hover = false;
      data.onLeave(data);
    }
  }
}

function updatePointerData(data, rect) {
  data.position.set(pointerPosition.x - rect.left, pointerPosition.y - rect.top);
  data.nPosition.set((data.position.x / rect.width) * 2 - 1, (-data.position.y / rect.height) * 2 + 1);
}

function isInside(rect) {
  return (
    pointerPosition.x >= rect.left &&
    pointerPosition.x <= rect.left + rect.width &&
    pointerPosition.y >= rect.top &&
    pointerPosition.y <= rect.top + rect.height
  );
}

class SpheresInstance extends InstancedMesh {
  constructor(renderer, params = {}) {
    const config = {
      count: 200,
      colors: [0, 0, 0],
      ambientColor: 0xffffff,
      ambientIntensity: 1,
      lightIntensity: 200,
      materialParams: {
        metalness: 0.5,
        roughness: 0.5,
        clearcoat: 1,
        clearcoatRoughness: 0.15
      },
      minSize: 0.5,
      maxSize: 1,
      size0: 1,
      gravity: 0.5,
      friction: 0.9975,
      wallBounce: 0.95,
      maxVelocity: 0.15,
      maxX: 5,
      maxY: 5,
      maxZ: 2,
      controlSphere0: false,
      followCursor: true,
      ...params
    };

    const roomEnv = new RoomEnvironment();
    const pmrem = new PMREMGenerator(renderer);
    const envTexture = pmrem.fromScene(roomEnv).texture;
    const geometry = new SphereGeometry();
    const material = new CustomMaterial({ envMap: envTexture, ...config.materialParams });
    material.envMapRotation.x = -Math.PI / 2;

    super(geometry, material, config.count);
    this.config = config;
    this.physics = new Physics(config);
    this._setupLights();
    this.setColors(config.colors);
  }

  _setupLights() {
    this.ambientLight = new AmbientLight(this.config.ambientColor, this.config.ambientIntensity);
    this.add(this.ambientLight);
    this.light = new PointLight(this.config.colors[0], this.config.lightIntensity);
    this.add(this.light);
  }

  setColors(colors) {
    if (Array.isArray(colors) && colors.length > 1) {
      const colorObjects = colors.map(col => new Color(col));

      const getColorAt = (ratio) => {
        const clamped = Math.max(0, Math.min(1, ratio));
        const scaled = clamped * (colors.length - 1);
        const idx = Math.floor(scaled);
        const start = colorObjects[idx];
        if (idx >= colors.length - 1) return start.clone();
        const alpha = scaled - idx;
        const end = colorObjects[idx + 1];
        return new Color(
          start.r + alpha * (end.r - start.r),
          start.g + alpha * (end.g - start.g),
          start.b + alpha * (end.b - start.b)
        );
      };

      for (let idx = 0; idx < this.count; idx++) {
        this.setColorAt(idx, getColorAt(idx / this.count));
        if (idx === 0) {
          this.light.color.copy(getColorAt(idx / this.count));
        }
      }

      if (this.instanceColor) {
        this.instanceColor.needsUpdate = true;
      }
    }
  }

  update(deltaInfo) {
    this.physics.update(deltaInfo);
    for (let idx = 0; idx < this.count; idx++) {
      tempObject.position.fromArray(this.physics.positionData, 3 * idx);
      if (idx === 0 && this.config.followCursor === false) {
        tempObject.scale.setScalar(0);
      } else {
        tempObject.scale.setScalar(this.physics.sizeData[idx]);
      }
      tempObject.updateMatrix();
      this.setMatrixAt(idx, tempObject.matrix);
      if (idx === 0) this.light.position.copy(tempObject.position);
    }
    this.instanceMatrix.needsUpdate = true;
  }
}

function createBallpit(canvas, config = {}) {
  const threeInstance = new ThreeBase({
    canvas,
    size: 'parent',
    rendererOptions: { antialias: true, alpha: true }
  });

  threeInstance.renderer.toneMapping = ACESFilmicToneMapping;
  threeInstance.camera.position.set(0, 0, 20);
  threeInstance.camera.lookAt(0, 0, 0);
  threeInstance.cameraMaxAspect = 1.5;
  threeInstance.resize();

  const spheres = new SpheresInstance(threeInstance.renderer, config);
  threeInstance.scene.add(spheres);

  const raycaster = new Raycaster();
  const plane = new Plane(new Vector3(0, 0, 1), 0);
  const intersectionPoint = new Vector3();
  let isPaused = false;

  const pointerData = createPointerData({
    domElement: canvas,
    onMove() {
      raycaster.setFromCamera(pointerData.nPosition, threeInstance.camera);
      threeInstance.camera.getWorldDirection(plane.normal);
      raycaster.ray.intersectPlane(plane, intersectionPoint);
      spheres.physics.center.copy(intersectionPoint);
      spheres.config.controlSphere0 = true;
    },
    onLeave() {
      spheres.config.controlSphere0 = false;
    }
  });

  threeInstance.onBeforeRender = deltaInfo => {
    if (!isPaused) spheres.update(deltaInfo);
  };

  threeInstance.onAfterResize = size => {
    spheres.config.maxX = size.wWidth / 2;
    spheres.config.maxY = size.wHeight / 2;
  };

  return {
    three: threeInstance,
    spheres,
    setCount(count) {
      // Implement if needed
    },
    togglePause() {
      isPaused = !isPaused;
    },
    dispose() {
      if (pointerData.dispose) pointerData.dispose();
      threeInstance.dispose();
    }
  };
}

onMounted(() => {
  const canvas = canvasRef.value;
  if (!canvas) return;

  const { followCursor, ...restProps } = props;

  const safeMaterialParams = {
    metalness: props.materialParams.metalness ?? 0.5,
    roughness: props.materialParams.roughness ?? 0.5,
    clearcoat: props.materialParams.clearcoat ?? 1,
    clearcoatRoughness: props.materialParams.clearcoatRoughness ?? 0.15
  };

  spheresInstanceRef.value = createBallpit(canvas, {
    ...restProps,
    followCursor,
    materialParams: safeMaterialParams
  });
});

onUnmounted(() => {
  if (spheresInstanceRef.value) {
    spheresInstanceRef.value.dispose();
  }
});
</script>

<template>
  <canvas ref="canvasRef" :class="['w-full', 'h-full', props.className]" />
</template>

<style scoped>
canvas {
  display: block;
}
</style>
