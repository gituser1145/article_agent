import api from './api'

export default {
  // 获取报告
  async getReport(taskId) {
    const response = await api.get(`/reports/${taskId}`)
    return response.data
  },

  // 获取报告列表
  async getReportList(page = 1, pageSize = 20) {
    const response = await api.get('/reports/list', {
      params: { page, page_size: pageSize }
    })
    return response.data
  },

  // 下载报告PDF
  async downloadReport(taskId) {
    const response = await api.get(`/reports/${taskId}/download`, {
      responseType: 'blob'
    })
    return response.data
  }
}

