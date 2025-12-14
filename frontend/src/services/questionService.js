import api from './api'

export default {
  // 生成问题
  async generateQuestions(keyword, myBrand = '', competitorBrands = []) {
    const response = await api.post('/questions/generate', {
      keyword,
      myBrand,
      competitorBrands
    })
    return response.data
  },

  // 获取可用模型
  async getAvailableModels() {
    const response = await api.get('/questions/models')
    return response.data
  }
}

