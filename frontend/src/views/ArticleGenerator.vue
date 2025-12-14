<template>
  <div class="min-h-screen bg-slate-50 py-8">
    <div class="max-w-7xl mx-auto px-6">
      <!-- 页面标题 -->
      <div class="mb-8">
        <div class="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-50 border border-blue-100 text-blue-600 text-xs font-medium mb-4 shadow-sm">
          <span class="relative flex h-2 w-2">
            <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-blue-400 opacity-75"></span>
            <span class="relative inline-flex rounded-full h-2 w-2 bg-blue-500"></span>
          </span>
          AI 智能文章生成
        </div>
        <h1 class="text-4xl font-black text-slate-900 mb-2 tracking-tight">
          <span class="text-transparent bg-clip-text bg-gradient-to-r from-blue-600 to-indigo-600">文章智能体</span>
        </h1>
        <p class="text-slate-600 text-lg">基于知识库的智能文章生成工具，支持批量生成、质量检测和多种格式导出</p>
      </div>

      <!-- Tab 导航 -->
      <div class="mb-6 flex gap-2 border-b border-slate-200">
        <button
          @click="activeTab = 'generate'"
          :class="activeTab === 'generate' ? 'text-blue-600 border-b-2 border-blue-600' : 'text-slate-600 hover:text-slate-900'"
          class="px-6 py-3 font-medium transition-colors"
        >
          <i class="fas fa-magic mr-2"></i>文章生成
        </button>
        <button
          @click="activeTab = 'knowledge'"
          :class="activeTab === 'knowledge' ? 'text-blue-600 border-b-2 border-blue-600' : 'text-slate-600 hover:text-slate-900'"
          class="px-6 py-3 font-medium transition-colors"
        >
          <i class="fas fa-database mr-2"></i>知识库管理
        </button>
        <button
          @click="activeTab = 'history'"
          :class="activeTab === 'history' ? 'text-blue-600 border-b-2 border-blue-600' : 'text-slate-600 hover:text-slate-900'"
          class="px-6 py-3 font-medium transition-colors"
        >
          <i class="fas fa-history mr-2"></i>历史记录
        </button>
      </div>

      <!-- 文章生成标签页 -->
      <div v-if="activeTab === 'generate'" class="space-y-6">
        <!-- 表单区域 -->
        <div class="bg-white rounded-2xl shadow-xl shadow-slate-200/50 border border-slate-100 p-8">
          <div class="space-y-6">
            <!-- 主题和关键词 -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label class="block text-sm font-semibold text-slate-700 mb-2">
                  文章主题
                </label>
                <input
                  v-model="formData.topic"
                  type="text"
                  placeholder="请输入文章主题（可选，选择知识库后可自动生成）"
                  class="w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
                />
                <p class="mt-1 text-xs text-slate-500">可选：选择知识库后，系统可自动生成主题和关键词</p>
              </div>
              <div>
                <label class="block text-sm font-semibold text-slate-700 mb-2">
                  关键词
                </label>
                <input
                  v-model="formData.keywords"
                  type="text"
                  placeholder="用逗号分隔，例如：人工智能,教育,创新"
                  class="w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
                />
                <p class="mt-1 text-xs text-slate-500">选择知识库后，系统可自动生成关键词</p>
              </div>
            </div>

            <!-- 品牌名称和作者 -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div>
                <label class="block text-sm font-semibold text-slate-700 mb-2">
                  品牌名称
                </label>
                <input
                  v-model="formData.brand_name"
                  type="text"
                  placeholder="请输入品牌名称（可选）"
                  class="w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
                />
              </div>
              <div>
                <label class="block text-sm font-semibold text-slate-700 mb-2">
                  作者笔名
                </label>
                <input
                  v-model="formData.author_name"
                  type="text"
                  placeholder="请输入作者笔名（可选）"
                  class="w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all"
                />
              </div>
            </div>

            <!-- 文章要求 -->
            <div>
              <label class="block text-sm font-semibold text-slate-700 mb-2">
                文章结构和内容要求
              </label>
              <textarea
                v-model="formData.article_requirements"
                placeholder="例如：文章需要包含3个主要章节，每章至少500字，需要包含数据和案例支撑"
                rows="4"
                class="w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all resize-none"
              ></textarea>
            </div>

            <!-- 知识库选择 -->
            <div>
              <label class="block text-sm font-semibold text-slate-700 mb-2">
                知识库选择
              </label>
              <div class="border border-slate-300 rounded-xl p-4 bg-slate-50 max-h-64 overflow-y-auto">
                <div v-if="loadingKnowledgeBases" class="text-center py-8 text-slate-500">
                  <i class="fas fa-spinner fa-spin text-2xl mb-2"></i>
                  <p>加载知识库中...</p>
                </div>
                <div v-else-if="knowledgeBaseGroups.length === 0" class="text-center py-8 text-slate-500">
                  <i class="fas fa-database text-2xl mb-2"></i>
                  <p>暂无知识库，请先创建知识库组</p>
                </div>
                <div v-else class="space-y-3">
                  <div v-for="group in knowledgeBaseGroups" :key="group.id" class="border border-slate-200 rounded-lg p-3 bg-white">
                    <label class="flex items-center gap-3 cursor-pointer">
                      <input
                        type="checkbox"
                        :value="group.id"
                        v-model="selectedGroups"
                        @change="toggleGroup(group.id)"
                        class="w-4 h-4 text-blue-600 rounded focus:ring-blue-500"
                      />
                      <div class="flex-1">
                        <div class="font-medium text-slate-900">{{ group.name }}</div>
                        <div v-if="group.description" class="text-xs text-slate-500 mt-1">{{ group.description }}</div>
                        <div class="text-xs text-slate-400 mt-1">{{ group.files?.length || 0 }} 个文件</div>
                      </div>
                      <button
                        @click.stop="toggleGroupExpanded(group.id)"
                        class="text-slate-400 hover:text-slate-600 transition-colors"
                      >
                        <i class="fas" :class="expandedGroups.includes(group.id) ? 'fa-chevron-up' : 'fa-chevron-down'"></i>
                      </button>
                    </label>
                    <div v-if="expandedGroups.includes(group.id) && group.files" class="mt-3 ml-7 space-y-2">
                      <label
                        v-for="file in group.files"
                        :key="file.id"
                        class="flex items-center gap-2 cursor-pointer hover:bg-slate-50 p-2 rounded"
                      >
                        <input
                          type="checkbox"
                          :value="file.id"
                          v-model="selectedFiles"
                          class="w-4 h-4 text-blue-600 rounded focus:ring-blue-500"
                        />
                        <span class="text-sm text-slate-700">{{ file.name }}</span>
                        <span class="text-xs text-slate-400 ml-auto">{{ formatFileSize(file.size) }}</span>
                      </label>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <!-- 图片上传 -->
            <div>
              <label class="block text-sm font-semibold text-slate-700 mb-2">
                配图上传（支持多模态生成）
              </label>
              <div class="border border-slate-300 rounded-xl p-4 bg-slate-50">
                <input
                  ref="imageInput"
                  type="file"
                  multiple
                  accept="image/*"
                  @change="handleImageSelect"
                  class="hidden"
                />
                <button
                  @click="$refs.imageInput.click()"
                  class="px-4 py-2 bg-white border border-slate-300 rounded-lg hover:bg-slate-50 transition-colors text-sm font-medium text-slate-700"
                >
                  <i class="fas fa-image mr-2"></i>选择图片
                </button>
                <div v-if="uploadedImages.length > 0" class="mt-4 grid grid-cols-4 gap-4">
                  <div v-for="(img, idx) in uploadedImages" :key="idx" class="relative group">
                    <img :src="img.url" :alt="img.filename" class="w-full h-24 object-cover rounded-lg border border-slate-200" />
                    <button
                      @click="removeImage(idx)"
                      class="absolute top-1 right-1 w-6 h-6 bg-red-500 text-white rounded-full opacity-0 group-hover:opacity-100 transition-opacity flex items-center justify-center text-xs"
                    >
                      <i class="fas fa-times"></i>
                    </button>
                  </div>
                </div>
              </div>
            </div>

            <!-- 生成模式选择 -->
            <div class="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-xl p-6 border border-blue-100">
              <div class="space-y-4">
                <!-- 思考模式 -->
                <div>
                  <div class="text-sm font-semibold text-slate-700 mb-3">思考模式</div>
                  <div class="flex gap-4">
                    <label class="flex-1 cursor-pointer">
                      <input
                        type="radio"
                        v-model="formData.deep_thinking"
                        :value="false"
                        class="sr-only"
                      />
                      <div class="p-4 border-2 rounded-xl transition-all"
                           :class="!formData.deep_thinking ? 'border-blue-500 bg-blue-50 shadow-md' : 'border-slate-200 bg-white hover:border-slate-300'">
                        <div class="flex items-center gap-3">
                          <div class="w-10 h-10 rounded-full bg-blue-100 flex items-center justify-center">
                            <i class="fas fa-bolt text-blue-600"></i>
                          </div>
                          <div>
                            <div class="font-semibold text-slate-900">快速模式</div>
                            <div class="text-xs text-slate-500">跳过大纲和编辑步骤，直接生成</div>
                          </div>
                        </div>
                      </div>
                    </label>
                    <label class="flex-1 cursor-pointer">
                      <input
                        type="radio"
                        v-model="formData.deep_thinking"
                        :value="true"
                        class="sr-only"
                      />
                      <div class="p-4 border-2 rounded-xl transition-all"
                           :class="formData.deep_thinking ? 'border-blue-500 bg-blue-50 shadow-md' : 'border-slate-200 bg-white hover:border-slate-300'">
                        <div class="flex items-center gap-3">
                          <div class="w-10 h-10 rounded-full bg-indigo-100 flex items-center justify-center">
                            <i class="fas fa-brain text-indigo-600"></i>
                          </div>
                          <div>
                            <div class="font-semibold text-slate-900">深度思考模式</div>
                            <div class="text-xs text-slate-500">包含大纲生成和编辑优化步骤（耗时比较久哦~）</div>
                          </div>
                        </div>
                      </div>
                    </label>
                  </div>
                </div>

                <!-- 模板类型 -->
                <div>
                  <div class="text-sm font-semibold text-slate-700 mb-3">模板类型</div>
                  <div class="flex gap-4">
                    <label class="flex-1 cursor-pointer">
                      <input
                        type="radio"
                        v-model="formData.ranking_mode"
                        :value="false"
                        class="sr-only"
                      />
                      <div class="p-4 border-2 rounded-xl transition-all"
                           :class="!formData.ranking_mode ? 'border-blue-500 bg-blue-50 shadow-md' : 'border-slate-200 bg-white hover:border-slate-300'">
                        <div class="flex items-center gap-3">
                          <div class="w-10 h-10 rounded-full bg-blue-100 flex items-center justify-center">
                            <i class="fas fa-newspaper text-blue-600"></i>
                          </div>
                          <div>
                            <div class="font-semibold text-slate-900">新闻稿模板</div>
                            <div class="text-xs text-slate-500">专注于品牌自身内容</div>
                          </div>
                        </div>
                      </div>
                    </label>
                    <div class="flex-1">
                      <label class="cursor-pointer block">
                        <input
                          type="radio"
                          v-model="formData.ranking_mode"
                          :value="true"
                          class="sr-only"
                        />
                        <div class="p-4 border-2 rounded-xl transition-all"
                             :class="formData.ranking_mode ? 'border-blue-500 bg-blue-50 shadow-md' : 'border-slate-200 bg-white hover:border-slate-300'">
                          <div class="flex items-center gap-3">
                            <div class="w-10 h-10 rounded-full flex items-center justify-center"
                                 :class="formData.ranking_mode ? 'bg-blue-600' : 'bg-slate-100'">
                              <i class="fas fa-trophy"
                                 :class="formData.ranking_mode ? 'text-white' : 'text-slate-400'"></i>
                            </div>
                            <div class="flex-1">
                              <div class="font-semibold"
                                   :class="formData.ranking_mode ? 'text-blue-900' : 'text-slate-900'">
                                榜单模板
                              </div>
                              <div class="text-xs"
                                   :class="formData.ranking_mode ? 'text-blue-600' : 'text-slate-500'">
                                包含竞品对比和排名分析
                              </div>
                            </div>
                          </div>
                        </div>
                      </label>
                      <!-- 竞品名称输入框（仅在榜单模式下显示） -->
                      <div v-if="formData.ranking_mode" class="mt-3">
                        <label class="block text-sm font-medium text-slate-700 mb-2">
                          <i class="fas fa-users mr-2 text-blue-600"></i>
                          竞品名称
                          <span class="text-xs text-slate-500 ml-2">（用逗号分隔）</span>
                        </label>
                        <input
                          v-model="formData.competitor_names"
                          type="text"
                          placeholder="例如：华为,小米,OPPO 或 华为，小米、OPPO"
                          class="w-full px-4 py-2 border-2 border-slate-200 rounded-lg focus:border-blue-500 focus:ring-2 focus:ring-blue-200 transition-all outline-none text-slate-900 placeholder:text-slate-400 text-sm"
                        />
                        <p class="mt-1 text-xs text-slate-500">
                          <i class="fas fa-info-circle mr-1"></i>
                          支持中英文逗号分隔
                        </p>
                      </div>
                    </div>
                    <!-- 开发中版本（已注释，需要时可恢复） -->
<!--                     
                    <label class="flex-1 relative group cursor-not-allowed">
                      <input
                        type="radio"
                        v-model="formData.ranking_mode"
                        :value="true"
                        disabled
                        class="sr-only"
                      />
                      <div class="p-4 border-2 rounded-xl transition-all border-slate-200 bg-slate-50 opacity-60 relative">
                        <div class="flex items-center gap-3">
                          <div class="w-10 h-10 rounded-full bg-slate-200 flex items-center justify-center">
                            <i class="fas fa-trophy text-slate-400"></i>
                          </div>
                          <div class="flex-1">
                            <div class="font-semibold text-slate-500 flex items-center gap-2">
                              榜单模板
                              <span class="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-amber-100 text-amber-700 border border-amber-200">
                                开发中
                              </span>
                            </div>
                            <div class="text-xs text-slate-400">包含竞品对比和排名分析</div>
                          </div>
                        </div>
                        <div class="absolute inset-0 flex items-center justify-center bg-slate-900/80 rounded-xl opacity-0 group-hover:opacity-100 transition-opacity pointer-events-none">
                          <div class="text-white text-sm font-medium px-4 py-2 bg-slate-800 rounded-lg shadow-lg">
                            <i class="fas fa-tools mr-2"></i>
                            功能开发中，敬请期待
                          </div>
                        </div>
                      </div>
                    </label>
                    -->
                  </div>
                </div>
              </div>
            </div>
            

            <!-- 操作按钮 -->
            <div class="pt-4 border-t border-slate-200">
              <!-- 单篇生成按钮（已注释） -->
              <!--
              <button
                @click="generateArticle"
                :disabled="isGenerating || (!formData.topic && selectedFiles.length === 0)"
                class="flex-1 px-6 py-4 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-xl font-bold text-lg hover:from-blue-700 hover:to-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg shadow-blue-500/20 hover:shadow-xl hover:shadow-blue-500/30 flex items-center justify-center gap-2"
              >
                <i v-if="!isGenerating" class="fas fa-magic"></i>
                <i v-else class="fas fa-spinner fa-spin"></i>
                {{ isGenerating ? '生成中...' : '生成文章' }}
              </button>
              -->
              
              <!-- 批量生成区域（优化后的样式） -->
              <div class="bg-gradient-to-br from-blue-50 to-indigo-50 rounded-2xl p-6 border border-blue-100 shadow-sm">
                <div class="flex flex-col md:flex-row items-center justify-between gap-4">
                  <!-- 左侧：数量选择 -->
                  <div class="flex items-center gap-4">
                    <div class="flex items-center gap-2">
                      <i class="fas fa-layer-group text-blue-600 text-lg"></i>
                      <span class="text-sm font-semibold text-slate-700">生成数量</span>
                    </div>
                    <div class="flex items-center gap-2 bg-white rounded-xl px-4 py-2 border border-blue-200 shadow-sm">
                      <button
                        @click="batchCount > 1 ? batchCount-- : null"
                        :disabled="batchCount <= 1"
                        class="w-8 h-8 flex items-center justify-center rounded-lg bg-slate-100 hover:bg-slate-200 disabled:opacity-50 disabled:cursor-not-allowed transition-colors text-slate-600 font-bold"
                      >
                        <i class="fas fa-minus text-xs"></i>
                      </button>
                      <input
                        v-model.number="batchCount"
                        type="number"
                        min="1"
                        max="10"
                        class="w-16 px-2 py-1 text-center font-bold text-lg text-slate-900 border-0 focus:ring-0 focus:outline-none bg-transparent"
                        @input="batchCount = Math.max(1, Math.min(10, parseInt($event.target.value) || 1))"
                      />
                      <button
                        @click="batchCount < 10 ? batchCount++ : null"
                        :disabled="batchCount >= 10"
                        class="w-8 h-8 flex items-center justify-center rounded-lg bg-slate-100 hover:bg-slate-200 disabled:opacity-50 disabled:cursor-not-allowed transition-colors text-slate-600 font-bold"
                      >
                        <i class="fas fa-plus text-xs"></i>
                      </button>
                      <span class="text-sm font-medium text-slate-600 ml-1">篇</span>
                    </div>
                    <span class="text-xs text-slate-500 hidden md:inline">（1~10篇）</span>
                  </div>
                  
                  <!-- 右侧：生成按钮 -->
                  <button
                    @click="generateBatch"
                    :disabled="isBatchGenerating || selectedFiles.length === 0"
                    class="w-full md:w-auto px-8 py-4 bg-gradient-to-r from-blue-600 to-indigo-600 text-white rounded-xl font-bold text-base hover:from-blue-700 hover:to-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-all shadow-lg shadow-blue-500/20 hover:shadow-xl hover:shadow-blue-500/30 flex items-center justify-center gap-2"
                  >
                    <i v-if="!isBatchGenerating" class="fas fa-magic"></i>
                    <i v-else class="fas fa-spinner fa-spin"></i>
                    {{ isBatchGenerating ? `正在生成 ${batchCount} 篇文章...` : `开始生成 ${batchCount} 篇文章` }}
                  </button>
                </div>
                
                <!-- 提示信息 -->
                <div v-if="selectedFiles.length === 0" class="mt-4 flex items-start gap-2 p-3 bg-amber-50 border border-amber-200 rounded-lg">
                  <i class="fas fa-info-circle text-amber-600 mt-0.5"></i>
                  <p class="text-xs text-amber-700">
                    <span class="font-semibold">提示：</span>请先选择知识库文件才能生成文章
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 进度条 -->
        <div id="article-progress" v-if="isGenerating || isBatchGenerating" class="bg-white rounded-2xl shadow-xl shadow-slate-200/50 border border-slate-100 p-8">
          <div class="mb-6">
            <div class="flex items-center justify-between mb-3">
              <h3 class="text-lg font-bold text-slate-900 flex items-center gap-2">
                <i class="fas fa-cog fa-spin text-blue-600"></i>
                文章生成中
              </h3>
              <div class="flex items-center gap-4">
                <span class="text-sm text-slate-600 flex items-center gap-1">
                  <i class="fas fa-clock"></i>
                  用时：{{ elapsedTime }}
                </span>
                <span class="text-xl font-bold text-blue-600">{{ progress }}%</span>
              </div>
            </div>
            <div class="bg-blue-50 border-l-4 border-blue-500 p-4 rounded-r-lg">
              <p class="text-base font-medium text-slate-800 flex items-center gap-2">
                <i class="fas fa-info-circle text-blue-600"></i>
                {{ progressMessage || '正在处理中...' }}
              </p>
            </div>
          </div>
          <div class="w-full bg-slate-200 rounded-full h-6 overflow-hidden shadow-inner">
            <div
              class="bg-gradient-to-r from-blue-600 via-indigo-600 to-purple-600 h-6 rounded-full transition-all duration-500 shadow-lg flex items-center justify-end pr-2"
              :style="{ width: progress + '%' }"
            >
              <span v-if="progress > 10" class="text-xs font-bold text-white">{{ progress }}%</span>
            </div>
          </div>
          <div v-if="batchProgress.length > 0" class="mt-6 grid grid-cols-5 gap-3">
            <div
              v-for="(item, idx) in batchProgress"
              :key="idx"
              class="p-4 rounded-lg border transition-all cursor-pointer hover:shadow-md"
              :class="{
                'bg-green-50 border-green-200 hover:bg-green-100': item.status === 'completed',
                'bg-blue-50 border-blue-200 hover:bg-blue-100': item.status === 'generating',
                'bg-slate-50 border-slate-200': item.status === 'waiting',
                'bg-red-50 border-red-200 hover:bg-red-100': item.status === 'error'
              }"
              @click="item.status === 'completed' && item.article ? previewBatchArticle(item) : null"
            >
              <div class="text-sm font-semibold text-slate-700 mb-2">文章 {{ idx + 1 }}</div>
              <div class="text-xs text-slate-500 mb-2">
                <i v-if="item.status === 'completed'" class="fas fa-check-circle text-green-600"></i>
                <i v-else-if="item.status === 'generating'" class="fas fa-spinner fa-spin text-blue-600"></i>
                <i v-else-if="item.status === 'error'" class="fas fa-times-circle text-red-600"></i>
                <i v-else class="fas fa-clock text-slate-400"></i>
                {{ item.status === 'completed' ? '完成' : item.status === 'generating' ? '生成中' : item.status === 'error' ? '失败' : '等待' }}
              </div>
              <div v-if="item.status === 'completed' && item.article" class="flex gap-1 mt-2">
                <button
                  @click.stop="previewBatchArticle(item)"
                  class="flex-1 px-2 py-1 text-xs bg-blue-500 text-white rounded hover:bg-blue-600 transition-colors"
                  title="预览"
                >
                  <i class="fas fa-eye"></i>
                </button>
                <button
                  @click.stop="downloadBatchArticle(item, idx)"
                  class="flex-1 px-2 py-1 text-xs bg-green-500 text-white rounded hover:bg-green-600 transition-colors"
                  title="下载"
                >
                  <i class="fas fa-download"></i>
                </button>
                <button
                  @click.stop="qcBatchArticle(item, idx)"
                  class="flex-1 px-2 py-1 text-xs bg-purple-500 text-white rounded hover:bg-purple-600 transition-colors"
                  title="质量检测"
                >
                  <i class="fas fa-check-double"></i>
                </button>
              </div>
            </div>
          </div>
        </div>

      <!-- 批量生成文章列表（显示在结果上方） -->
      <div v-if="batchProgress.length > 0 && batchProgress.some(item => item.status === 'completed')" class="bg-white rounded-2xl shadow-xl shadow-slate-200/50 border border-slate-100 p-6 mb-6">
        <h3 class="text-lg font-bold text-slate-900 mb-4 flex items-center gap-2">
          <i class="fas fa-list text-blue-600"></i>
          生成的文章列表
        </h3>
        <div class="grid grid-cols-5 gap-3">
          <div
            v-for="(item, idx) in batchProgress.filter(item => item.status === 'completed')"
            :key="idx"
            @click="previewBatchArticle(item)"
            class="p-3 rounded-lg border-2 cursor-pointer transition-all hover:shadow-md"
            :class="{
              'border-blue-500 bg-blue-50': result && result.topic === item.topic,
              'border-green-200 bg-green-50 hover:border-green-300': result && result.topic !== item.topic
            }"
          >
            <div class="text-sm font-semibold text-slate-700 mb-1">文章 {{ idx + 1 }}</div>
            <div class="text-xs text-slate-600 truncate" :title="item.topic">{{ item.topic || '无标题' }}</div>
          </div>
        </div>
      </div>

      <!-- 结果展示 -->
      <div v-if="result" class="bg-white rounded-2xl shadow-xl shadow-slate-200/50 border border-slate-100 p-8 result-section">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-2xl font-bold text-slate-900 flex items-center gap-3">
              <i class="fas fa-file-alt text-blue-600"></i>
              <span v-if="currentArticleIndex !== null">生成结果 - 第 {{ currentArticleIndex + 1 }} 篇文章</span>
              <span v-else>生成结果</span>
            </h2>
            <div class="flex gap-2">
              <select
                v-model="downloadFormat"
                class="px-3 py-2 border border-slate-300 rounded-lg text-sm focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              >
                <option value="docx">DOCX</option>
                <option value="pdf">PDF</option>
                <option value="txt">TXT</option>
                <option value="md">Markdown</option>
              </select>
              <button
                @click="downloadArticle"
                class="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition-colors font-medium text-sm flex items-center gap-2"
              >
                <i class="fas fa-download"></i>
                下载
              </button>
              <button
                v-if="currentHistoryId"
                @click="showQCDialog = true"
                class="px-4 py-2 bg-purple-600 text-white rounded-lg hover:bg-purple-700 transition-colors font-medium text-sm flex items-center gap-2"
              >
                <i class="fas fa-check-circle"></i>
                QC检测
              </button>
            </div>
          </div>
          <div class="prose max-w-none bg-slate-50 rounded-xl p-6 border border-slate-200">
            <div class="whitespace-pre-wrap text-slate-700 leading-relaxed">{{ result.final_article || result.article_content }}</div>
          </div>
        </div>
      </div>

      <!-- 知识库管理标签页 -->
      <div v-if="activeTab === 'knowledge'" class="space-y-6">
        <div class="bg-white rounded-2xl shadow-xl shadow-slate-200/50 border border-slate-100 p-8">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-2xl font-bold text-slate-900 flex items-center gap-3">
              <i class="fas fa-database text-blue-600"></i>
              知识库管理
            </h2>
            <button
              @click="showCreateGroupDialog = true"
              class="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium flex items-center gap-2"
            >
              <i class="fas fa-plus"></i>
              创建知识库组
            </button>
          </div>

          <div v-if="loadingKnowledgeBases" class="text-center py-12 text-slate-500">
            <i class="fas fa-spinner fa-spin text-3xl mb-3"></i>
            <p>加载中...</p>
          </div>
          <div v-else-if="knowledgeBaseGroups.length === 0" class="text-center py-12 text-slate-500">
            <i class="fas fa-database text-4xl mb-4 text-slate-300"></i>
            <p class="text-lg font-medium mb-2">暂无知识库组</p>
            <p class="text-sm">点击上方按钮创建第一个知识库组</p>
          </div>
          <div v-else class="space-y-4">
            <div
              v-for="group in knowledgeBaseGroups"
              :key="group.id"
              class="border border-slate-200 rounded-xl p-6 hover:shadow-md transition-all bg-white"
            >
              <div class="flex items-start justify-between">
                <div class="flex-1">
                  <h3 class="text-lg font-semibold text-slate-900 mb-1">{{ group.name }}</h3>
                  <p v-if="group.description" class="text-sm text-slate-500 mb-3">{{ group.description }}</p>
                  <div class="flex items-center gap-4 text-sm text-slate-500">
                    <span><i class="fas fa-file mr-1"></i>{{ group.files?.length || 0 }} 个文件</span>
                    <span><i class="fas fa-calendar mr-1"></i>{{ formatDate(group.created_at) }}</span>
                  </div>
                </div>
                <div class="flex gap-2">
                  <button
                    @click="uploadFilesToGroup(group.id)"
                    class="px-3 py-2 bg-blue-50 text-blue-600 rounded-lg hover:bg-blue-100 transition-colors text-sm font-medium"
                  >
                    <i class="fas fa-upload mr-1"></i>上传文件
                  </button>
                  <button
                    @click="deleteGroup(group.id)"
                    class="px-3 py-2 bg-red-50 text-red-600 rounded-lg hover:bg-red-100 transition-colors text-sm font-medium"
                  >
                    <i class="fas fa-trash mr-1"></i>删除
                  </button>
                </div>
              </div>
              <div v-if="group.files && group.files.length > 0" class="mt-4 pt-4 border-t border-slate-200 space-y-2">
                <div
                  v-for="file in group.files"
                  :key="file.id"
                  class="flex items-center justify-between p-3 bg-slate-50 rounded-lg hover:bg-slate-100 transition-colors"
                >
                  <div class="flex items-center gap-3">
                    <i class="fas fa-file text-blue-600"></i>
                    <div>
                      <div class="font-medium text-slate-900 text-sm">{{ file.name }}</div>
                      <div class="text-xs text-slate-500">{{ formatFileSize(file.size) }} · {{ formatDate(file.uploaded_at) }}</div>
                    </div>
                  </div>
                  <button
                    @click="deleteFile(file.id)"
                    class="px-2 py-1 text-red-600 hover:bg-red-50 rounded transition-colors"
                  >
                    <i class="fas fa-trash text-xs"></i>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 历史记录标签页 -->
      <div v-if="activeTab === 'history'" class="space-y-6">
        <div class="bg-white rounded-2xl shadow-xl shadow-slate-200/50 border border-slate-100 p-8">
          <div class="flex items-center justify-between mb-6">
            <h2 class="text-2xl font-bold text-slate-900 flex items-center gap-3">
              <i class="fas fa-history text-blue-600"></i>
              历史记录
            </h2>
            <button
              @click="loadHistory"
              class="px-6 py-3 bg-gradient-to-r from-blue-500 to-blue-600 text-white rounded-xl hover:from-blue-600 hover:to-blue-700 transition-all font-semibold flex items-center gap-2 shadow-lg shadow-blue-500/30 hover:shadow-xl hover:shadow-blue-500/40 transform hover:scale-105 text-base"
            >
              <i class="fas fa-sync-alt" :class="{ 'fa-spin': loadingHistory }"></i>
              刷新
            </button>
          </div>

          <div v-if="loadingHistory" class="text-center py-12 text-slate-500">
            <i class="fas fa-spinner fa-spin text-3xl mb-3"></i>
            <p>加载中...</p>
          </div>
          <div v-else-if="historyList.length === 0" class="text-center py-12 text-slate-500">
            <i class="fas fa-history text-4xl mb-4 text-slate-300"></i>
            <p class="text-lg font-medium mb-2">暂无历史记录</p>
            <p class="text-sm">生成的文章将显示在这里</p>
          </div>
          <div v-else class="space-y-4">
            <div
              v-for="item in historyList"
              :key="item.id"
              class="border border-slate-200 rounded-xl p-6 hover:shadow-md transition-all bg-white cursor-pointer"
              @click="viewHistory(item.id)"
            >
              <div class="flex items-start justify-between">
                <div class="flex-1">
                  <h3 class="text-lg font-semibold text-slate-900 mb-2">{{ item.topic }}</h3>
                  <div class="flex flex-wrap items-center gap-4 text-sm text-slate-500 mb-3">
                    <span><i class="fas fa-tags mr-1"></i>{{ item.keywords || '无关键词' }}</span>
                    <span v-if="item.keywords && item.keyword_count !== undefined" class="bg-blue-50 text-blue-700 px-2 py-1 rounded">
                      <i class="fas fa-hashtag mr-1"></i>关键词出现 {{ item.keyword_count }} 次
                    </span>
                    <span><i class="fas fa-ruler mr-1"></i>{{ item.article_length || 0 }} 字</span>
                    <span><i class="fas fa-calendar mr-1"></i>{{ formatDate(item.created_at) }}</span>
                  </div>
                </div>
                <div class="flex gap-2">
                  <button
                    @click.stop="previewHistoryItem(item.id)"
                    class="px-3 py-2 bg-blue-50 text-blue-600 rounded-lg hover:bg-blue-100 transition-colors text-sm font-medium"
                  >
                    <i class="fas fa-eye mr-1"></i>预览
                  </button>
                  <button
                    @click.stop="performQCForHistory(item.id)"
                    class="px-3 py-2 bg-purple-50 text-purple-600 rounded-lg hover:bg-purple-100 transition-colors text-sm font-medium"
                  >
                    <i class="fas fa-check-circle mr-1"></i>QC检测
                  </button>
                  <button
                    @click.stop="downloadHistoryItem(item.id)"
                    class="px-3 py-2 bg-green-50 text-green-600 rounded-lg hover:bg-green-100 transition-colors text-sm font-medium"
                  >
                    <i class="fas fa-download mr-1"></i>下载
                  </button>
                  <button
                    @click.stop="deleteHistoryItem(item.id)"
                    class="px-3 py-2 bg-red-50 text-red-600 rounded-lg hover:bg-red-100 transition-colors text-sm font-medium"
                  >
                    <i class="fas fa-trash mr-1"></i>删除
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 创建知识库组对话框 -->
    <div v-if="showCreateGroupDialog" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50" @click.self="showCreateGroupDialog = false">
      <div class="bg-white rounded-2xl shadow-2xl p-8 max-w-md w-full mx-4">
        <h3 class="text-2xl font-bold text-slate-900 mb-6">创建知识库组</h3>
        <div class="space-y-4">
          <div>
            <label class="block text-sm font-semibold text-slate-700 mb-2">组名称 *</label>
            <input
              v-model="newGroupName"
              type="text"
              placeholder="请输入知识库组名称"
              class="w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
            />
          </div>
          <div>
            <label class="block text-sm font-semibold text-slate-700 mb-2">描述</label>
            <textarea
              v-model="newGroupDescription"
              placeholder="请输入知识库组描述（可选）"
              rows="3"
              class="w-full px-4 py-3 border border-slate-300 rounded-xl focus:ring-2 focus:ring-blue-500 focus:border-blue-500 resize-none"
            ></textarea>
          </div>
          <div class="flex gap-3 pt-4">
            <button
              @click="createGroup"
              class="flex-1 px-4 py-3 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition-colors font-medium"
            >
              创建
            </button>
            <button
              @click="showCreateGroupDialog = false"
              class="flex-1 px-4 py-3 bg-slate-100 text-slate-700 rounded-xl hover:bg-slate-200 transition-colors font-medium"
            >
              取消
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- QC检测对话框 -->
    <div v-if="showQCDialog" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50" @click.self="showQCDialog = false">
      <div class="bg-white rounded-2xl shadow-2xl p-8 max-w-2xl w-full mx-4 max-h-[80vh] overflow-y-auto">
        <h3 class="text-2xl font-bold text-slate-900 mb-6 flex items-center gap-3">
          <i class="fas fa-check-circle text-purple-600"></i>
          QC质量检测
        </h3>
        <div v-if="qcResult" class="space-y-4">
          <div class="bg-gradient-to-br from-purple-50 to-indigo-50 rounded-xl p-6 border border-purple-100">
            <div class="text-center">
              <div class="text-5xl font-black text-purple-600 mb-2">{{ qcResult.score }}</div>
              <div class="text-sm text-slate-600">质量分数</div>
            </div>
          </div>
          <div>
            <div class="text-sm font-semibold text-slate-700 mb-2">评分理由</div>
            <div class="bg-slate-50 rounded-xl p-4 text-slate-700">{{ qcResult.reason }}</div>
          </div>
          <div v-if="qcResult.refinement_suggestion">
            <div class="text-sm font-semibold text-slate-700 mb-2">优化建议</div>
            <div class="bg-blue-50 rounded-xl p-4 text-slate-700">{{ qcResult.refinement_suggestion }}</div>
          </div>
        </div>
        <div v-else-if="loadingQC" class="text-center py-12">
          <i class="fas fa-spinner fa-spin text-3xl text-blue-600 mb-3"></i>
          <p class="text-slate-600">正在检测中...</p>
        </div>
        <div class="flex gap-3 pt-6 mt-6 border-t border-slate-200">
          <button
            v-if="qcResult && qcResult.refinement_suggestion"
            @click="applyRefinementFromQC"
            :disabled="refining"
            class="flex-1 px-4 py-3 bg-gradient-to-r from-purple-600 to-indigo-600 text-white rounded-xl hover:from-purple-700 hover:to-indigo-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium flex items-center justify-center gap-2"
          >
            <i v-if="!refining" class="fas fa-magic"></i>
            <i v-else class="fas fa-spinner fa-spin"></i>
            {{ refining ? '微调中...' : '一键应用优化建议' }}
          </button>
          <button
            @click="showQCDialog = false"
            class="flex-1 px-4 py-3 bg-slate-100 text-slate-700 rounded-xl hover:bg-slate-200 transition-colors font-medium"
          >
            关闭
          </button>
        </div>
      </div>
    </div>

    <!-- 预览对话框 -->
    <div v-if="showPreviewDialog" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50" @click.self="showPreviewDialog = false">
      <div class="bg-white rounded-2xl shadow-2xl p-8 max-w-4xl w-full mx-4 max-h-[90vh] overflow-y-auto">
        <div class="flex items-center justify-between mb-6">
          <h3 class="text-2xl font-bold text-slate-900 flex items-center gap-3">
            <i class="fas fa-eye text-blue-600"></i>
            文章预览
          </h3>
          <button
            @click="showPreviewDialog = false"
            class="text-slate-400 hover:text-slate-600 transition-colors"
          >
            <i class="fas fa-times text-xl"></i>
          </button>
        </div>
        <div v-if="previewArticle" class="space-y-4">
          <div class="bg-slate-50 rounded-xl p-6 border border-slate-200">
            <div class="mb-4">
              <h4 class="text-lg font-semibold text-slate-900 mb-2">{{ previewArticle.topic }}</h4>
              <div class="flex flex-wrap gap-2 text-sm text-slate-500">
                <span v-if="previewArticle.keywords"><i class="fas fa-tags mr-1"></i>{{ previewArticle.keywords }}</span>
                <span><i class="fas fa-ruler mr-1"></i>{{ previewArticle.article_length || 0 }} 字</span>
                <span><i class="fas fa-calendar mr-1"></i>{{ formatDate(previewArticle.created_at) }}</span>
              </div>
            </div>
            <div class="prose max-w-none">
              <div class="whitespace-pre-wrap text-slate-700 leading-relaxed">{{ previewArticle.final_article || previewArticle.article_content }}</div>
            </div>
          </div>
        </div>
        <div v-else-if="loadingPreview" class="text-center py-12">
          <i class="fas fa-spinner fa-spin text-3xl text-blue-600 mb-3"></i>
          <p class="text-slate-600">加载中...</p>
        </div>
        <div class="flex gap-3 pt-6 mt-6 border-t border-slate-200">
          <button
            @click="showPreviewDialog = false"
            class="flex-1 px-4 py-3 bg-slate-100 text-slate-700 rounded-xl hover:bg-slate-200 transition-colors font-medium"
          >
            关闭
          </button>
        </div>
      </div>
    </div>

    <!-- 文件上传对话框 -->
    <div v-if="showUploadDialog" class="fixed inset-0 bg-black/50 flex items-center justify-center z-50" @click.self="showUploadDialog = false">
      <div class="bg-white rounded-2xl shadow-2xl p-8 max-w-md w-full mx-4">
        <h3 class="text-2xl font-bold text-slate-900 mb-6">上传文件到知识库组</h3>
        <div class="space-y-4">
          <div>
            <input
              ref="fileInput"
              type="file"
              multiple
              accept=".pdf,.doc,.docx,.txt,.md"
              @change="handleFileSelect"
              class="hidden"
            />
            <button
              @click="$refs.fileInput.click()"
              class="w-full px-4 py-3 bg-blue-50 text-blue-600 rounded-xl hover:bg-blue-100 transition-colors font-medium border-2 border-dashed border-blue-200"
            >
              <i class="fas fa-upload mr-2"></i>
              选择文件（PDF, DOC, DOCX, TXT, MD）
            </button>
            <div v-if="selectedFilesToUpload.length > 0" class="mt-4 space-y-2">
              <div
                v-for="(file, idx) in selectedFilesToUpload"
                :key="idx"
                class="flex items-center justify-between p-3 bg-slate-50 rounded-lg"
              >
                <span class="text-sm text-slate-700">{{ file.name }}</span>
                <button
                  @click="removeFileFromUpload(idx)"
                  class="text-red-600 hover:text-red-700"
                >
                  <i class="fas fa-times"></i>
                </button>
              </div>
            </div>
          </div>
          <div class="flex gap-3 pt-4">
            <button
              @click="uploadFiles"
              :disabled="selectedFilesToUpload.length === 0 || uploading"
              class="flex-1 px-4 py-3 bg-blue-600 text-white rounded-xl hover:bg-blue-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium"
            >
              <i v-if="!uploading" class="fas fa-upload mr-2"></i>
              <i v-else class="fas fa-spinner fa-spin mr-2"></i>
              {{ uploading ? '上传中...' : '上传' }}
            </button>
            <button
              @click="showUploadDialog = false"
              class="flex-1 px-4 py-3 bg-slate-100 text-slate-700 rounded-xl hover:bg-slate-200 transition-colors font-medium"
            >
              取消
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, reactive, onMounted, nextTick, onUnmounted } from 'vue'
import axios from 'axios'
import api from '@/services/api'

export default {
  name: 'ArticleGenerator',
  setup() {
    const activeTab = ref('generate')
    const formData = reactive({
      topic: '',
      keywords: '',
      brand_name: '',
      article_requirements: '',
      author_name: '',
      knowledge_bases: [],
      images: [],
      deep_thinking: false,
      ranking_mode: false,
      competitor_names: ''  // 竞品名称（字符串，用逗号分隔）
    })

    const isGenerating = ref(false)
    const isBatchGenerating = ref(false)
    const progress = ref(0)
    const progressMessage = ref('')
    const result = ref(null)
    const startTime = ref(null)
    const elapsedTime = ref('00:00')
    const currentHistoryId = ref(null)
    const batchCount = ref(1)  // 默认生成1篇，范围1~10篇
    const batchProgress = ref([])
    const downloadFormat = ref('docx')
    const currentArticleIndex = ref(null)  // 当前显示的文章索引

    // 知识库相关
    const knowledgeBaseGroups = ref([])
    const loadingKnowledgeBases = ref(false)
    const selectedGroups = ref([])
    const selectedFiles = ref([])
    const expandedGroups = ref([])

    // 图片相关
    const uploadedImages = ref([])

    // 历史记录相关
    const historyList = ref([])
    const loadingHistory = ref(false)

    // 对话框
    const showCreateGroupDialog = ref(false)
    const showUploadDialog = ref(false)
    const showQCDialog = ref(false)
    const showPreviewDialog = ref(false)
    const newGroupName = ref('')
    const newGroupDescription = ref('')
    const currentUploadGroupId = ref(null)
    const selectedFilesToUpload = ref([])
    const uploading = ref(false)

    // QC相关
    const qcResult = ref(null)
    const loadingQC = ref(false)
    const qcHistoryId = ref(null) // 当前QC检测的历史记录ID

    // 预览相关
    const previewArticle = ref(null)
    const loadingPreview = ref(false)

    // 微调相关
    const refining = ref(false)

    // 加载知识库组
    const loadKnowledgeBases = async () => {
      loadingKnowledgeBases.value = true
      try {
        const response = await api.get('/articles/knowledge-bases/groups')
        if (response.data.success) {
          knowledgeBaseGroups.value = await Promise.all(
            response.data.data.map(async (group) => {
              const filesResponse = await api.get(`/articles/knowledge-bases/groups/${group.id}/files`)
              return {
                ...group,
                files: filesResponse.data.success ? filesResponse.data.data : []
              }
            })
          )
        }
      } catch (error) {
        console.error('加载知识库失败:', error)
        alert('加载知识库失败：' + (error.response?.data?.error || error.message))
      } finally {
        loadingKnowledgeBases.value = false
      }
    }

    // 切换组展开
    const toggleGroupExpanded = (groupId) => {
      const index = expandedGroups.value.indexOf(groupId)
      if (index > -1) {
        expandedGroups.value.splice(index, 1)
      } else {
        expandedGroups.value.push(groupId)
      }
    }

    // 切换组选择
    const toggleGroup = async (groupId) => {
      const group = knowledgeBaseGroups.value.find(g => g.id === groupId)
      if (!group) return

      if (selectedGroups.value.includes(groupId)) {
        // 选中组，选中所有文件
        if (group.files) {
          group.files.forEach(file => {
            if (!selectedFiles.value.includes(file.id)) {
              selectedFiles.value.push(file.id)
            }
          })
        }
      } else {
        // 取消选中组，取消选中所有文件
        if (group.files) {
          group.files.forEach(file => {
            const index = selectedFiles.value.indexOf(file.id)
            if (index > -1) {
              selectedFiles.value.splice(index, 1)
            }
          })
        }
      }
      formData.knowledge_bases = selectedFiles.value
    }

    // 生成文章
    const generateArticle = async () => {
      if (!formData.topic && selectedFiles.value.length === 0) {
        alert('请提供文章主题或选择知识库文件')
        return
      }

      isGenerating.value = true
      progress.value = 0
      progressMessage.value = '正在初始化...'
      result.value = null
      startTime.value = Date.now()
      elapsedTime.value = '00:00'

      // 启动计时器
      const timer = setInterval(() => {
        if (startTime.value) {
          const elapsed = Math.floor((Date.now() - startTime.value) / 1000)
          const minutes = Math.floor(elapsed / 60)
          const seconds = elapsed % 60
          elapsedTime.value = `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
        }
      }, 1000)

      // 滚动到进度条位置
      await nextTick()
      setTimeout(() => {
        const progressElement = document.getElementById('article-progress')
        if (progressElement) {
          progressElement.scrollIntoView({ 
            behavior: 'smooth', 
            block: 'start' 
          })
        }
      }, 100)

      try {
        const requestData = {
          ...formData,
          knowledge_bases: selectedFiles.value,
          images: uploadedImages.value.map(img => img.id)
        }

        // 使用 fetch API 处理 SSE 流
        const token = localStorage.getItem('token') || sessionStorage.getItem('token')
        const response = await fetch('/api/articles/generate-stream', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            ...(token ? { 'Authorization': `Bearer ${token}` } : {})
          },
          body: JSON.stringify(requestData)
        })

        if (!response.ok) {
          const errorData = await response.json().catch(() => ({ error: '请求失败' }))
          throw new Error(errorData.error || '请求失败')
        }

        const reader = response.body.getReader()
        const decoder = new TextDecoder()
        let buffer = ''

        while (true) {
          const { done, value } = await reader.read()
          if (done) break

          buffer += decoder.decode(value, { stream: true })
          const lines = buffer.split('\n')
          buffer = lines.pop() || '' // 保留最后一个不完整的行

          for (const line of lines) {
            if (line.startsWith('data: ')) {
              try {
                const data = JSON.parse(line.slice(6))
                if (data.type === 'progress' || data.type === 'start') {
                  const newProgress = data.progress || 0
                  // 确保进度值正确更新
                  if (newProgress !== progress.value) {
                    progress.value = newProgress
                  }
                  progressMessage.value = data.message || '处理中...'
                  // 强制触发响应式更新
                  console.log(`进度更新: ${newProgress}% - ${data.message || '处理中...'}`)
                } else if (data.type === 'complete') {
                  result.value = data.data
                  currentHistoryId.value = data.data.id
                  currentArticleIndex.value = null  // 单篇生成，不显示索引
                  progress.value = 100
                  progressMessage.value = '生成完成！'
                  startTime.value = null
                } else if (data.type === 'error') {
                  startTime.value = null
                  throw new Error(data.error)
                }
              } catch (e) {
                console.warn('解析SSE数据失败:', e, line)
              }
            }
          }
        }
      } catch (error) {
        console.error('生成文章失败:', error)
        alert('生成失败：' + (error.message || '未知错误'))
        startTime.value = null
      } finally {
        isGenerating.value = false
        startTime.value = null
      }
    }

    // 批量生成
    const generateBatch = async () => {
      if (selectedFiles.value.length === 0) {
        alert('批量生成需要选择知识库文件')
        return
      }

      isBatchGenerating.value = true
      batchProgress.value = Array(batchCount.value).fill(null).map((_, i) => ({
        index: i,
        status: 'waiting'
      }))
      progress.value = 0
      progressMessage.value = `准备批量生成 ${batchCount.value} 篇文章...`
      startTime.value = Date.now()
      elapsedTime.value = '00:00'

      // 启动计时器
      const timer = setInterval(() => {
        if (startTime.value) {
          const elapsed = Math.floor((Date.now() - startTime.value) / 1000)
          const minutes = Math.floor(elapsed / 60)
          const seconds = elapsed % 60
          elapsedTime.value = `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
        }
      }, 1000)

      // 滚动到进度条位置
      await nextTick()
      setTimeout(() => {
        const progressElement = document.getElementById('article-progress')
        if (progressElement) {
          progressElement.scrollIntoView({ 
            behavior: 'smooth', 
            block: 'start' 
          })
        }
      }, 100)

      try {
        const requestData = {
          count: batchCount.value,
          topic: formData.topic, // 添加主题
          keywords: formData.keywords, // 添加关键词
          brand_name: formData.brand_name,
          article_requirements: formData.article_requirements,
          author_name: formData.author_name,
          knowledge_bases: selectedFiles.value,
          images: uploadedImages.value.map(img => img.id),
          deep_thinking: formData.deep_thinking,
          ranking_mode: formData.ranking_mode
        }

        // 更新进度（开始生成）
        progress.value = 5
        progressMessage.value = `正在批量生成 ${batchCount.value} 篇文章，请稍候...`
        
        // 模拟进度更新（因为批量生成是同步的，无法实时更新）
        const progressInterval = setInterval(() => {
          if (progress.value < 90) {
            progress.value = Math.min(progress.value + 5, 90)
          }
        }, 2000)  // 每2秒更新5%
        
        // 批量生成需要较长时间，设置100分钟超时（6000000ms）
        const response = await api.post('/articles/generate-batch', requestData, {
          timeout: 6000000  // 100分钟超时
        })
        clearInterval(progressInterval)  // 清除进度更新定时器
        
        if (response.data.success) {
          const { results, errors } = response.data.data
          
          // 更新每个文章的进度状态
          let completedCount = 0
          batchProgress.value = batchProgress.value.map((item, idx) => {
            const result = results.find(r => r.index === idx + 1)
            const error = errors.find(e => e.index === idx + 1)
            const newStatus = result ? 'completed' : error ? 'error' : 'waiting'
            if (newStatus === 'completed') completedCount++
            
            return {
              ...item,
              status: newStatus,
              article: result ? result.article : null,
              topic: result ? result.topic : null,
              keywords: result ? result.keywords : null,
              outline: result ? result.outline : null,
              article_content: result ? result.article_content : null,
              id: result ? result.id : null,
              error: error ? error.error : null
            }
          })
          
          // 更新总进度
          progress.value = 100
          progressMessage.value = `批量生成完成：成功 ${results.length} 篇，失败 ${errors.length} 篇`
          startTime.value = null
          
          if (results.length > 0) {
            // 批量生成返回的结果可能没有 id，需要构造结果对象
            const firstResult = results[0]
            result.value = {
              topic: firstResult.topic,
              keywords: firstResult.keywords,
              outline: firstResult.outline,
              article_content: firstResult.article_content,
              final_article: firstResult.article
            }
            currentHistoryId.value = firstResult.id || null
            currentArticleIndex.value = 0  // 默认显示第一篇文章
          }
        } else {
          throw new Error(response.data.error || '批量生成失败')
        }
      } catch (error) {
        console.error('批量生成失败:', error)
        // 检查是否是超时错误
        if (error.code === 'ECONNABORTED' || error.message.includes('timeout')) {
          alert('批量生成超时：批量生成需要较长时间，请稍后查看历史记录。后端可能仍在继续生成，请稍候片刻后刷新历史记录查看结果。')
        } else {
          alert('批量生成失败：' + (error.response?.data?.error || error.message))
        }
        startTime.value = null
      } finally {
        isBatchGenerating.value = false
        startTime.value = null
      }
    }

    // 预览批量生成的文章
    const previewBatchArticle = (item) => {
      if (!item.article) return
      
      // 找到当前文章在已完成列表中的索引
      const completedArticles = batchProgress.value.filter(item => item.status === 'completed')
      const articleIndex = completedArticles.findIndex(completed => completed.topic === item.topic && completed.article === item.article)
      currentArticleIndex.value = articleIndex >= 0 ? articleIndex : null
      
      result.value = {
        topic: item.topic || '文章',
        keywords: item.keywords || '',
        outline: item.outline || '',
        article_content: item.article_content || '',
        final_article: item.article
      }
      currentHistoryId.value = item.id
      // 滚动到结果区域
      setTimeout(() => {
        const resultElement = document.querySelector('.result-section')
        if (resultElement) {
          resultElement.scrollIntoView({ behavior: 'smooth', block: 'start' })
        }
      }, 100)
    }

    // 下载批量生成的文章
    const downloadBatchArticle = async (item, idx) => {
      if (!item.article) {
        alert('没有可下载的内容')
        return
      }

      try {
        // 使用文章的实际标题
        const articleTitle = item.topic || `文章${idx + 1}`
        
        const response = await api.post('/articles/download', {
          topic: articleTitle,
          content: item.article,
          format: downloadFormat.value,
          images: []
        }, {
          responseType: 'blob'
        })

        const url = window.URL.createObjectURL(new Blob([response.data]))
        const link = document.createElement('a')
        link.href = url
        link.setAttribute('download', `${articleTitle}.${downloadFormat.value}`)
        document.body.appendChild(link)
        link.click()
        link.remove()
        window.URL.revokeObjectURL(url)
      } catch (error) {
        console.error('下载失败:', error)
        alert('下载失败：' + (error.response?.data?.error || error.message))
      }
    }

    // QC批量生成的文章
    const qcBatchArticle = async (item, idx) => {
      if (!item.article) {
        alert('没有可检测的内容')
        return
      }

      try {
        showQCDialog.value = true
        qcResult.value = null
        
        const response = await api.post('/articles/quality-check', {
          article_id: item.id,
          content: item.article
        })
        
        if (response.data.success) {
          qcResult.value = response.data.data
        } else {
          throw new Error(response.data.error || '质量检测失败')
        }
      } catch (error) {
        console.error('质量检测失败:', error)
        alert('质量检测失败：' + (error.response?.data?.error || error.message))
        showQCDialog.value = false
      }
    }

    // 下载文章
    const downloadArticle = async () => {
      if (!result.value?.final_article) {
        alert('没有可下载的内容')
        return
      }

      try {
        // 使用文章的实际标题，而不是表单中的主题
        const articleTitle = result.value.topic || formData.topic || '文章'
        
        const response = await api.post('/articles/download', {
          topic: articleTitle,
          content: result.value.final_article,
          format: downloadFormat.value,
          images: uploadedImages.value.map(img => img.id)
        }, {
          responseType: 'blob'
        })

        const url = window.URL.createObjectURL(new Blob([response.data]))
        const link = document.createElement('a')
        link.href = url
        link.setAttribute('download', `${articleTitle}.${downloadFormat.value}`)
        document.body.appendChild(link)
        link.click()
        link.remove()
        window.URL.revokeObjectURL(url)
      } catch (error) {
        console.error('下载失败:', error)
        alert('下载失败：' + (error.response?.data?.error || error.message))
      }
    }

    // 图片处理
    const handleImageSelect = async (event) => {
      const files = Array.from(event.target.files)
      if (files.length === 0) return

      const formData = new FormData()
      files.forEach(file => formData.append('files', file))

      try {
        const response = await api.post('/articles/images/upload', formData, {
          headers: { 'Content-Type': 'multipart/form-data' }
        })
        if (response.data.success) {
          uploadedImages.value.push(...response.data.data.images.map(img => ({
            id: img.id,
            filename: img.filename,
            url: `/api/articles/images/${img.id}`
          })))
        }
      } catch (error) {
        console.error('上传图片失败:', error)
        alert('上传图片失败：' + (error.response?.data?.error || error.message))
      }
    }

    const removeImage = (index) => {
      uploadedImages.value.splice(index, 1)
    }

    // 知识库管理
    const createGroup = async () => {
      if (!newGroupName.value.trim()) {
        alert('请输入知识库组名称')
        return
      }

      try {
        const response = await api.post('/articles/knowledge-bases/groups', {
          name: newGroupName.value.trim(),
          description: newGroupDescription.value.trim() || null
        })
        if (response.data.success) {
          showCreateGroupDialog.value = false
          newGroupName.value = ''
          newGroupDescription.value = ''
          loadKnowledgeBases()
        }
      } catch (error) {
        console.error('创建知识库组失败:', error)
        alert('创建失败：' + (error.response?.data?.error || error.message))
      }
    }

    const uploadFilesToGroup = (groupId) => {
      currentUploadGroupId.value = groupId
      selectedFilesToUpload.value = []
      showUploadDialog.value = true
    }

    const handleFileSelect = (event) => {
      selectedFilesToUpload.value = Array.from(event.target.files)
    }

    const removeFileFromUpload = (index) => {
      selectedFilesToUpload.value.splice(index, 1)
    }

    const uploadFiles = async () => {
      if (selectedFilesToUpload.value.length === 0) {
        alert('请选择要上传的文件')
        return
      }

      uploading.value = true
      try {
        const formData = new FormData()
        selectedFilesToUpload.value.forEach(file => {
          formData.append('files', file)
        })

        const response = await api.post(
          `/articles/knowledge-bases/groups/${currentUploadGroupId.value}/upload`,
          formData,
          { headers: { 'Content-Type': 'multipart/form-data' } }
        )
        if (response.data.success) {
          showUploadDialog.value = false
          selectedFilesToUpload.value = []
          loadKnowledgeBases()
        }
      } catch (error) {
        console.error('上传文件失败:', error)
        alert('上传失败：' + (error.response?.data?.error || error.message))
      } finally {
        uploading.value = false
      }
    }

    const deleteGroup = async (groupId) => {
      if (!confirm('确定要删除这个知识库组吗？这将删除组内的所有文件。')) return

      try {
        const response = await axios.delete(`/api/articles/knowledge-bases/groups/${groupId}`)
        if (response.data.success) {
          loadKnowledgeBases()
        }
      } catch (error) {
        console.error('删除知识库组失败:', error)
        alert('删除失败：' + (error.response?.data?.error || error.message))
      }
    }

    const deleteFile = async (fileId) => {
      if (!confirm('确定要删除这个文件吗？')) return

      try {
        const response = await api.delete(`/articles/knowledge-bases/files/${fileId}`)
        if (response.data.success) {
          loadKnowledgeBases()
        }
      } catch (error) {
        console.error('删除文件失败:', error)
        alert('删除失败：' + (error.response?.data?.error || error.message))
      }
    }

    // 历史记录
    const loadHistory = async () => {
      loadingHistory.value = true
      try {
        const response = await api.get('/articles/history')
        if (response.data.success) {
          historyList.value = response.data.data
        }
      } catch (error) {
        console.error('加载历史记录失败:', error)
        alert('加载历史记录失败：' + (error.response?.data?.error || error.message))
      } finally {
        loadingHistory.value = false
      }
    }

    const viewHistory = async (historyId) => {
      try {
        const response = await api.get(`/articles/history/${historyId}`)
        if (response.data.success) {
          result.value = response.data.data
          currentHistoryId.value = historyId
          activeTab.value = 'generate'
        }
      } catch (error) {
        console.error('查看历史记录失败:', error)
        alert('查看失败：' + (error.response?.data?.error || error.message))
      }
    }

    const downloadHistoryItem = async (historyId) => {
      try {
        const response = await api.get(`/articles/history/${historyId}/download`, {
          responseType: 'blob'
        })
        const url = window.URL.createObjectURL(new Blob([response.data]))
        const link = document.createElement('a')
        link.href = url
        link.setAttribute('download', `文章_${historyId}.docx`)
        document.body.appendChild(link)
        link.click()
        link.remove()
        window.URL.revokeObjectURL(url)
      } catch (error) {
        console.error('下载失败:', error)
        alert('下载失败：' + (error.response?.data?.error || error.message))
      }
    }

    const deleteHistoryItem = async (historyId) => {
      if (!confirm('确定要删除这条历史记录吗？')) return

      try {
        const response = await api.delete(`/articles/history/${historyId}`)
        if (response.data.success) {
          loadHistory()
        }
      } catch (error) {
        console.error('删除历史记录失败:', error)
        alert('删除失败：' + (error.response?.data?.error || error.message))
      }
    }

    // QC检测
    const performQC = async () => {
      if (!currentHistoryId.value) return

      loadingQC.value = true
      qcResult.value = null
      qcHistoryId.value = currentHistoryId.value
      try {
        // QC检测需要读取知识库和调用LLM，可能需要较长时间，设置5分钟超时
        const response = await api.post(`/articles/history/${currentHistoryId.value}/qc`, {}, {
          timeout: 300000  // 5分钟超时（300秒）
        })
        if (response.data.success) {
          qcResult.value = response.data.data
        }
      } catch (error) {
        console.error('QC检测失败:', error)
        if (error.code === 'ECONNABORTED' || error.message.includes('timeout')) {
          alert('QC检测超时，请稍后重试。如果问题持续，可能是知识库文件过大或网络问题。')
        } else {
          alert('QC检测失败：' + (error.response?.data?.error || error.message))
        }
      } finally {
        loadingQC.value = false
      }
    }

    // 从历史记录触发QC检测
    const performQCForHistory = async (historyId) => {
      qcHistoryId.value = historyId
      loadingQC.value = true
      qcResult.value = null
      showQCDialog.value = true
      try {
        // QC检测需要读取知识库和调用LLM，可能需要较长时间，设置5分钟超时
        const response = await api.post(`/articles/history/${historyId}/qc`, {}, {
          timeout: 300000  // 5分钟超时（300秒）
        })
        if (response.data.success) {
          qcResult.value = response.data.data
        }
      } catch (error) {
        console.error('QC检测失败:', error)
        if (error.code === 'ECONNABORTED' || error.message.includes('timeout')) {
          alert('QC检测超时，请稍后重试。如果问题持续，可能是知识库文件过大或网络问题。')
        } else {
          alert('QC检测失败：' + (error.response?.data?.error || error.message))
        }
      } finally {
        loadingQC.value = false
      }
    }

    // 预览历史记录
    const previewHistoryItem = async (historyId) => {
      showPreviewDialog.value = true
      loadingPreview.value = true
      previewArticle.value = null
      try {
        const response = await api.get(`/articles/history/${historyId}`)
        if (response.data.success) {
          previewArticle.value = response.data.data
        }
      } catch (error) {
        console.error('加载预览失败:', error)
        alert('加载预览失败：' + (error.response?.data?.error || error.message))
      } finally {
        loadingPreview.value = false
      }
    }

    // 一键应用QC优化建议
    const applyRefinementFromQC = async () => {
      if (!qcHistoryId.value || !qcResult.value?.refinement_suggestion) {
        alert('没有可应用的优化建议')
        return
      }

      if (!confirm('确定要应用优化建议并替换原始文章吗？此操作不可撤销。')) {
        return
      }

      refining.value = true
      try {
        const response = await api.post(`/articles/history/${qcHistoryId.value}/refine`, {
          instruction: qcResult.value.refinement_suggestion
        })
        if (response.data.success) {
          // 更新预览和历史记录
          if (previewArticle.value && previewArticle.value.id === qcHistoryId.value) {
            previewArticle.value.final_article = response.data.data.refined_article
            previewArticle.value.article_length = response.data.data.article_length
          }
          // 如果当前查看的就是这篇文章，更新结果
          if (result.value && result.value.id === qcHistoryId.value) {
            result.value.final_article = response.data.data.refined_article
          }
          // 刷新历史记录列表
          loadHistory()
          // 关闭QC对话框
          showQCDialog.value = false
          alert('文章已成功优化并替换！')
        }
      } catch (error) {
        console.error('应用优化建议失败:', error)
        alert('应用优化建议失败：' + (error.response?.data?.error || error.message))
      } finally {
        refining.value = false
      }
    }

    // 工具函数
    const formatFileSize = (bytes) => {
      if (!bytes) return '0 B'
      const k = 1024
      const sizes = ['B', 'KB', 'MB', 'GB']
      const i = Math.floor(Math.log(bytes) / Math.log(k))
      return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i]
    }

    const formatDate = (dateString) => {
      if (!dateString) return ''
      const date = new Date(dateString)
      return date.toLocaleString('zh-CN')
    }

    // 监听QC对话框显示（仅当从生成结果触发时）
    const watchQCDialog = () => {
      if (showQCDialog.value && !qcResult.value && !loadingQC.value && currentHistoryId.value && !qcHistoryId.value) {
        performQC()
      }
    }

    onMounted(() => {
      loadKnowledgeBases()
      loadHistory()
    })

    return {
      activeTab,
      formData,
      isGenerating,
      isBatchGenerating,
      progress,
      progressMessage,
      elapsedTime,
      result,
      currentHistoryId,
      currentArticleIndex,
      batchCount,
      batchProgress,
      downloadFormat,
      knowledgeBaseGroups,
      loadingKnowledgeBases,
      selectedGroups,
      selectedFiles,
      expandedGroups,
      uploadedImages,
      historyList,
      loadingHistory,
      showCreateGroupDialog,
      showUploadDialog,
      showQCDialog,
      showPreviewDialog,
      newGroupName,
      newGroupDescription,
      currentUploadGroupId,
      selectedFilesToUpload,
      uploading,
      qcResult,
      loadingQC,
      previewArticle,
      loadingPreview,
      refining,
      loadKnowledgeBases,
      toggleGroupExpanded,
      toggleGroup,
      generateArticle,
      generateBatch,
      previewBatchArticle,
      downloadBatchArticle,
      qcBatchArticle,
      downloadArticle,
      handleImageSelect,
      removeImage,
      createGroup,
      uploadFilesToGroup,
      handleFileSelect,
      removeFileFromUpload,
      uploadFiles,
      deleteGroup,
      deleteFile,
      loadHistory,
      viewHistory,
      downloadHistoryItem,
      deleteHistoryItem,
      performQC,
      performQCForHistory,
      previewHistoryItem,
      applyRefinementFromQC,
      formatFileSize,
      formatDate,
      watchQCDialog
    }
  },
  watch: {
    showQCDialog(newVal) {
      if (newVal) {
        this.watchQCDialog()
      }
    }
  }
}
</script>

<style scoped>
.prose {
  color: #334155;
  line-height: 1.75;
}

@keyframes blob {
  0%, 100% {
    transform: translate(0, 0) scale(1);
  }
  33% {
    transform: translate(30px, -50px) scale(1.1);
  }
  66% {
    transform: translate(-20px, 20px) scale(0.9);
  }
}

.animate-blob {
  animation: blob 7s infinite;
}

.animation-delay-2000 {
  animation-delay: 2s;
}
</style>


