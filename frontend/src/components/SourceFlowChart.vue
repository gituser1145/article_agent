<!-- components/SourceFlowChart.vue -->
<template>
  <div class="flow-chart-wrapper">
    <header class="chart-header">
      <h1 class="text-xl font-bold text-slate-800">大模型 LLM 信源流量溯源</h1>
      <div class="subtitle">
        MEDIA SOURCES (信源)
        <span class="mx-4 text-slate-300">——— DATA STREAM GEO FLOW ———</span>
        AI MODELS (模型)
      </div>
    </header>

    <div ref="containerRef" class="flow-container" :style="{ transform: `scale(${scale})` }">
      <!-- 左侧：来源 -->
      <div
        class="column left-col"
        ref="sourcesListRef"
        @scroll="handleScroll"
      >
        <div
          v-for="(source, index) in uniqueSources"
          :key="source"
          class="item source-item"
          :class="{ 'highlight-source': isHighlightSource(source) }"
          :data-name="source"
          :style="{
            color: getColor(index),
            borderRight: `3px solid ${getColor(index)}`
          }"
        >
          {{ source }}
          <div
            class="anchor"
            :style="{ backgroundColor: getColor(index), borderColor: getColor(index) }"
          ></div>
        </div>
      </div>

      <!-- 中间：SVG 连线层 -->
      <svg ref="svgLayerRef" class="svg-layer">
        <defs>
          <!-- 增强版发光滤镜 -->
          <filter id="flow-glow" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="3" result="coloredBlur"/>
            <feMerge>
              <feMergeNode in="coloredBlur"/>
              <feMergeNode in="SourceGraphic"/>
            </feMerge>
          </filter>
        </defs>
        <g v-for="(line, idx) in lines" :key="idx" class="connection-group">
          <!-- 底层虚线 -->
          <path
            :d="line.d"
            class="base-line"
            :stroke="line.color"
            :stroke-width="line.width"
          />
          <!-- 顶层流光线 -->
          <path
            :d="line.d"
            class="flow-line"
            stroke="rgba(255, 255, 255, 0.75)"
            :style="{
              color: line.color,
              filter: 'url(#flow-glow)',
              strokeWidth: line.width,
              strokeDasharray: line.dashArray,
              strokeDashoffset: line.dashOffset,
              animationDuration: line.duration
            }"
          >
            <title>{{ line.title }}</title>
          </path>
        </g>
      </svg>

      <!-- 右侧：模型 -->
      <div
        class="column right-col"
        ref="modelsListRef"
        @scroll="handleScroll"
      >
        <div
          v-for="model in uniqueModels"
          :key="model"
          class="item model-item"
          :data-name="model"
        >
          <div class="anchor"></div>
          {{ model }}
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, watch, onUnmounted } from 'vue';

// 接收父组件传递的数据
const props = defineProps({
  data: {
    type: [Array, Object],
    default: () => []
  }
});

// 响应式状态
const containerRef = ref(null);
const sourcesListRef = ref(null);
const modelsListRef = ref(null);
const svgLayerRef = ref(null);
const scale = ref(1);
const lines = ref([]);

// 配置缩放范围
const MIN_SCALE = 0.8; // 最小缩放（比如缩小到 0.5 倍）
const MAX_SCALE = 1.2; // 最大缩放（比如放大到 3.0 倍）

// 颜色配置
const colors = [
  '#e11d48', '#d97706', '#65a30d', '#059669', '#0891b2',
  '#2563eb', '#7c3aed', '#c026d3', '#db2777', '#dc2626',
  '#ea580c', '#ca8a04', '#16a34a', '#0d9488', '#4f46e5'
];

// 数据标准化
const normalizedData = computed(() => {
  const raw = props.data;
  if (!raw) return [];
  const result = [];

  // 1. 确保是数组
  const dataList = Array.isArray(raw) ? raw : [];

  // 2. 遍历数组进行转换
  dataList.forEach(item => {
    // 检查是否符合新格式: { name: "xxx", value: { ... } }
    if (item.name && item.value && typeof item.value === 'object') {
      const sourceName = item.name; // 提取信源名称 (如 "携程旅行")
      const targetDict = item.value; // 提取目标字典 (如 {"元宝": 51, "Kimi": 23})

      // 遍历 value 字典中的每一个模型
      Object.keys(targetDict).forEach(modelName => {
        result.push({
          source: sourceName,       // 左侧：携程旅行
          target: modelName,        // 右侧：元宝
          value: Number(targetDict[modelName]) // 数值：51
        });
      });
    }
    // 兼容逻辑：如果已经是标准格式 { source, target, value }，直接保留
    else if (item.source && item.target && item.value) {
      result.push(item);
    }
  });
  return result;
});

// 计算属性：去重后的源和模型
const uniqueSources = computed(() => [...new Set(normalizedData.value.map(d => d.source))]);
const uniqueModels = computed(() => [...new Set(normalizedData.value.map(d => d.target))]);

// 辅助：高亮特定来源
const isHighlightSource = (name) => ['微信公众号', '抖音', '今日头条'].includes(name);
const getColor = (index) => colors[index % colors.length];

// 核心绘制逻辑
const drawConnections = () => {
  if (!containerRef.value || !sourcesListRef.value || !modelsListRef.value) return;

  const computedLines = [];
  const containerRect = containerRef.value.getBoundingClientRect();
  const currentScale = scale.value;

  normalizedData.value.forEach(data => {
    // 通过 data-name 查找 DOM 元素
    // 注意：我们在 Vue 中不直接操作 DOM，但这里为了获取精确布局位置，需要访问 element
    const sourceEl = sourcesListRef.value.querySelector(`.item[data-name="${data.source}"]`);
    const targetEl = modelsListRef.value.querySelector(`.item[data-name="${data.target}"]`);

    if (sourceEl && targetEl) {
      const sourceAnchor = sourceEl.querySelector('.anchor').getBoundingClientRect();
      const targetAnchor = targetEl.querySelector('.anchor').getBoundingClientRect();

      // 计算相对坐标
      const startX = (sourceAnchor.left - containerRect.left) / currentScale + (sourceAnchor.width / 2 / currentScale);
      const startY = (sourceAnchor.top - containerRect.top) / currentScale + (sourceAnchor.height / 2 / currentScale);
      const endX = (targetAnchor.left - containerRect.left) / currentScale + (targetAnchor.width / 2 / currentScale);
      const endY = (targetAnchor.top - containerRect.top) / currentScale + (targetAnchor.height / 2 / currentScale);

      // 贝塞尔曲线控制点
      const deltaX = endX - startX;
      const cp1X = startX + deltaX * 0.6;
      const cp1Y = startY;
      const cp2X = endX - deltaX * 0.6;
      const cp2Y = endY;
      const pathData = `M ${startX} ${startY} C ${cp1X} ${cp1Y}, ${cp2X} ${cp2Y}, ${endX} ${endY}`;

      // 线宽和动画速度计算
      const baseWidth = 1.5;
      const maxWidth = 10;
      const normalizedWidth = Math.min(maxWidth, Math.max(baseWidth, Math.log(data.value) * 2));

      const slowLimit = 3.0;
      const fastLimit = 0.8;
      const duration = Math.max(fastLimit, slowLimit - (Math.log(data.value) / Math.log(120)) * (slowLimit - fastLimit));

      const dotSize = Math.max(20, normalizedWidth * 8);
      const gapSize = Math.max(150, 400 - data.value * 2);

      // 获取来源颜色
      const sourceIndex = uniqueSources.value.indexOf(data.source);
      const lineColor = getColor(sourceIndex);

      computedLines.push({
        d: pathData,
        color: lineColor,
        width: normalizedWidth,
        duration: `${duration}s`,
        dashArray: `${dotSize} ${gapSize}`,
        dashOffset: gapSize + dotSize,
        title: `${data.source} -> ${data.target}: ${data.value}次`
      });
    }
  });

  lines.value = computedLines;
};

// 事件处理
const handleScroll = () => {
  // 使用 requestAnimationFrame 优化滚动重绘
  requestAnimationFrame(drawConnections);
};

const handleWheel = (e) => {
  // 防止页面跟随滚动
  if(e.target.closest('.flow-container')) {
     e.preventDefault();
  }
  // 计算缩放增量 (0.001 是灵敏度，可以根据需要调整)
  const delta = e.deltaY * -0.001;

  // 计算预期的新缩放值
  let newScale = scale.value + delta;
  // 【核心逻辑】限制范围：如果小于最小，取最小；如果大于最大，取最大
  if (newScale < MIN_SCALE) newScale = MIN_SCALE;
  if (newScale > MAX_SCALE) newScale = MAX_SCALE;
  // 更新缩放值
  scale.value = newScale;

  // 触发重绘连接线（保持连线位置正确）
  nextTick(drawConnections);
};

// 生命周期与监听
let resizeObserver = null;

onMounted(() => {
  // 初始绘制
  nextTick(() => {
    drawConnections();
  });

  // 监听容器尺寸变化 (比 window resize 更精确)
  resizeObserver = new ResizeObserver(() => {
    drawConnections();
  });
  if (containerRef.value) {
    resizeObserver.observe(containerRef.value);
    containerRef.value.addEventListener('wheel', handleWheel, { passive: false });
  }
});

onUnmounted(() => {
  if (resizeObserver) resizeObserver.disconnect();
  if (containerRef.value) {
    containerRef.value.removeEventListener('wheel', handleWheel);
  }
});

// 监听数据变化
watch(() => props.data, () => {
  nextTick(drawConnections);
}, { deep: true });

</script>

<style scoped>
/* 这里移除了 Tailwind 依赖，转为原生 CSS 以确保独立性 */
.flow-chart-wrapper {
  font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif;
  background-color: #f8fafc;
  color: #334155;
  position: relative;
  width: 100%;
  height: 600px; /* 或者根据需要自适应 */
  overflow: hidden;
  border-radius: 8px;
  border: 1px solid #e2e8f0;
  display: flex;
  flex-direction: column;
}

.chart-header {
  text-align: center;
  padding: 16px 0;
  background: #fff;
  border-bottom: 1px solid #f1f5f9;
  z-index: 10;
  flex-shrink: 0;
}

h1 {
  font-weight: 800;
  color: #1e293b;
  margin: 0 0 4px 0;
  font-size: 20px;
  letter-spacing: 1px;
}

.subtitle {
  font-size: 12px;
  color: #64748b;
}
.subtitle span {
  margin: 0 1rem;
  color: #cbd5e1;
}

.flow-container {
  position: relative;
  flex-grow: 1;
  width: 98%;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  align-items: stretch;
  padding: 20px 40px;
  box-sizing: border-box;
  transform-origin: center top;
  transition: transform 0.1s ease-out;
}

.column {
  display: flex;
  flex-direction: column;
  z-index: 2;
  overflow-y: auto;
  padding: 10px 0;
  /* 隐藏滚动条 */
  scrollbar-width: none;
  -ms-overflow-style: none;
}
.column::-webkit-scrollbar { display: none; }

.left-col {
  width: auto;
  min-width: 100px;
  max-width: 300px;
  justify-content: center; /* 垂直居中对齐列表 */
  align-items: stretch;
}

.right-col {
  width: 140px;
  justify-content: center;
}

.item {
  background: white;
  border-radius: 6px;
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
  font-weight: 600;
  position: relative;
  display: flex;
  align-items: center;
  transition: all 0.3s;
  cursor: default;
  flex-shrink: 0;
  border: 1px solid rgba(0,0,0,0.05);
}

.item:hover {
  transform: scale(1.05);
  box-shadow: 0 6px 12px rgba(0,0,0,0.1);
  z-index: 100;
  border-color: rgba(0,0,0,0.2);
}

.source-item {
  justify-content: flex-end;
  padding: 6px 12px 6px 10px;
  margin: 3px 0;
  font-size: 12px;
  margin-right: 5px;
  min-height: 28px;
  white-space: nowrap;
}

.source-item.highlight-source {
  /* border-right 由 style 动态控制 */
  background-color: #f0f9ff;
}

.model-item {
  justify-content: flex-start;
  padding: 12px;
  padding-left: 22px;
  margin: 8px 0;
  margin-left: 10px;
  background-color: #f8fafc;
  border-left: 3px solid #64748b;
  color: #334155;
  height: 50px;
  font-size: 14px;
}

.anchor {
  width: 6px;
  height: 6px;
  background-color: #94a3b8;
  border-radius: 50%;
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  border: 1px solid #fff;
  box-shadow: 0 0 0 1px rgba(0,0,0,0.1);
  z-index: 20;
}

.left-col .anchor { right: -3px; }
.right-col .anchor { left: -5px; background-color: #64748b; }

.svg-layer {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 1;
  pointer-events: none;
}

/* 动画 Keyframes */
@keyframes dashFlow {
  to { stroke-dashoffset: 0; }
}

.base-line {
  fill: none;
  stroke-linecap: round;
  stroke-dasharray: 2, 4; /* 细腻虚线 */
  opacity: 0.15;
  transition: opacity 0.3s;
}

.flow-line {
  fill: none;
  stroke-linecap: round;
  animation-name: dashFlow;
  animation-timing-function: linear;
  animation-iteration-count: infinite;
  opacity: 0.9;
  mix-blend-mode: screen; /* 混合模式 */
}

.connection-group:hover .base-line {
  opacity: 0.4 !important;
}

/* 使用 :deep() 确保 svg 内部元素的样式生效（虽然此处未全用组件库，但保险起见） */
.connection-group:hover .flow-line {
  /* filter 在 inline style 中定义了 */
  stroke-width: 4px !important;
  opacity: 1;
}

.zoom-hint {
  position: absolute;
  bottom: 20px;
  right: 20px;
  background: rgba(255,255,255,0.8);
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 12px;
  color: #666;
  pointer-events: none;
  z-index: 50;
  box-shadow: 0 2px 5px rgba(0,0,0,0.1);
  backdrop-filter: blur(4px);
}
</style>
