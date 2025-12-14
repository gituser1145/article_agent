<template>
  <div class="min-h-screen bg-gradient-to-br from-slate-50 via-blue-50 to-slate-100">
    <!-- 导航栏 -->
    <nav class="bg-white shadow-sm border-b border-gray-200">
      <div class="max-w-7xl mx-auto px-6 py-4">
        <div class="flex items-center justify-between">
          <button @click="$router.push('/tasks')" class="text-gray-600 hover:text-brand">
            <i class="fas fa-arrow-left mr-2"></i>返回任务列表
          </button>
          <h1 class="text-xl font-bold text-gray-800">任务详情</h1>
          <button @click="$router.push('/')" class="text-gray-600 hover:text-brand">
            <i class="fas fa-home mr-2"></i>首页
          </button>
        </div>
      </div>
    </nav>

    <!-- 加载状态 -->
    <div v-if="loading" class="flex items-center justify-center min-h-[60vh]">
      <div class="text-center">
        <div class="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-brand"></div>
        <p class="mt-4 text-gray-600">加载任务详情中...</p>
      </div>
    </div>

    <!-- 任务详情 -->
    <div v-else-if="mainTask" class="max-w-7xl mx-auto px-6 py-8">
      <!-- 主任务头部 -->
      <div class="bg-white rounded-2xl shadow-lg overflow-hidden mb-6">
        <!-- 顶部信息栏 -->
        <div class="px-8 py-4 bg-gray-50 border-b border-gray-200">
          <div class="flex items-center justify-between text-sm">
            <div class="flex items-center gap-6">
              <div>
                <span class="text-gray-500">创建时间</span>
                <span class="ml-2 font-medium text-gray-800">{{ formatTime(mainTask.created_at) }}</span>
              </div>
              <div v-if="mainTask.started_at">
                <span class="text-gray-500">开始时间</span>
                <span class="ml-2 font-medium text-gray-800">{{ formatTime(mainTask.started_at) }}</span>
              </div>
              <div v-if="mainTask.completed_at">
                <span class="text-gray-500">完成时间</span>
                <span class="ml-2 font-medium text-green-600">{{ formatTime(mainTask.completed_at) }}</span>
              </div>
              <div v-if="mainTask.completed_at && mainTask.started_at">
                <span class="text-gray-500">耗时</span>
                <span class="ml-2 font-medium text-blue-600">{{ getDuration() }}</span>
              </div>
            </div>
            <div v-if="mainTask.status === 'completed'">
              <button
                @click="viewReport"
                class="px-6 py-2 bg-brand text-white rounded-xl hover:bg-brand-dark transition-all transform hover:scale-105 shadow-lg"
              >
                <i class="fas fa-chart-line mr-2"></i>
                查看完整报告
              </button>
            </div>
          </div>
        </div>

        <!-- 任务标题和进度 -->
        <div :class="['px-8 py-6', statusColors[mainTask.status]?.bg || 'bg-gray-50']">
          <div class="flex items-center justify-between mb-4">
            <div class="flex items-center gap-4">
              <div :class="['w-16 h-16 rounded-full flex items-center justify-center', statusColors[mainTask.status]?.icon || 'bg-white']">
                <i :class="['text-2xl', statusIcons[mainTask.status] || 'fas fa-question', statusColors[mainTask.status]?.text || 'text-gray-600']"></i>
              </div>
              <div>
                <h2 class="text-2xl font-bold text-gray-800 mb-1">{{ mainTask.keyword || '品牌分析任务' }}</h2>
                <div class="flex items-center gap-3">
                  <span :class="['px-3 py-1 rounded-full text-sm font-medium', statusColors[mainTask.status]?.badge || 'bg-gray-200 text-gray-700']">
                    {{ statusText[mainTask.status] || mainTask.status }}
                  </span>
                  <span class="text-gray-600 text-sm">
                    {{ mainTask.completed_subtasks || 0 }} / {{ mainTask.total_subtasks || 0 }} 任务完成
                  </span>
                </div>
              </div>
            </div>
          </div>

          <!-- 进度条 -->
          <div class="flex items-center gap-4">
            <div class="flex-1">
              <div class="flex items-center justify-between mb-2">
                <span class="text-sm font-medium text-gray-700">总体进度</span>
                <span class="text-sm font-bold text-brand">{{ mainTask.progress || 0 }}%</span>
              </div>
              <div class="w-full bg-gray-200 rounded-full h-3 overflow-hidden">
                <div 
                  class="bg-gradient-to-r from-blue-500 to-blue-600 h-3 rounded-full transition-all duration-500"
                  :style="{ width: `${mainTask.progress || 0}%` }"
                ></div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 执行状态总览 - 紧凑布局 -->
      <div class="bg-white rounded-2xl shadow-lg p-6 mb-6">
        <h3 class="text-lg font-bold text-gray-800 mb-4 flex items-center">
          <i class="fas fa-tasks text-blue-500 mr-2"></i>
          执行状态总览
          <span class="ml-2 px-2 py-1 bg-blue-100 text-blue-700 rounded-full text-xs">
            {{ questions.length }}问题 × {{ models.length }}模型 = {{ mainTask.total_subtasks - 1 }}分析任务
          </span>
        </h3>

        <!-- 模型状态卡片 -->
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
          <div 
            v-for="model in models" 
            :key="model"
            class="border-2 border-gray-200 rounded-xl p-4 hover:shadow-md transition-shadow"
          >
            <div class="flex items-center justify-between mb-3">
              <div class="flex items-center gap-2">
                <i class="fas fa-robot text-blue-500"></i>
                <h4 class="font-semibold text-gray-800">{{ getModelDisplayName(model) }}</h4>
              </div>
              <span class="text-sm text-gray-600">
                {{ getModelCompletedCount(model) }} / {{ questions.length }}
              </span>
            </div>
            
            <!-- 进度条 -->
            <div class="w-full bg-gray-200 rounded-full h-2 mb-2">
              <div 
                class="bg-blue-500 h-2 rounded-full transition-all duration-500"
                :style="{ width: `${(getModelCompletedCount(model) / questions.length) * 100}%` }"
              ></div>
            </div>

            <!-- 状态标记 -->
            <div class="flex flex-wrap gap-1">
              <div 
                v-for="(q, qIndex) in questions" 
                :key="`${model}-${qIndex}`"
                :class="[
                  'w-6 h-6 rounded flex items-center justify-center text-xs',
                  getSubTaskStatusClass(qIndex, model)
                ]"
                :title="`Q${qIndex + 1}: ${getSubTaskStatus(qIndex, model)}`"
              >
                {{ qIndex + 1 }}
              </div>
            </div>
          </div>
        </div>

        <!-- 聚合任务 -->
        <div v-if="aggregationTask" class="border-2 border-purple-200 rounded-xl p-4 bg-purple-50">
          <div class="flex items-center gap-3">
            <div :class="['w-12 h-12 rounded-full flex items-center justify-center', getAggregationStatusBg()]">
              <i :class="['text-xl', getAggregationStatusIcon()]"></i>
            </div>
            <div class="flex-1">
              <h4 class="font-semibold text-gray-800">报告生成任务</h4>
              <p class="text-sm text-gray-600">{{ getAggregationStatusText() }}</p>
            </div>
            <SubTaskCard :subtask="aggregationTask" />
          </div>
        </div>
      </div>

      <!-- 问题详细答案 -->
      <div class="bg-white rounded-2xl shadow-lg p-6">
        <h3 class="text-lg font-bold text-gray-800 mb-4 flex items-center">
          <i class="fas fa-list text-green-500 mr-2"></i>
          问题详细分析
        </h3>

        <div class="space-y-4">
          <div 
            v-for="(question, qIndex) in questions" 
            :key="qIndex"
            class="border-2 border-gray-200 rounded-xl overflow-hidden hover:border-blue-300 transition-all"
          >
            <!-- 问题标题 - 可点击展开 -->
            <button
              @click="toggleQuestion(qIndex)"
              class="w-full px-6 py-4 bg-gray-50 hover:bg-gray-100 flex items-center justify-between transition-colors"
            >
              <div class="flex items-center gap-3 flex-1 text-left">
                <div class="flex-shrink-0 w-10 h-10 bg-brand text-white rounded-full flex items-center justify-center font-bold">
                  {{ qIndex + 1 }}
                </div>
                <div class="flex-1">
                  <p class="text-gray-800 font-medium">{{ question }}</p>
                  <p class="text-sm text-gray-500 mt-1">
                    {{ getQuestionCompletedCount(qIndex) }} / {{ models.length }} 模型已完成
                  </p>
                </div>
              </div>
              <i :class="['fas transition-transform', expandedQuestions[qIndex] ? 'fa-chevron-up' : 'fa-chevron-down']"></i>
            </button>

            <!-- 问题的模型回答 - 可展开 -->
            <div v-if="expandedQuestions[qIndex]" class="border-t border-gray-200">
              <div 
                v-for="model in models" 
                :key="`${qIndex}-${model}`"
                class="border-b border-gray-100 last:border-b-0"
              >
                <div class="px-6 py-4">
                  <div class="flex items-start gap-3">
                    <SubTaskCard 
                      v-if="getSubTask(qIndex, model)"
                      :subtask="getSubTask(qIndex, model)"
                      class="flex-shrink-0"
                    />
                    <div class="flex-1 min-w-0">
                      <div class="flex items-center gap-2 mb-2">
                        <i class="fas fa-robot text-gray-400"></i>
                        <span class="font-semibold text-gray-700">{{ getModelDisplayName(model) }}</span>
                      </div>
                      
                      <!-- 如果任务完成，显示分析结果 -->
                      <div v-if="getSubTask(qIndex, model)?.status === 'completed' && getSubTask(qIndex, model)?.result">
                        <div class="prose prose-sm max-w-none">
                          <div v-if="getSubTask(qIndex, model).result.analysis" class="bg-gray-50 rounded-lg p-4 text-sm text-gray-700 whitespace-pre-wrap">
                            {{ getSubTask(qIndex, model).result.analysis }}
                          </div>
                          <div v-else class="text-gray-400 italic">暂无分析内容</div>
                        </div>
                      </div>
                      <div v-else-if="getSubTask(qIndex, model)?.status === 'failed'" class="text-red-600 text-sm">
                        <i class="fas fa-exclamation-circle mr-1"></i>
                        {{ getSubTask(qIndex, model).error_message || '分析失败' }}
                      </div>
                      <div v-else class="text-gray-400 text-sm italic">
                        等待分析...
                      </div>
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
    <div v-else class="flex items-center justify-center min-h-[60vh]">
      <div class="text-center">
        <i class="fas fa-exclamation-circle text-red-500 text-5xl mb-4"></i>
        <p class="text-gray-600">{{ error || '任务不存在' }}</p>
        <button @click="$router.push('/tasks')" class="mt-4 px-6 py-2 bg-brand text-white rounded-lg hover:bg-brand-dark">
          返回任务列表
        </button>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import taskService from '@/services/taskService'
import SubTaskCard from '@/components/SubTaskCard.vue'

export default {
  name: 'TaskDetail',
  components: {
    SubTaskCard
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

    const statusColors = {
      pending: { bg: 'bg-yellow-50', icon: 'bg-white', text: 'text-yellow-600', badge: 'bg-yellow-200 text-yellow-800' },
      processing: { bg: 'bg-blue-50', icon: 'bg-white', text: 'text-blue-600', badge: 'bg-blue-200 text-blue-800' },
      completed: { bg: 'bg-green-50', icon: 'bg-white', text: 'text-green-600', badge: 'bg-green-200 text-green-800' },
      failed: { bg: 'bg-red-50', icon: 'bg-white', text: 'text-red-600', badge: 'bg-red-200 text-red-800' },
      cancelled: { bg: 'bg-gray-50', icon: 'bg-white', text: 'text-gray-600', badge: 'bg-gray-200 text-gray-800' }
    }

    const statusIcons = {
      pending: 'fas fa-hourglass-half',
      processing: 'fas fa-spinner fa-spin',
      completed: 'fas fa-check-circle',
      failed: 'fas fa-times-circle',
      cancelled: 'fas fa-ban'
    }

    const statusText = {
      pending: '等待处理',
      processing: '分析中',
      completed: '已完成',
      failed: '失败',
      cancelled: '已取消'
    }

    const questions = computed(() => mainTask.value?.questions || [])
    const models = computed(() => mainTask.value?.selected_models || [])
    const aggregationTask = computed(() => subTasks.value.find(st => st.task_type === 'aggregation'))

    const getModelDisplayName = (model) => {
      const names = { 'DeepSeek': 'DeepSeek', 'Kimi': 'Kimi', 'DouBao': '豆包', 'Qwen': '通义', '元宝': '元宝' }
      return names[model] || model
    }

    const getSubTask = (questionIndex, modelName) => {
      return subTasks.value.find(st => st.task_type === 'analysis' && st.question_index === questionIndex && st.model_name === modelName)
    }

    const getSubTaskStatus = (questionIndex, modelName) => {
      const st = getSubTask(questionIndex, modelName)
      return statusText[st?.status] || '未知'
    }

    const getSubTaskStatusClass = (questionIndex, modelName) => {
      const st = getSubTask(questionIndex, modelName)
      if (!st) return 'bg-gray-200 text-gray-600'
      
      switch(st.status) {
        case 'completed': return 'bg-green-500 text-white'
        case 'processing': return 'bg-blue-500 text-white animate-pulse'
        case 'failed': return 'bg-red-500 text-white'
        default: return 'bg-yellow-200 text-yellow-800'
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
      if (!aggregationTask.value) return 'bg-gray-200'
      switch(aggregationTask.value.status) {
        case 'completed': return 'bg-green-100'
        case 'processing': return 'bg-blue-100'
        case 'failed': return 'bg-red-100'
        default: return 'bg-yellow-100'
      }
    }

    const getAggregationStatusIcon = () => {
      if (!aggregationTask.value) return 'fas fa-question text-gray-400'
      switch(aggregationTask.value.status) {
        case 'completed': return 'fas fa-check-circle text-green-600'
        case 'processing': return 'fas fa-spinner fa-spin text-blue-600'
        case 'failed': return 'fas fa-times-circle text-red-600'
        default: return 'fas fa-clock text-yellow-600'
      }
    }

    const getAggregationStatusText = () => {
      if (!aggregationTask.value) return '等待创建'
      const completed = mainTask.value?.completed_subtasks - 1 || 0
      const total = mainTask.value?.total_subtasks - 1 || 0
      
      switch(aggregationTask.value.status) {
        case 'completed': return '报告已生成'
        case 'processing': return '正在生成报告...'
        case 'failed': return '生成失败'
        default: return `等待所有分析完成 (${completed}/${total})`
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
      viewReport
    }
  }
}
</script>

<style scoped>
.bg-brand {
  background-color: #3b82f6;
}

.text-brand {
  color: #3b82f6;
}

.bg-brand-dark {
  background-color: #2563eb;
}

.hover\:bg-brand-dark:hover {
  background-color: #2563eb;
}

.hover\:text-brand:hover {
  color: #3b82f6;
}
</style>

