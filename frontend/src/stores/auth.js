import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import api from '@/services/api'

export const useAuthStore = defineStore('auth', () => {
  const token = ref(localStorage.getItem('token') || '')
  const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))

  const isAuthenticated = computed(() => !!token.value)

  const setToken = (newToken) => {
    token.value = newToken
    localStorage.setItem('token', newToken)
  }

  const setUser = (newUser) => {
    user.value = newUser
    localStorage.setItem('user', JSON.stringify(newUser))
  }

  const login = async (phone, password) => {
    const response = await api.post('/auth/login', { phone, password })
    setToken(response.data.token)
    setUser(response.data.user)
    return response.data
  }

  const register = async (userData) => {
    const response = await api.post('/auth/register', userData)
    return response.data
  }

  const registerAdmin = async (userData) => {
    const response = await api.post('/auth/register-admin', userData)
    return response.data
  }

  const sendResetCode = async (phone) => {
    const response = await api.post('/auth/send-reset-code', { phone })
    return response.data
  }

  const resetPassword = async (data) => {
    const response = await api.post('/auth/reset-password', data)
    return response.data
  }

  const logout = () => {
    token.value = ''
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  // 刷新用户信息（用于更新生成次数等）
  const refreshUser = async () => {
    try {
      const response = await api.get('/auth/me')
      setUser(response.data.user)
      return response.data.user
    } catch (err) {
      console.error('刷新用户信息失败:', err)
      return null
    }
  }

  return {
    token,
    user,
    isAuthenticated,
    login,
    register,
    registerAdmin,
    sendResetCode,
    resetPassword,
    logout,
    refreshUser
  }
})

