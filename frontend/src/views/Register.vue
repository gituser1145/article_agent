<template>
  <div class="min-h-screen bg-slate-50 flex items-center justify-center p-4 relative overflow-hidden">
    <!-- Background Effects -->
    <div class="absolute top-0 left-1/2 -translate-x-1/2 w-full h-full max-w-7xl pointer-events-none">
      <div class="absolute top-[-10%] right-[20%] w-[500px] h-[500px] bg-blue-100 rounded-full mix-blend-multiply filter blur-3xl opacity-70 animate-blob"></div>
      <div class="absolute bottom-[-10%] left-[20%] w-[500px] h-[500px] bg-indigo-100 rounded-full mix-blend-multiply filter blur-3xl opacity-70 animate-blob animation-delay-2000"></div>
    </div>

    <div class="max-w-md w-full bg-white/80 backdrop-blur-xl rounded-3xl shadow-xl border border-white/50 p-10 relative z-10">
      <div class="text-center mb-8">
        <h1 class="text-3xl font-bold text-slate-800 mb-2 tracking-tight">创建账号</h1>
        <p class="text-slate-500">加入 GEO Studio，探索数据价值</p>
      </div>

      <form @submit.prevent="handleRegister" class="space-y-5">
        <div class="space-y-2">
          <label class="block text-xs font-medium text-slate-500 uppercase tracking-wider ml-1">用户名</label>
          <div class="relative">
            <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
              <i class="fas fa-user text-slate-400"></i>
            </div>
          <input
            v-model="form.username"
            type="text"
            placeholder="请输入用户名"
              class="w-full pl-11 pr-4 py-3.5 bg-slate-50 border border-slate-200 rounded-xl focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none transition-all text-slate-800 placeholder-slate-400"
            required
          />
          </div>
        </div>

        <div class="space-y-2">
          <label class="block text-xs font-medium text-slate-500 uppercase tracking-wider ml-1">手机号</label>
          <div class="relative">
            <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
              <i class="fas fa-mobile-alt text-slate-400"></i>
            </div>
          <input
            v-model="form.phone"
            type="tel"
            placeholder="请输入11位手机号"
            @blur="validatePhoneFormat"
            @input="clearPhoneError"
              :class="[
                'w-full pl-11 pr-4 py-3.5 bg-slate-50 border rounded-xl focus:ring-1 focus:ring-blue-500 outline-none transition-all text-slate-800 placeholder-slate-400',
                phoneError ? 'border-red-300 focus:border-red-500' : 'border-slate-200 focus:border-blue-500'
              ]"
            required
          />
          </div>
          <p v-if="phoneError" class="text-xs text-red-500 ml-1 flex items-center">
            <i class="fas fa-exclamation-circle mr-1"></i>
            {{ phoneError }}
          </p>
          <p v-else class="text-xs text-slate-400 ml-1">请输入11位有效手机号（以1开头）</p>
        </div>

        <div class="space-y-2">
          <label class="block text-xs font-medium text-slate-500 uppercase tracking-wider ml-1">
            微信号
            <span class="text-red-500 ml-1">*</span>
          </label>
          <div class="relative">
            <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
              <i class="fab fa-weixin text-slate-400"></i>
            </div>
          <input
            v-model="form.wechat_id"
            type="text"
            placeholder="请输入微信号"
              class="w-full pl-11 pr-4 py-3.5 bg-slate-50 border border-slate-200 rounded-xl focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none transition-all text-slate-800 placeholder-slate-400"
            required
          />
          </div>
        </div>

        <div class="space-y-2">
          <label class="block text-xs font-medium text-slate-500 uppercase tracking-wider ml-1">
            公司名称
            <span class="text-red-500 ml-1">*</span>
          </label>
          <div class="relative">
            <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
              <i class="fas fa-building text-slate-400"></i>
            </div>
          <input
            v-model="form.company_name"
            type="text"
            placeholder="请输入公司名称"
              class="w-full pl-11 pr-4 py-3.5 bg-slate-50 border border-slate-200 rounded-xl focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none transition-all text-slate-800 placeholder-slate-400"
            required
          />
          </div>
        </div>

        <div class="space-y-2">
          <label class="block text-xs font-medium text-slate-500 uppercase tracking-wider ml-1">邮箱（可选）</label>
          <div class="relative">
            <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
              <i class="fas fa-envelope text-slate-400"></i>
            </div>
          <input
            v-model="form.email"
            type="email"
            placeholder="请输入邮箱"
            @blur="validateEmailFormat"
            @input="clearEmailError"
              :class="[
                'w-full pl-11 pr-4 py-3.5 bg-slate-50 border rounded-xl focus:ring-1 focus:ring-blue-500 outline-none transition-all text-slate-800 placeholder-slate-400',
                emailError ? 'border-red-300 focus:border-red-500' : 'border-slate-200 focus:border-blue-500'
              ]"
          />
          </div>
          <p v-if="emailError" class="text-xs text-red-500 ml-1 flex items-center">
            <i class="fas fa-exclamation-circle mr-1"></i>
            {{ emailError }}
          </p>
        </div>

        <div class="space-y-2">
          <label class="block text-xs font-medium text-slate-500 uppercase tracking-wider ml-1">
            邀请码
            <span class="text-red-500 ml-1">*</span>
          </label>
          <div class="relative">
            <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
              <i class="fas fa-key text-slate-400"></i>
            </div>
          <input
            v-model="form.invite_code"
            type="text"
            placeholder="请输入邀请码"
              :class="[
                'w-full pl-11 pr-4 py-3.5 bg-slate-50 border rounded-xl focus:ring-1 focus:ring-blue-500 outline-none transition-all text-slate-800 placeholder-slate-400',
                inviteCodeError ? 'border-red-300 focus:border-red-500' : 'border-slate-200 focus:border-blue-500'
              ]"
            required
            @input="clearInviteCodeError"
          />
          </div>
          <p v-if="inviteCodeError" class="text-xs text-red-500 ml-1 flex items-center">
            <i class="fas fa-exclamation-circle mr-1"></i>
            {{ inviteCodeError }}
          </p>
        </div>

<!--        <div class="space-y-2">-->
<!--          <label class="block text-xs font-medium text-slate-500 uppercase tracking-wider ml-1">-->
<!--            管理员码（可选）-->
<!--          </label>-->
<!--          <div class="relative">-->
<!--            <div class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">-->
<!--              <i class="fas fa-user-shield text-slate-400"></i>-->
<!--            </div>-->
<!--          <input-->
<!--            v-model="form.admin_code"-->
<!--            type="text"-->
<!--            placeholder="请输入管理员码（仅管理员需要）"-->
<!--              class="w-full pl-11 pr-4 py-3.5 bg-slate-50 border border-slate-200 rounded-xl focus:border-blue-500 focus:ring-1 focus:ring-blue-500 outline-none transition-all text-slate-800 placeholder-slate-400"-->
<!--          />-->
<!--          </div>-->
<!--          <p class="text-xs text-slate-400 ml-1">输入管理员码可注册为管理员账号，获得使用Gemini模型的权限</p>-->
<!--        </div>-->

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

        <div v-if="error" class="p-3 bg-red-50 border border-red-100 rounded-xl text-red-500 text-sm text-center">
          <i class="fas fa-exclamation-circle mr-1"></i>
          {{ error }}
        </div>

        <div v-if="success" class="p-3 bg-green-50 border border-green-100 rounded-xl text-green-600 text-sm text-center">
          <i class="fas fa-check-circle mr-1"></i>
          {{ success }}
        </div>

        <button
          type="submit"
          :disabled="loading"
          class="w-full bg-slate-900 hover:bg-slate-800 text-white font-bold py-4 rounded-xl transition-all transform hover:scale-[1.02] shadow-lg shadow-slate-900/20 disabled:opacity-50 disabled:cursor-not-allowed disabled:transform-none mt-2"
        >
          <i v-if="loading" class="fas fa-spinner fa-spin mr-2"></i>
          {{ loading ? '注册中...' : '立即注册' }}
        </button>

        <div class="text-center pt-2">
          <router-link to="/login" class="text-slate-500 hover:text-blue-600 text-sm transition-colors">
            已有账号？<span class="text-blue-600 font-medium">立即登录</span>
          </router-link>
        </div>
      </form>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

export default {
  name: 'Register',
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()
    
    const form = ref({
      username: '',
      phone: '',
      wechat_id: '',
      company_name: '',
      email: '',
      password: '',
      invite_code: '',
      admin_code: ''
    })
    
    const loading = ref(false)
    const error = ref('')
    const success = ref('')
    const phoneError = ref('')
    const emailError = ref('')
    const inviteCodeError = ref('')

    // 验证手机号格式
    const validatePhoneFormat = () => {
      const phone = form.value.phone.trim().replace(/\s+/g, '').replace(/-/g, '')
      const phonePattern = /^1[3-9]\d{9}$/
      
      if (!phone) {
        phoneError.value = '手机号不能为空'
        return false
      }
      
      if (!phonePattern.test(phone)) {
        phoneError.value = '手机号格式不正确，请输入11位有效手机号（以1开头）'
        return false
      }
      
      phoneError.value = ''
      form.value.phone = phone // 更新为格式化后的手机号
      return true
    }

    // 验证邮箱格式
    const validateEmailFormat = () => {
      const email = form.value.email.trim()
      
      // 邮箱是可选的，如果为空则不验证
      if (!email) {
        emailError.value = ''
        return true
      }
      
      const emailPattern = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/
      if (!emailPattern.test(email)) {
        emailError.value = '邮箱格式不正确，请输入有效的邮箱地址'
        return false
      }
      
      emailError.value = ''
      return true
    }

    // 清除手机号错误
    const clearPhoneError = () => {
      if (phoneError.value) {
        phoneError.value = ''
      }
    }

    // 清除邮箱错误
    const clearEmailError = () => {
      if (emailError.value) {
        emailError.value = ''
      }
    }

    // 清除邀请码错误
    const clearInviteCodeError = () => {
      if (inviteCodeError.value) {
        inviteCodeError.value = ''
      }
    }

    const handleRegister = async () => {
      // 清除之前的错误
      error.value = ''
      phoneError.value = ''
      emailError.value = ''
      inviteCodeError.value = ''
      
      // 验证必填字段
      if (!form.value.username || !form.value.phone || !form.value.password || 
          !form.value.wechat_id || !form.value.company_name) {
        error.value = '请填写完整信息（用户名、手机号、密码、微信号、公司名称为必填项）'
        return
      }

      // 验证邀请码
      if (!form.value.invite_code || !form.value.invite_code.trim()) {
        inviteCodeError.value = '请输入邀请码'
        return
      }

      // 验证手机号格式
      if (!validatePhoneFormat()) {
        return
      }

      // 验证邮箱格式（如果提供了）
      if (form.value.email && !validateEmailFormat()) {
        return
      }

      loading.value = true
      success.value = ''

      try {
        // 如果提供了管理员码，使用管理员注册接口
        if (form.value.admin_code && form.value.admin_code.trim()) {
          await authStore.registerAdmin(form.value)
          success.value = '管理员注册成功！正在跳转登录...'
        } else {
          await authStore.register(form.value)
          success.value = '注册成功！正在跳转登录...'
        }
        setTimeout(() => {
          router.push('/login')
        }, 1500)
      } catch (err) {
        const errorMsg = err.response?.data?.error || '注册失败，请重试'
        error.value = errorMsg
        
        // 如果是邀请码或管理员码错误，显示在对应输入框下方
        if (errorMsg.includes('邀请码')) {
          inviteCodeError.value = errorMsg
          error.value = ''
        } else if (errorMsg.includes('管理员码')) {
          error.value = errorMsg
        }
      } finally {
        loading.value = false
      }
    }

    return {
      form,
      loading,
      error,
      success,
      phoneError,
      emailError,
      inviteCodeError,
      handleRegister,
      validatePhoneFormat,
      validateEmailFormat,
      clearPhoneError,
      clearEmailError,
      clearInviteCodeError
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
</style>