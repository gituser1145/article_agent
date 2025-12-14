<template>
  <div class="max-w-7xl mx-auto px-6 py-8">
      <!-- 加载中 -->
    <div v-if="loading" class="text-center py-20">
      <div class="inline-block w-10 h-10 border-4 border-blue-100 border-t-blue-600 rounded-full animate-spin"></div>
      <p class="text-slate-500 mt-4">正在加载深度分析报告...</p>
      </div>

      <!-- 任务处理中 -->
    <div v-else-if="task && task.status !== 'completed'" class="bg-white rounded-3xl border border-slate-100 p-12 text-center max-w-2xl mx-auto mt-12 shadow-xl shadow-slate-200/50">
      <div class="w-16 h-16 bg-blue-50 rounded-full flex items-center justify-center mx-auto mb-6">
        <i class="fas fa-cog fa-spin text-2xl text-blue-600"></i>
      </div>
      <h2 class="text-2xl font-bold text-slate-800 mb-2">
            {{ getStatusText(task.status) }}
          </h2>
      <p class="text-slate-500 mb-8">{{ task.current_step || '正在进行全维深度分析...' }}</p>
          
          <!-- 进度条 -->
          <div class="max-w-md mx-auto">
        <div class="flex justify-between text-sm text-slate-500 mb-2">
          <span>分析进度</span>
          <span class="text-blue-600 font-mono">{{ task.progress }}%</span>
            </div>
        <div class="w-full bg-slate-100 rounded-full h-2 overflow-hidden">
              <div
            class="bg-gradient-to-r from-blue-600 to-indigo-500 h-2 rounded-full transition-all duration-500 relative"
                :style="{ width: `${task.progress}%` }"
          >
            <div class="absolute inset-0 bg-white/20 w-full h-full animate-[shimmer_2s_infinite]"></div>
          </div>
            </div>
          </div>

          <!-- 错误信息 -->
      <div v-if="task.status === 'failed' && task.error_message" class="mt-8 p-4 bg-red-50 border border-red-100 rounded-xl text-red-600 text-left">
        <div class="flex items-start gap-3">
          <i class="fas fa-exclamation-circle mt-1"></i>
          <div>
            <p class="font-bold mb-1">分析遇到问题</p>
            <p class="text-sm opacity-90">{{ task.error_message }}</p>
          </div>
        </div>
        <div class="mt-4 text-center">
            <button
              @click="retryTask"
            class="px-6 py-2 bg-red-500 text-white rounded-lg hover:bg-red-600 transition-colors text-sm font-medium"
            >
            重新尝试
            </button>
          </div>
        </div>
      </div>

      <!-- 报告内容 -->
    <div v-else-if="report" class="space-y-6" id="report-container">
        <!-- 报告头部 -->
      <div class="relative overflow-hidden bg-gradient-to-br from-blue-900 via-indigo-900 to-purple-900 rounded-3xl p-8 text-white shadow-2xl report-header">
        <div class="absolute top-0 right-0 w-96 h-96 bg-blue-500/20 blur-[100px] rounded-full pointer-events-none -translate-y-1/2 translate-x-1/2"></div>
        
        <div class="relative z-10 flex items-center justify-between flex-wrap gap-6">
            <div>
            <div class="flex items-center gap-3 text-blue-100 mb-2 text-sm font-medium">
               <span class="px-2.5 py-0.5 bg-white/10 rounded-lg border border-white/10 backdrop-blur-sm">
                {{ getModelNames(report) }}
              </span>
              <span>{{ formatDate(report.created_at) }}</span>
            </div>
            <h1 class="text-3xl md:text-4xl font-bold mb-4 leading-tight">
              {{ report.report_title || 'GEO 深度品牌分析报告' }}
              </h1>
            <div class="flex flex-wrap gap-2">
              <div class="flex items-center gap-2 px-3 py-1.5 bg-white/10 rounded-lg border border-white/10 backdrop-blur-md text-xs text-blue-100">
                <i class="fas fa-hashtag text-blue-300"></i>
                ID: {{ taskId.slice(0, 8) }}
              </div>
              <div class="flex items-center gap-2 px-3 py-1.5 bg-white/10 rounded-lg border border-white/10 backdrop-blur-md text-xs text-blue-100">
                <i class="fas fa-question-circle text-purple-300"></i>
                {{ task?.questions?.length || 0 }} 个核心问题
              </div>
              <div class="flex items-center gap-2 px-3 py-1.5 bg-white/10 rounded-lg border border-white/10 backdrop-blur-md text-xs text-blue-100">
                <i class="fas fa-robot text-indigo-300"></i>
                {{ report.visualization_data?.total_models || 0 }} 个分析模型
              </div>
            </div>
          </div>
          
          <div class="flex gap-3 no-print">
            <button
              @click="goBackTask"
              class="px-5 py-2.5 bg-white/10 hover:bg-white/20 text-white rounded-xl backdrop-blur-md border border-white/10 transition-all flex items-center gap-2 text-sm font-medium"
            >
              <i class="fas fa-arrow-left"></i>
              返回任务
            </button>
            <button
              @click="retryTask"
              class="px-5 py-2.5 bg-white/10 hover:bg-white/20 text-white rounded-xl backdrop-blur-md border border-white/10 transition-all flex items-center gap-2 text-sm font-medium"
            >
              <i class="fas fa-redo"></i>
              重新分析
            </button>
            <button
              @click="downloadPDF"
              :disabled="downloadingPDF"
              class="px-5 py-2.5 bg-white text-blue-900 hover:bg-blue-50 rounded-xl shadow-lg transition-all flex items-center gap-2 text-sm font-medium disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <i v-if="!downloadingPDF" class="fas fa-file-pdf"></i>
              <i v-else class="fas fa-spinner fa-spin"></i>
              {{ downloadingPDF ? '生成中...' : '导出报告' }}
            </button>
          </div>
          </div>
        </div>

        <!-- Tab切换 -->
      <div class="bg-white border border-slate-100 rounded-2xl shadow-xl shadow-slate-200/50 overflow-hidden print-no-bg">
        <div class="border-b border-slate-100 bg-slate-50/50 no-print">
            <nav class="flex">
              <button
                v-for="tab in tabs"
                :key="tab.id"
                @click="activeTab = tab.id"
                :class="[
                'px-6 py-4 text-sm font-medium transition-all relative flex items-center gap-2',
                  activeTab === tab.id
                  ? 'text-blue-600 bg-white shadow-sm border-t-2 border-t-blue-600'
                  : 'text-slate-500 hover:text-slate-800 hover:bg-slate-100'
                ]"
              >
              <i :class="tab.icon"></i>
                {{ tab.label }}
              </button>
            </nav>
          </div>

          <!-- Tab内容 -->
        <div class="p-6 bg-white min-h-[600px] print-content"> 
          
            <!-- 可视化报告 -->
          <div v-show="activeTab === 'visualization'" class="visualization-wrapper">
              <ReportVisualization
                v-if="report.visualization_data"
                :visualization-data="report.visualization_data"
                :brand-analysis-results="report.brand_analysis_results"
                :aggregated-data="report.aggregated_data"
                :strategic-insights="report.strategic_insights"
                :model-call-stats="report.visualization_data.model_call_stats"
                :geo-stream-report="report.report_content"
              :keyword="task?.keyword"
              />
            <div v-else class="text-center py-20 text-slate-400">
              <i class="fas fa-chart-bar text-4xl mb-4 opacity-50"></i>
                <p>暂无可视化数据</p>
              </div>
            </div>

            <!-- Markdown报告 -->
            <div v-show="activeTab === 'report'">
              <div class="markdown-body prose max-w-none" v-html="renderedMarkdown"></div>
            </div>

            <!-- 原始数据 -->
<!--            <div v-show="activeTab === 'raw'">-->
<!--            <div class="bg-slate-50 rounded-xl p-6 border border-slate-200">-->
<!--              <pre class="text-xs text-slate-600 overflow-auto font-mono leading-relaxed">{{ JSON.stringify(report, null, 2) }}</pre>-->
<!--              </div>-->
<!--            </div>-->
          </div>
        </div>
      </div>

      <!-- 错误提示 -->
    <div v-else class="bg-white border border-slate-100 rounded-3xl p-12 text-center mt-12 shadow-lg">
      <div class="w-16 h-16 bg-slate-50 rounded-full flex items-center justify-center mx-auto mb-4 text-slate-400 text-2xl">
        <i class="fas fa-search-minus"></i>
      </div>
      <h3 class="text-xl font-bold text-slate-800 mb-2">无法找到报告</h3>
      <p class="text-slate-500 mb-6">报告可能已被删除或您没有权限访问</p>
      <router-link to="/tasks" class="px-6 py-2.5 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition-all inline-flex items-center gap-2">
        <i class="fas fa-arrow-left"></i>
          返回任务列表
        </router-link>
      </div>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import taskService from '@/services/taskService'
import reportService from '@/services/reportService'
import api from '@/services/api'
import { marked } from 'marked'
import ReportVisualization from '@/components/ReportVisualization.vue'

export default {
  name: 'Report',
  components: {
    ReportVisualization
  },
  setup() {
    const route = useRoute()
    const router = useRouter()
    const authStore = useAuthStore()
    const user = computed(() => authStore.user)

    const taskId = route.params.taskId
    const task = ref(null)
    const report = ref(null)
    const loading = ref(true)
    const pollInterval = ref(null)
    const downloadingPDF = ref(false)
    const activeTab = ref('visualization')

    const tabs = [
      { id: 'visualization', label: '全维分析视图', icon: 'fas fa-chart-pie' },
      { id: 'report', label: '详细分析报告', icon: 'fas fa-file-alt' },
      // { id: 'raw', label: '源数据', icon: 'fas fa-code' }
    ]

    const handleLogout = () => {
      authStore.logout()
      router.push('/login')
    }

    const loadTaskAndReport = async () => {
      try {
        const taskData = await taskService.getTask(taskId)
        task.value = taskData.task

        if (task.value.status === 'completed') {
          const reportData = await reportService.getReport(taskId)
          report.value = reportData.report
          stopPolling()
        }
      } catch (err) {
        console.error('加载失败:', err)
      } finally {
        loading.value = false
      }
    }

    const startPolling = () => {
      pollInterval.value = setInterval(async () => {
        if (task.value && task.value.status !== 'completed') {
          await loadTaskAndReport()
        }
      }, 5000)
    }

    const stopPolling = () => {
      if (pollInterval.value) {
        clearInterval(pollInterval.value)
        pollInterval.value = null
      }
    }

    const retryTask = async () => {
      try {
        const result = await taskService.retryTask(taskId)
        router.push(`/reports/${result.task_id}`)
      } catch (err) {
        alert('创建任务失败: ' + (err.response?.data?.error || err.message))
      }
    }

    const renderedMarkdown = computed(() => {
      if (!report.value || !report.value.report_content) return ''
      return marked(report.value.report_content)
    })

    const getStatusText = (status) => {
      const statusMap = {
        pending: '等待处理中',
        processing: '正在生成全维报告',
        completed: '报告生成完成',
        failed: '生成失败',
        cancelled: '已取消'
      }
      return statusMap[status] || status
    }

    const formatDate = (dateString) => {
      if (!dateString) return ''
      const date = new Date(dateString)
      return date.toLocaleString('zh-CN')
    }

    const getModelNames = (report) => {
      if (!report?.visualization_data?.total_models) return '多模型分析';
      return 'AI 多模型聚合分析'; 
    }

    const goBackTask = () => {
      if (taskId) {
        router.push(`/tasks/${taskId}`)
      } else {
        router.push('/tasks')
      }
    }

    const downloadPDF = async () => {
      downloadingPDF.value = true;

      try {
        // 调用后端 API 生成并下载 PDF
        const response = await api.get(`/reports/${taskId}/export-pdf`, {
          responseType: 'blob'
        });

        // 创建下载链接
        const url = window.URL.createObjectURL(new Blob([response.data], { type: 'application/pdf' }));
        const link = document.createElement('a');
        link.href = url;
        link.download = `GEO分析报告.pdf`;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        window.URL.revokeObjectURL(url);
      } catch (error) {
        console.error('PDF 下载失败:', error);
        alert('PDF 下载失败: ' + (error.response?.data?.error || error.message || '未知错误'));
      } finally {
        downloadingPDF.value = false;
      }
    };

    onMounted(() => {
      loadTaskAndReport()
      startPolling()
    })

    onUnmounted(() => {
      stopPolling()
    })

    return {
      user,
      task,
      report,
      loading,
      downloadingPDF,
      activeTab,
      tabs,
      taskId,
      handleLogout,
      retryTask,
      goBackTask,
      downloadPDF,
      renderedMarkdown,
      getStatusText,
      formatDate,
      getModelNames
    }
  }
}
</script>

<style scoped>
@keyframes shimmer {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}

/* Markdown Styles - Light Theme */
.markdown-body {
  color: #334155;
  line-height: 1.8;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif;
}

.markdown-body h1,
.markdown-body h2,
.markdown-body h3 {
  color: #0f172a;
  font-weight: 700;
  margin-top: 2em;
  margin-bottom: 1em;
}

.markdown-body h1 { font-size: 2.25em; border-bottom: 2px solid #e2e8f0; padding-bottom: 0.3em; }
.markdown-body h2 { font-size: 1.75em; border-bottom: 1px solid #e2e8f0; padding-bottom: 0.3em; }
.markdown-body h3 { font-size: 1.5em; }

.markdown-body p { margin-bottom: 1.25em; }

.markdown-body ul, .markdown-body ol {
  padding-left: 1.5em;
  margin-bottom: 1.25em;
}

.markdown-body blockquote {
  border-left: 4px solid #3b82f6;
  background: #f8fafc;
  padding: 1em;
  border-radius: 0 0.5em 0.5em 0;
  color: #475569;
  margin-bottom: 1.25em;
}

.markdown-body code {
  background: #f1f5f9;
  padding: 0.2em 0.4em;
  border-radius: 0.25em;
  font-size: 0.875em;
  color: #0f172a;
  border: 1px solid #e2e8f0;
}

.markdown-body pre {
  background: #1e293b;
  padding: 1.25em;
  border-radius: 0.75em;
  overflow-x: auto;
  margin-bottom: 1.5em;
}

.markdown-body pre code {
  background: transparent;
  color: #e2e8f0;
  padding: 0;
  border: none;
}

/* PDF Mode Styles */
.pdf-mode .no-print {
  display: none !important;
}

.pdf-mode .print-no-bg {
  background: white !important;
  border: none !important;
  box-shadow: none !important;
}

.pdf-mode .report-header {
  background: #1e3a8a !important;
  color: white !important;
}
</style>