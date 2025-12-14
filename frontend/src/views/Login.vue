<template>
  <div class="min-h-screen bg-slate-50 flex items-center justify-center p-4 relative overflow-hidden">
    <!-- Background Effects -->
    <div class="absolute top-0 left-1/2 -translate-x-1/2 w-full h-full max-w-7xl pointer-events-none">
      <div class="absolute top-[-10%] left-[20%] w-[500px] h-[500px] bg-blue-100 rounded-full mix-blend-multiply filter blur-3xl opacity-70 animate-blob"></div>
      <div class="absolute top-[-10%] right-[20%] w-[500px] h-[500px] bg-indigo-100 rounded-full mix-blend-multiply filter blur-3xl opacity-70 animate-blob animation-delay-2000"></div>
      <div class="absolute -bottom-8 left-[30%] w-[500px] h-[500px] bg-purple-100 rounded-full mix-blend-multiply filter blur-3xl opacity-70 animate-blob animation-delay-4000"></div>
    </div>

    <div class="max-w-md w-full bg-white/80 backdrop-blur-xl rounded-3xl shadow-xl border border-white/50 p-10 relative z-10">
      <div class="text-center mb-10">
        <div class="w-16 h-16 bg-gradient-to-br from-blue-600 to-indigo-600 rounded-2xl flex items-center justify-center mx-auto mb-6 shadow-lg shadow-blue-500/30">
          <span class="text-white font-bold text-2xl">G</span>
        </div>
        <h1 class="text-3xl font-bold text-slate-800 mb-2 tracking-tight">欢迎回来</h1>
        <p class="text-slate-500">登录 GEO Studio 开启品牌洞察</p>
      </div>

      <form @submit.prevent="handleLogin" class="space-y-6">
        <div class="space-y-2">
          <label class="block text-xs font-medium text-slate-500 uppercase tracking-wider ml-1">手机号</label>
          <div class="relative">
            <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
              <i class="fas fa-mobile-alt text-slate-400"></i>
            </div>
          <input
            v-model="form.phone"
            type="tel"
            placeholder="请输入手机号"
              class="w-full pl-11 pr-4 py-3.5 bg-slate-50 border border-slate-200 rounded-xl focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none transition-all text-slate-800 placeholder-slate-400"
            required
          />
          </div>
        </div>

        <div class="space-y-2">
          <label class="block text-xs font-medium text-slate-500 uppercase tracking-wider ml-1">密码</label>
          <div class="relative">
            <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
              <i class="fas fa-lock text-slate-400"></i>
            </div>
          <input
            v-model="form.password"
            type="password"
            placeholder="请输入密码"
              class="w-full pl-11 pr-4 py-3.5 bg-slate-50 border border-slate-200 rounded-xl focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none transition-all text-slate-800 placeholder-slate-400"
            required
          />
          </div>
        </div>

        <div class="flex justify-end">
          <button type="button" @click="showForgotModal = true" class="text-sm text-blue-600 hover:text-blue-700 font-medium">
            忘记密码？
          </button>
        </div>

        <div v-if="error" class="p-3 bg-red-50 border border-red-100 rounded-xl text-red-500 text-sm text-center">
          <i class="fas fa-exclamation-circle mr-1"></i>
          {{ error }}
        </div>

        <button
          type="submit"
          :disabled="loading"
          class="w-full bg-slate-900 hover:bg-slate-800 text-white font-bold py-4 rounded-xl transition-all transform hover:scale-[1.02] shadow-lg shadow-slate-900/20 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none"
        >
          <i v-if="loading" class="fas fa-spinner fa-spin mr-2"></i>
          {{ loading ? '正在登录...' : '登 录' }}
        </button>

        <div class="text-center pt-2">
          <router-link to="/register" class="text-slate-500 hover:text-blue-600 text-sm transition-colors">
            还没有账号？<span class="text-blue-600 font-medium">立即注册</span>
          </router-link>
        </div>
      </form>
    </div>

    <!-- Forgot Password Modal -->
    <div v-if="showForgotModal" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/50 backdrop-blur-sm">
      <div class="bg-white rounded-3xl shadow-2xl w-full max-w-md p-8 relative animate-in fade-in zoom-in duration-200">
        <button @click="showForgotModal = false" class="absolute top-4 right-4 text-slate-400 hover:text-slate-600 transition-colors">
          <i class="fas fa-times text-xl"></i>
        </button>
        
        <div class="text-center mb-6">
          <h2 class="text-2xl font-bold text-slate-800">重置密码</h2>
          <p class="text-slate-500 text-sm mt-1">请输入手机号获取验证码</p>
        </div>

        <form @submit.prevent="handleResetPassword" class="space-y-4">
          <!-- Phone -->
          <div class="space-y-1">
            <label class="block text-xs font-medium text-slate-500 uppercase tracking-wider ml-1">手机号</label>
            <div class="relative">
              <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                <i class="fas fa-mobile-alt text-slate-400"></i>
              </div>
              <input
                v-model="resetForm.phone"
                type="tel"
                placeholder="请输入手机号"
                class="w-full pl-11 pr-4 py-3 bg-slate-50 border border-slate-200 rounded-xl focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none transition-all text-slate-800"
                required
              />
            </div>
          </div>

          <!-- Code -->
          <div class="space-y-1">
            <label class="block text-xs font-medium text-slate-500 uppercase tracking-wider ml-1">验证码</label>
            <div class="flex gap-3">
              <div class="relative flex-1">
                <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                  <i class="fas fa-shield-alt text-slate-400"></i>
                </div>
                <input
                  v-model="resetForm.code"
                  type="text"
                  placeholder="请输入验证码"
                  class="w-full pl-11 pr-4 py-3 bg-slate-50 border border-slate-200 rounded-xl focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none transition-all text-slate-800"
                  required
                />
              </div>
              <button 
                type="button"
                @click="handleSendCode"
                :disabled="codeTimer > 0 || !resetForm.phone"
                class="px-4 py-3 bg-blue-50 text-blue-600 rounded-xl text-sm font-medium hover:bg-blue-100 disabled:opacity-50 disabled:cursor-not-allowed transition-colors whitespace-nowrap min-w-[100px]"
              >
                {{ codeTimer > 0 ? `${codeTimer}s` : '获取验证码' }}
              </button>
            </div>
          </div>

          <!-- New Password -->
          <div class="space-y-1">
            <label class="block text-xs font-medium text-slate-500 uppercase tracking-wider ml-1">新密码</label>
            <div class="relative">
              <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
                <i class="fas fa-lock text-slate-400"></i>
              </div>
              <input
                v-model="resetForm.new_password"
                type="password"
                placeholder="请输入新密码"
                class="w-full pl-11 pr-4 py-3 bg-slate-50 border border-slate-200 rounded-xl focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none transition-all text-slate-800"
                required
              />
            </div>
          </div>

          <div v-if="resetError" class="p-3 bg-red-50 border border-red-100 rounded-xl text-red-500 text-sm text-center">
            {{ resetError }}
          </div>

          <div v-if="resetSuccess" class="p-3 bg-green-50 border border-green-100 rounded-xl text-green-600 text-sm text-center">
            {{ resetSuccess }}
          </div>

          <button
            type="submit"
            :disabled="resetLoading"
            class="w-full bg-slate-900 hover:bg-slate-800 text-white font-bold py-3.5 rounded-xl transition-all shadow-lg shadow-slate-900/20 disabled:opacity-50 mt-2"
          >
            <i v-if="resetLoading" class="fas fa-spinner fa-spin mr-2"></i>
            {{ resetLoading ? '正在重置...' : '确认重置' }}
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

export default {
  name: 'Login',
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()
    
    const form = ref({
      phone: '',
      password: ''
    })
    
    const loading = ref(false)
    const error = ref('')

    // Reset Password State
    const showForgotModal = ref(false)
    const resetForm = ref({
      phone: '',
      code: '',
      new_password: ''
    })
    const codeTimer = ref(0)
    const resetLoading = ref(false)
    const resetError = ref('')
    const resetSuccess = ref('')

    const handleLogin = async () => {
      if (!form.value.phone || !form.value.password) {
        error.value = '请填写完整信息'
        return
      }

      loading.value = true
      error.value = ''

      try {
        await authStore.login(form.value.phone, form.value.password)
        router.push('/')
      } catch (err) {
        error.value = err.response?.data?.error || '登录失败，请重试'
      } finally {
        loading.value = false
      }
    }

    const handleSendCode = async () => {
      if (!resetForm.value.phone) return
      
      try {
        await authStore.sendResetCode(resetForm.value.phone)
        // Start Timer
        codeTimer.value = 60
        const timer = setInterval(() => {
          codeTimer.value--
          if (codeTimer.value <= 0) clearInterval(timer)
        }, 1000)
        resetError.value = ''
      } catch (err) {
        resetError.value = err.response?.data?.error || '验证码发送失败'
      }
    }

    const handleResetPassword = async () => {
      if (!resetForm.value.phone || !resetForm.value.code || !resetForm.value.new_password) {
        resetError.value = '请填写完整信息'
        return
      }

      resetLoading.value = true
      resetError.value = ''
      resetSuccess.value = ''

      try {
        await authStore.resetPassword(resetForm.value)
        resetSuccess.value = '密码重置成功，请登录'
        setTimeout(() => {
          showForgotModal.value = false
          resetForm.value = { phone: '', code: '', new_password: '' }
          resetSuccess.value = ''
        }, 1500)
      } catch (err) {
        resetError.value = err.response?.data?.error || '重置失败，请检查验证码'
      } finally {
        resetLoading.value = false
      }
    }

    return {
      form,
      loading,
      error,
      handleLogin,
      // Reset Password
      showForgotModal,
      resetForm,
      codeTimer,
      resetLoading,
      resetError,
      resetSuccess,
      handleSendCode,
      handleResetPassword
    }
  }
}
</script>

<style scoped>
@keyframes blob {
  0% { transform: translate(0px, 0px) scale(1); }
  33% { transform: translate(30px, -50px) scale(1.1); }
  66% { transform: translate(-20px, 20px) scale(0.9); }
  100% { transform: translate(0px, 0px) scale(1); }
}

.animate-blob {
  animation: blob 7s infinite;
}

.animation-delay-2000 {
  animation-delay: 2s;
}

.animation-delay-4000 {
  animation-delay: 4s;
}
</style>