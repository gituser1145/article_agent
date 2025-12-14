<template>
  <div class="brand-mentions-chart relative w-full h-full min-h-[400px] overflow-hidden rounded-xl bg-white border border-slate-100">
    <!-- Info Panel -->
    <div 
      class="absolute top-5 right-5 z-20 bg-white/90 backdrop-blur-md border border-white/90 border-l-4 border-l-[#A78BFA] px-6 py-3 rounded-2xl shadow-lg transition-all duration-300"
      ref="infoPanel"
    >
      <div class="text-[10px] font-bold text-gray-400 tracking-widest uppercase mb-1">Brand AI Data</div>
      <div class="flex flex-col">
        <span class="text-xl font-black text-gray-800 mb-1 font-sans">{{ currentName }}</span>
        <div class="flex items-baseline gap-2">
          <span class="text-3xl font-black text-transparent bg-clip-text bg-gradient-to-r from-purple-600 to-indigo-500 font-sans">
            {{ displayValue }}
          </span>
          <span class="text-xs text-gray-500 font-bold">Mentions</span>
        </div>
      </div>
    </div>

    <!-- Chart Container -->
    <div ref="chartContainer" class="w-full h-full"></div>

    <!-- Tag -->
    <div class="absolute bottom-4 left-1/2 -translate-x-1/2 flex items-center gap-3 bg-white/60 px-5 py-2 rounded-full border border-purple-200/50 shadow-sm pointer-events-none">
      <div class="w-1.5 h-1.5 bg-purple-500 rounded-full animate-pulse shadow-[0_0_8px_#8B5CF6]"></div>
      <span class="text-[10px] font-bold tracking-[0.2em] text-purple-500 font-sans">AI MENTIONS RANK</span>
      <div class="w-1.5 h-1.5 bg-purple-500 rounded-full animate-pulse shadow-[0_0_8px_#8B5CF6]"></div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted, watch, computed } from 'vue'
import * as echarts from 'echarts'

export default {
  name: 'BrandMentionsChart',
  props: {
    data: {
      type: Object, // { brandName: count }
      default: () => ({})
    }
  },
  setup(props) {
    const chartContainer = ref(null)
    const infoPanel = ref(null)
    let myChart = null
    const currentName = ref('--')
    const displayValue = ref('--')
    const barWidth = 24
    let selectedIndex = -1

    // Transform props data to array format
    const chartData = computed(() => {
      if (!props.data) return []
      return Object.entries(props.data)
        .map(([name, value]) => ({ name, value }))
        .sort((a, b) => b.value - a.value)
        .slice(0, 10)
    })

    const getPurpleColor = (index, total) => {
      const ratio = index / (total - 1 || 1)
      const hue = 262
      const saturation = 75 - 10 * ratio
      const lightness = 60 + 22 * ratio
      
      return {
        base: `hsl(${hue}, ${saturation}%, ${lightness}%)`,
        light: `hsl(${hue}, ${saturation}%, ${lightness + 12}%)`,
        dark: `hsl(${hue}, ${saturation}%, ${lightness - 8}%)`
      }
    }

    const selectedPurple = {
      base: '#6D28D9',
      light: '#8B5CF6',
      dark: '#5B21B6'
    }

    const getBodyGradient = (index, isSelected, total) => {
      const colors = isSelected ? selectedPurple : getPurpleColor(index, total)
      return {
        type: 'linear', x: 0, y: 0, x2: 1, y2: 0,
        colorStops: [
          { offset: 0, color: colors.dark },
          { offset: 0.3, color: colors.base },
          { offset: 0.5, color: colors.light },
          { offset: 0.8, color: colors.base },
          { offset: 1, color: colors.dark }
        ]
      }
    }

    const getTopGradient = (index, isSelected, total) => {
      const colors = isSelected ? selectedPurple : getPurpleColor(index, total)
      return {
        type: 'linear', x: 0, y: 0, x2: 0, y2: 1,
        colorStops: [
          { offset: 0, color: '#ffffff' },
          { offset: 0.3, color: colors.light },
          { offset: 1, color: colors.base }
        ]
      }
    }

    const getBottomColor = (index, isSelected, total) => {
      const colors = isSelected ? selectedPurple : getPurpleColor(index, total)
      return colors.dark
    }

    const animateValue = (start, end, duration) => {
      let startTimestamp = null
      const step = (timestamp) => {
        if (!startTimestamp) startTimestamp = timestamp
        const progress = Math.min((timestamp - startTimestamp) / duration, 1)
        const easeProgress = 1 - Math.pow(1 - progress, 4)
        displayValue.value = Math.floor(easeProgress * (end - start) + start).toLocaleString()
        if (progress < 1) window.requestAnimationFrame(step)
      }
      window.requestAnimationFrame(step)
    }

    const initChart = () => {
      if (!chartContainer.value) return
      
      myChart = echarts.init(chartContainer.value)
      
      const xData = chartData.value.map(item => item.name)
      const yData = chartData.value.map(item => item.value)
      const total = chartData.value.length

      const option = {
        backgroundColor: 'transparent',
        grid: {
          top: '15%',
          bottom: '15%',
          left: '5%',
          right: '5%',
          containLabel: true
        },
        tooltip: { show: false },
        xAxis: {
          data: xData,
          axisTick: { show: false },
          axisLine: { show: false },
          axisLabel: {
            interval: 0,
            margin: 15,
            color: '#9CA3AF',
            fontSize: 10,
            fontWeight: 'bold',
            fontFamily: '"Noto Sans SC", sans-serif',
            formatter: (value) => {
              // Only split if name is long, otherwise keep
              return value.length > 4 ? value.substring(0, 4) + '..' : value
            }
          }
        },
        yAxis: {
          show: true,
          splitLine: {
            show: true,
            lineStyle: {
              color: 'rgba(167, 139, 250, 0.1)',
              width: 1,
              type: 'dashed'
            }
          },
          axisLine: { show: false },
          axisLabel: {
            color: '#9CA3AF',
            fontWeight: 'bold',
            fontSize: 10,
            fontFamily: 'Inter'
          }
        },
        series: [
          // 1. Shadow/Projection
          {
            z: 1,
            type: 'pictorialBar',
            symbol: 'circle',
            symbolSize: [barWidth * 1.6, 10],
            symbolOffset: [0, 12],
            itemStyle: {
              color: {
                type: 'radial', x: 0.5, y: 0.5, r: 0.5,
                colorStops: [
                  { offset: 0, color: 'rgba(167, 139, 250, 0.15)' },
                  { offset: 0.8, color: 'rgba(167, 139, 250, 0.02)' },
                  { offset: 1, color: 'rgba(0,0,0,0)' }
                ]
              }
            },
            data: yData,
            silent: true,
            animationDuration: 1000
          },
          // 2. Bottom Face
          {
            z: 2,
            type: 'pictorialBar',
            symbolSize: [barWidth, 10],
            symbolOffset: [0, 5],
            itemStyle: {
              color: (params) => getBottomColor(params.dataIndex, params.dataIndex === selectedIndex, total)
            },
            data: yData,
            animationDuration: 1000
          },
          // 3. Body Bar
          {
            z: 3,
            type: 'bar',
            barWidth: barWidth,
            itemStyle: {
              color: (params) => getBodyGradient(params.dataIndex, params.dataIndex === selectedIndex, total),
              borderRadius: [0, 0, 2, 2] // Slight radius at bottom
            },
            data: yData,
            animationDuration: 1000,
            animationEasing: 'cubicOut'
          },
          // 4. Top Face
          {
            z: 4,
            type: 'pictorialBar',
            symbolSize: [barWidth, 10],
            symbolOffset: [0, -5],
            symbolPosition: 'end',
            itemStyle: {
              color: (params) => getTopGradient(params.dataIndex, params.dataIndex === selectedIndex, total),
              shadowBlur: (params) => params.dataIndex === selectedIndex ? 20 : 5,
              shadowColor: (params) => params.dataIndex === selectedIndex ? 'rgba(109, 40, 217, 0.4)' : 'rgba(255, 255, 255, 0.5)',
              shadowOffsetY: (params) => params.dataIndex === selectedIndex ? -2 : 0
            },
            data: yData,
            animationDuration: 1000,
            animationEasing: 'cubicOut'
          }
        ]
      }

      myChart.setOption(option)

      myChart.on('click', (params) => {
        selectedIndex = params.dataIndex
        myChart.setOption({
          series: [
            {}, 
            { itemStyle: { color: (p) => getBottomColor(p.dataIndex, p.dataIndex === selectedIndex, total) } },
            { itemStyle: { color: (p) => getBodyGradient(p.dataIndex, p.dataIndex === selectedIndex, total) } },
            { 
              itemStyle: { 
                color: (p) => getTopGradient(p.dataIndex, p.dataIndex === selectedIndex, total),
                shadowBlur: (p) => p.dataIndex === selectedIndex ? 20 : 5,
                shadowColor: (p) => p.dataIndex === selectedIndex ? 'rgba(109, 40, 217, 0.4)' : 'rgba(255, 255, 255, 0.5)',
                shadowOffsetY: (p) => p.dataIndex === selectedIndex ? -2 : 0
              } 
            }
          ]
        })
        
        currentName.value = params.name
        animateValue(parseInt(displayValue.value.replace(/,/g, '')) || 0, params.value, 600)
        
        // Jiggle effect
        if(infoPanel.value) {
          infoPanel.value.style.transform = "scale(0.98)"
          setTimeout(() => {
            if(infoPanel.value) infoPanel.value.style.transform = "scale(1)"
          }, 100)
        }
      })

      myChart.getZr().on('click', (event) => {
        if (!event.target) {
          selectedIndex = -1
          // Reset styles
          myChart.setOption({
             series: [
                {}, 
                { itemStyle: { color: (p) => getBottomColor(p.dataIndex, false, total) } },
                { itemStyle: { color: (p) => getBodyGradient(p.dataIndex, false, total) } },
                { 
                  itemStyle: { 
                    color: (p) => getTopGradient(p.dataIndex, false, total),
                    shadowBlur: 5, shadowColor: 'rgba(255, 255, 255, 0.5)', shadowOffsetY: 0
                  } 
                }
              ]
          })
        }
      })

      // Init Default Selection (Top 1)
      if (chartData.value.length > 0) {
        currentName.value = chartData.value[0].name
        animateValue(0, chartData.value[0].value, 1500)
      }
    }

    watch(() => props.data, () => {
      if (myChart) {
        myChart.dispose()
      }
      initChart()
    }, { deep: true })

    onMounted(() => {
      initChart()
      window.addEventListener('resize', handleResize)
    })

    const handleResize = () => {
      myChart && myChart.resize()
    }

    onUnmounted(() => {
      window.removeEventListener('resize', handleResize)
      myChart && myChart.dispose()
    })

    return {
      chartContainer,
      infoPanel,
      currentName,
      displayValue
    }
  }
}
</script>
