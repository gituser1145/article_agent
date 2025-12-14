<template>
  <div ref="chartContainer" class="treemap-chart-container"></div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue';
import * as echarts from 'echarts';

const props = defineProps({
  data: {
    type: Array,
    default: () => []
  },
  topN: {
    type: Number,
    default: 15
  },
  title: {
    type: String,
    default: '信源分布分析'
  },
  height: {
    type: Number,
    default: 600
  }
});

const chartContainer = ref(null);
let chartInstance = null;

/**
 * 转换数据为树状图格式
 */
function transformToTreemapData(data, topN) {
  const total = data.reduce((sum, item) => sum + item.value, 0);
  const topData = data.slice(0, topN);
  const otherData = data.slice(topN);
  const otherValue = otherData.reduce((sum, item) => sum + item.value, 0);

  const children = [
    ...topData.map((item) => ({
      name: item.name,
      value: item.value,
      percentage: ((item.value / total) * 100).toFixed(1),
    })),
  ];

  // if (otherValue > 0) {
  //   children.push({
  //     name: '其他信源',
  //     value: otherValue,
  //     percentage: ((otherValue / total) * 100).toFixed(1),
  //   });
  // }

  return {
    name: '所有信源',
    children,
    total,
  };
}

/**
 * 初始化图表
 */
function initChart() {
  if (!chartContainer.value) return;

  // 初始化ECharts实例
  if (!chartInstance) {
    chartInstance = echarts.init(chartContainer.value, null, {
      renderer: 'canvas',
    });
  }

  // 转换数据
  const transformed = transformToTreemapData(props.data, props.topN);
  const total = transformed.total;

  // 配置选项
  const option = {
    title: {
      show: false,
      text: props.title,
      left: 'center',
      top: 10,
      textStyle: {
        fontSize: 24,
        fontWeight: 'bold',
        color: '#333',
      },
    },
    tooltip: {
      show: false,
      formatter: function (params) {
        if (params.componentSubType === 'treemap') {
          const value = params.value;
          const percentage = ((value / total) * 100).toFixed(1);
          return `<div style="padding: 8px; font-size: 14px;">
            <strong>${params.name}</strong><br/>
            命中次数: <strong>${value}</strong><br/>
            占比: <strong>${percentage}%</strong>
          </div>`;
        }
        return params.name;
      },
    },
    series: [
      {
        type: 'treemap',
        data: transformed.children,
        top: 80,
        bottom: 20,
        left: 20,
        right: 20,
        breadcrumb: {
          show: false,
        },
        label: {
          show: true,
          formatter: function (params) {
            const name = params.name;
            const value = params.value;
            const percentage = ((value / total) * 100).toFixed(1);
            return `${name}`;
          },
          fontSize: 20,
          fontWeight: 'bold',
          color: '#fff',
        },
        itemStyle: {
          borderColor: '#fff',
          borderWidth: 2,
        },
        levels: [
          {
            itemStyle: {
              borderColor: '#fff',
              borderWidth: 2,
              gapWidth: 2,
            },
          },
          {
            colorMappingBy: 'value',
            itemStyle: {
              borderColor: '#fff',
              borderWidth: 2,
              gapWidth: 2,
            },
            colorSaturation: [0.35, 0.5, 0.15],
          },
        ],
        colorBy: 'value'
      },
    ],
  };

  // 设置选项
  chartInstance.setOption(option);
}

/**
 * 处理窗口大小改变
 */
function handleResize() {
  chartInstance?.resize();
}

/**
 * 生命周期钩子
 */
onMounted(() => {
  initChart();
  window.addEventListener('resize', handleResize);
});

onUnmounted(() => {
  window.removeEventListener('resize', handleResize);
  if (chartInstance) {
    chartInstance.dispose();
    chartInstance = null;
  }
});

/**
 * 监听props变化
 */
watch(
  () => [props.data, props.topN, props.title],
  () => {
    initChart();
  },
  { deep: true }
);
</script>

<style scoped>
.treemap-chart-container {
  width: 100%;
  height: 500px;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}
</style>
