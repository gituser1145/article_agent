<template>
  <div id="app" class="min-h-screen bg-slate-50 text-slate-800 font-sans selection:bg-blue-100 selection:text-blue-900">
    <!-- Global Navigation -->
    <nav v-if="!route.meta.hideNav" class="fixed top-0 left-0 right-0 z-50 border-b border-slate-200 bg-white/95 backdrop-blur-xl shadow-sm h-20 transition-all duration-300">
      <div class="max-w-[90rem] mx-auto px-8 h-full flex items-center justify-between">
        <!-- Logo Section -->
        <div
          class="flex items-center cursor-pointer group select-none gap-0"
          @click="router.push('/')"
        >
          <!-- Logo Image -->
          <img
            src="@/assets/logo.png"
            alt="GEO Studio Logo"
            class="h-16 w-auto object-contain transition-transform duration-300 group-hover:scale-105 drop-shadow-sm"
          >
          <!-- Divider Line -->
          <div class="h-8 w-[1.5px] bg-slate-300 mx-2 rounded-full opacity-50"></div>
          <!-- Text -->
          <h1 class="text-3xl font-extrabold tracking-wider text-blue-600 flex items-center leading-none pt-1 drop-shadow-sm">
            GEO
          </h1>
        </div>

        <!-- Main Menu -->
        <div class="hidden md:flex items-center gap-1">
          <router-link 
            to="/" 
            class="relative px-4 py-2 rounded-lg text-sm font-medium transition-all duration-300"
            :class="route.path === '/' ? 'text-blue-600 bg-blue-50' : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'"
          >
            <div class="flex items-center gap-2">
              <i class="fas fa-globe-asia"></i>
              O2 GEO
            </div>
            <div v-if="route.path === '/'" class="absolute bottom-0 left-1/2 -translate-x-1/2 w-1/2 h-0.5 bg-blue-600 rounded-full"></div>
          </router-link>

          <!-- 管理员可以使用文章智能体 -->
          <router-link
            v-if="user && user.is_admin"
            to="/articles"
            class="relative px-4 py-2 rounded-lg text-sm font-medium transition-all duration-300 flex items-center gap-2"
            :class="route.path === '/articles' ? 'text-blue-600 bg-blue-50' : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'"
          >
            <i class="fas fa-pen-nib"></i>
            O2 文章智能体
            <div v-if="route.path === '/articles'" class="absolute bottom-0 left-1/2 -translate-x-1/2 w-1/2 h-0.5 bg-blue-600 rounded-full"></div>
          </router-link>

          <!-- 普通用户显示敬请期待 -->
          <button
            v-else
            class="relative px-4 py-2 rounded-lg text-sm font-medium flex items-center gap-2 text-slate-400 bg-slate-100 cursor-not-allowed opacity-60"
            disabled
            title="敬请期待"
            style="pointer-events: none;"
          >
            <i class="fas fa-pen-nib"></i>
            O2 文章智能体
            <span class="ml-2 text-xs font-semibold bg-slate-200 px-2 py-0.5 rounded text-slate-500">敬请期待</span>
          </button>

          <a
            href="https://pr.o2bp.com/"
            target="_blank"
            rel="noopener noreferrer"
            class="relative px-4 py-2 rounded-lg text-sm font-medium transition-all duration-300 flex items-center gap-2 text-slate-600 hover:text-slate-900 hover:bg-slate-50"
          >
            <i class="fas fa-paper-plane"></i>
            文章发布智能体
          </a>
        </div>

        <!-- Mobile Menu Button -->
        <button 
          class="md:hidden p-2 text-slate-600 hover:bg-slate-50 rounded-lg"
          @click="isMobileMenuOpen = !isMobileMenuOpen"
        >
          <i class="fas" :class="isMobileMenuOpen ? 'fa-times' : 'fa-bars'"></i>
        </button>

        <!-- User Profile -->
        <div class="hidden md:flex items-center gap-4">
          <router-link 
            to="/tasks" 
            class="relative px-4 py-2 rounded-lg text-sm font-medium transition-all duration-300"
            :class="route.path === '/tasks' ? 'text-blue-600 bg-blue-50' : 'text-slate-600 hover:text-slate-900 hover:bg-slate-50'"
          >
            <div class="flex items-center gap-2">
              <i class="fas fa-history"></i>
              历史报告
            </div>
            <div v-if="route.path === '/tasks'" class="absolute bottom-0 left-1/2 -translate-x-1/2 w-1/2 h-0.5 bg-blue-600 rounded-full"></div>
          </router-link>

          <div class="relative" ref="dropdownRef">
            <button 
              @click="toggleDropdown"
              class="flex items-center gap-3 pl-1 pr-3 py-1 rounded-full border border-slate-200 bg-white hover:bg-slate-50 transition-all duration-300 shadow-sm hover:shadow"
            >
              <div class="w-8 h-8 rounded-full bg-gradient-to-br from-blue-100 to-indigo-100 flex items-center justify-center text-blue-600 text-sm font-bold">
                {{ user?.username?.charAt(0).toUpperCase() }}
              </div>
              <span class="text-sm font-medium text-slate-700 max-w-[100px] truncate">{{ user?.username }}</span>
              <i class="fas fa-chevron-down text-xs text-slate-400 transition-transform duration-300" :class="{ 'rotate-180': isDropdownOpen }"></i>
            </button>

            <!-- Dropdown Menu -->
            <transition
              enter-active-class="transition duration-200 ease-out"
              enter-from-class="transform scale-95 opacity-0"
              enter-to-class="transform scale-100 opacity-100"
              leave-active-class="transition duration-150 ease-in"
              leave-from-class="transform scale-100 opacity-100"
              leave-to-class="transform scale-95 opacity-0"
            >
              <div v-if="isDropdownOpen" class="absolute right-0 mt-2 w-56 rounded-xl bg-white border border-slate-100 shadow-xl shadow-slate-200/50 overflow-hidden z-50">
                <div class="p-2">
                  <div class="px-3 py-2 mb-2 border-b border-slate-100">
                    <p class="text-xs text-slate-500">当前账户</p>
                    <p class="text-sm font-medium text-slate-900 truncate">{{ user?.username }}</p>
                  </div>
                  
                  <button class="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-slate-400 cursor-not-allowed hover:bg-slate-50 transition-colors">
                    <i class="fas fa-coins w-4"></i>
                    <span>购买积分</span>
                    <span class="ml-auto text-[10px] bg-slate-100 px-1.5 py-0.5 rounded text-slate-400">开发中</span>
                  </button>
                  
                  <button class="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-slate-400 cursor-not-allowed hover:bg-slate-50 transition-colors">
                    <i class="fas fa-wallet w-4"></i>
                    <span>剩余积分</span>
                    <span class="ml-auto text-[10px] bg-slate-100 px-1.5 py-0.5 rounded text-slate-400">开发中</span>
                  </button>
                </div>
                
                <div class="p-2 border-t border-slate-100 bg-slate-50/50">
                  <button 
                    @click="handleLogout"
                    class="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-red-600 hover:bg-red-50 transition-colors"
                  >
                    <i class="fas fa-sign-out-alt w-4"></i>
                    退出登录
                  </button>
                </div>
              </div>
            </transition>
          </div>
        </div>
      </div>
    </nav>

    <!-- Mobile Menu -->
    <transition
      enter-active-class="transition duration-200 ease-out"
      enter-from-class="transform -translate-y-4 opacity-0"
      enter-to-class="transform translate-y-0 opacity-100"
      leave-active-class="transition duration-150 ease-in"
      leave-from-class="transform translate-y-0 opacity-100"
      leave-to-class="transform -translate-y-4 opacity-0"
    >
      <div v-if="isMobileMenuOpen" class="fixed top-16 left-0 right-0 bg-white border-b border-slate-200 shadow-xl z-40 md:hidden overflow-y-auto max-h-[calc(100vh-4rem)]">
        <div class="p-4 space-y-4">
          <!-- User Info in Mobile Menu -->
          <div class="flex items-center gap-3 px-4 py-3 bg-slate-50 rounded-xl">
            <div class="w-10 h-10 rounded-full bg-gradient-to-br from-blue-100 to-indigo-100 flex items-center justify-center text-blue-600 font-bold">
              {{ user?.username?.charAt(0).toUpperCase() }}
            </div>
            <div class="flex-1 min-w-0">
              <p class="font-medium text-slate-900 truncate">{{ user?.username }}</p>
              <p class="text-xs text-slate-500 truncate">{{ user?.phone }}</p>
            </div>
          </div>

          <!-- Navigation Links -->
          <div class="space-y-2">
            <router-link 
              to="/" 
              class="flex items-center gap-3 px-4 py-3 rounded-xl transition-colors"
              :class="route.path === '/' ? 'bg-blue-50 text-blue-600' : 'text-slate-600 hover:bg-slate-50'"
              @click="isMobileMenuOpen = false"
            >
              <i class="fas fa-globe-asia w-5 text-center"></i>
              <span class="font-medium">O2 GEO</span>
            </router-link>

            <router-link 
              to="/tasks" 
              class="flex items-center gap-3 px-4 py-3 rounded-xl transition-colors"
              :class="route.path === '/tasks' ? 'bg-blue-50 text-blue-600' : 'text-slate-600 hover:bg-slate-50'"
              @click="isMobileMenuOpen = false"
            >
              <i class="fas fa-history w-5 text-center"></i>
              <span class="font-medium">历史报告</span>
            </router-link>

            <!-- 管理员可以使用文章智能体 -->
            <router-link
              v-if="user && user.is_admin"
              to="/articles"
              class="flex items-center gap-3 px-4 py-3 rounded-xl transition-colors"
              :class="route.path === '/articles' ? 'bg-blue-50 text-blue-600' : 'text-slate-600 hover:bg-slate-50'"
              @click="isMobileMenuOpen = false"
            >
              <i class="fas fa-pen-nib w-5 text-center"></i>
              <span class="font-medium">O2 文章智能体</span>
            </router-link>

            <!-- 普通用户显示敬请期待 -->
            <button
              v-else
              class="flex items-center gap-3 px-4 py-3 rounded-xl text-slate-400 bg-slate-100 cursor-not-allowed opacity-60 w-full text-left"
              disabled
              title="敬请期待"
            >
              <i class="fas fa-pen-nib w-5 text-center"></i>
              <span class="font-medium">O2 文章智能体</span>
              <span class="ml-auto text-[10px] bg-slate-200 px-1.5 py-0.5 rounded text-slate-500">敬请期待</span>
            </button>

<!--            <div class="px-4 py-2">-->
<!--              <div class="text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2">更多功能</div>-->
<!--              <button class="w-full flex items-center gap-3 py-2 text-slate-400 cursor-not-allowed">-->
<!--                <i class="fas fa-paper-plane w-5 text-center"></i>-->
<!--                <span>文章发布</span>-->
<!--                <span class="ml-auto text-[10px] bg-slate-100 px-1.5 py-0.5 rounded">开发中</span>-->
<!--              </button>-->
<!--            </div>-->
<!--          </div>-->

            <a
              href="https://pr.o2bp.com/"
              target="_blank"
              rel="noopener noreferrer"
              class="flex items-center gap-3 px-4 py-3 rounded-xl text-slate-600 hover:bg-slate-50 transition-colors"
            >
              <i class="fas fa-paper-plane w-5 text-center"></i>
              <span class="font-medium">文章发布智能体</span>
            </a>
          </div>

          <!-- Logout -->
          <div class="pt-4 border-t border-slate-100">
            <button 
              @click="handleLogout"
              class="w-full flex items-center gap-3 px-4 py-3 rounded-xl text-red-600 hover:bg-red-50 transition-colors"
            >
              <i class="fas fa-sign-out-alt w-5 text-center"></i>
              <span class="font-medium">退出登录</span>
            </button>
          </div>
        </div>
      </div>
    </transition>

    <!-- Content Area -->
    <main :class="{'pt-20': !route.meta.hideNav}">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </main>

    <!-- 超时退出弹窗 -->
    <teleport to="body">
      <div v-if="showTimeoutModal" class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 px-4">
        <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-sm w-full p-6 relative">
          <button
            class="absolute top-3 right-3 text-slate-400 hover:text-slate-600"
            @click="confirmTimeoutLogout"
          >
            <i class="fas fa-times"></i>
          </button>
          <div class="text-center space-y-4">
            <h3 class="text-lg font-bold text-slate-900">长时间未操作</h3>
            <p class="text-slate-600 text-sm whitespace-pre-line">
              您已长时间未操作，为保障账号安全，请重新登录。
            </p>
            <button
              class="w-full py-2.5 bg-slate-900 text-white rounded-lg font-semibold hover:bg-slate-800 transition"
              @click="confirmTimeoutLogout"
            >
              我知道了
            </button>
          </div>
        </div>
      </div>
    </teleport>
  </div>
</template>

<script>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

export default {
  name: 'App',
  setup() {
    const route = useRoute()
    const router = useRouter()
    const authStore = useAuthStore()
    const isDropdownOpen = ref(false)
    const isMobileMenuOpen = ref(false)
    const dropdownRef = ref(null)

    const user = computed(() => authStore.user)
    const isAuthenticated = computed(() => authStore.isAuthenticated)
    const lastActivity = ref(Date.now())
    const isBusy = ref(false) // 生成任务中不触发超时
    const showTimeoutModal = ref(false)
    let inactivityTimer = null
    const INACTIVE_LIMIT = 12* 60* 60* 1000 // 12小时

    const toggleDropdown = () => {
      isDropdownOpen.value = !isDropdownOpen.value
    }

    const confirmTimeoutLogout = () => {
      showTimeoutModal.value = false
      authStore.logout()
      isDropdownOpen.value = false
      isMobileMenuOpen.value = false
      router.push('/login')
    }

    const handleLogout = () => {
      authStore.logout()
      isDropdownOpen.value = false
      isMobileMenuOpen.value = false
      router.push('/login')
    }

    // Click outside to close dropdown
    const handleClickOutside = (event) => {
      if (dropdownRef.value && !dropdownRef.value.contains(event.target)) {
        isDropdownOpen.value = false
      }
    }

    const resetActivity = () => {
      lastActivity.value = Date.now()
    }

    const setBusy = (status) => {
      isBusy.value = status
      if (!status) resetActivity()
    }

    const busyStartHandler = () => setBusy(true)
    const busyStopHandler = () => setBusy(false)

    const startInactivityWatch = () => {
      inactivityTimer = setInterval(() => {
        if (!isAuthenticated.value) return
        if (isBusy.value) return
        if (showTimeoutModal.value) return
        if (Date.now() - lastActivity.value > INACTIVE_LIMIT) {
          showTimeoutModal.value = true
        }
      }, 30 * 1000)
    }

    const stopInactivityWatch = () => {
      if (inactivityTimer) {
        clearInterval(inactivityTimer)
        inactivityTimer = null
      }
    }

    onMounted(() => {
      document.addEventListener('click', handleClickOutside)
      ;['click', 'keydown', 'mousemove', 'touchstart'].forEach(evt => {
        window.addEventListener(evt, resetActivity, { passive: true })
      })
      window.addEventListener('task-busy-start', busyStartHandler)
      window.addEventListener('task-busy-stop', busyStopHandler)
      startInactivityWatch()
    })

    onUnmounted(() => {
      document.removeEventListener('click', handleClickOutside)
      ;['click', 'keydown', 'mousemove', 'touchstart'].forEach(evt => {
        window.removeEventListener(evt, resetActivity)
      })
      window.removeEventListener('task-busy-start', busyStartHandler)
      window.removeEventListener('task-busy-stop', busyStopHandler)
      stopInactivityWatch()
    })

    return {
      route,
      router,
      user,
      isDropdownOpen,
      isMobileMenuOpen,
      dropdownRef,
      toggleDropdown,
      confirmTimeoutLogout,
      handleLogout,
      showTimeoutModal
    }
  }
}
</script>

<style>
/* Global Styles */
body {
  background-color: #f8fafc;
  color: #1e293b;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>