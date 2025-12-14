<template>
  <div class="brand-sov-chart relative w-full h-full min-h-[400px] overflow-hidden rounded-xl bg-[#F3F4F6] border border-slate-100">
    <!-- Info Panel -->
    <div 
      class="absolute top-5 right-5 z-20 bg-white/90 backdrop-blur-md border border-white/90 border-l-4 px-4 py-2 rounded-xl shadow-lg transition-colors duration-500 min-w-[140px]"
      ref="infoPanel"
      :style="{ borderLeftColor: currentBorderColor }"
    >
      <div class="text-[9px] font-bold text-gray-400 tracking-widest uppercase mb-1">Current Brand</div>
      <div class="flex flex-col">
        <span class="text-lg font-black text-gray-800 mb-0.5 font-sans leading-tight">{{ currentName }}</span>
        <div class="flex items-baseline gap-1.5">
          <span class="text-2xl font-black text-transparent bg-clip-text bg-gradient-to-r from-purple-500 to-indigo-400 font-sans">
            {{ displayValue }}
          </span>
          <span class="text-sm text-gray-600 font-bold">%</span>
        </div>
      </div>
    </div>

    <!-- Chart Container -->
    <div ref="chartContainer" class="w-full h-full"></div>

    <!-- Center Copyright (Breathing) -->
    <div class="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 font-black text-[#A78BFA] text-2xl pointer-events-none z-10 text-center whitespace-nowrap animate-breathe font-orbitron">
      O2 GEO
    </div>

    <!-- Tag -->
    <div class="absolute bottom-4 left-1/2 -translate-x-1/2 flex items-center gap-3 bg-white/60 px-5 py-2 rounded-full border border-purple-200/20 shadow-sm pointer-events-none">
      <div class="w-1.5 h-1.5 bg-purple-500 rounded-full animate-pulse shadow-[0_0_8px_#8B5CF6]"></div>
      <span class="text-[10px] font-bold tracking-[0.2em] text-purple-500 font-sans">O2 GEO STREAM</span>
      <div class="w-1.5 h-1.5 bg-purple-500 rounded-full animate-pulse shadow-[0_0_8px_#8B5CF6]"></div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted, watch, computed } from 'vue'
import Highcharts from 'highcharts'
import Highcharts3D from 'highcharts/highcharts-3d'

// Initialize 3D module
if (typeof Highcharts3D === 'function') {
  Highcharts3D(Highcharts)
}

export default {
  name: 'BrandSOVChart',
  props: {
    data: {
      type: Object, // { brandName: percentage } or similar
      default: () => ({})
    }
  },
  setup(props) {
    const chartContainer = ref(null)
    const infoPanel = ref(null)
    let chart = null
    const currentName = ref('--')
    const displayValue = ref('0')
    const currentBorderColor = ref('#8B5CF6')
    let autoPlayInterval = null

    // Transform props data to array format for Highcharts
    const chartData = computed(() => {
      if (!props.data || Object.keys(props.data).length === 0) return []
      
      const rawEntries = Object.entries(props.data).map(([name, val]) => ({ name, y: val }))
      // Sort descending
      rawEntries.sort((a, b) => b.y - a.y)
      
      // Take top 8, merge rest
      const top8 = rawEntries.slice(0, 8)
      const othersValue = rawEntries.slice(8).reduce((acc, cur) => acc + cur.y, 0)
      
      const finalData = [...top8]
      if (othersValue > 0) {
        finalData.push({ name: '其他品牌', y: othersValue, isOther: true })
      }
      
      const total = finalData.reduce((acc, cur) => acc + cur.y, 0)

      // Colors
      const glassColors = [
        'rgba(139, 92, 246, 0.9)', 
        'rgba(156, 115, 248, 0.85)',
        'rgba(167, 139, 250, 0.85)',
        'rgba(180, 160, 252, 0.85)',
        'rgba(196, 181, 253, 0.85)',
        'rgba(216, 180, 254, 0.85)',
        'rgba(233, 213, 255, 0.85)',
        'rgba(245, 243, 255, 0.85)'
      ]
      const otherColor = 'rgba(200, 200, 210, 0.2)'

      return finalData.map((item, index) => ({
        name: item.name,
        y: item.y,
        color: item.isOther ? otherColor : glassColors[index % glassColors.length],
        borderColor: item.isOther ? 'rgba(0,0,0,0)' : 'rgba(255, 255, 255, 0.5)',
        borderWidth: item.isOther ? 0 : 1,
        percentage: Math.round((item.y / total) * 100),
        sliced: false,
        selected: false
      }))
    })

    const animateValue = (start, end, duration) => {
      let startTimestamp = null
      const step = (timestamp) => {
        if (!startTimestamp) startTimestamp = timestamp
        const progress = Math.min((timestamp - startTimestamp) / duration, 1)
        const easeProgress = 1 - Math.pow(1 - progress, 3)
        displayValue.value = Math.floor(easeProgress * (end - start) + start).toString()
        if (progress < 1) window.requestAnimationFrame(step)
      }
      window.requestAnimationFrame(step)
    }

    const updatePanel = (name, percentValue, color) => {
      currentName.value = name
      animateValue(parseInt(displayValue.value) || 0, percentValue, 300)
      currentBorderColor.value = name === '其他品牌' ? '#9CA3AF' : color.replace('0.9', '1').replace('0.85', '1')
    }

    const startAutoPlay = (chartInstance) => {
      const c = chartInstance || chart
      if (!c || !c.series || !c.series[0]) return
      
      const points = c.series[0].points
      if (!points || points.length === 0) return

      let currentIndex = points.findIndex(p => p.selected)
      if (currentIndex === -1) {
        currentIndex = 0
        highlightIndex(0)
      }

      if (autoPlayInterval) clearInterval(autoPlayInterval)
      autoPlayInterval = setInterval(() => {
        currentIndex = (currentIndex + 1) % points.length
        highlightIndex(currentIndex)
      }, 3000)

      function highlightIndex(index) {
        if (!c || !c.series[0].points[index]) return
        const p = c.series[0].points[index]
        
        // Deselect all
        c.series[0].points.forEach(point => point.select(false, false))
        // Select current
        p.select(true, true)
        
        updatePanel(p.name, Math.round(p.percentage), p.color)
      }
    }

    const initChart = () => {
      if (!chartContainer.value || chartData.value.length === 0) return

      chart = Highcharts.chart(chartContainer.value, {
        chart: {
          type: 'pie',
          backgroundColor: 'transparent',
          options3d: {
            enabled: true,
            alpha: 45,
            beta: 0,
            depth: 55,
            viewDistance: 25
          },
          events: {
            load: function () {
              startAutoPlay(this)
            }
          }
        },
        title: { text: null },
        credits: { enabled: false },
        tooltip: { enabled: false }, // Use custom panel
        plotOptions: {
          pie: {
            size: '85%',
            innerSize: '65%',
            depth: 55,
            allowPointSelect: true,
            cursor: 'default',
            slicedOffset: 25,
            dataLabels: {
              enabled: true,
              formatter: function() {
                if (this.point.name === '其他品牌') return null
                return Math.round(this.percentage) + '%'
              },
              distance: 20,
              style: {
                color: '#333',
                fontSize: '14px',
                fontWeight: '900',
                fontFamily: 'SimHei, "Microsoft YaHei", sans-serif',
                textOutline: '3px contrast'
              },
              connectorShape: 'crookedLine',
              connectorColor: 'rgba(139, 92, 246, 0.4)'
            },
            point: {
              events: {
                click: function () { return false },
                mouseOver: function () {
                  if (autoPlayInterval) clearInterval(autoPlayInterval)
                  this.select(true, false)
                  updatePanel(this.name, Math.round(this.percentage), this.color)
                },
                mouseOut: function () {
                  startAutoPlay(this.series.chart)
                }
              }
            },
            shadow: false,
            states: {
              hover: { 
                brightness: 0.1,
                animation: { duration: 50 } 
              },
              select: { 
                brightness: 0.1,
                animation: { duration: 200 }
              }
            }
          }
        },
        series: [{
          name: 'SOV占比',
          data: chartData.value,
          borderColor: null
        }]
      })
    }

    watch(() => props.data, () => {
      if (chart) {
        chart.destroy()
      }
      initChart()
    }, { deep: true })

    onMounted(() => {
      initChart()
    })

    onUnmounted(() => {
      if (autoPlayInterval) clearInterval(autoPlayInterval)
      if (chart) chart.destroy()
    })

    return {
      chartContainer,
      infoPanel,
      currentName,
      displayValue,
      currentBorderColor
    }
  }
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Noto+Sans+SC:wght@300;400;700&display=swap');

.font-orbitron {
  font-family: 'Orbitron', sans-serif;
}

.animate-breathe {
  animation: breathe 4s infinite ease-in-out;
}

@keyframes breathe {
  0%, 100% { 
    opacity: 0.4; 
    transform: translate(-50%, -50%) scale(0.95); 
    text-shadow: 0 0 0px rgba(139, 92, 246, 0); 
  }
  50% { 
    opacity: 0.9; 
    transform: translate(-50%, -50%) scale(1.05); 
    text-shadow: 0 0 20px rgba(139, 92, 246, 0.6); 
  }
}
</style>
