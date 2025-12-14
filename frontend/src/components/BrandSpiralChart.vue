<template>
  <div class="brand-spiral-chart relative w-full h-full min-h-[500px] flex items-center justify-center bg-gradient-to-br from-slate-50 to-white overflow-hidden rounded-xl border border-slate-100">
    <div ref="chartContainer" class="w-full h-full absolute inset-0"></div>

    <!-- Title Overlay -->
    <div class="absolute top-6 left-8 pointer-events-none z-10">
      <h3 class="text-2xl font-bold text-slate-800 tracking-tight">{{ brandName }}</h3>
      <p class="text-sm text-slate-500 mt-1 uppercase tracking-widest">Brand Perception Spiral</p>
    </div>

    <!-- Tooltip -->
    <div ref="tooltip" class="absolute bottom-8 left-8 w-72 bg-white/95 backdrop-blur-md p-6 rounded-2xl shadow-xl border-l-4 border-purple-600 transition-all duration-300 opacity-0 pointer-events-none z-20 transform translate-y-4">
      <div class="text-lg font-bold text-slate-800 mb-2">{{ tooltipData.category }}</div>
      <div class="text-sm text-slate-600 leading-relaxed min-h-[3rem]">{{ tooltipData.desc }}</div>
      <div class="mt-4 pt-3 border-t border-slate-100 flex justify-between items-center">
        <span class="text-xs text-slate-400">认知热度</span>
        <span class="text-3xl font-bold text-purple-600 font-mono">{{ tooltipData.value }}</span>
      </div>
      <div class="absolute -right-2 -top-2 w-8 h-8 rounded-full bg-purple-100 flex items-center justify-center text-purple-600 text-xs font-bold shadow-sm">
        {{ tooltipData.group ? tooltipData.group[0] : '' }}
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, watch, onUnmounted } from 'vue'
import * as d3 from 'd3'

export default {
  name: 'BrandSpiralChart',
  props: {
    data: {
      type: Array,
      default: () => []
    },
    brandName: {
      type: String,
      default: 'Brand'
    }
  },
  setup(props) {
    const chartContainer = ref(null)
    const tooltip = ref(null)
    const tooltipData = ref({ category: '', desc: '', value: 0, group: '' })
    let resizeObserver = null

    const renderChart = () => {
      if (!chartContainer.value || !props.data || props.data.length === 0) return

      const container = chartContainer.value
      d3.select(container).selectAll('*').remove()

      const width = container.clientWidth
      const height = container.clientHeight
      const center = { x: width * 0.6, y: height / 2 } // 保持偏右构图
      const innerRadius = 40
      // 这里的 100 是为了给最外圈的文字留出足够的安全距离
      const maxRadius = Math.min(width, height) / 2 - 100

      const svg = d3.select(container).append('svg')
        .attr('width', width)
        .attr('height', height)
        .append('g')
        .attr('transform', `translate(${center.x},${center.y})`)

      const limitedData = [...props.data].slice(0, 15);
      const sortedData = limitedData.sort((a, b) => b.value - a.value)

      const angleScale = d3.scaleBand()
        .range([0, 2 * Math.PI])
        .align(0)
        .domain(sortedData.map(d => d.category))

      const radiusScale = d3.scaleLinear()
        .range([innerRadius, maxRadius])
        .domain([0, 100])

      const colorScale = d3.scaleSequential()
        .domain([40, 100])
        .interpolator(d3.interpolatePurples)

      // 背景网格
      const yTicks = radiusScale.ticks(5)
      svg.append('g')
        .attr('class', 'grid')
        .selectAll('circle')
        .data(yTicks)
        .join('circle')
        .attr('fill', 'none')
        .attr('stroke', '#e2e8f0')
        .attr('stroke-dasharray', '4 4')
        .attr('r', d => radiusScale(d))

      // 滤镜定义
      const defs = svg.append('defs')
      const filter = defs.append('filter')
        .attr('id', 'drop-shadow')
        .attr('height', '130%')
      filter.append('feGaussianBlur')
        .attr('in', 'SourceAlpha')
        .attr('stdDeviation', 3)
        .attr('result', 'blur')
      filter.append('feOffset')
        .attr('in', 'blur')
        .attr('dx', 2)
        .attr('dy', 2)
        .attr('result', 'offsetBlur')
      const feMerge = filter.append('feMerge')
      feMerge.append('feMergeNode').attr('in', 'offsetBlur')
      feMerge.append('feMergeNode').attr('in', 'SourceGraphic')

      // 绘制条形
      const bars = svg.append('g')
        .selectAll('path')
        .data(sortedData)
        .join('path')
        .attr('class', 'bar')
        .attr('fill', d => colorScale(d.value))
        .attr('d', d3.arc() // 初始状态 d
          .innerRadius(innerRadius)
          .outerRadius(innerRadius)
          .startAngle(d => angleScale(d.category))
          .endAngle(d => angleScale(d.category) + angleScale.bandwidth())
          .padAngle(0.02)
          .padRadius(innerRadius)
          .cornerRadius(4)
        )
        .style('cursor', 'pointer')
        .style('transition', 'all 0.3s ease')

      bars.transition()
        .duration(1200)
        .delay((d, i) => i * 40)
        .attrTween('d', function(d) {
          const i = d3.interpolate(innerRadius, radiusScale(d.value))
          return t => d3.arc()
            .innerRadius(innerRadius)
            .outerRadius(i(t))
            .startAngle(angleScale(d.category))
            .endAngle(angleScale(d.category) + angleScale.bandwidth())
            .padAngle(0.02)
            .padRadius(innerRadius)
            .cornerRadius(4)()
        })

      /** 修复部分的开始 **/
      svg.append('g')
        .selectAll('text')
        .data(sortedData)
        .join('text')
        .attr('class', 'label-text')
        .attr('text-anchor', d => {
          // 计算角度（度数），-90 是为了修正 D3 的起始角度
          const angle = (angleScale(d.category) + angleScale.bandwidth() / 2) * 180 / Math.PI - 90;
          // 如果角度在左半边（>90 或 <-90），文字翻转，此时需要用 end 对齐（看起来是向左对齐）
          // 否则用 start 对齐（看起来是向右对齐）
          return (angle > 90 || angle < -90) ? "end" : "start";
        })
        .attr('dominant-baseline', 'middle') // 垂直居中
        .attr('transform', d => {
          const angleRad = angleScale(d.category) + angleScale.bandwidth() / 2;
          const angleDeg = angleRad * 180 / Math.PI - 90;
          // 距离图块末端 +10px
          const r = radiusScale(d.value) + 10;
          // 旋转角度 -> 沿X轴平移到半径距离 -> 如果在左边则翻转文字
          return `rotate(${angleDeg}) translate(${r},0) ${angleDeg > 90 || angleDeg < -90 ? 'rotate(180)' : ''}`;
        })
        .text(d => d.category)
        .style('font-size', '12px')
        .style('fill', '#64748b')
        .style('font-weight', '500')
        .style('opacity', 0)
        .style('pointer-events', 'none')
        .transition()
        .delay((d, i) => i * 40 + 600)
        .style('opacity', 1)
      /** 修复部分的结束 **/

      const centerGroup = svg.append('g')

      centerGroup.append('circle')
        .attr('r', innerRadius - 10)
        .attr('fill', 'white')
        .style('filter', 'drop-shadow(0 0 15px rgba(100,100,200,0.15))')

      bars.on('mouseover', function(event, d) {
        d3.selectAll('.bar').style('opacity', 0.3)
        d3.select(this)
          .style('opacity', 1)
          .style('filter', 'url(#drop-shadow)')

        tooltipData.value = d
        if (tooltip.value) {
            tooltip.value.style.opacity = '1'
            tooltip.value.style.transform = 'translateY(0)'
            tooltip.value.style.borderLeftColor = colorScale(d.value)
        }

      }).on('mouseout', function() {
        d3.selectAll('.bar').style('opacity', 1).style('filter', null)
        if (tooltip.value) {
            tooltip.value.style.opacity = '0'
            tooltip.value.style.transform = 'translateY(16px)'
        }
      })
    }

    watch(() => props.data, renderChart, { deep: true })

    onMounted(() => {
      renderChart()
      resizeObserver = new ResizeObserver(() => {
        renderChart()
      })
      resizeObserver.observe(chartContainer.value)
    })

    onUnmounted(() => {
      if (resizeObserver) resizeObserver.disconnect()
    })

    return {
      chartContainer,
      tooltip,
      tooltipData
    }
  }
}
</script>
