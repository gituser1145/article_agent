<template>
  <div class="relative min-h-screen bg-slate-50 overflow-hidden">
    <!-- Ballpit Background -->
    <div class="absolute inset-0 pointer-events-none" style="height: 100vh;">
      <Ballpit
        :count=150
        :gravity=0.01
        :friction=0.9975
        :wallBounce=0.95
        :followCursor="true"
        :colors="[0x6366f1, 0x8b5cf6, 0xa855f7, 0xe0e7ff, 0xc7d2fe, 0xddd6fe]"
        :ambientIntensity=1
        :lightIntensity=200
        :minSize=0.5
        :maxSize=1
        :maxVelocity=0.15
        :max-x=10
        :max-y=2
        :max-z=5
      />
    </div>

    <!-- Overlay gradient for better text readability -->
    <div class="absolute inset-0 bg-gradient-to-b from-white/80 via-white/60 to-white/90 -z-[5] pointer-events-none"></div>

    <!-- Generation Progress Overlay -->
    <GenerationProgress v-if="loading" :loading="loading" />

    <!-- 客服二维码弹窗 -->
    <teleport to="body">
      <div v-if="showQrModal" class="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 px-4">
        <div class="bg-white rounded-2xl shadow-2xl border border-slate-200 max-w-sm w-full p-6 relative">
          <button
            class="absolute top-3 right-3 text-slate-400 hover:text-slate-600"
            @click="showQrModal = false"
          >
            <i class="fas fa-times"></i>
          </button>
          <div class="text-center space-y-4">
            <h3 class="text-lg font-bold text-slate-900">生成次数已用完</h3>
            <p class="text-slate-600 text-sm whitespace-pre-line">{{ limitMessage }}</p>
            <div class="flex justify-center">
              <img :src="qrUrl" alt="客服二维码" class="w-48 h-48 object-contain border rounded-xl p-2 bg-slate-50" />
            </div>
            <p class="text-slate-500 text-sm">{{ qrText }}</p>
            <button
              class="w-full py-2.5 bg-slate-900 text-white rounded-lg font-semibold hover:bg-slate-800 transition"
              @click="showQrModal = false"
            >
              我知道了
            </button>
          </div>
        </div>
      </div>
    </teleport>
    
    <div class="max-w-7xl mx-auto px-6 pt-20 pb-12">

      <!-- Hero Section (New) -->
      <section class="text-center py-20 md:py-28 fade-in">
         <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-50 border border-blue-100 text-blue-600 text-xs font-medium mb-8 shadow-sm">
           <span class="relative flex h-2 w-2">
             <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-blue-400 opacity-75"></span>
             <span class="relative inline-flex rounded-full h-2 w-2 bg-blue-500"></span>
           </span>
           Answer Engine Insights
          </div>

         <h1 class="text-5xl md:text-7xl font-black text-slate-900 mb-8 tracking-tight leading-tight">
           洞察 <span class="text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-indigo-600">AI</span> 如何<br/>
           谈论您的品牌
         </h1>

         <p class="text-lg md:text-xl text-slate-500 max-w-2xl mx-auto mb-12 leading-relaxed">
           追踪 AI 搜索引擎中的品牌可见度，深度分析 AI 提及内容，<br class="hidden md:block" />
           挖掘数据洞察，优化市场表现。
         </p>

         <div class="flex flex-col sm:flex-row items-center justify-center gap-4">
           <button
             @click="scrollToAnalysis"
             class="px-8 py-4 bg-slate-900 text-white rounded-full font-bold text-lg hover:bg-slate-800 hover:scale-105 transition-all shadow-xl shadow-slate-900/20 flex items-center gap-2"
           >
             立即开始
             <i class="fas fa-arrow-right"></i>
           </button>
<!--           <button class="px-8 py-4 bg-white text-slate-700 border border-slate-200 rounded-full font-bold text-lg hover:bg-slate-50 hover:border-slate-300 transition-all shadow-sm hover:shadow-md">-->
<!--             了解更多-->
<!--           </button>-->
              </div>
      </section>

      <!-- 1. Visual Center: Real-time Data Dashboard -->
      <section class="mb-24 relative">
        <!-- Dashboard Header with Category Selector -->
        <div class="flex items-center justify-between mb-8 px-1">
          <h2 class="text-2xl font-bold text-slate-800 flex items-center gap-3">
            <i class="fas fa-chart-pie text-blue-600"></i>
            行业数据洞察
          </h2>

          <div class="relative z-20" ref="categoryDropdownRef">
            <button
              @click="isCategoryDropdownOpen = !isCategoryDropdownOpen"
              class="flex items-center gap-3 px-5 py-2.5 bg-white border border-slate-200 rounded-xl shadow-sm hover:border-blue-400 transition-all group"
            >
              <span class="text-slate-400 text-xs uppercase font-bold tracking-wider">当前行业</span>
              <span class="font-bold text-slate-700">{{ selectedCategory }}</span>
              <i class="fas fa-chevron-down text-xs text-slate-400 group-hover:text-blue-500 transition-transform duration-300" :class="{ 'rotate-180': isCategoryDropdownOpen }"></i>
            </button>

            <transition
              enter-active-class="transition duration-200 ease-out"
              enter-from-class="transform scale-95 opacity-0"
              enter-to-class="transform scale-100 opacity-100"
              leave-active-class="transition duration-150 ease-in"
              leave-from-class="transform scale-100 opacity-100"
              leave-to-class="transform scale-95 opacity-0"
            >
              <div v-if="isCategoryDropdownOpen" class="absolute right-0 top-full mt-2 w-48 bg-white border border-slate-100 rounded-xl shadow-xl overflow-hidden py-1 ring-1 ring-black ring-opacity-5">
                <div
                  v-for="cat in categories"
                  :key="cat"
                  @click="selectedCategory = cat; isCategoryDropdownOpen = false"
                  class="px-4 py-2.5 hover:bg-slate-50 cursor-pointer text-sm text-slate-600 hover:text-blue-600 transition-colors flex items-center justify-between"
                  :class="{ 'bg-blue-50 text-blue-600 font-medium': selectedCategory === cat }"
                >
                  {{ cat }}
                  <i v-if="selectedCategory === cat" class="fas fa-check text-xs"></i>
                </div>
              </div>
            </transition>
          </div>
        </div>

        <div class="grid grid-cols-1 lg:grid-cols-12 gap-8">
          <!-- Search Volume Card -->
          <div class="lg:col-span-4">
            <div class="bg-white rounded-3xl p-8 shadow-xl shadow-slate-200/50 border border-slate-100 h-full flex flex-col justify-between group hover:shadow-2xl hover:shadow-slate-200/60 transition-all duration-500">
              <div class="flex items-center justify-between mb-6">
                <h3 class="text-lg font-bold text-slate-800 flex items-center gap-2">
                  <i class="fas fa-search text-blue-500"></i>
                  全网搜索热度
                </h3>
                <span class="px-2 py-1 bg-green-50 text-green-600 text-xs font-bold rounded-lg animate-pulse">实时监测中</span>
              </div>

              <div>
                <div class="flex items-end gap-3 mb-4">
                  <span class="text-5xl font-black text-slate-900 tracking-tight">
                    {{ formatNumber(searchVolume) }}
                  </span>
                  <span class="text-lg text-slate-500 mb-2">次/月</span>
      </div>

                <div class="w-full bg-slate-100 rounded-full h-3 mb-3 overflow-hidden">
                  <div class="bg-gradient-to-r from-green-400 to-blue-500 h-3 rounded-full animate-pulse" style="width: 75%"></div>
                </div>
                <p class="text-sm text-slate-400">基于 GEO 大模型聚合数据估算，覆盖主流搜索引擎与社交平台</p>
              </div>
            </div>
        </div>

          <!-- Real-time Tracking Chart -->
          <div class="lg:col-span-8">
            <div class="bg-white rounded-3xl p-8 shadow-xl shadow-slate-200/50 border border-slate-100 h-full group hover:shadow-2xl hover:shadow-slate-200/60 transition-all duration-500">
              <div class="flex items-center justify-between mb-6">
                <h3 class="text-lg font-bold text-slate-800 flex items-center gap-2">
                  <i class="fas fa-chart-line text-indigo-500"></i>
                  GEO 趋势追踪
                </h3>
                <div class="flex items-center gap-3">
                  <div class="flex items-center gap-2 text-sm text-slate-500">
                    <span class="w-2 h-2 rounded-full bg-blue-500"></span>
                    关注度指数
        </div>
                  <span :class="['px-3 py-1 text-xs font-bold rounded-full border', trackingData.trend.startsWith('+') ? 'bg-green-50 text-green-600 border-green-200' : 'bg-red-50 text-red-600 border-red-200']">
                    {{ trackingData.trend }} 环比
                  </span>
        </div>
      </div>

              <div class="h-64 w-full relative">
                <canvas ref="trackingChart"></canvas>
              </div>
            </div>
          </div>
        </div>
      </section>

      <!-- 2. Brand Analysis Section -->
      <section id="analysis-input" class="relative scroll-mt-24">
        <!-- Title Header -->
        <div class="text-center mb-12">
          <h2 class="text-4xl md:text-5xl font-bold text-slate-900 mb-6 tracking-tight leading-tight">
            开始你的
            <span class="bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">品牌深度分析</span>
          </h2>
          <p class="text-slate-500 text-lg md:text-xl max-w-2xl mx-auto">
            输入核心关键词，AI 将为你构建多维度的分析框架，洞察品牌市场地位
          </p>
        </div>

        <!-- Step 1: Input Area (Centered) -->
        <div class="max-w-4xl mx-auto mb-16">
          <div class="bg-white rounded-3xl p-8 md:p-10 shadow-xl shadow-slate-200/50 border border-slate-100 relative overflow-hidden group hover:shadow-2xl hover:shadow-slate-200/60 transition-all duration-500">
            <!-- Decorative background element -->
            <div class="absolute top-0 right-0 w-64 h-64 bg-gradient-to-br from-blue-50 to-white rounded-bl-full -z-0 opacity-50"></div>

            <div class="space-y-8 relative z-10">
              <!-- 生成次数提示区域 -->
              <!-- 次数用完时显示红色警告 -->
              <div v-if="isGenerationDisabled" class="bg-red-50 border-2 border-red-200 rounded-xl p-4 flex items-start gap-3">
                <div class="flex-shrink-0 mt-0.5">
                  <i class="fas fa-exclamation-triangle text-red-600 text-xl"></i>
                </div>
                <div class="flex-1">
                  <h4 class="text-red-900 font-bold mb-1">生成次数已用完</h4>
                  <p class="text-red-700 text-sm whitespace-pre-line">{{ limitMessage }}</p>
                  <button
                    class="mt-3 inline-flex items-center gap-2 px-3 py-2 rounded-lg bg-red-100 text-red-700 text-sm font-medium hover:bg-red-200 transition"
                    @click="() => { showQrModal = true }"
                  >
                    <i class="fas fa-qrcode"></i> 查看客服二维码
                  </button>
                </div>
              </div>
              
              <!-- 有剩余次数时显示蓝色提示 -->
              <div v-else-if="user && (user.generation_count !== undefined && user.generation_count !== null) && user.generation_count > 0" class="bg-blue-50 border-2 border-blue-200 rounded-xl p-4 flex items-center gap-3">
                <div class="flex-shrink-0">
                  <i class="fas fa-info-circle text-blue-600 text-xl"></i>
                </div>
                <div class="flex-1">
                  <p class="text-blue-900 text-sm">
                    <span class="font-bold">剩余生成次数：</span>
                    <span class="text-blue-700 font-bold text-lg">{{ user.generation_count }}</span>
                    <span class="text-blue-600"> 次</span>
                  </p>
                </div>
              </div>
              
              <!-- 调试信息（开发时可见，生产环境可删除） -->
              <!-- <div class="text-xs text-gray-400 p-2 bg-gray-50 rounded">
                调试: user={{ user }}, generation_count={{ user?.generation_count }}, isDisabled={{ isGenerationDisabled }}
              </div> -->
              
              <!-- Keyword Input -->
              <div class="relative group/input">
                <div class="absolute inset-y-0 left-0 pl-6 flex items-center pointer-events-none">
                  <i class="fas fa-search text-slate-400 group-focus-within/input:text-blue-500 transition-colors"></i>
                </div>
            <input
              v-model="keyword"
              type="text"
              placeholder="输入核心关键词，如：户外露营帐篷、AI写作工具..."
                  class="w-full pl-14 pr-40 py-6 text-xl bg-slate-50 border border-slate-200 rounded-2xl focus:border-blue-500 focus:ring-4 focus:ring-blue-50 outline-none transition-all placeholder:text-slate-400 text-slate-800 shadow-inner"
                  @keydown.enter="generateQuestions"
                  @input="handleKeywordInput"
            />
            <button
              @click="generateQuestions"
              :disabled="loading || !keyword || !myBrand || !competitorBrandsInput.trim() || isGenerationDisabled"
                  class="absolute right-3 top-1/2 -translate-y-1/2 px-8 py-3.5 bg-slate-900 text-white rounded-xl font-bold hover:bg-slate-800 disabled:bg-slate-200 disabled:text-slate-400 disabled:cursor-not-allowed transition-all shadow-lg shadow-slate-900/20 hover:shadow-xl hover:scale-105 flex items-center gap-2"
            >
                  <i v-if="loading" class="fas fa-circle-notch fa-spin"></i>
                  <i v-else-if="isGenerationDisabled" class="fas fa-lock"></i>
                  <i v-else class="fas fa-magic"></i>
              {{ loading ? '生成中...' : (isGenerationDisabled ? '次数已用完' : '生成问题') }}
            </button>
          </div>

              <!-- Brand Inputs -->
              <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label class="block text-xs font-bold text-slate-500 mb-2 ml-1 uppercase tracking-wider flex items-center gap-2">
                    <i class="fas fa-tag"></i> 我的品牌
                  </label>
            <input
              v-model="myBrand"
              type="text"
                    placeholder="例如：Nike"
                    class="w-full px-5 py-4 bg-slate-50 border border-slate-200 rounded-xl focus:border-blue-500 focus:ring-2 focus:ring-blue-50 outline-none transition-all text-slate-700"
            />
                </div>
                <div>
                  <label class="block text-xs font-bold text-slate-500 mb-2 ml-1 uppercase tracking-wider flex items-center gap-2">
                    <i class="fas fa-users"></i> 竞品品牌 (必填)
                  </label>
            <input
              v-model="competitorBrandsInput"
              type="text"
                    placeholder="例如：Adidas, Puma"
                    class="w-full px-5 py-4 bg-slate-50 border border-slate-200 rounded-xl focus:border-blue-500 focus:ring-2 focus:ring-blue-50 outline-none transition-all text-slate-700"
            />
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- Steps Indicator (Visible when analysis starts) -->
        <div v-if="scenarios.length > 0" class="flex items-center justify-center mb-12 fade-in">
          <div class="flex items-center gap-4 bg-white/80 backdrop-blur-lg px-8 py-4 rounded-2xl shadow-sm border border-slate-100">
            <div :class="['flex items-center gap-3 transition-all duration-300', currentStep >= 1 ? 'text-blue-600' : 'text-slate-400']">
              <div :class="['w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold border transition-all duration-300', currentStep >= 1 ? 'bg-blue-50 border-blue-200 text-blue-600' : 'border-slate-200 bg-slate-50']">1</div>
              <span class="font-medium">关键词</span>
            </div>
            <div class="w-12 h-px bg-slate-200"></div>
            <div :class="['flex items-center gap-3 transition-all duration-300', currentStep >= 2 ? 'text-blue-600' : 'text-slate-400']">
              <div :class="['w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold border transition-all duration-300', currentStep >= 2 ? 'bg-blue-50 border-blue-200 text-blue-600' : 'border-slate-200 bg-slate-50']">2</div>
              <span class="font-medium">选择问题</span>
            </div>
            <div class="w-12 h-px bg-slate-200"></div>
            <div :class="['flex items-center gap-3 transition-all duration-300', currentStep >= 3 ? 'text-blue-600' : 'text-slate-400']">
              <div :class="['w-8 h-8 rounded-full flex items-center justify-center text-sm font-bold border transition-all duration-300', currentStep >= 3 ? 'bg-blue-50 border-blue-200 text-blue-600' : 'border-slate-200 bg-slate-50']">3</div>
              <span class="font-medium">选择模型</span>
            </div>
          </div>
        </div>

        <!-- Analysis Workflow: Steps 2 & 3 + Visualization -->
        <div id="questions-result" v-if="scenarios.length > 0" class="space-y-12 fade-in">
          <!-- Visualization (Sunburst) - Full Width on Top -->
          <section class="w-full">
            <div class="bg-white rounded-3xl p-8 shadow-xl shadow-slate-200/50 border border-slate-100 transition-all duration-500">
              <h3 class="text-lg font-bold text-slate-800 mb-6 flex items-center gap-2">
                <i class="fas fa-chart-pie text-purple-500"></i>
                问题场景分布
              </h3>
              <div id="chart-container" class="bg-slate-50 rounded-2xl p-4 border border-slate-100 flex justify-center relative overflow-hidden" style="height: 600px;">
                <!-- D3 Chart will be rendered here -->
              </div>
              <div class="mt-4 text-center text-xs text-slate-400">
                注：氧气科技 O2 GEO 独家算法，基于用户行为数据模型反向推导，生成高相关性长尾问题集合，精准映射用户真实疑问维度，为品牌提供精准的用户需求数据支撑。
              </div>
        </div>
      </section>

          <!-- Selection Steps - Full Width Below -->
          <div class="w-full space-y-8">
            <!-- Step 2: Question Selection -->
            <section>
              <div class="bg-white rounded-3xl p-8 shadow-xl shadow-slate-200/50 border border-slate-100">
                <!-- Header & Filter -->
                <div class="flex flex-col gap-6 mb-6">
                  <div class="flex items-center justify-between">
                  <div>
                    <h3 class="text-xl font-bold text-slate-800 mb-1">选择分析问题</h3>
                    <p class="text-sm text-slate-500">
                      已选择 <span class="text-blue-600 font-bold">{{ selectedQuestions.length }}</span>/10 个问题
                    </p>
                    </div>
                  </div>

                  <!-- Level 1 Filter: Phases -->
                  <div class="flex flex-wrap items-center gap-2 border-b border-slate-100 pb-4">
            <button
                      @click="selectPhase('all')"
                      :class="['px-4 py-2 text-sm font-bold rounded-lg transition-all', selectedPhase === 'all' ? 'bg-slate-900 text-white shadow-md' : 'text-slate-500 hover:bg-slate-100']"
                    >
                      全部问题
                    </button>
                    <button
                      v-for="phase in phases"
                      :key="phase.name"
                      @click="selectPhase(phase)"
                      :class="['px-4 py-2 text-sm font-bold rounded-lg transition-all', selectedPhase === phase.name ? 'bg-slate-900 text-white shadow-md' : 'text-slate-500 hover:bg-slate-100']"
                    >
                      {{ phase.shortName }}
                    </button>
                  </div>

                  <!-- Level 2 Filter: SubCategories (only if a phase is selected) -->
                  <div v-if="selectedPhase !== 'all' && subCategories.length > 0" class="flex flex-wrap items-center gap-2">
                    <button
                      @click="selectedSubCategory = 'all'"
                      :class="['px-3 py-1.5 text-xs font-medium rounded-full border transition-all', selectedSubCategory === 'all' ? 'bg-blue-50 border-blue-200 text-blue-600' : 'bg-white border-slate-200 text-slate-500 hover:border-slate-300']"
            >
              全部
            </button>
            <button
                      v-for="cat in subCategories"
                      :key="cat"
                      @click="selectedSubCategory = cat"
                      :class="['px-3 py-1.5 text-xs font-medium rounded-full border transition-all', selectedSubCategory === cat ? 'bg-blue-50 border-blue-200 text-blue-600' : 'bg-white border-slate-200 text-slate-500 hover:border-slate-300']"
            >
                      {{ cat }}
            </button>
          </div>
        </div>

                <!-- Custom Question Input -->
                <div class="mb-6 flex gap-2">
                   <input
                    v-model="customQuestion"
                    type="text"
                    placeholder="添加自定义分析问题..."
                    class="flex-1 px-4 py-2.5 bg-slate-50 border border-slate-200 rounded-xl focus:border-blue-500 focus:ring-2 focus:ring-blue-50 outline-none transition-all text-slate-700 text-sm"
                    @keypress.enter="addCustomQuestion"
                  />
                  <button
                    @click="addCustomQuestion"
                    :disabled="!customQuestion.trim()"
                    class="px-4 py-2.5 bg-white border border-slate-200 hover:bg-slate-50 text-slate-600 text-sm font-medium rounded-xl disabled:opacity-50 transition-all shadow-sm"
                  >
                    <i class="fas fa-plus"></i>
                  </button>
                </div>

                <!-- Questions Grid -->
                <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <button
            v-for="(question, index) in filteredQuestions"
            :key="index"
            @click="toggleQuestion(question)"
            :class="[
                      'group relative px-5 py-4 text-left border rounded-xl transition-all duration-300',
              question.selected
                        ? 'border-blue-500 bg-blue-50/50 shadow-md shadow-blue-500/10'
                        : 'border-slate-100 bg-slate-50/50 hover:border-blue-200 hover:bg-white hover:shadow-sm'
            ]"
          >
                    <div class="flex items-start gap-4">
              <div :class="[
                        'flex-shrink-0 w-5 h-5 rounded border transition-all flex items-center justify-center mt-0.5',
                        question.selected ? 'border-blue-500 bg-blue-500' : 'border-slate-300 group-hover:border-blue-400'
              ]">
                <i v-if="question.selected" class="fas fa-check text-white text-xs"></i>
              </div>
              <div class="flex-1 min-w-0">
                        <p :class="['font-medium text-sm transition-colors', question.selected ? 'text-blue-900' : 'text-slate-600 group-hover:text-slate-900']">{{ question.text }}</p>
                        <div class="flex items-center gap-2 mt-2">
                          <span class="px-2 py-0.5 text-[10px] bg-slate-100 text-slate-500 rounded border border-slate-200">
                            {{ question.category ? question.category.split('-').pop().trim() : '通用' }}
                </span>
                        </div>
              </div>
            </div>
          </button>
        </div>

                <div v-if="filteredQuestions.length === 0" class="text-center py-12 text-slate-400">
                  <i class="fas fa-inbox text-2xl mb-2"></i>
                  <p class="text-sm">该分类下暂无问题</p>
        </div>

                <p v-if="error" class="mt-4 text-sm text-red-500 text-center bg-red-50 py-2 rounded-lg border border-red-100">{{ error }}</p>
              </div>
      </section>

            <!-- Step 3: Model Selection & Submit -->
            <section v-if="selectedQuestions.length > 0" class="fade-in">
              <div class="bg-white rounded-3xl p-8 shadow-xl shadow-slate-200/50 border border-slate-100">
                <div class="flex items-center justify-between mb-8">
                  <div>
                    <h3 class="text-xl font-bold text-slate-800 mb-1">选择分析模型</h3>
                    <p class="text-sm text-slate-500">选择适合的 AI 模型进行深度分析</p>
                  </div>
                  <span class="px-3 py-1 bg-blue-50 text-blue-600 text-xs font-medium rounded-full border border-blue-100">
                    已选 {{ selectedModels.length }} 个
                  </span>
                </div>

                <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4 mb-10">
          <button
            v-for="model in availableModels"
            :key="model"
            @click="toggleModel(model)"
            :disabled="model === 'Gemini' && !(user && user.is_admin)"
            :class="[
                      'group relative p-5 text-center border rounded-2xl transition-all duration-300',
                      (model === 'Gemini' && !(user && user.is_admin))
                        ? 'opacity-50 cursor-not-allowed border-slate-200 bg-slate-100/50'
                        : 'hover:-translate-y-1',
              selectedModels.includes(model)
                        ? 'border-blue-500 bg-blue-50/50 shadow-md shadow-blue-500/10'
                        : 'border-slate-100 bg-slate-50/50 hover:border-blue-200 hover:bg-white hover:shadow-sm'
            ]"
          >
                    <div class="flex flex-col items-center gap-3">
              <div :class="[
                        'w-12 h-12 rounded-xl flex items-center justify-center transition-all text-xl shadow-sm',
                        (model === 'Gemini' && !(user && user.is_admin))
                          ? 'bg-slate-200 text-slate-400'
                          : selectedModels.includes(model)
                            ? 'bg-blue-600 text-white shadow-blue-200'
                            : 'bg-white text-slate-400 group-hover:text-blue-500 group-hover:shadow-md'
              ]">
                <img
                  :src="getModelLogoPath(model)"
                  :alt="model"
                  class="w-full h-full object-contain p-1"
                  onerror="this.src='/models/default.png'"
                />
              </div>
              <div>
                        <p :class="['font-semibold text-sm mb-1', selectedModels.includes(model) ? 'text-blue-900' : 'text-slate-600 group-hover:text-slate-900']">{{ getModelName(model) }}</p>
                        <p class="text-xs text-slate-400 group-hover:text-slate-500">{{ getModelDescription(model).split('，')[0] }}</p>
              </div>
            </div>

                    <div v-if="selectedModels.includes(model)" class="absolute top-3 right-3 w-5 h-5 bg-blue-500 rounded-full flex items-center justify-center shadow-sm">
                      <i class="fas fa-check text-white text-[10px]"></i>
            </div>
          </button>
        </div>

                <p v-if="modelError" class="mb-6 text-sm text-red-500 text-center">{{ modelError }}</p>

                <div class="flex justify-center">
        <button
          @click="submitTask"
          :disabled="submitting"
                    class="group relative px-16 py-4 bg-slate-900 text-white text-lg font-bold rounded-2xl disabled:opacity-50 disabled:cursor-not-allowed shadow-xl shadow-slate-900/30 hover:shadow-2xl hover:shadow-slate-900/40 hover:scale-105 transition-all duration-300 overflow-hidden"
                  >
                    <div class="absolute inset-0 bg-gradient-to-r from-blue-600 to-indigo-600 opacity-0 group-hover:opacity-100 transition-opacity duration-500"></div>
                    <span class="relative z-10 flex items-center gap-2">
                      <span v-if="submitting" class="flex items-center gap-2">
                        <i class="fas fa-spinner fa-spin"></i>
                        正在初始化分析任务...
                      </span>
                      <span v-else class="flex items-center gap-2">
                        <i class="fas fa-rocket"></i>
                        启动全维分析
                      </span>
                    </span>

                    <span v-if="!submitting" class="absolute -top-1 -right-1 px-2.5 py-1 bg-red-500 text-white text-xs font-bold rounded-lg shadow-lg transform rotate-12 group-hover:rotate-0 transition-transform z-20">
                      {{ selectedQuestions.length }} × {{ selectedModels.length }}
          </span>
        </button>
      </div>
              </div>
            </section>
          </div>
        </div>
      </section>

      <!-- New Generation Progress V2 Overlay (Replaces the top one for actual submission) -->
    </div>
  </div>
</template>

<script>
import { ref, computed, watch, onMounted, nextTick, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import api from '@/services/api'
import { Chart, registerables } from 'chart.js'
import { CATEGORIES, getSearchVolume, getTrackingData } from '@/config/mockData'
import Ballpit from '@/components/Ballpit.vue'
import GenerationProgress from '@/components/GenerationProgress.vue'
import wechatQRImage from '@/assets/WeChatQR.png'
import * as d3 from 'd3'

Chart.register(...registerables)

export default {
  name: 'Home',
  components: {
    Ballpit,
    GenerationProgress
  },
  setup() {
    const router = useRouter()
    const authStore = useAuthStore()

    const keyword = ref('')
    const myBrand = ref('')
    const competitorBrandsInput = ref('')
    const customQuestion = ref('')
    const questions = ref([])
    const scenarios = ref([])
    // New Filter State
    const selectedPhase = ref('all')
    const selectedSubCategory = ref('all')
    
    const selectedModels = ref([])
    const loading = ref(false)
    const submitting = ref(false)
    const error = ref('')
    const modelError = ref('')
    const pieChart = ref(null)
    const trackingChart = ref(null)
    const currentStep = ref(1)
    const treeData = ref(null)
    const keywordCategory = ref('通用')

    // Dashboard States
    const categories = CATEGORIES
    const selectedCategory = ref(categories[0] || '默认')
    const isCategoryDropdownOpen = ref(false)
    const searchVolume = ref(0)
    const trackingData = ref({ labels: [], data: [], trend: '0%' })
    let trackingChartInstance = null
    const categoryDropdownRef = ref(null)

    const availableModels = ['DeepSeek', 'Kimi', 'DouBao', 'Qwen', '元宝', 'Gemini']

    const user = computed(() => authStore.user)
    
    // 生成次数相关
    const limitMessage = ref('您已使用完 3 次免费体验机会。\n' +
      '如需继续使用本系统，请联系我们的客服团队获取正式使用权限。\n' +
      '📞 客服电话：400-968-8290\n' +
      '（服务时间：工作日 9:00–18:00）\n' +
      '感谢您的支持与信任！')
    const qrDefault = wechatQRImage
    const showQrModal = ref(false)
    const qrUrl = ref(qrDefault)
    const qrText = ref('扫码联系微信智能客服')
    const isGenerationDisabled = computed(() => {
      return user.value && user.value.generation_count !== undefined && user.value.generation_count <= 0
    })

    const selectedQuestions = computed(() => questions.value.filter(q => q.selected))

    // Computed properties for filters
    const phases = computed(() => {
      if (!treeData.value || !treeData.value.children) return []
      return treeData.value.children.map(child => ({
        name: child.name,
        shortName: child.name.split('·')[0].trim() || child.name
      }))
    })

    const subCategories = computed(() => {
      if (selectedPhase.value === 'all' || !treeData.value) return []
      
      const phaseNode = treeData.value.children.find(c => c.name === selectedPhase.value)
      if (!phaseNode || !phaseNode.children) return []
      
      return phaseNode.children.map(c => c.name)
    })

    const filteredQuestions = computed(() => {
      let filtered = questions.value

      // Phase Filter
      if (selectedPhase.value !== 'all') {
        filtered = filtered.filter(q => q.phase === selectedPhase.value)
        
        // SubCategory Filter (only if Phase is selected)
        if (selectedSubCategory.value !== 'all') {
          filtered = filtered.filter(q => q.subCategory === selectedSubCategory.value)
        }
      }

      return filtered
    })

    watch(questions, () => {
      if (questions.value.length > 0) {
        currentStep.value = 2
      }
    })

    watch(selectedQuestions, () => {
      if (selectedQuestions.value.length > 0) {
        currentStep.value = 3
      }
    })

    // Reset sub-category when phase changes
    watch(selectedPhase, () => {
      selectedSubCategory.value = 'all'
    })

    // Update dashboard data when category changes
    watch(selectedCategory, () => {
      updateDashboardData()
    })

    const selectPhase = (phase) => {
      selectedPhase.value = typeof phase === 'object' ? phase.name : phase
    }

    const updateDashboardData = () => {
      const cat = selectedCategory.value
      searchVolume.value = getSearchVolume(cat)
      trackingData.value = getTrackingData(cat)
      updateTrackingChart()
    }

    const updateTrackingChart = () => {
      if (!trackingChart.value) return;

      if (trackingChartInstance) {
        trackingChartInstance.destroy();
      }

      const ctx = trackingChart.value.getContext('2d');
      // Create gradient
      const gradient = ctx.createLinearGradient(0, 0, 0, 400);
      gradient.addColorStop(0, 'rgba(79, 70, 229, 0.2)'); // Indigo
      gradient.addColorStop(1, 'rgba(79, 70, 229, 0)');

      trackingChartInstance = new Chart(ctx, {
        type: 'line',
        data: {
          labels: trackingData.value.labels,
          datasets: [{
            label: 'GEO 关注度指数',
            data: trackingData.value.data,
            borderColor: '#4f46e5',
            backgroundColor: gradient,
            borderWidth: 3,
            fill: true,
            tension: 0.4, // Smooth curve
            pointRadius: 0,
            pointHoverRadius: 6
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            legend: { display: false },
            tooltip: {
              mode: 'index',
              intersect: false,
              backgroundColor: 'rgba(255, 255, 255, 0.9)',
              titleColor: '#1e293b',
              bodyColor: '#1e293b',
              borderColor: '#e2e8f0',
              borderWidth: 1,
              padding: 10,
              displayColors: false,
              callbacks: {
                label: (context) => `指数: ${context.parsed.y}`
              }
            }
          },
          scales: {
            x: {
              grid: { display: false },
              ticks: {
                color: '#94a3b8',
                font: { size: 10 }
              }
            },
            y: {
              display: false,
              min: 0
            }
          },
          interaction: {
            intersect: false,
            mode: 'nearest',
          },
        }
      });
    }

    const scrollToAnalysis = () => {
      const element = document.getElementById('analysis-input');
      if (element) {
        element.scrollIntoView({ behavior: 'smooth' });
      }
    }

    // Click outside to close category dropdown
    const handleClickOutside = (event) => {
      if (categoryDropdownRef.value && !categoryDropdownRef.value.contains(event.target)) {
        isCategoryDropdownOpen.value = false
      }
    }

    const generateQuestions = async () => {
      if (!keyword.value) {
        error.value = '请输入关键词'
        return
      }

      if (!myBrand.value) {
        error.value = '请输入我的品牌'
        return
      }

      if (!competitorBrandsInput.value.trim()) {
        error.value = '请输入竞品品牌，多个用逗号分隔'
        return
      }

      // 先刷新用户信息确保数据最新
      await authStore.refreshUser()

      loading.value = true
      error.value = ''

      // 实现重试机制
      let retryCount = 0
      const maxRetries = 3

      const executeGenerate = async () => {
        try {
          const response = await api.post('/questions/generate', {
            keyword: keyword.value,
            myBrand: myBrand.value,
            competitorBrands: competitorBrandsInput.value.split(',').map(b => b.trim()).filter(b => b)
          })

          // 更新用户信息（包含新的生成次数）
          if (response.data.generation_count !== undefined) {
            await authStore.refreshUser()
          }

          const scenariosData = response.data.scenarios || []
          const rawTreeData = response.data.tree_data
          treeData.value = rawTreeData
          keywordCategory.value = response.data.category || "通用"

          questions.value = []

          // Parse questions with Phase and SubCategory info
          if (rawTreeData && rawTreeData.children) {
            rawTreeData.children.forEach(phase => {
              if (phase.children) {
                phase.children.forEach(subCat => {
                  if (subCat.children) {
                    subCat.children.forEach(qNode => {
                      questions.value.push({
                        text: qNode.name,
                        category: `${phase.name} - ${subCat.name}`,
                        phase: phase.name,
                        subCategory: subCat.name,
                        selected: false
                      })
                    })
                  }
                })
              }
            })
          } else {
            // Fallback to old flat structure if tree data is missing
            scenariosData.forEach(scenario => {
              const scenarioQuestions = scenario.questions || []
              scenarioQuestions.forEach(questionText => {
                questions.value.push({
                  text: questionText,
                  category: scenario.name,
                  phase: 'all', // Fallback
                  subCategory: 'all', // Fallback
                  selected: false
                })
              })
            })
          }

          // 检查questions是否为空，如果为空则重试
          if (questions.value.length === 0) {
            throw new Error('生成的问题列表为空')
          }

          scenarios.value = scenariosData.map(scenario => ({
            name: scenario.name,
            questions: questions.value.filter(q => q.category === scenario.name)
          }))

          // Default to the first Phase (L1)
          if (rawTreeData && rawTreeData.children && rawTreeData.children.length > 0) {
            selectedPhase.value = rawTreeData.children[0].name
          } else {
            selectedPhase.value = 'all'
          }

          setTimeout(() => renderD3Chart(), 100)

          // 滚动到问题结果区域
          await nextTick()
          setTimeout(() => {
            const resultElement = document.getElementById('questions-result')
            if (resultElement) {
              resultElement.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
              })
            }
          }, 200)
        } catch (err) {
          const errorMsg = err.response?.data?.error || err.message || '生成问题失败'
          const statusCode = err.response?.status || 500

          // 如果是403错误（次数用完）或错误消息包含相关关键词，更新提示信息
          if (statusCode === 403 || errorMsg.includes('生成次数') || errorMsg.includes('次数已用完') || errorMsg.includes('无法继续生成') || errorMsg.includes('免费体验机会')) {
            // 使用后端返回的自定义消息
            limitMessage.value = errorMsg
            // 设置二维码弹窗
            qrUrl.value = err.response?.data?.qr_url || qrDefault
            showQrModal.value = true
            // 刷新用户信息
            await authStore.refreshUser()
            error.value = '' // 清空错误提示，因为已经显示在输入框上方了
            throw err // 不再重试这些特定错误
          }
          // 如果是questions为空的错误且还有重试次数，则重试
          else if (errorMsg === '生成的问题列表为空' && retryCount < maxRetries) {
            retryCount++
            console.log(`重试第${retryCount}次...`)
            return await executeGenerate()
          }
          // 对于其他错误，如果有重试次数则重试
          else if (retryCount < maxRetries) {
            retryCount++
            console.log(`重试第${retryCount}次...`)
            return await executeGenerate()
          }
          // 达到最大重试次数或不需要重试的错误
          else {
            error.value = errorMsg
            throw err // 抛出错误以结束重试
          }
        }
      }

      try {
        await executeGenerate()
      } catch (err) {
        // 错误已在executeGenerate中处理，这里可以添加额外的日志记录等
        console.error('生成问题最终失败:', err)
      } finally {
        loading.value = false
      }
    }

    const toggleQuestion = (question) => {
      if (question.selected) {
        question.selected = false
        error.value = ''
      } else {
        if (selectedQuestions.value.length >= 10) {
          error.value = '最多选择10个问题'
          setTimeout(() => error.value = '', 2000)
          return
        }
        question.selected = true
        error.value = ''
      }
    }

    const toggleModel = (model) => {
      const index = selectedModels.value.indexOf(model)
      if (index > -1) {
        selectedModels.value.splice(index, 1)
      } else {
        selectedModels.value.push(model)
      }
    }

    const getModelName = (model) => {
      const names = {
        'DeepSeek': 'DeepSeek',
        'Kimi': 'Kimi',
        'DouBao': '豆包',
        'Qwen': '通义千问',
        '元宝': '腾讯混元',
        'Gemini': 'Gemini 3 Pro'
      }
      return names[model] || model
    }

    // 获取模型 Logo 路径的方法
    const getModelLogoPath = (modelName) => {
      if (modelName === 'Gemini') {
        return '/images/models/gemini.svg'
      }
      return `/images/models/${modelName}.png`
    }

    const getModelDescription = (model) => {
      const descriptions = {
        'DeepSeek': '推理能力强，适合复杂分析',
        'Kimi': '长文本处理，上下文理解好',
        'DouBao': '响应快速，性价比高',
        'Qwen': '阿里出品，综合能力均衡',
        '元宝': '腾讯出品，中文理解优秀',
        'Gemini': '谷歌最新旗舰，推理能力强'
      }
      return descriptions[model] || '大语言模型'
    }

    const addCustomQuestion = () => {
      if (!customQuestion.value.trim()) {
        error.value = '请输入问题内容'
        setTimeout(() => error.value = '', 2000)
        return
      }

      const exists = questions.value.some(q => q.text === customQuestion.value.trim())
      if (exists) {
        error.value = '该问题已存在'
        setTimeout(() => error.value = '', 2000)
        return
      }

      questions.value.unshift({
        text: customQuestion.value.trim(),
        category: '自定义',
        phase: selectedPhase.value !== 'all' ? selectedPhase.value : '自定义',
        subCategory: selectedSubCategory.value !== 'all' ? selectedSubCategory.value : '自定义',
        selected: false
      })

      customQuestion.value = ''
      error.value = ''
    }

    const renderD3Chart = async () => {
      if (!treeData.value) return
      
      const container = document.getElementById('chart-container')
      if (!container) return
      
      // Clear previous chart
      d3.select("#chart-container").selectAll("svg").remove()
      
      const rawData = treeData.value
      
      const width = container.clientWidth || 800
      const height = 600
      const radius = Math.min(width, height) / 2 - 20
      
      // 布局参数：宽阔的缓冲区
      const r_layout = {
        L1_text: radius * 0.38, // 意图词位置
        L2_inner: radius * 0.82, // 分类环起始
        L2_outer: radius * 0.90,
        L3_inner: radius * 0.91,
        L3_outer: radius * 0.98
      }

      const svg = d3.select("#chart-container").append("svg")
        .attr("width", width)
        .attr("height", height)
        .attr("viewBox", [-width / 2, -height / 2, width, height])
        .style("cursor", "move");
      
      const g = svg.append("g");
      
      svg.call(d3.zoom().scaleExtent([0.5, 3]).on("zoom", e => g.attr("transform", e.transform)));

      // --- 3. 布局计算 (Cluster) ---
      const cluster = d3.cluster()
        .size([360, r_layout.L1_text])
        .separation((a, b) => (a.parent == b.parent ? 1 : 2) / a.depth);

      const root = d3.hierarchy(rawData);
      cluster(root);

      // 调整节点半径以适应布局
      root.each(d => {
        if (d.depth === 0) d.y = 0;
        // 为了让线条从中心自然发散，内部节点的半径按比例分布
        else if (d.depth === 1) d.y = r_layout.L1_text * 0.3; 
        else if (d.depth === 2) d.y = r_layout.L1_text * 0.6;
        else if (d.depth === 3) d.y = r_layout.L1_text;
      });

      // --- 4. 连线生成 ---
      const linkGenerator = d3.linkRadial()
        .angle(d => d.x * Math.PI / 180)
        .radius(d => d.y);

      function getColor(d) {
        let p = d;
        while(p.depth > 1 && p.parent) p = p.parent;
        return p.data.color || "#ccc";
      }

      // 绘制所有层级的连线
      const linkGroup = g.append("g").attr("class", "links");
      
      linkGroup.selectAll("path")
        .data(root.links())
        .join("path")
        .attr("class", "link")
        .attr("d", linkGenerator)
        .style("stroke", d => getColor(d.target))
        .style("fill", "none")
        .style("stroke-width", "0.8px")
        .style("stroke-opacity", "0.4")
        .style("transition", "all 0.3s ease");

      // --- 5. 意图词文字 ---
      const labelGroup = g.append("g").attr("class", "labels");

      labelGroup.selectAll("text")
        .data(root.leaves())
        .join("text")
        .attr("class", "leaf-label")
        .attr("dy", "0.31em")
        .attr("transform", d => `
          rotate(${d.x - 90}) 
          translate(${d.y + 8},0) 
          ${d.x < 180 ? "" : "rotate(180)"}
        `)
        .attr("text-anchor", d => d.x < 180 ? "start" : "end")
        .text(d => d.data.name)
        .style("font-family", "'Noto Serif SC', serif")
        .style("font-size", "9px")
        .style("fill", "#444")
        .style("cursor", "pointer")
        .style("transition", "opacity 0.3s ease")
        .on("click", (e, d) => {
          // Toggle question selection when clicking on the leaf node
          const q = questions.value.find(q => q.text === d.data.name)
          if (q) toggleQuestion(q)
        });

      // --- 6. 外围分类环 ---
      const arc = d3.arc()
        .startAngle(d => d.x0 * Math.PI / 180)
        .endAngle(d => d.x1 * Math.PI / 180)
        .padAngle(0.005)
        .innerRadius(d => d.y0)
        .outerRadius(d => d.y1)
        .cornerRadius(3);

      function computeArcData(node) {
        const arcs = [];
        node.each(d => {
          if (d.depth === 2) { 
            const leaves = d.leaves();
            if (leaves.length > 0) {
              arcs.push({
                data: d.data,
                node: d,
                depth: 2,
                x0: d3.min(leaves, l => l.x) - 2,
                x1: d3.max(leaves, l => l.x) + 2,
                y0: r_layout.L2_inner,
                y1: r_layout.L2_outer,
                color: getColor(d)
              });
            }
          }
          if (d.depth === 1) { 
            const leaves = d.leaves();
             if (leaves.length > 0) {
              arcs.push({
                data: d.data,
                node: d,
                depth: 1,
                x0: d3.min(leaves, l => l.x) - 3,
                x1: d3.max(leaves, l => l.x) + 3,
                y0: r_layout.L3_inner,
                y1: r_layout.L3_outer,
                color: d.data.color
              });
            }
          }
        });
        return arcs;
      }

      const arcData = computeArcData(root);
      const arcGroup = g.append("g").attr("class", "arcs");
      
      const drawnArcs = arcGroup.selectAll("path")
        .data(arcData)
        .join("path")
        .attr("class", "arc-path")
        .attr("d", arc)
        .style("fill", d => d.color)
        .style("opacity", d => d.depth === 1 ? 1 : 0.6)
        .style("transition", "opacity 0.3s ease")
        .style("cursor", "pointer");

      drawnArcs.each(function(d, i) {
        if (d.x1 - d.x0 < 5) return; 
        
        const arcId = `arc-${i}`;
        const r = (d.y0 + d.y1) / 2;
        const startAngle = d.x0 * Math.PI/180 - Math.PI/2;
        const endAngle = d.x1 * Math.PI/180 - Math.PI/2;
        
        const flip = (startAngle + endAngle) / 2 > 0 && (startAngle + endAngle) / 2 < Math.PI;
        
        const x1 = r * Math.cos(startAngle);
        const y1 = r * Math.sin(startAngle);
        const x2 = r * Math.cos(endAngle);
        const y2 = r * Math.sin(endAngle);
        
        let pathD = `M${x1},${y1} A${r},${r} 0 0,1 ${x2},${y2}`;
        if (flip) {
          pathD = `M${x2},${y2} A${r},${r} 0 0,0 ${x1},${y1}`;
        }

        // Remove existing defs to prevent duplicates if re-rendering
        d3.select(this.parentNode).selectAll(`#${arcId}`).remove();

        d3.select(this.parentNode).append("defs").append("path")
          .attr("id", arcId)
          .attr("d", pathD);

        d3.select(this.parentNode).append("text")
          .append("textPath")
          .attr("xlink:href", `#${arcId}`)
          .attr("startOffset", "50%")
          .attr("class", `arc-label ${d.depth === 1 ? 'arc-label-phase' : 'arc-label-category'}`)
          .text(d.data.name.split("·")[0].split(" ")[0])
          .style("font-family", "'Roboto Condensed', sans-serif")
          .style("fill", "#fff")
          .style("text-anchor", "middle")
          .style("pointer-events", "none")
          .style("font-weight", "700")
          .style("font-size", d.depth === 1 ? "13px" : "9px")
          .style("letter-spacing", d.depth === 1 ? "3px" : "0.5px")
          .style("text-transform", d.depth === 1 ? "uppercase" : "none");
      });

      // --- 7. 中心装饰 (图片大脑) ---
      const centerGroup = g.append("g").attr("class", "center-group");
      
      centerGroup.append("defs")
        .append("clipPath")
        .attr("id", "center-clip")
        .append("circle")
        .attr("r", 35);

      centerGroup.append("circle")
        .attr("r", 38)
        .style("fill", "#fff")
        .style("stroke", "#2c3e50")
        .style("stroke-width", 2);

      centerGroup.append("image")
        .attr("xlink:href", "/images/assets/brain.svg") 
        .attr("width", 70)
        .attr("height", 70)
        .attr("x", -35)
        .attr("y", -35)
        .attr("clip-path", "url(#center-clip)")
        .attr("class", "center-image")
        .style("transition", "transform 0.5s ease")
        .on("error", function() {
            d3.select(this).attr("xlink:href", "/favicon.ico"); // Fallback image
        });
        
      // Center hover effect
      centerGroup.on("mouseover", function() {
        d3.select(this).select(".center-image").attr("transform", "scale(1.1)");
      }).on("mouseout", function() {
        d3.select(this).select(".center-image").attr("transform", "scale(1)");
      });

      // --- 8. 交互逻辑 ---
      function highlight(d) {
        g.selectAll(".link").style("opacity", 0.1).style("stroke-width", "0.8px").style("stroke", null);
        g.selectAll(".leaf-label").style("opacity", 0.1).style("font-weight", "normal");
        g.selectAll(".arc-path").style("opacity", 0.1);

        let activeNodes = new Set();
        
        if (d.node) { // Arc
          activeNodes = new Set(d.node.descendants());
          d.node.ancestors().forEach(n => activeNodes.add(n));
        } else if (d.data) { // Leaf or Node
          activeNodes = new Set(d.ancestors());
        }

        // Highlight links
        g.selectAll(".link")
          .filter(l => activeNodes.has(l.source) && activeNodes.has(l.target))
          .style("opacity", 1)
          .style("stroke-width", "1.5px")
          .style("stroke", "#2c3e50");

        // Highlight text
        g.selectAll(".leaf-label")
          .filter(l => activeNodes.has(l))
          .style("opacity", 1)
          .style("font-weight", "bold");

        // Highlight arcs
        g.selectAll(".arc-path")
          .filter(arcD => activeNodes.has(arcD.node))
          .style("opacity", 1);
      }

      function reset() {
        g.selectAll(".link").style("opacity", 1).style("stroke-width", "0.8px").style("stroke", d => getColor(d.target));
        g.selectAll(".leaf-label").style("opacity", 1).style("font-weight", "normal");
        g.selectAll(".arc-path").style("opacity", d => d.depth === 1 ? 1 : 0.6);
      }

      g.selectAll(".leaf-label").on("mouseover", (e, d) => highlight(d)).on("mouseout", reset);
      g.selectAll(".arc-path").on("mouseover", (e, d) => highlight(d)).on("mouseout", reset);
    }

    const submitTask = async () => {
      if (selectedQuestions.value.length < 1 || selectedQuestions.value.length > 10) {
        modelError.value = '请选择1-10个问题'
        return
      }

      if (selectedModels.value.length === 0) {
        modelError.value = '请至少选择一个模型'
        return
      }

      submitting.value = true
      modelError.value = ''

      try {
        const competitorBrands = competitorBrandsInput.value
          .split(',')
          .map(b => b.trim())
          .filter(b => b)

        const response = await api.post('/tasks/create', {
          keyword: keyword.value,
          keyword_category: keywordCategory.value,
          my_brand: myBrand.value,
          competitor_brands: competitorBrands,
          questions: selectedQuestions.value.map(q => q.text),
          selected_models: selectedModels.value
        })

        router.push(`/tasks/${response.data.task_id}`)
      } catch (err) {
        modelError.value = err.response?.data?.error || '创建任务失败'
      } finally {
        submitting.value = false
      }
    }

    const formatNumber = (num) => {
      return new Intl.NumberFormat('en-US', { notation: "compact", compactDisplay: "short" }).format(num);
    }
    
    // Kept for template compatibility, but logic moved to updateDashboardData
    const handleKeywordInput = () => {
      // No-op for dashboard data
    }

    onMounted(async () => {
      // 页面加载时刷新用户信息，获取最新的生成次数
      await authStore.refreshUser()
      
      updateDashboardData();
      document.addEventListener('click', handleClickOutside);
      // Initialize tracking chart
      nextTick(() => {
        updateTrackingChart();
      });
    })
    
    onUnmounted(() => {
      document.removeEventListener('click', handleClickOutside);
    })

    return {
      keyword,
      myBrand,
      competitorBrandsInput,
      customQuestion,
      questions,
      scenarios,
      selectedPhase,
      selectedSubCategory,
      phases,
      subCategories,
      selectedQuestions,
      filteredQuestions,
      selectedModels,
      availableModels,
      loading,
      submitting,
      error,
      modelError,
      user,
      pieChart,
      currentStep,
      generateQuestions,
      toggleQuestion,
      selectPhase,
      toggleModel,
      getModelName,
      getModelLogoPath,
      getModelDescription,
      addCustomQuestion,
      submitTask,
      searchVolume,
      trackingChart,
      trackingData,
      formatNumber,
      handleKeywordInput,
      categories,
      selectedCategory,
      isCategoryDropdownOpen,
      categoryDropdownRef,
      scrollToAnalysis,
      limitMessage,
      showQrModal,
      qrUrl,
      qrText,
      isGenerationDisabled
    }
  }
}
</script>

<style scoped>
.fade-in {
  animation: fadeIn 0.5s ease-out forwards;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(20px); }
  to { opacity: 1; transform: translateY(0); }
}

/* Animation blobs */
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

/* Hide scrollbar for Chrome, Safari and Opera */
.no-scrollbar::-webkit-scrollbar {
  display: none;
}

/* Hide scrollbar for IE, Edge and Firefox */
.no-scrollbar {
  -ms-overflow-style: none;  /* IE and Edge */
  scrollbar-width: none;  /* Firefox */
}
</style>