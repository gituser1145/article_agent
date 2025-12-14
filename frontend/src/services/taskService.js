import api from './api'

export default {
  // 创建任务
  async createTask(taskData) {
    const response = await api.post('/tasks/create', taskData)
    return response.data
  },

  // 获取主任务详情
  async getTask(taskId) {
    const response = await api.get(`/tasks/${taskId}`)
    return response.data
  },

  // 获取任务状态
  async getTaskStatus(taskId) {
    const response = await api.get(`/tasks/${taskId}/status`)
    return response.data
  },

  // 获取子任务列表
  async getSubTasks(taskId, params = {}) {
    const response = await api.get(`/tasks/${taskId}/subtasks`, { params })
    return response.data
  },

  // 获取单个子任务详情
  async getSubTaskDetail(subtaskId) {
    const response = await api.get(`/subtasks/${subtaskId}`)
    return response.data
  },

  // 重试失败的子任务
  async retrySubTask(subtaskId) {
    const response = await api.post(`/subtasks/${subtaskId}/retry`)
    return response.data
  },

  // 取消任务
  async cancelTask(taskId) {
    const response = await api.post(`/tasks/${taskId}/cancel`)
    return response.data
  },

  // 获取任务列表
  async getTaskList(page = 1, pageSize = 20, status = null) {
    const params = { page, page_size: pageSize }
    if (status) {
      params.status = status
    }
    const response = await api.get('/tasks/list', { params })
    return response.data
  },

  // 重新创建任务（继续创作）
  async retryTask(taskId) {
    const response = await api.post(`/tasks/${taskId}/retry`)
    return response.data
  }
}
