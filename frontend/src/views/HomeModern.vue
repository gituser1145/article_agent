<template>
  <div class="min-h-screen bg-gradient-to-br from-gray-50 via-blue-50/30 to-gray-50">
    <!-- 现代化导航栏 -->
    <nav class="border-b border-gray-200/50 bg-white/80 backdrop-blur-md sticky top-0 z-50">
      <div class="max-w-5xl mx-auto px-6 py-4">
        <div class="flex items-center justify-between">
          <!-- Logo -->
          <div class="flex items-center gap-2">
            <div class="w-8 h-8 rounded-lg flex items-center justify-center">
              <img src="@/assets/O2 logo.png" alt="GEO Studio Logo" class="w-5 h-5 object-contain">            </div>
            <h1 class="text-xl font-bold bg-gradient-to-r from-blue-600 to-blue-500 bg-clip-text text-transparent">
              GEO Studio
            </h1>
          </div>
          
          <!-- 导航按钮 -->
          <div class="flex items-center gap-3">
            <router-link 
              to="/tasks" 
              class="group flex items-center gap-2 px-4 py-2 rounded-lg text-sm font-medium text-gray-700 hover:text-blue-600 hover:bg-blue-50 transition-all"
            >
              <i class="fas fa-history text-gray-400 group-hover:text-blue-500 transition-colors"></i>
              历史任务
            </router-link>
            
            <div class="h-4 w-px bg-gray-300"></div>
            
            <div class="flex items-center gap-2 text-sm">
              <div class="w-7 h-7 rounded-full bg-gradient-to-br from-blue-500 to-purple-500 flex items-center justify-center text-white text-xs font-semibold">
                {{ user?.username?.charAt(0).toUpperCase() }}
              </div>
              <span class="text-gray-700 font-medium">{{ user?.username }}</span>
            </div>
            
            <button 
              @click="handleLogout" 
              class="px-3 py-1.5 text-sm text-gray-600 hover:text-red-600 hover:bg-red-50 rounded-lg transition-all"
            >
              <i class="fas fa-sign-out-alt mr-1"></i>
              退出
            </button>
          </div>
        </div>
      </div>
    </nav>

    <!-- 主内容区 -->
    <main class="max-w-5xl mx-auto px-6 py-12">
      <!-- 步骤指示器 -->
      <div class="flex items-center gap-3 mb-8">
        <div :class="['flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium', currentStep >= 1 ? 'bg-blue-500 text-white' : 'bg-gray-200 text-gray-600']">
          <span class="w-5 h-5 rounded-full bg-white/20 flex items-center justify-center text-xs">1</span>
          关键词
        </div>
        <div class="flex-1 h-px bg-gray-200"></div>
        <div :class="['flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium', currentStep >= 2 ? 'bg-blue-500 text-white' : 'bg-gray-200 text-gray-600']">
          <span class="w-5 h-5 rounded-full bg-white/20 flex items-center justify-center text-xs">2</span>
          选择问题
        </div>
        <div class="flex-1 h-px bg-gray-200"></div>
        <div :class="['flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium', currentStep >= 3 ? 'bg-blue-500 text-white' : 'bg-gray-200 text-gray-600']">
          <span class="w-5 h-5 rounded-full bg-white/20 flex items-center justify-center text-xs">3</span>
          选择模型
        </div>
      </div>

      <!-- 步骤1: 输入关键词 -->
      <section class="mb-12">
        <div class="text-center mb-6">
          <h2 class="text-2xl font-bold text-gray-800 mb-2">开始你的品牌分析</h2>
          <p class="text-gray-500">输入关键词，我们将为你生成专业的分析问题</p>
        </div>

        <div class="space-y-4">
          <!-- 关键词输入 -->
          <div class="relative">
            <input
              v-model="keyword"
              type="text"
              placeholder="输入核心关键词，如：户外露营帐篷、AI写作工具..."
              class="w-full px-5 py-4 text-base border-2 border-gray-200 rounded-2xl focus:border-blue-500 focus:ring-4 focus:ring-blue-100 outline-none transition-all placeholder:text-gray-400"
            />
            <button
              @click="generateQuestions"
              :disabled="loading || !keyword"
              class="absolute right-2 top-1/2 -translate-y-1/2 px-6 py-2.5 bg-gradient-to-r from-blue-500 to-blue-600 text-white rounded-xl font-medium hover:from-blue-600 hover:to-blue-700 disabled:from-gray-300 disabled:to-gray-400 disabled:cursor-not-allowed transition-all shadow-lg shadow-blue-500/30 hover:shadow-xl hover:shadow-blue-500/40"
            >
              <i v-if="loading" class="fas fa-spinner fa-spin mr-2"></i>
              <i v-else class="fas fa-magic mr-2"></i>
              {{ loading ? '生成中' : '生成问题' }}
            </button>
          </div>

          <!-- 品牌信息 - 紧凑布局 -->
          <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
            <input
              v-model="myBrand"
              type="text"
              placeholder="我的品牌"
              class="px-4 py-3 text-sm border border-gray-200 rounded-xl focus:border-blue-500 focus:ring-2 focus:ring-blue-100 outline-none transition-all"
            />
            <input
              v-model="competitorBrandsInput"
              type="text"
              placeholder="竞品品牌（逗号分隔）"
              class="px-4 py-3 text-sm border border-gray-200 rounded-xl focus:border-blue-500 focus:ring-2 focus:ring-blue-100 outline-none transition-all"
            />
          </div>
        </div>
      </section>

      <!-- 问题场景分布 - 简约卡片 -->
      <section v-if="scenarios.length > 0" class="mb-8">
        <div class="border border-gray-200 rounded-2xl p-6 bg-white/50 backdrop-blur-sm">
          <h3 class="text-lg font-semibold text-gray-800 mb-4">问题场景分布</h3>
          <div ref="pieChart" style="width: 100%; height: 650px;"></div>
        </div>
      </section>

      <!-- 自定义问题 -->
      <section v-if="questions.length > 0" class="mb-8">
        <div class="flex items-center gap-3 mb-4">
          <input
            v-model="customQuestion"
            type="text"
            placeholder="添加自定义问题..."
            class="flex-1 px-4 py-3 text-sm border border-gray-200 rounded-xl focus:border-blue-500 focus:ring-2 focus:ring-blue-100 outline-none transition-all"
            @keypress.enter="addCustomQuestion"
          />
          <button
            @click="addCustomQuestion"
            :disabled="!customQuestion.trim()"
            class="px-5 py-3 bg-gray-600 text-white text-sm font-medium rounded-xl hover:bg-gray-700 disabled:bg-gray-300 disabled:cursor-not-allowed transition-all"
          >
            <i class="fas fa-plus mr-2"></i>
            添加
          </button>
        </div>
      </section>

      <!-- 问题选择 -->
      <section v-if="questions.length > 0" class="mb-8">
        <div class="flex items-center justify-between mb-4">
          <h3 class="text-lg font-semibold text-gray-800">
            选择分析问题
            <span class="text-sm font-normal text-gray-500 ml-2">
              ({{ selectedQuestions.length }}/10 已选)
            </span>
          </h3>
          
          <!-- 场景筛选 -->
          <div class="flex items-center gap-2">
            <button
              @click="selectedScenario = null"
              :class="[
                'px-3 py-1.5 text-xs font-medium rounded-lg transition-all',
                !selectedScenario ? 'bg-blue-500 text-white' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              ]"
            >
              全部
            </button>
            <button
              v-for="scenario in scenarios"
              :key="scenario.name"
              @click="selectedScenario = selectedScenario === scenario.name ? null : scenario.name"
              :class="[
                'px-3 py-1.5 text-xs font-medium rounded-lg transition-all',
                selectedScenario === scenario.name ? 'bg-blue-500 text-white' : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              ]"
            >
              {{ scenario.name }}
            </button>
          </div>
        </div>

        <!-- 问题列表 - 紧凑网格 -->
        <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
          <button
            v-for="(question, index) in filteredQuestions"
            :key="index"
            @click="toggleQuestion(question)"
            :class="[
              'group relative px-4 py-3 text-left text-sm border-2 rounded-xl transition-all',
              question.selected
                ? 'border-blue-500 bg-blue-50 text-blue-700'
                : 'border-gray-200 bg-white hover:border-blue-300 hover:bg-blue-50/50 text-gray-700'
            ]"
          >
            <div class="flex items-start gap-3">
              <div :class="[
                'flex-shrink-0 w-5 h-5 rounded-md border-2 transition-all flex items-center justify-center',
                question.selected ? 'border-blue-500 bg-blue-500' : 'border-gray-300 group-hover:border-blue-400'
              ]">
                <i v-if="question.selected" class="fas fa-check text-white text-xs"></i>
              </div>
              <div class="flex-1 min-w-0">
                <p class="font-medium">{{ question.text }}</p>
                <span class="inline-block mt-1 px-2 py-0.5 text-xs bg-gray-100 text-gray-600 rounded">
                  {{ question.category }}
                </span>
              </div>
            </div>
          </button>
        </div>

        <p v-if="error" class="mt-3 text-sm text-red-600">{{ error }}</p>
      </section>

      <!-- 模型选择 -->
      <section v-if="selectedQuestions.length > 0" class="mb-8">
        <div class="flex items-center justify-between mb-4">
          <h3 class="text-lg font-semibold text-gray-800">
            选择分析模型
            <span class="text-sm font-normal text-gray-500 ml-2">
              ({{ selectedModels.length }} 已选)
            </span>
          </h3>
        </div>

        <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-3">
          <button
            v-for="model in availableModels"
            :key="model"
            @click="toggleModel(model)"
            :class="[
              'group relative p-4 text-center border-2 rounded-xl transition-all',
              selectedModels.includes(model)
                ? 'border-blue-500 bg-blue-50'
                : 'border-gray-200 bg-white hover:border-blue-300 hover:bg-blue-50/50'
            ]"
          >
            <div class="flex flex-col items-center gap-2">
              <div :class="[
                'w-10 h-10 rounded-lg flex items-center justify-center transition-all',
                selectedModels.includes(model) ? 'bg-blue-500 text-white' : 'bg-gray-100 text-gray-600 group-hover:bg-blue-100'
              ]">
                <i class="fas fa-robot"></i>
              </div>
              <div>
                <p class="text-sm font-semibold text-gray-800">{{ getModelName(model) }}</p>
                <p class="text-xs text-gray-500 mt-0.5">{{ getModelDescription(model).split('，')[0] }}</p>
              </div>
            </div>
            <div v-if="selectedModels.includes(model)" class="absolute top-2 right-2 w-5 h-5 bg-blue-500 rounded-full flex items-center justify-center">
              <i class="fas fa-check text-white text-xs"></i>
            </div>
          </button>
        </div>

        <p v-if="modelError" class="mt-3 text-sm text-red-600">{{ modelError }}</p>
      </section>

      <!-- 开始分析按钮 -->
      <div v-if="selectedQuestions.length > 0 && selectedModels.length > 0" class="flex justify-center">
        <button
          @click="submitTask"
          :disabled="submitting"
          class="group relative px-12 py-4 bg-gradient-to-r from-blue-500 to-blue-600 text-white text-lg font-semibold rounded-2xl hover:from-blue-600 hover:to-blue-700 disabled:from-gray-300 disabled:to-gray-400 disabled:cursor-not-allowed transition-all shadow-2xl shadow-blue-500/40 hover:shadow-blue-500/60 hover:scale-105"
        >
          <i v-if="submitting" class="fas fa-spinner fa-spin mr-2"></i>
          <i v-else class="fas fa-rocket mr-2"></i>
          {{ submitting ? '创建中...' : '开始分析' }}
          <span class="absolute -top-1 -right-1 px-2 py-1 bg-red-500 text-white text-xs rounded-full">
            {{ selectedQuestions.length }}×{{ selectedModels.length }}
          </span>
        </button>
      </div>
    </main>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import apiClient from '@/utils/apiClient'

export default {
  name: 'Home',
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()
    
    const keyword = ref('')
    const myBrand = ref('')
    const competitorBrandsInput = ref('')
    const customQuestion = ref('')
    const questions = ref([])
    const scenarios = ref([])
    const selectedScenario = ref(null)
    const selectedModels = ref([])
    const loading = ref(false)
    const submitting = ref(false)
    const error = ref('')
    const modelError = ref('')
    const pieChart = ref(null)
    const currentStep = ref(1)

    const availableModels = ['DeepSeek', 'Kimi', 'DouBao', 'Qwen', '元宝']

    const user = computed(() => authStore.user)
    
    const selectedQuestions = computed(() => questions.value.filter(q => q.selected))
    
    const filteredQuestions = computed(() => {
      if (!selectedScenario.value) return questions.value
      return questions.value.filter(q => q.category === selectedScenario.value)
    })

    watch(questions, () => {
      if (questions.value.length > 0) {
        currentStep.value = 2
      }
    })

    watch(selectedQuestions, () => {
      if (selectedQuestions.value.length > 0) {
        currentStep.value = 3
      }
    })

    const handleLogout = () => {
      authStore.logout()
      router.push('/login')
    }

    const generateQuestions = async () => {
      if (!keyword.value) {
        error.value = '请输入关键词'
        return
      }

      loading.value = true
      error.value = ''

      try {
        const response = await apiClient.post('/api/questions/generate', {
          keyword: keyword.value
        })

        questions.value = response.data.questions.map(q => ({
          text: q.question || q,
          category: q.category || '其他',
          selected: false
        }))

        // 按场景分组
        const scenarioMap = {}
        questions.value.forEach(q => {
          if (!scenarioMap[q.category]) {
            scenarioMap[q.category] = []
          }
          scenarioMap[q.category].push(q)
        })

        scenarios.value = Object.keys(scenarioMap).map(name => ({
          name,
          questions: scenarioMap[name]
        }))

        // 渲染饼图
        setTimeout(() => renderPieChart(), 100)
      } catch (err) {
        error.value = err.response?.data?.error || '生成问题失败'
      } finally {
        loading.value = false
      }
    }

    const toggleQuestion = (question) => {
      if (question.selected) {
        question.selected = false
        error.value = ''
      } else {
        if (selectedQuestions.value.length >= 10) {
          error.value = '最多选择10个问题'
          setTimeout(() => error.value = '', 2000)
          return
        }
        question.selected = true
        error.value = ''
      }
    }

    const toggleModel = (model) => {
      const index = selectedModels.value.indexOf(model)
      if (index > -1) {
        selectedModels.value.splice(index, 1)
      } else {
        selectedModels.value.push(model)
      }
    }

    const getModelName = (model) => {
      const names = {
        'DeepSeek': 'DeepSeek',
        'Kimi': 'Kimi',
        'DouBao': '豆包',
        'Qwen': '通义千问',
        '元宝': '腾讯混元'
      }
      return names[model] || model
    }

    const getModelDescription = (model) => {
      const descriptions = {
        'DeepSeek': '推理能力强，适合复杂分析',
        'Kimi': '长文本处理，上下文理解好',
        'DouBao': '响应快速，性价比高',
        'Qwen': '阿里出品，综合能力均衡',
        '元宝': '腾讯出品，中文理解优秀'
      }
      return descriptions[model] || '大语言模型'
    }

    const addCustomQuestion = () => {
      if (!customQuestion.value.trim()) {
        error.value = '请输入问题内容'
        setTimeout(() => error.value = '', 2000)
        return
      }

      const exists = questions.value.some(q => q.text === customQuestion.value.trim())
      if (exists) {
        error.value = '该问题已存在'
        setTimeout(() => error.value = '', 2000)
        return
      }

      questions.value.unshift({
        text: customQuestion.value.trim(),
        category: '自定义',
        selected: false
      })

      customQuestion.value = ''
      error.value = ''
    }

    const renderPieChart = async () => {
      await new Promise((resolve) => {
        if (window.Plotly) {
          resolve()
        } else {
          const checkPlotly = setInterval(() => {
            if (window.Plotly) {
              clearInterval(checkPlotly)
              resolve()
            }
          }, 100)
          setTimeout(() => {
            clearInterval(checkPlotly)
            resolve()
          }, 10000)
        }
      })
      
      if (!pieChart.value || scenarios.value.length === 0 || !window.Plotly) {
        return
      }

      const scenarioLabels = []
      const scenarioValues = []
      const questionLabels = []
      const questionTexts = []
      const questionValues = []
      const questionParents = []
      
      const scenarioColors = [
        '#3b82f6', '#8b5cf6', '#ec4899', '#f59e0b', 
        '#10b981', '#06b6d4', '#f43f5e', '#84cc16'
      ]
      
      scenarios.value.forEach((scenario, index) => {
        scenarioLabels.push(scenario.name)
        scenarioValues.push(scenario.questions.length)
        
        scenario.questions.forEach((question) => {
          const questionText = question.text || question
          const shortLabel = questionText.length > 20 
            ? questionText.substring(0, 20) + '...' 
            : questionText
          
          questionLabels.push(shortLabel)
          questionTexts.push(questionText)
          questionValues.push(1)
          questionParents.push(scenario.name)
        })
      })

      const data = [{
        type: 'sunburst',
        labels: [keyword.value, ...scenarioLabels, ...questionLabels],
        parents: ['', ...Array(scenarioLabels.length).fill(keyword.value), ...questionParents],
        values: [undefined, ...scenarioValues, ...questionValues],
        textinfo: 'label',
        hovertemplate: '<b>%{customdata}</b><br>占比: %{percentParent:.1f}%<extra></extra>',
        customdata: [
          keyword.value,
          ...scenarioLabels,
          ...questionTexts
        ],
        textfont: {
          size: [
            12,
            ...Array(scenarioLabels.length).fill(13),
            ...Array(questionLabels.length).fill(10)
          ],
          color: '#1f2937'
        },
        marker: {
          colors: [
            '#e5e7eb',
            ...scenarioColors.slice(0, scenarioLabels.length),
            ...questionParents.map(parent => {
              const index = scenarioLabels.indexOf(parent)
              return scenarioColors[index % scenarioColors.length] + 'cc'
            })
          ],
          line: { width: 2, color: '#ffffff' }
        },
        branchvalues: 'total',
        insidetextorientation: 'radial'
      }]

      const layout = {
        height: 650,
        margin: { t: 20, b: 20, l: 20, r: 20 },
        sunburstcolorway: scenarioColors,
        font: {
          family: 'Arial, sans-serif, "Microsoft YaHei", "PingFang SC"',
          size: 11
        },
        uniformtext: {
          minsize: 10,
          mode: 'hide'
        }
      }

      const config = {
        responsive: true,
        displayModeBar: false,
        locale: 'zh-CN'
      }

      window.Plotly.purge(pieChart.value)
      window.Plotly.newPlot(pieChart.value, data, layout, config)
    }

    const submitTask = async () => {
      if (selectedQuestions.value.length < 1 || selectedQuestions.value.length > 10) {
        modelError.value = '请选择1-10个问题'
        return
      }

      if (selectedModels.value.length === 0) {
        modelError.value = '请至少选择一个模型'
        return
      }

      if (!myBrand.value) {
        modelError.value = '请输入您的品牌名称'
        return
      }

      submitting.value = true
      modelError.value = ''

      try {
        const competitorBrands = competitorBrandsInput.value
          .split(',')
          .map(b => b.trim())
          .filter(b => b)

        const response = await apiClient.post('/api/tasks/create', {
          keyword: keyword.value,
          my_brand: myBrand.value,
          competitor_brands: competitorBrands,
          questions: selectedQuestions.value.map(q => q.text),
          selected_models: selectedModels.value
        })

        router.push(`/tasks/${response.data.task_id}`)
      } catch (err) {
        modelError.value = err.response?.data?.error || '创建任务失败'
      } finally {
        submitting.value = false
      }
    }

    return {
      keyword,
      myBrand,
      competitorBrandsInput,
      customQuestion,
      questions,
      scenarios,
      selectedScenario,
      selectedQuestions,
      filteredQuestions,
      selectedModels,
      availableModels,
      loading,
      submitting,
      error,
      modelError,
      user,
      pieChart,
      currentStep,
      handleLogout,
      generateQuestions,
      toggleQuestion,
      toggleModel,
      getModelName,
      getModelDescription,
      addCustomQuestion,
      submitTask
    }
  }
}
</script>

<style scoped>
/* 简约现代样式 */
</style>

