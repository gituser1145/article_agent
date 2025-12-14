<template>
  <div class="max-w-7xl mx-auto px-6 py-8">
    <!-- 加载状态 -->
    <div v-if="loading" class="flex flex-col items-center justify-center min-h-[60vh]">
      <div class="w-16 h-16 border-4 border-blue-200 border-t-blue-600 rounded-full animate-spin mb-6"></div>
      <h3 class="text-xl font-bold text-slate-800 mb-2">正在加载任务详情...</h3>
      <p class="text-slate-500">正在获取最新的分析数据</p>
    </div>

    <!-- 任务详情 -->
    <div v-else-if="mainTask" class="fade-in">
      <!-- 导航面包屑 -->
      <div class="flex items-center gap-3 mb-6 text-sm text-slate-500">
        <button @click="$router.push('/tasks')" class="hover:text-slate-800 transition-colors flex items-center gap-2">
          <i class="fas fa-arrow-left"></i>
          返回任务列表
        </button>
        <span class="text-slate-300">/</span>
        <span class="text-slate-800 font-medium">任务详情</span>
      </div>

      <!-- 主任务头部 -->
      <div class="bg-white border border-slate-100 rounded-3xl overflow-hidden shadow-lg shadow-slate-200/50 mb-8">
        <!-- 顶部信息栏 -->
        <div class="px-8 py-5 bg-slate-50/50 border-b border-slate-100">
          <div class="flex flex-wrap items-center justify-between gap-4 text-sm">
            <div class="flex flex-wrap items-center gap-6 text-slate-500">
              <div class="flex items-center gap-2">
                <i class="fas fa-clock text-slate-400"></i>
                <span>创建于 {{ formatTime(mainTask.created_at) }}</span>
              </div>
              <div v-if="mainTask.started_at" class="flex items-center gap-2">
                <i class="fas fa-play-circle text-slate-400"></i>
                <span>开始于 {{ formatTime(mainTask.started_at) }}</span>
              </div>
              <div v-if="mainTask.completed_at" class="flex items-center gap-2 text-green-600">
                <i class="fas fa-check-circle"></i>
                <span>完成于 {{ formatTime(mainTask.completed_at) }}</span>
              </div>
              <div v-if="mainTask.completed_at && mainTask.started_at" class="flex items-center gap-2 text-blue-600">
                <i class="fas fa-stopwatch"></i>
                <span>耗时 {{ getDuration() }}</span>
              </div>
            </div>
            
            <div v-if="mainTask.status === 'completed'">
              <button
                @click="viewReport"
                class="px-6 py-2.5 bg-slate-900 text-white rounded-xl hover:shadow-lg hover:shadow-slate-900/20 transition-all transform hover:scale-105 flex items-center gap-2 font-medium"
              >
                <i class="fas fa-chart-pie"></i>
                查看完整报告
              </button>
            </div>
          </div>
        </div>

        <!-- 任务标题和进度 -->
        <div class="px-8 py-8">
          <div class="flex flex-col md:flex-row md:items-center justify-between gap-6">
            <div class="flex items-start gap-5">
              <div
                :class="['w-16 h-16 rounded-2xl flex items-center justify-center shadow-sm', statusColors[mainTask.status]?.bg || 'bg-slate-100']"
                v-html="getStatusIcon(mainTask.status)"
              ></div>
              <div>
                <h2 class="text-2xl font-bold text-slate-800 mb-2">{{ mainTask.keyword || '品牌分析任务' }}</h2>
                <div class="flex items-center gap-3">
                  <span :class="['px-3 py-1 rounded-lg text-xs font-medium border', statusColors[mainTask.status]?.badge || 'bg-slate-50 text-slate-500 border-slate-200']">
                    {{ statusText[mainTask.status] || mainTask.status }}
                  </span>
                  <span class="text-slate-500 text-sm">
                    <span class="text-blue-600 font-bold">{{ mainTask.completed_subtasks || 0 }}</span> / {{ mainTask.total_subtasks || 0 }} 分析节点已完成
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Generation Progress (Embedded) -->
      <GenerationProgressV2 
        v-if="showOverlay" 
        :loading="isProcessing" 
        :selected-models="mainTask?.selected_models || []"
        :embedded="true"
        @close="showOverlay = false"
      />

      <!-- 执行状态总览 -->
      <div class="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        <!-- 状态概览 -->
        <div class="lg:col-span-3 bg-white border border-slate-100 rounded-2xl p-6 shadow-md shadow-slate-200/50">
          <h3 class="text-lg font-bold text-slate-800 mb-6 flex items-center gap-2">
            <i class="fas fa-microchip text-blue-500"></i>
            分析矩阵状态
            <span class="ml-2 px-2 py-0.5 bg-blue-50 text-blue-600 rounded text-xs border border-blue-100 font-normal">
              {{ questions.length }} 维度 × {{ models.length }} 模型
          </span>
        </h3>

        <!-- 模型状态卡片 -->
          <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div 
            v-for="model in models" 
            :key="model"
              class="bg-slate-50 border border-slate-100 rounded-xl p-5 hover:border-blue-200 hover:shadow-sm transition-all"
          >
              <div class="flex items-center justify-between mb-4">
                <div class="flex items-center gap-3">
                  <div class="w-8 h-8 rounded-lg bg-white shadow-sm flex items-center justify-center overflow-hidden">
                    <img
                      :src="getModelLogoPath(model)"
                      :alt="model"
                      class="w-full h-full object-contain"
                      @error="handleImageError"
                    />
                  </div>
                  <h4 class="font-semibold text-slate-700">{{ getModelDisplayName(model) }}</h4>
              </div>
                <span class="text-xs font-mono text-slate-400">
                  {{ getModelCompletedCount(model) }}/{{ questions.length }}
              </span>
            </div>
            
            <!-- 进度条 -->
              <div class="w-full bg-white rounded-full h-1.5 mb-3 border border-slate-100">
              <div 
                  class="bg-blue-500 h-1.5 rounded-full transition-all duration-500"
                :style="{ width: `${(getModelCompletedCount(model) / questions.length) * 100}%` }"
              ></div>
            </div>

            <!-- 状态标记 -->
            <div class="flex flex-wrap gap-1">
              <div 
                v-for="(q, qIndex) in questions" 
                :key="`${model}-${qIndex}`"
                :class="[
                    'w-6 h-1 rounded-full transition-colors',
                  getSubTaskStatusClass(qIndex, model)
                ]"
                  :title="`问题 ${qIndex + 1}: ${getSubTaskStatus(qIndex, model)}`"
                ></div>
            </div>
          </div>
        </div>

        <!-- 聚合任务 -->
          <div v-if="aggregationTask" class="mt-6 bg-gradient-to-r from-purple-50 to-indigo-50 border border-purple-100 rounded-xl p-4 flex items-center gap-4">
             <div :class="['w-10 h-10 rounded-lg flex items-center justify-center text-lg shadow-sm', getAggregationStatusBg()]">
              <i :class="getAggregationStatusIcon()"></i>
            </div>
            <div class="flex-1">
              <h4 class="font-semibold text-slate-700">最终报告生成</h4>
              <p class="text-xs text-slate-500 mt-1">{{ getAggregationStatusText() }}</p>
            </div>
            <div class="text-xs px-3 py-1 rounded-full bg-white text-purple-600 border border-purple-100 font-medium shadow-sm">
              {{ aggregationTask.status === 'completed' ? '已就绪' : '处理中' }}
            </div>
          </div>
        </div>
      </div>

      <!-- 问题详细分析 -->
      <div class="bg-white border border-slate-100 rounded-2xl p-6 shadow-md shadow-slate-200/50">
        <h3 class="text-lg font-bold text-slate-800 mb-6 flex items-center gap-2">
          <i class="fas fa-list-alt text-green-500"></i>
          详细分析记录
        </h3>

        <div class="space-y-3">
          <div 
            v-for="(question, qIndex) in questions" 
            :key="qIndex"
            class="border border-slate-100 rounded-xl overflow-hidden bg-white transition-all duration-300 hover:shadow-md"
          >
            <!-- 问题标题 -->
            <button
              @click="toggleQuestion(qIndex)"
              class="w-full px-6 py-4 flex items-center justify-between hover:bg-slate-50 transition-colors group"
            >
              <div class="flex items-center gap-4 flex-1 text-left">
                <div class="flex-shrink-0 w-8 h-8 bg-blue-50 text-blue-600 border border-blue-100 rounded-lg flex items-center justify-center font-bold text-sm group-hover:bg-blue-600 group-hover:text-white transition-colors">
                  {{ qIndex + 1 }}
                </div>
                <div class="flex-1">
                  <p class="text-slate-700 font-medium group-hover:text-slate-900 transition-colors">{{ question }}</p>
                  <p class="text-xs text-slate-400 mt-1 flex items-center gap-2">
                    <span class="w-2 h-2 rounded-full" :class="getQuestionCompletedCount(qIndex) === models.length ? 'bg-green-500' : 'bg-yellow-500'"></span>
                    {{ getQuestionCompletedCount(qIndex) }} / {{ models.length }} 模型已完成
                  </p>
                </div>
              </div>
              <i :class="['fas text-slate-400 transition-transform duration-300', expandedQuestions[qIndex] ? 'fa-chevron-up rotate-180' : 'fa-chevron-down']"></i>
            </button>

            <!-- 展开内容 -->
            <div v-if="expandedQuestions[qIndex]" class="border-t border-slate-100 bg-slate-50/30">
              <div 
                v-for="model in models" 
                :key="`${qIndex}-${model}`"
                class="border-b border-slate-100 last:border-b-0 px-6 py-4"
              >
                <div class="flex items-start gap-4">
                  <!-- 状态图标 -->
                  <div class="mt-1">
                     <div v-if="getSubTask(qIndex, model)?.status === 'completed'" class="text-green-500" title="完成">
                       <i class="fas fa-check-circle"></i>
                     </div>
                     <div v-else-if="getSubTask(qIndex, model)?.status === 'failed'" class="text-red-500" title="失败">
                       <i class="fas fa-times-circle"></i>
                     </div>
                     <div v-else class="text-blue-500 animate-pulse" title="处理中">
                       <i class="fas fa-spinner fa-spin"></i>
                     </div>
                  </div>

                    <div class="flex-1 min-w-0">
                      <div class="flex items-center gap-2 mb-2">
                      <span class="font-medium text-slate-600 text-sm bg-white px-2 py-0.5 rounded border border-slate-200 shadow-sm">{{ getModelDisplayName(model) }}</span>
                      <span v-if="getSubTask(qIndex, model)?.status === 'processing'" class="text-xs text-blue-500">正在思考...</span>
                      </div>
                      
                    <!-- 分析内容 -->
                      <div v-if="getSubTask(qIndex, model)?.status === 'completed' && getSubTask(qIndex, model)?.result">
                      <div class="prose prose-slate prose-sm max-w-none">
                        <!-- 优先显示文本分析 -->
                        <div v-if="getSubTask(qIndex, model).result.analysis" class="text-slate-600 text-sm leading-relaxed bg-white p-4 rounded-lg border border-slate-200 mb-3">
                            {{ getSubTask(qIndex, model).result.analysis }}
                        </div>
                        
                        <!-- 如果有品牌属性（优势/劣势），也显示出来 -->
                        <div v-if="getSubTask(qIndex, model).result.brand_attributes" class="grid grid-cols-1 gap-3">
                          <div v-for="(attrs, brand) in getSubTask(qIndex, model).result.brand_attributes" :key="brand" class="bg-slate-50 p-3 rounded-lg text-xs">
                             <strong class="block text-slate-700 mb-1">{{ brand }}</strong>
                             <div v-if="attrs.advantages && attrs.advantages.length" class="mb-1">
                               <span class="text-green-600 font-medium">优势：</span>
                               <span class="text-slate-500">{{ attrs.advantages.join('、') }}</span>
                             </div>
                             <div v-if="attrs.weaknesses && attrs.weaknesses.length">
                               <span class="text-red-500 font-medium">劣势：</span>
                               <span class="text-slate-500">{{ attrs.weaknesses.join('、') }}</span>
                             </div>
                          </div>
                        </div>

                        <div v-if="!getSubTask(qIndex, model).result.analysis && !getSubTask(qIndex, model).result.brand_attributes" class="text-slate-400 italic text-sm">暂无详细分析内容</div>
                      </div>
                    </div>
                    <div v-else-if="getSubTask(qIndex, model)?.status === 'failed'" class="text-red-500 text-sm bg-red-50 p-3 rounded-lg border border-red-100 inline-block">
                      {{ getSubTask(qIndex, model).error_message || '分析失败' }}
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 错误状态 -->
    <div v-if="error || (!loading && !mainTask)" class="flex flex-col items-center justify-center min-h-[60vh] text-center">
      <div class="w-20 h-20 bg-slate-100 rounded-full flex items-center justify-center mb-6 text-slate-400">
        <i class="fas fa-search text-3xl"></i>
      </div>
      <h3 class="text-xl font-bold text-slate-800 mb-2">找不到任务</h3>
      <p class="text-slate-500 mb-6">{{ error || '任务可能已被删除或您没有权限访问' }}</p>
      <button @click="$router.push('/tasks')" class="px-6 py-2.5 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition-all shadow-lg shadow-blue-600/20">
        返回任务列表
      </button>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import taskService from '@/services/taskService'
import SubTaskCard from '@/components/SubTaskCard.vue'
import GenerationProgressV2 from '@/components/GenerationProgressV2.vue'

export default {
  name: 'TaskDetail',
  components: {
    SubTaskCard,
    GenerationProgressV2
  },
  
  setup() {
    const route = useRoute()
    const router = useRouter()
    
    const mainTask = ref(null)
    const subTasks = ref([])
    const loading = ref(true)
    const error = ref('')
    const pollInterval = ref(null)
    const expandedQuestions = ref({})
    const showOverlay = ref(false)

    const isProcessing = computed(() => {
      return mainTask.value && (mainTask.value.status === 'processing' || mainTask.value.status === 'pending')
    })

    const statusColors = {
      pending: { bg: 'bg-yellow-50', icon: 'text-yellow-500', text: 'text-yellow-600', badge: 'bg-yellow-50 text-yellow-600 border-yellow-200' },
      processing: { bg: 'bg-blue-50', icon: 'text-blue-500', text: 'text-blue-600', badge: 'bg-blue-50 text-blue-600 border-blue-200' },
      completed: { bg: 'bg-green-50', icon: 'text-green-500', text: 'text-green-600', badge: 'bg-green-50 text-green-600 border-green-200' },
      failed: { bg: 'bg-red-50', icon: 'text-red-500', text: 'text-red-600', badge: 'bg-red-50 text-red-600 border-red-200' },
      cancelled: { bg: 'bg-slate-50', icon: 'text-slate-400', text: 'text-slate-500', badge: 'bg-slate-50 text-slate-500 border-slate-200' }
    }

    const statusIcons = {
      pending: 'fas fa-hourglass-half',
      processing: 'fas fa-spinner fa-spin',
      completed: 'fas fa-check-circle',
      failed: 'fas fa-times-circle',
      cancelled: 'fas fa-ban'
    }

      const getStatusIcon = (status) => {
      if (status === 'processing') {
        return '<img src="/images/icons/processing.gif" class="w-8 h-8" />'
      }
      return `<i class="${statusIcons[status] || 'fas fa-question'}"></i>`
    }

    const statusText = {
      pending: '等待开始',
      processing: '分析进行中',
      completed: '已完成',
      failed: '分析失败',
      cancelled: '已取消'
    }

    const handleImageError = (event) => {
      // 当图片加载失败时，显示默认的机器人图标
      event.target.style.display = 'none'
      // 在图片容器中添加默认图标
      const parent = event.target.parentElement
      if (parent) {
        parent.innerHTML = '<i class="fas fa-robot text-blue-600"></i>'
      }
    }

    const questions = computed(() => mainTask.value?.questions || [])
    const models = computed(() => mainTask.value?.selected_models || [])
    const aggregationTask = computed(() => subTasks.value.find(st => st.task_type === 'aggregation'))

    const getModelDisplayName = (model) => {
      const names = { 'DeepSeek': 'DeepSeek', 'Kimi': 'Kimi', 'DouBao': '豆包', 'Qwen': '通义', '元宝': '元宝' }
      return names[model] || model
    }

    // 获取模型 Logo 路径的方法
    const getModelLogoPath = (modelName) => {
      if (modelName === 'Gemini') {
        return '/images/models/gemini.svg'
      }
      return `/images/models/${modelName}.png`
    }

    const getSubTask = (questionIndex, modelName) => {
      return subTasks.value.find(st => st.task_type === 'analysis' && st.question_index === questionIndex && st.model_name === modelName)
    }

    const getSubTaskStatus = (questionIndex, modelName) => {
      const st = getSubTask(questionIndex, modelName)
      return statusText[st?.status] || '等待中'
    }

    const getSubTaskStatusClass = (questionIndex, modelName) => {
      const st = getSubTask(questionIndex, modelName)
      if (!st) return 'bg-slate-200'
      
      switch(st.status) {
        case 'completed': return 'bg-green-500'
        case 'processing': return 'bg-blue-500 animate-pulse'
        case 'failed': return 'bg-red-500'
        default: return 'bg-yellow-400'
      }
    }

    const getModelCompletedCount = (modelName) => {
      return subTasks.value.filter(st => 
        st.task_type === 'analysis' && 
        st.model_name === modelName && 
        st.status === 'completed'
      ).length
    }

    const getQuestionCompletedCount = (questionIndex) => {
      return subTasks.value.filter(st => 
        st.task_type === 'analysis' && 
        st.question_index === questionIndex && 
        st.status === 'completed'
      ).length
    }

    const getAggregationStatusBg = () => {
      if (!aggregationTask.value) return 'bg-slate-100 text-slate-400'
      switch(aggregationTask.value.status) {
        case 'completed': return 'bg-green-100 text-green-600'
        case 'processing': return 'bg-blue-100 text-blue-600'
        case 'failed': return 'bg-red-100 text-red-600'
        default: return 'bg-yellow-100 text-yellow-600'
      }
    }

    const getAggregationStatusIcon = () => {
      if (!aggregationTask.value) return 'fas fa-question'
      switch(aggregationTask.value.status) {
        case 'completed': return 'fas fa-check'
        case 'processing': return 'fas fa-spinner fa-spin'
        case 'failed': return 'fas fa-times'
        default: return 'fas fa-clock'
      }
    }

    const getAggregationStatusText = () => {
      if (!aggregationTask.value) return '等待生成报告...'
      const completed = mainTask.value?.completed_subtasks || 0
      const total = mainTask.value?.total_subtasks || 0
      
      switch(aggregationTask.value.status) {
        case 'completed': return '分析报告已生成'
        case 'processing': return '正在整合分析结果...'
        case 'failed': return '报告生成失败'
        default: return `分析中 (${completed}/${total})`
      }
    }

    const toggleQuestion = (qIndex) => {
      expandedQuestions.value[qIndex] = !expandedQuestions.value[qIndex]
    }

    const formatTime = (dateString) => {
      if (!dateString) return '-'
      const date = new Date(dateString)
      return date.toLocaleString('zh-CN', {
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit'
      })
    }

    const getDuration = () => {
      if (!mainTask.value?.started_at || !mainTask.value?.completed_at) return '-'
      const start = new Date(mainTask.value.started_at)
      const end = new Date(mainTask.value.completed_at)
      const seconds = Math.floor((end - start) / 1000)
      
      if (seconds < 60) return `${seconds}秒`
      const minutes = Math.floor(seconds / 60)
      const remainingSeconds = seconds % 60
      return `${minutes}分${remainingSeconds}秒`
    }

    const viewReport = () => {
      router.push(`/reports/${mainTask.value.task_id}`)
    }

    const fetchTaskData = async () => {
      const taskId = route.params.id
      if (!taskId) {
        error.value = '缺少任务ID'
        loading.value = false
        return
      }

      try {
        const mainTaskResponse = await taskService.getTask(taskId)
        mainTask.value = mainTaskResponse.task
        
        // Initialize overlay state
        if (mainTask.value.status === 'processing' || mainTask.value.status === 'pending') {
          showOverlay.value = true
        }

        const subTasksResponse = await taskService.getSubTasks(taskId)
        subTasks.value = subTasksResponse.subtasks || []
        
        loading.value = false
      } catch (err) {
        error.value = err.response?.data?.error || '获取任务详情失败'
        loading.value = false
      }
    }

    const startPolling = () => {
      if (pollInterval.value) clearInterval(pollInterval.value)

      pollInterval.value = setInterval(async () => {
        if (!mainTask.value) return

        if (mainTask.value.status === 'processing' || mainTask.value.status === 'pending') {
          try {
            const mainTaskResponse = await taskService.getTask(mainTask.value.task_id)
            mainTask.value = mainTaskResponse.task
            
            const subTasksResponse = await taskService.getSubTasks(mainTask.value.task_id)
            subTasks.value = subTasksResponse.subtasks || []
          } catch (err) {
            console.error('刷新任务状态失败:', err)
          }
        } else {
          // Task finished (or failed/cancelled)
          if (pollInterval.value) {
            clearInterval(pollInterval.value)
            pollInterval.value = null
          }
        }
      }, 2000)
    }

    onMounted(async () => {
      await fetchTaskData()
      if (mainTask.value) {
        startPolling()
      }
    })

    onUnmounted(() => {
      if (pollInterval.value) {
        clearInterval(pollInterval.value)
      }
    })

    return {
      mainTask,
      subTasks,
      loading,
      error,
      statusColors,
      statusIcons,
      statusText,
      questions,
      models,
      aggregationTask,
      expandedQuestions,
      getModelDisplayName,
      getModelLogoPath,
      getSubTask,
      getSubTaskStatus,
      getSubTaskStatusClass,
      getModelCompletedCount,
      getQuestionCompletedCount,
      getAggregationStatusBg,
      getAggregationStatusIcon,
      getAggregationStatusText,
      toggleQuestion,
      formatTime,
      getDuration,
      viewReport,
      handleImageError,
      getStatusIcon,
      isProcessing,
      showOverlay
    }
  }
}
</script>

<style scoped>
@keyframes shimmer {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}

.fade-in {
  animation: fadeIn 0.3s ease-out forwards;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}
</style>