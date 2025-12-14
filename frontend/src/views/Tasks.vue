<template>
  <div class="max-w-7xl mx-auto px-6 py-8">
    <div class="flex flex-col md:flex-row md:items-center justify-between mb-8 gap-4">
      <h1 class="text-3xl font-bold text-slate-800">任务历史</h1>

      <!-- 筛选 -->
        <div class="flex flex-wrap gap-4">
          <select
            v-model="filterStatus"
            @change="loadTasks"
          class="bg-white border border-slate-200 text-slate-700 rounded-xl px-4 py-2 outline-none focus:border-blue-500 focus:ring-1 focus:ring-blue-500 transition-all appearance-none cursor-pointer hover:bg-slate-50 shadow-sm"
          >
            <option value="">全部状态</option>
            <option value="pending">待处理</option>
            <option value="processing">处理中</option>
            <option value="completed">已完成</option>
            <option value="failed">失败</option>
            <option value="cancelled">已取消</option>
          </select>
          <button
            @click="loadTasks"
          class="px-4 py-2 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition-colors flex items-center gap-2 shadow-sm shadow-blue-600/20"
          >
          <i class="fas fa-sync-alt" :class="{ 'fa-spin': loading }"></i>
            刷新
          </button>
        </div>
      </div>

      <!-- 任务列表 -->
    <div v-if="loading && tasks.length === 0" class="text-center py-20">
      <div class="inline-block w-10 h-10 border-4 border-slate-200 border-t-blue-600 rounded-full animate-spin"></div>
      <p class="text-slate-500 mt-4">加载中...</p>
    </div>

    <div v-else-if="tasks.length === 0" class="text-center py-20 bg-white rounded-3xl border border-slate-100 shadow-sm">
      <div class="w-16 h-16 bg-slate-50 rounded-full flex items-center justify-center mx-auto mb-4 text-slate-400 text-2xl">
        <i class="fas fa-inbox"></i>
      </div>
      <p class="text-slate-500">暂无任务历史</p>
      <router-link to="/" class="mt-6 inline-flex items-center gap-2 px-6 py-2.5 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition-all shadow-lg shadow-blue-600/20">
        <i class="fas fa-plus"></i>
          创建新任务
        </router-link>
      </div>

    <div v-else class="grid grid-cols-1 gap-4">
        <div
          v-for="task in tasks"
          :key="task.task_id"
        class="bg-white border border-slate-100 rounded-2xl p-6 hover:shadow-lg hover:shadow-slate-200/50 hover:border-blue-100 transition-all duration-300 group"
        >
        <div class="flex flex-col md:flex-row md:items-start justify-between gap-4 mb-4">
            <div class="flex-1">
            <div class="flex items-center gap-3 mb-2">
              <h3 class="text-lg font-bold text-slate-800 group-hover:text-blue-600 transition-colors">
                {{ task.keyword }}
              </h3>
              <span :class="['px-2.5 py-0.5 text-xs font-medium rounded-full border', getStatusClass(task.status)]">
                  {{ getStatusText(task.status) }}
                </span>
              </div>
            
            <div class="flex flex-wrap items-center gap-4 text-xs text-slate-500">
              <span class="flex items-center gap-1.5">
                <i class="fas fa-hashtag"></i>
                {{ task.task_id.slice(0, 8) }}
              </span>
              <span class="w-1 h-1 rounded-full bg-slate-300"></span>
              <span class="flex items-center gap-1.5">
                <i class="fas fa-clock"></i>
                {{ formatDate(task.created_at) }}
              </span>
            </div>
          </div>

          <div class="flex items-center gap-2">
              <router-link
                :to="`/tasks/${task.task_id}`"
              class="px-4 py-2 bg-slate-50 text-slate-600 rounded-lg hover:bg-slate-100 hover:text-slate-900 text-sm transition-colors font-medium"
              >
              详情
              </router-link>
            
              <router-link
                v-if="task.status === 'completed'"
                :to="`/reports/${task.task_id}`"
              class="px-4 py-2 bg-blue-50 text-blue-600 border border-blue-100 rounded-lg hover:bg-blue-600 hover:text-white transition-colors text-sm font-medium"
              >
              <i class="fas fa-chart-pie mr-1"></i>
                查看报告
              </router-link>
            
              <button
                v-if="task.status === 'completed'"
                @click="retryTask(task.task_id)"
              class="px-4 py-2 bg-slate-50 text-slate-600 rounded-lg hover:bg-slate-100 hover:text-blue-600 text-sm transition-colors"
              title="基于此任务重新生成"
              >
              <i class="fas fa-redo"></i>
              </button>
            
              <button
                v-if="task.status === 'pending'"
                @click="cancelTask(task.task_id)"
              class="px-4 py-2 bg-red-50 text-red-500 border border-red-100 rounded-lg hover:bg-red-500 hover:text-white transition-colors text-sm"
              >
                取消
              </button>
            </div>
          </div>

          <!-- 进度条 -->
        <div v-if="task.status === 'processing'" class="mb-4 bg-slate-50 rounded-lg p-3 border border-slate-100">
          <div class="flex justify-between text-xs text-slate-500 mb-2">
            <span>{{ task.current_step || '正在处理...' }}</span>
            <span class="text-blue-600 font-bold">{{ task.progress }}%</span>
            </div>
          <div class="w-full bg-slate-200 rounded-full h-1.5 overflow-hidden">
              <div
              class="bg-blue-600 h-1.5 rounded-full transition-all duration-500 relative"
                :style="{ width: `${task.progress}%` }"
            >
              <div class="absolute inset-0 bg-white/20 w-full h-full animate-[shimmer_2s_infinite]"></div>
            </div>
            </div>
          </div>

          <!-- 问题列表 -->
        <div v-if="task.questions && task.questions.length > 0" class="flex flex-wrap gap-2">
              <span
                v-for="(question, index) in task.questions.slice(0, 3)"
                :key="index"
            class="px-2.5 py-1 text-xs bg-slate-50 text-slate-600 rounded border border-slate-200"
              >
                {{ question }}
              </span>
              <span
                v-if="task.questions.length > 3"
            class="px-2.5 py-1 text-xs text-slate-400"
              >
            +{{ task.questions.length - 3 }}
              </span>
          </div>
        </div>
      </div>

      <!-- 分页 -->
    <div v-if="totalPages > 1" class="mt-8 flex justify-center gap-2">
        <button
          v-for="page in totalPages"
          :key="page"
          @click="changePage(page)"
        class="w-10 h-10 rounded-lg text-sm font-medium transition-all"
        :class="page === currentPage ? 'bg-blue-600 text-white shadow-lg shadow-blue-600/20' : 'bg-white text-slate-600 border border-slate-200 hover:bg-slate-50'"
        >
          {{ page }}
        </button>
      </div>
  </div>
</template>

<script>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import taskService from '@/services/taskService'

export default {
  name: 'Tasks',
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()
    const user = computed(() => authStore.user)

    const tasks = ref([])
    const loading = ref(false)
    const filterStatus = ref('')
    const currentPage = ref(1)
    const pageSize = ref(20)
    const totalPages = ref(1)

    const loadTasks = async () => {
      loading.value = true
      try {
        const result = await taskService.getTaskList(
          currentPage.value,
          pageSize.value,
          filterStatus.value || null
        )
        tasks.value = result.tasks
        totalPages.value = result.total_pages
      } catch (err) {
        console.error('加载任务列表失败:', err)
      } finally {
        loading.value = false
      }
    }

    const changePage = (page) => {
      currentPage.value = page
      loadTasks()
    }

    const retryTask = async (taskId) => {
      try {
        const result = await taskService.retryTask(taskId)
        router.push(`/reports/${result.task_id}`)
      } catch (err) {
        alert('创建任务失败: ' + (err.response?.data?.error || err.message))
      }
    }

    const cancelTask = async (taskId) => {
      if (!confirm('确定要取消这个任务吗？')) return
      
      try {
        await taskService.cancelTask(taskId)
        loadTasks()
      } catch (err) {
        alert('取消任务失败: ' + (err.response?.data?.error || err.message))
      }
    }

    const getStatusText = (status) => {
      const statusMap = {
        pending: '待处理',
        processing: '处理中',
        completed: '已完成',
        failed: '失败',
        cancelled: '已取消'
      }
      return statusMap[status] || status
    }

    const getStatusClass = (status) => {
      const classMap = {
        pending: 'bg-yellow-50 text-yellow-600 border-yellow-200',
        processing: 'bg-blue-50 text-blue-600 border-blue-200',
        completed: 'bg-green-50 text-green-600 border-green-200',
        failed: 'bg-red-50 text-red-600 border-red-200',
        cancelled: 'bg-slate-50 text-slate-500 border-slate-200'
      }
      return classMap[status] || ''
    }

    const formatDate = (dateString) => {
      if (!dateString) return ''
      const date = new Date(dateString)
      return date.toLocaleString('zh-CN')
    }

    onMounted(() => {
      loadTasks()
    })

    return {
      user,
      tasks,
      loading,
      filterStatus,
      currentPage,
      totalPages,
      loadTasks,
      changePage,
      retryTask,
      cancelTask,
      getStatusText,
      getStatusClass,
      formatDate
    }
  }
}
</script>

<style scoped>
@keyframes shimmer {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}
</style>