<template>
  <div class="report-visualization">
    <!-- KPI 指标卡片 -->
    <section class="kpi-section">
      <h2 class="section-title">
        <i class="fas fa-chart-line"></i>
        关键指标概览
      </h2>
      <div class="kpi-grid">
        <div class="kpi-card">
          <div class="kpi-icon" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
            <i class="fas fa-hashtag"></i>
          </div>
          <div class="kpi-content">
            <h3 class="kpi-title">总提及次数</h3>
            <p class="kpi-value">{{ aggregatedStats.total_mentions || 0 }}</p>
            <p class="kpi-subtitle">所有品牌累计提及</p>
          </div>
        </div>

        <div class="kpi-card">
          <div class="kpi-icon" style="background: linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%);">
            <i class="fas fa-user-tag"></i>
          </div>
          <div class="kpi-content">
            <h3 class="kpi-title">品牌提及次数</h3>
            <p class="kpi-value">{{ aggregatedStats.my_brand_mentions || 0 }}</p>
            <p class="kpi-subtitle">我的品牌提及统计</p>
          </div>
        </div>
        
        <div class="kpi-card">
          <div class="kpi-icon" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
            <i class="fas fa-question-circle"></i>
          </div>
          <div class="kpi-content">
            <h3 class="kpi-title">分析问题数</h3>
            <p class="kpi-value">{{ aggregatedStats.analyzed_questions || 0 }}</p>
            <p class="kpi-subtitle">深度分析维度</p>
          </div>
        </div>
        
        <div class="kpi-card">
          <div class="kpi-icon" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
            <i class="fas fa-robot"></i>
          </div>
          <div class="kpi-content">
            <h3 class="kpi-title">模型数量</h3>
            <p class="kpi-value">{{ aggregatedStats.analyzed_models || 0 }}</p>
            <p class="kpi-subtitle">多模型综合分析</p>
          </div>
        </div>
        
        <div class="kpi-card">
          <div class="kpi-icon" style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);">
            <i class="fas fa-check-circle"></i>
          </div>
          <div class="kpi-content">
            <h3 class="kpi-title">模型一致性</h3>
            <p class="kpi-value">{{ formatConsistency(aggregatedStats.model_consistency) }}</p>
            <p class="kpi-subtitle">数据可靠性指标</p>
          </div>
        </div>
        
        <div class="kpi-card">
          <div class="kpi-icon" style="background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);">
            <i class="fas fa-building"></i>
          </div>
          <div class="kpi-content">
            <h3 class="kpi-title">品牌数量</h3>
            <p class="kpi-value">{{ aggregatedStats.brands_analyzed || 0 }}</p>
            <p class="kpi-subtitle">竞品对比分析</p>
          </div>
        </div>
      </div>
    </section>

    <!-- 简要报告 -->
    <section class="summary-section">
      <h2 class="section-title">
        <i class="fas fa-file-alt"></i>
        简要报告
      </h2>
      <div class="summary-card">
        <div class="summary-content">
          {{ visualizationData.report_summary || '暂无简要报告' }}
        </div>
      </div>
    </section>

    <!-- Top3长尾关键词 (MOVED HERE) -->
<!--    <section class="top-keywords-section">-->
<!--      <div class="chart-card full-width">-->
<!--        <h3 class="chart-title">-->
<!--          <i class="fas fa-key"></i>-->
<!--          Top3 长尾关键词-->
<!--        </h3>-->
<!--        <div class="top-keywords-container">-->
<!--          <div-->
<!--            v-for="(keyword, index) in topKeywords"-->
<!--            :key="index"-->
<!--            class="keyword-item"-->
<!--          >-->
<!--            <div class="keyword-content">-->
<!--              <span class="keyword-prefix">Q:</span>-->
<!--              <span class="keyword-text">{{ keyword }}</span>-->
<!--            </div>-->
<!--            <div class="keyword-rank">-->
<!--              <img-->
<!--                :src="`/images/assets/top${index + 1}.png`"-->
<!--                :alt="`Top ${index + 1}`"-->
<!--                class="rank-badge"-->
<!--                @error="handleImageError"-->
<!--              />-->
<!--            </div>-->
<!--          </div>-->
<!--        </div>-->
<!--      </div>-->
<!--    </section>-->

    <!-- 品牌AI综合认知 (Moved Up) -->
    <section class="ai-cognition-section mb-12" v-if="brandPerceptionData && brandPerceptionData.length > 0">
      <h2 class="section-title">
        <i class="fas fa-brain"></i>
        AI品牌认知螺旋图谱
      </h2>

      <div class="w-full bg-white rounded-2xl shadow-sm border border-slate-100 p-1 h-[600px] overflow-hidden">
         <BrandSpiralChart :data="brandPerceptionData" :brand-name="aggregatedStats.my_brand || '我的品牌'" />
      </div>
      <div class="mt-2 text-center text-xs text-slate-400">
        * 基于氧气科技和AI大模型对品牌全网信息的深度语义理解生成的认知图谱
      </div>
    </section>

    <!-- 品牌对比图表区域 -->
    <section class="charts-section">
      <h2 class="section-title">
        <i class="fas fa-chart-bar"></i>
        品牌综合对比
      </h2>

      <div class="charts-grid">
        <!-- 品牌提及次数对比 -->
        <div class="chart-card">
          <h3 class="chart-title">
            <i class="fas fa-tag"></i>
            品牌提及次数
          </h3>
          <div class="chart-container" style="height: 450px;">
            <BrandMentionsChart
              :data="aggregatedData.brand_mentions_total"
              :my-brand-name="aggregatedStats.my_brand"
            />
          </div>
        </div>

        <!-- 品牌市场份额 -->
        <div class="chart-card">
          <h3 class="chart-title">
            <i class="fas fa-chart-pie"></i>
            品牌声量SOV占比
          </h3>
          <div class="chart-container" style="height: 450px;">
            <BrandSOVChart
              :data="aggregatedData.brand_market_share"
              :my-brand-name="aggregatedStats.my_brand"
            />
          </div>
        </div>

        <!-- 大模型调用统计 -->
        <div class="chart-card full-width">
          <h3 class="chart-title">
            <i class="fas fa-microchip"></i>
            我的品牌提及次数
          </h3>
          <div class="model-stats-container">
            <div
              v-for="(count, modelKey) in modelCallStats"
              :key="modelKey"
              class="model-stat-item"
            >
              <div class="model-logo-placeholder">
                <img
                  :src="getModelLogoPath(modelKey)"
                  :alt="modelKey"
                  class="model-logo"
                  @error="handleImageError"
                />
              </div>
              <div class="model-info">
                <div class="model-name">{{ getModelDisplayName(modelKey) }}</div>
                <div class="model-count">
                  <template v-if="count === -1">未提及</template>
                  <template v-else>{{ count }} 次</template>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Top3长尾关键词 -->
        <div class="chart-card full-width">
          <h3 class="chart-title">
            <i class="fas fa-key"></i>
            Top3 长尾关键词
          </h3>
          <div class="top-keywords-container">
            <div
              v-for="(keyword, index) in topKeywords"
              :key="index"
              class="keyword-item"
            >
              <div class="keyword-content">
                <span class="keyword-prefix">Q:</span>
                <span class="keyword-text">{{ keyword }}</span>
              </div>
              <div class="keyword-rank">
                <img
                  :src="`/images/assets/top${index + 1}.png`"
                  :alt="`Top ${index + 1}`"
                  class="rank-badge"
                  @error="handleImageError"
                />
              </div>
            </div>
          </div>
        </div>

        <!-- GEO-STREAM五维雷达图 -->
        <div class="chart-card full-width">
          <h3 class="chart-title">
            <i class="fas fa-star"></i>
            GEO-STREAM 五维评分对比
          </h3>
          <div class="geo-stream-container">
            <div class="geo-content">
              <div class="geo-text-content">
                <h3 class="geo-title">GEO-STREAM 五维分析模型</h3>
                <div class="geo-description">
                  <p>五个核心维度全面评估品牌在AI大模型中的表现：</p>
                  <ul class="geo-dimensions-list">
                    <li><strong>S-语义维度(Semantic)：</strong>内容的结构化程度和AI检索性</li>
                    <li><strong>T-时间维度(Temporal)：</strong>信息内容的新鲜度与时效性</li>
                    <li><strong>R-可信维度(Reliable)：</strong>内容来源的权威性与可信度</li>
                    <li><strong>E-共鸣维度(Emotional)：</strong>用户的情感共鸣度和接受度</li>
                    <li><strong>A-一致维度(Alignment)：</strong>跨平台品牌信息的一致程度</li>
                  </ul>
                  <p class="geo-summary">通过多维度综合分析，为您提供全面的品牌认知洞察。</p>
                </div>
              </div>
              <div class="geo-chart-content">
                <div class="chart-container" style="height: 500px;">
                  <GeoStream3DChart
                    v-if="geo3DData.hasData"
                    :my-brand-data="geo3DData.myBrandData"
                    :competitor-data="geo3DData.competitorData"
                    :my-brand-name="geo3DData.myBrandName"
                    :competitor-name="geo3DData.competitorName"
                  />
                  <div v-else class="flex items-center justify-center h-full text-slate-400">
                    暂无评分数据
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 信源分析 -->
    <section class="source-analysis-section">
       <div class="chart-card full-width bg-white shadow-sm rounded-lg p-0 overflow-hidden border border-slate-100">
        <!-- 只有当 sourceData 存在时才渲染组件 -->
        <SourceFlowChart v-if="sourceData && Object.keys(sourceData).length > 0" :data="sourceData" />
        <div v-else class="p-8 text-center text-slate-400">
          暂无信源追溯数据
        </div>
      </div>
      <div class="mt-2 text-center text-xs text-slate-400">
        * 基于品类通用数据生成非实时信源溯源
      </div>
    </section>

    <!-- 品牌AI综合认知 (Placeholder removed) -->

    <!-- 战略洞察 -->
    <section v-if="hasStrategicInsights" class="strategic-insights-section">
      <h2 class="section-title">
        <i class="fas fa-lightbulb"></i>
        战略洞察与建议
      </h2>

      <!-- 洞察卡片网格 -->
      <div class="insights-modern-grid">
        <div class="modern-card trend">
          <div class="card-icon-wrapper">
            <i class="fas fa-chart-line"></i>
          </div>
          <h3>市场趋势</h3>
            <p>{{ strategicInsights.market_trend || '暂无数据' }}</p>
        </div>

        <div class="modern-card landscape">
          <div class="card-icon-wrapper">
            <i class="fas fa-chess"></i>
          </div>
          <h3>竞争格局</h3>
            <p>{{ strategicInsights.competitive_landscape || '暂无数据' }}</p>
        </div>

        <div class="modern-card position">
          <div class="card-icon-wrapper">
            <i class="fas fa-crosshairs"></i>
          </div>
          <h3>品牌定位</h3>
            <p>{{ strategicInsights.my_brand_position || '暂无数据' }}</p>
        </div>
      </div>

      <!-- 建议列表 -->
      <div class="recommendations-modern">
        <h3 class="rec-title">行动建议矩阵</h3>
        <div class="rec-grid">
          <div class="rec-column success">
            <div class="rec-header">
              <i class="fas fa-check-circle"></i>
              <span>战略建议</span>
        </div>
            <div class="rec-items">
              <div v-for="(rec, index) in strategicInsights.strategic_recommendations" :key="'rec-' + index" class="rec-item">
                {{ rec }}
        </div>
        </div>
      </div>

          <div class="rec-column warning">
            <div class="rec-header">
              <i class="fas fa-exclamation-triangle"></i>
              <span>风险预警</span>
      </div>
            <div class="rec-items">
              <div v-for="(risk, index) in strategicInsights.risk_warnings" :key="'risk-' + index" class="rec-item">
                {{ risk }}
          </div>
                  </div>
                </div>

          <div class="rec-column opportunity">
            <div class="rec-header">
              <i class="fas fa-star"></i>
              <span>机会领域</span>
                  </div>
            <div class="rec-items">
              <div v-for="(opp, index) in strategicInsights.opportunity_areas" :key="'opp-' + index" class="rec-item">
                {{ opp }}
                </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<script>
import { ref, computed, onMounted, onBeforeUnmount, watch, nextTick } from 'vue'
import { Chart, registerables } from 'chart.js'
import { marked } from 'marked'
import { getCategoryByKeyword, getSourceData } from '@/config/mockData'
import SourceFlowChart from '@/components/SourceFlowChart.vue';
import BrandSpiralChart from '@/components/BrandSpiralChart.vue'
import GeoStream3DChart from '@/components/GeoStream3DChart.vue'
import BrandMentionsChart from '@/components/BrandMentionsChart.vue'
import BrandSOVChart from '@/components/BrandSOVChart.vue'

Chart.register(...registerables)

export default {
  name: 'ReportVisualization',
  components: {
    SourceFlowChart,
    BrandSpiralChart,
    GeoStream3DChart,
    BrandMentionsChart,
    BrandSOVChart
  },
  props: {
    visualizationData: {
      type: Object,
      default: () => ({})
    },
    brandAnalysisResults: {
      type: Object,
      default: () => ({})
    },
    geoStreamReport: {
      type: String,
      default: ''
    },
    aggregatedData: {
      type: Object,
      default: () => ({})
    },
    strategicInsights: {
      type: Object,
      default: () => ({})
    },
    keyword: {
      type: String,
      default: '默认关键词'
    },
    modelCallStats: {
      type: Object,
      default: () => ({})
    }
  },
  setup(props) {
    // Chart refs
    // const brandMentionsChart = ref(null) // Removed
    // const brandShareChart = ref(null) // Removed
    // const geoRadarChart = ref(null) // Removed

    const chartInstances = ref({})

    // Mock Data Logic
    // const category = computed(() => getCategoryByKeyword(props.keyword))
    // const sourceData = computed(() => getSourceData(category.value))

    // 信源数据
    const sourceData = computed(() => {
      return props.visualizationData.source_distribution || []
    })

    const category = computed(() => {
      return props.visualizationData.category || ''
    })

    // 获取模型 Logo 路径的方法
    const getModelLogoPath = (modelName) => {
      if (modelName === 'Gemini') {
        return '/images/models/gemini.svg'
      }
      return `/images/models/${modelName}.png`
    }

    // 添加获取模型显示名称的方法
    const getModelDisplayName = (model) => {
      const names = { 'DeepSeek': 'DeepSeek', 'Kimi': 'Kimi', 'DouBao': '豆包', 'Qwen': '通义', '元宝': '元宝' }
      return names[model] || model
    }

    // 从 props 中获取 Top3 长尾词
    const topKeywords = computed(() => {
      const keywords = props.visualizationData?.top_keywords ||
                       props.aggregatedData?.top_keywords ||
                       []

      // 确保返回3个关键词（不足则填充默认值）
      const defaultKeywords = [
        '无剩余长尾关键词...',
        '无剩余长尾关键词...',
        '无剩余长尾关键词...'
      ]

      return [
        ...keywords.slice(0, 3),
        ...defaultKeywords.slice(keywords.length)
      ].slice(0, 3)
    })

    // 处理图片加载错误
    const handleImageError = (event) => {
      // 可以设置默认图片或者隐藏图片
      event.target.style.display = 'none'
    }

    // 聚合统计数据
    const aggregatedStats = computed(() => {
      const defaultStats = {
        total_mentions: 0,
        my_brand_mentions: 0,
        analyzed_questions: 0,
        analyzed_models: 0,
        model_consistency: 0,
        brands_analyzed: 0,
        my_brand: '',
        competitor_brands: []
      }

      if (props.aggregatedData && props.aggregatedData.statistics) {
        return { ...defaultStats, ...props.aggregatedData.statistics }
      }
      return defaultStats
    })

    // 战略洞察数据
    const strategicInsights = computed(() => {
      const defaultInsights = {
        market_trend: '',
        competitive_landscape: '',
        my_brand_position: '',
        strategic_recommendations: [],
        risk_warnings: [],
        opportunity_areas: []
      }
      return { ...defaultInsights, ...(props.strategicInsights || {}) }
    })

    // 是否有品牌数据
    const hasBrandData = computed(() => {
      return props.aggregatedData &&
             props.aggregatedData.brand_mentions_total &&
             Object.keys(props.aggregatedData.brand_mentions_total).length > 0
    })

    const brandPerceptionData = computed(() => {
      return props.visualizationData?.brand_perception || []
    })

    // 是否有战略洞察
    const hasStrategicInsights = computed(() => {
      return props.strategicInsights &&
             (props.strategicInsights.market_trend ||
              props.strategicInsights.competitive_landscape ||
              props.strategicInsights.my_brand_position)
    })

    // 计算云图位置和样式
    const getSourceNodeStyle = (index, total, value, color) => {
      const radius = 150;
      // 简单的环形分布
      const angle = (index / total) * 2 * Math.PI;
      const x = Math.cos(angle) * radius;
      const y = Math.sin(angle) * radius;

      // 根据占比调整大小
      const scale = 0.8 + (value / 50); // 基础0.8，最大增加到1.8倍

        return {
        transform: `translate(${x}px, ${y}px) scale(${scale})`,
        borderColor: color,
        color: '#1e293b'
      };
    }

    // 颜色方案
    const brandColors = {
      default: [
        '#3462e4', '#7e9dfd', '#abb9d9', '#af89d5', '#7b83f2',
      ]
    }

    const getBrandColor = (brand) => {
      let hash = 0
      for (let i = 0; i < brand.length; i++) {
        hash = ((hash << 5) - hash) + brand.charCodeAt(i)
        hash = hash & hash
      }
      const index = Math.abs(hash) % brandColors.default.length
      return brandColors.default[index]
    }

    const formatConsistency = (val) => {
      if (!val) return '0.0%'
      // 如果大于1，说明已经是百分比（如98.6），直接保留1位小数
      if (val > 1) return val.toFixed(1) + '%'
      // 否则乘以100
      return (val * 100).toFixed(1) + '%'
    }

    // 渲染图表
    const renderCharts = () => {
      // Logic for older charts removed, new components handle themselves
    }

    // GEO 3D Data
    const geo3DData = computed(() => {
      const geoScores = props.aggregatedData?.brand_geo_scores || {}
      const myBrand = props.aggregatedData?.statistics?.my_brand || "我的品牌"

      let myBrandScores = [0, 0, 0, 0, 0]
      let competitorScores = [0, 0, 0, 0, 0]
      let competitorCount = 0

      const brands = Object.keys(geoScores)
      if (brands.length === 0) return { hasData: false }

      // My Brand Data
      if (geoScores[myBrand]) {
        const s = geoScores[myBrand]
        myBrandScores = [s.S || 0, s.T || 0, s.R || 0, s.E || 0, s.A || 0]
      }

      // Competitor Data (Average of others)
      brands.forEach(brand => {
        if (brand !== myBrand) {
          const s = geoScores[brand]
          competitorScores[0] += s.S || 0
          competitorScores[1] += s.T || 0
          competitorScores[2] += s.R || 0
          competitorScores[3] += s.E || 0
          competitorScores[4] += s.A || 0
          competitorCount++
        }
      })

      if (competitorCount > 0) {
        competitorScores = competitorScores.map(val => val / competitorCount)
      } else {
        // If no competitors, maybe use some default or just 0
        // Or if myBrandData is available but no competitors,
        // we could simulate industry avg or just show 0
        // Let's copy myBrandScores but reduce slightly to simulate "Industry Avg" if missing
        if (brands.length === 1 && brands[0] === myBrand) {
           competitorScores = myBrandScores.map(v => Math.max(0, v - 10))
        }
      }

      return {
        hasData: true,
        myBrandData: myBrandScores,
        competitorData: competitorScores,
        myBrandName: myBrand,
        competitorName: competitorCount > 0 ? '行业均值' : '参考值'
      }
    })

    // const renderBrandMentionsChart = () => { ... } // Removed
    // const renderBrandShareChart = () => { ... } // Removed

    // const renderGeoRadarChart = () => {
    //   if (!geoRadarChart.value || !props.aggregatedData.brand_geo_scores) return
    //   if (chartInstances.value.geoRadar) chartInstances.value.geoRadar.destroy()

    //   const ctx = geoRadarChart.value.getContext('2d')
    //   const geoScores = props.aggregatedData.brand_geo_scores

    //   // 获取所有品牌
    //   const allBrands = Object.keys(geoScores)

    //   // 从props获取我的品牌和竞品品牌信息
    //   // 假设这些信息可以通过props.aggregatedData或其他方式获取
    //   const myBrand = props.aggregatedData.statistics.my_brand || "我的品牌"
    //   const competitorBrands = props.aggregatedData.statistics.competitor_brands || []

    //   // 按被大模型提及数排序所有品牌
    //   const sortedBrands = allBrands.sort((a, b) => {
    //     const mentionsA = (props.aggregatedData.brand_mentions_total && props.aggregatedData.brand_mentions_total[a]) || 0
    //     const mentionsB = (props.aggregatedData.brand_mentions_total && props.aggregatedData.brand_mentions_total[b]) || 0
    //     return mentionsB - mentionsA
    //   })

    //   // 构建展示品牌列表
    //   const displayBrands = new Set()
    //   // 添加我的品牌
    //   if (allBrands.includes(myBrand)) {
    //     displayBrands.add(myBrand)
    //   }

    //   // 添加竞品品牌 （如果存在）
    //   competitorBrands.forEach(brand => {
    //     if (allBrands.includes(brand)) {
    //       displayBrands.add(brand)
    //     }
    //   })

    //   // 添加被提及数最高的前2个品牌（排除已选品牌）
    //   let addedCount = 0
    //   for (const brand of sortedBrands) {
    //     if (!displayBrands.has(brand) && addedCount < 2) {
    //       displayBrands.add(brand)
    //       addedCount++
    //     }
    //     if (addedCount >= 2) break
    //   }


    //   if (displayBrands.size < 3) {
    //     for (const brand of sortedBrands) {
    //       if (!displayBrands.has(brand) && displayBrands.size < 3) {
    //         displayBrands.add(brand)
    //       }
    //       if (displayBrands.size >= 3) break
    //     }
    //   }

    //   const brands = Array.from(displayBrands)

    //   const datasets = brands.map(brand => {
    //     const scores = geoScores[brand]
    //     const color = getBrandColor(brand)
    //     return {
    //       label: brand,
    //       data: [scores.S || 0, scores.T || 0, scores.R || 0, scores.E || 0, scores.A || 0],
    //       backgroundColor: color + '20',
    //       borderColor: color,
    //       pointBackgroundColor: color,
    //       borderWidth: 2
    //     }
    //   })

    //   chartInstances.value.geoRadar = new Chart(ctx, {
    //     type: 'radar',
    //     data: {
    //       labels: ['S-语义', 'T-时间', 'R-可信', 'E-共鸣', 'A-一致'],
    //       datasets: datasets
    //     },
    //     options: {
    //       responsive: true,
    //       maintainAspectRatio: false,
    //       scales: { r: { min: 0, max: 100, ticks: { display: false }, grid: { color: '#e2e8f0' } } }
    //     }
    //   })
    // }

    watch(() => props.visualizationData, () => { renderCharts() }, { deep: true })

    onMounted(() => { renderCharts() })

    onBeforeUnmount(() => {
      Object.values(chartInstances.value).forEach(chart => { if (chart) chart.destroy() })
    })

      return {
      // brandMentionsChart,
      // brandShareChart,
      // geoRadarChart,
      aggregatedStats,
      strategicInsights,
      hasBrandData,
      hasStrategicInsights,
      category,
      sourceData,
      getSourceNodeStyle,
      formatConsistency,
      getModelLogoPath,
      getModelDisplayName,
      topKeywords,
      handleImageError,
      brandPerceptionData,
      geo3DData
    }
  }
}
</script>

<style scoped>
.report-visualization {
  padding: 1rem 0;
}

.section-title {
  font-size: 1.25rem;
  font-weight: 700;
  color: #1e293b;
  margin-bottom: 1.5rem;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding-left: 1rem;
  border-left: 4px solid #3b82f6;
}

/* KPI Grid */
.kpi-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 1rem;
  margin-bottom: 2rem;
}

.kpi-card {
  background: white;
  padding: 1rem;
  border-radius: 0.75rem;
  box-shadow: 0 2px 4px -1px rgba(0, 0, 0, 0.05);
  display: flex;
  align-items: center;
  gap: 0.75rem;
  border: 1px solid #f1f5f9;
  transition: transform 0.2s;
}

.kpi-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 12px -2px rgba(0, 0, 0, 0.05);
}

.kpi-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 1rem;
}

.kpi-value {
  font-size: 1.25rem;
  font-weight: 800;
  color: #0f172a;
  line-height: 1.2;
}

.kpi-subtitle {
  font-size: 0.65rem;
  color: #64748b;
}

/* Charts Grid */
.charts-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 1.5rem;
  margin-bottom: 3rem;
}

.chart-card {
  background: white;
  padding: 1.5rem;
  border-radius: 1rem;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
  border: 1px solid #f1f5f9;
}

.chart-card.full-width {
  grid-column: span 2;
}

.chart-container {
  height: 300px;
  position: relative;
}

.chart-card.full-width .chart-container {
  height: 400px;
}

/* Source Cloud */
.source-analysis-section {
  margin-bottom: 3rem;
}

/* Strategic Insights Modern */
.strategic-insights-section {
  margin-bottom: 2rem;
}

.insights-modern-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 1.5rem;
  margin-bottom: 2rem;
}

.modern-card {
  background: white;
  padding: 2rem;
  border-radius: 1rem;
  position: relative;
  overflow: hidden;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
  border: 1px solid #f1f5f9;
  transition: transform 0.3s;
}

.modern-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
}

.card-icon-wrapper {
  width: 50px;
  height: 50px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  margin-bottom: 1.5rem;
}

.trend .card-icon-wrapper { background: #eff6ff; color: #3b82f6; }
.landscape .card-icon-wrapper { background: #f3e8ff; color: #a855f7; }
.position .card-icon-wrapper { background: #ecfdf5; color: #10b981; }

.modern-card h3 {
  font-size: 1.1rem;
  font-weight: 700;
  color: #1e293b;
  margin-bottom: 0.75rem;
}

.modern-card p {
  color: #64748b;
  line-height: 1.6;
  font-size: 0.9rem;
}

/* Recommendations Modern */
.recommendations-modern {
  background: white;
  border-radius: 1rem;
  padding: 2rem;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
  border: 1px solid #f1f5f9;
}

.rec-title {
  font-size: 1.1rem;
  font-weight: 700;
  margin-bottom: 1.5rem;
  color: #1e293b;
}

.rec-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 2rem;
}

.rec-column {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.rec-header {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-weight: 600;
  padding-bottom: 0.5rem;
  border-bottom: 2px solid #f1f5f9;
}

.success .rec-header { color: #10b981; border-color: #10b981; }
.warning .rec-header { color: #f59e0b; border-color: #f59e0b; }
.opportunity .rec-header { color: #3b82f6; border-color: #3b82f6; }

.rec-item {
  padding: 0.75rem;
  background: #f8fafc;
  border-radius: 0.5rem;
  font-size: 0.9rem;
  color: #475569;
  line-height: 1.5;
}

/* 大模型调用统计样式 */
.model-stats-container {
  display: flex;
  grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  gap: 1.5rem;
  padding: 1.5rem 0;
  max-height: 300px;
  overflow-y: auto;
}

.model-stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 140px;
  height: 140px;
  background: #f8fafc;
  border-radius: 50%; /* 保持整体卡片为圆形 */
  transition: all 0.2s ease;
  margin: 0 auto;
  padding: 1rem 1rem 0.75rem 1rem;
  box-sizing: border-box;
}

.model-stat-item:hover {
  background: #f1f5f9;
  transform: translateY(-2px);
}

.model-logo-placeholder {
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0.25rem auto 0.5rem;
  background: white;
  border-radius: 12px; /* 改为圆角方形而不是圆形 */
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
}

.model-logo {
  width: 100%;
  height: 100%;
  object-fit: contain; /* 改为contain以保持完整图片 */
  border-radius: 4px; /* 减小圆角以适应方形容器 */
  object-position: center;
  display: block;
}

.model-info {
  text-align: center;
}

.model-name {
  font-size: 0.8rem;
  font-weight: 600;
  color: #1e293b;
  margin-bottom: 0.25rem;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 100px;
}

.model-count {
  font-size: 1.2rem;
  color: #64748b;
  font-weight: 700;
}

/* 滚动条样式优化 */
.model-stats-container::-webkit-scrollbar {
  width: 6px;
}

.model-stats-container::-webkit-scrollbar-track {
  background: #f1f5f9;
  border-radius: 3px;
}

.model-stats-container::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 3px;
}

.model-stats-container::-webkit-scrollbar-thumb:hover {
  background: #94a3b8;
}

.geo-stream-container {
  background: white;
  border-radius: 1rem;
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
  border: 1px solid #f1f5f9;
  padding: 1.5rem;
  margin-top: 1.5rem;
}

.geo-content {
  display: flex;
  gap: 3rem;
}

.geo-text-content {
  flex: 2;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.geo-title {
  font-size: 1.25rem;
  font-weight: 700;
  color: #1e293b;
  margin-bottom: 1.5rem;
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.geo-description p {
  color: #64748b;
  line-height: 1.6;
  margin-bottom: 1rem;
}

.geo-dimensions-list {
  padding-left: 1.5rem;
  margin-bottom: 1.5rem;
}

.geo-dimensions-list li {
  margin-bottom: 0.75rem;
  color: #475569;
  line-height: 1.5;
}

.geo-dimensions-list strong {
  color: #1e293b;
  font-weight: 600;
}

.geo-summary {
  font-style: italic;
  color: #64748b;
  padding-top: 1rem;
  border-top: 1px solid #e2e8f0;
}

.geo-chart-content {
  flex: 3;
  display: flex;
  align-items: center;
  justify-content: center;
}

.geo-chart-content .chart-container {
  height: 350px;
  width: 100%;
}

/* Top3长尾关键词样式 */
.top-keywords-container {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  padding: 1rem 1.5rem;
}
.keyword-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: #f8fafc;
  padding: 0.75rem 1.25rem;
  border-radius: 0.75rem;
  transition: all 0.3s ease;
  border: 2px solid transparent;
  gap: 1rem;
}
.keyword-item:hover {
  background: #f1f5f9;
  border-color: #e2e8f0;
  transform: translateX(5px);
}
.keyword-content {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 0.5rem;
  min-width: 0; /* 允许文本截断 */
}
.keyword-prefix {
  font-size: 1.1rem;
  font-weight: 700;
  color: #3b82f6; /* 蓝色 */
  flex-shrink: 0;
}
.keyword-text {
  font-size: 1rem;
  font-weight: 600;
  color: #1e293b;
  line-height: 1.4;
  word-break: break-word;
  flex: 1;
}
.keyword-rank {
  flex-shrink: 0;
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-left: auto;
}
.rank-badge {
  width: 100%;
  height: 100%;
  object-fit: contain;
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.1));
}

.summary-section {
  margin-bottom: 2rem;
}

.summary-card {
  background: white;
  padding: 1.5rem;
  border-radius: 0.75rem;
  box-shadow: 0 2px 4px -1px rgba(0, 0, 0, 0.05);
  border: 1px solid #f1f5f9;
}

.summary-content {
  font-size: 1rem;
  line-height: 1.6;
  color: #334155;
  white-space: pre-wrap;
}

@media (max-width: 768px) {
  .charts-grid, .insights-modern-grid, .rec-grid {
    grid-template-columns: 1fr;
  }
  .chart-card.full-width {
    grid-column: span 1;
  }
  .geo-content {
    flex-direction: column;
    gap: 2rem;
  }
  .geo-chart-content .chart-container {
    height: 300px;
  }
  .top-keywords-container {
    padding: 0.75rem 1rem;
    gap: 0.75rem;
  }
  .keyword-item {
    padding: 0.6rem 1rem;
    gap: 0.75rem;
  }
  .keyword-rank {
    width: 40px;
    height: 40px;
  }
  .keyword-prefix {
    font-size: 1rem;
  }
  .keyword-text {
    font-size: 0.9rem;
  }
}
</style>