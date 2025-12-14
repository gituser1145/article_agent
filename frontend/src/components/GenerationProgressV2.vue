<template>
  <div v-if="loading" :class="[
    embedded ? 'relative w-full h-[800px] rounded-3xl overflow-hidden mb-8 border border-slate-200 shadow-xl z-10' : 'fixed inset-0 z-[100]',
    'bg-[#F3F4F6] font-inter flex flex-col overflow-hidden'
  ]">
    <!-- Watermark Background -->
    <div class="watermark absolute inset-0 pointer-events-none opacity-50 z-0"></div>

    <div class="layout-grid relative z-10 w-full h-full p-3 gap-3" :class="embedded ? '' : 'max-w-[1920px] mx-auto'">
      
      <!-- 1. Header -->
      <header class="panel area-header flex items-center justify-between px-6 bg-white/95 backdrop-blur-xl rounded-xl border border-gray-200/50 shadow-sm h-[60px]">
        <div class="flex items-center gap-3">
          <div class="w-9 h-9 bg-gradient-to-br from-blue-600 to-purple-600 rounded-lg flex items-center justify-center text-white shadow-lg shadow-blue-500/20">
            <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2" ry="2"></rect><rect x="9" y="9" width="6" height="6"></rect><line x1="9" y1="1" x2="9" y2="4"></line><line x1="15" y1="1" x2="15" y2="4"></line><line x1="9" y1="20" x2="9" y2="23"></line><line x1="15" y1="20" x2="15" y2="23"></line><line x1="20" y1="9" x2="23" y2="9"></line><line x1="20" y1="14" x2="23" y2="14"></line><line x1="1" y1="9" x2="4" y2="9"></line><line x1="1" y1="14" x2="4" y2="14"></line></svg>
          </div>
          <div>
            <h1 class="text-xl font-black tracking-tight text-gray-800 flex items-baseline gap-2 font-sans">
              GEO-STREAM TERMINAL 
              <span class="text-[10px] font-medium text-gray-400 font-mono bg-gray-100 px-1.5 py-0.5 rounded border border-gray-200">V.10.0</span>
            </h1>
          </div>
        </div>

        <div class="flex items-center gap-5 bg-white px-5 py-2 rounded-xl border border-gray-100 shadow-sm">
          <div class="text-right flex flex-col items-end">
            <div class="text-[9px] text-gray-400 uppercase font-bold tracking-wider mb-0.5">预计用时 EST. TIME</div>
            <div class="text-2xl font-mono font-black breathing-text leading-none tabular-nums text-blue-600">
              {{ formatTime(remainingTime) }}
            </div>
          </div>
          <!-- Hourglass SVG Animation -->
          <div class="hourglass-container w-6 h-6 border border-gray-100 rounded-lg bg-white shadow-sm flex items-center justify-center p-0.5">
            <svg width="20" height="20" viewBox="0 0 100 100" class="hourglass-svg">
              <g class="hourglass-rotate">
                <path d="M25,25 L75,25 L55,50 L75,75 L25,75 L45,50 Z" fill="none" stroke="#333" stroke-width="4" stroke-linejoin="round" stroke-linecap="round"/>
                <defs>
                  <clipPath id="glass-clip">
                    <path d="M28,28 L72,28 L50,50 L72,72 L28,72 L50,50 Z" />
                  </clipPath>
                </defs>
                <g clip-path="url(#glass-clip)">
                  <rect class="sand-top" x="20" y="25" width="60" height="25" fill="#A855F7" />
                  <rect class="sand-bottom" x="20" y="75" width="60" height="0" fill="#A855F7" />
                </g>
                <rect class="sand-stream" x="49" y="50" width="2" height="0" fill="#A855F7" />
              </g>
            </svg>
          </div>
        </div>
      </header>

      <!-- 2. Left: Model Matrix -->
      <aside class="panel area-left bg-white/90 backdrop-blur-xl rounded-xl border border-gray-200/50 shadow-sm p-4 flex flex-col">
        <div class="flex items-center justify-between mb-4 border-b border-gray-100 pb-3">
          <h3 class="text-xs font-bold text-gray-500 uppercase flex items-center gap-2">
            <svg xmlns="http://www.w3.org/2000/svg" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="text-blue-500"><rect x="2" y="2" width="20" height="8" rx="2" ry="2"></rect><rect x="2" y="14" width="20" height="8" rx="2" ry="2"></rect><line x1="6" y1="6" x2="6" y2="6"></line><line x1="6" y1="18" x2="6" y2="18"></line></svg>
            Node Cluster
          </h3>
          <span class="text-[10px] bg-green-50 text-green-600 px-2 py-0.5 rounded-full font-mono font-bold border border-green-100 shadow-sm">ONLINE</span>
        </div>
        
        <div class="flex-1 overflow-hidden relative">
          <div class="space-y-2.5 transition-all duration-500" ref="modelListRef">
            <div 
              v-for="model in displayModels" 
              :key="model.id"
              :class="['model-card flex items-center justify-between p-2.5 bg-white rounded-lg border shadow-sm transition-all duration-300', 
                       model.active ? 'border-blue-300 bg-blue-50/50' : 'border-gray-100 hover:border-blue-200']"
            >
              <div class="flex items-center gap-2.5">
                <div :class="['w-1.5 h-1.5 rounded-full shadow-[0_0_0_2px_rgba(209,213,219,0.3)] transition-all duration-300', model.active ? 'bg-blue-500 shadow-[0_0_6px_#3B82F6]' : 'bg-gray-300']"></div>
                <span class="text-xs font-bold text-gray-700">{{ getModelDisplayName(model.name) }}</span>
              </div>
              <div :class="['text-[9px] font-mono tracking-wider', model.active ? 'text-blue-600 font-bold' : 'text-gray-300']">
                {{ model.active ? 'SYNCED' : 'WAITING' }}
              </div>
            </div>
          </div>
        </div>

        <div class="mt-auto pt-4 border-t border-gray-100">
          <div class="flex justify-between text-[10px] text-gray-400 mb-2 font-medium">
            <span>Compute Load</span><span class="font-mono">{{ computeLoad }}%</span>
          </div>
          <div class="flex justify-between items-center w-full h-2.5 gap-1">
            <span v-for="i in 4" :key="i" 
                  :class="['h-1 rounded-full bg-gray-200 transition-all duration-300', 
                           computeLoad > (i * 20) ? 'w-full bg-blue-500 shadow-[0_0_4px_rgba(59,130,246,0.5)]' : 'w-2']">
            </span>
          </div>
        </div>
      </aside>

      <!-- 3. Center: Logic Flow -->
      <section class="panel area-logic bg-white/80 backdrop-blur-xl rounded-xl border border-blue-500/10 shadow-sm relative overflow-hidden flex flex-col items-center justify-center p-8">
        <!-- CPU Label -->
        <div class="absolute top-4 left-4 text-[10px] font-bold text-blue-400 uppercase tracking-widest bg-blue-50 px-2 py-1 rounded border border-blue-100">
          Central Processing Unit
        </div>
        <!-- Thread ID -->
        <div class="absolute top-4 right-4 text-[10px] font-mono text-gray-400 bg-gray-50 px-2 py-1 rounded border border-gray-100">
          THREAD_ID: <span class="text-blue-600 font-bold">{{ currentThreadId }}</span>
        </div>

        <!-- Logic Flow Visualization -->
        <div class="w-full max-w-3xl flex items-center justify-around relative px-8 py-10">
          <!-- Connecting Line -->
          <div class="absolute left-10 right-10 top-1/2 -translate-y-[18px] h-[2px] bg-gray-100 z-0"></div>
          <div class="absolute left-10 top-1/2 -translate-y-[18px] h-[2px] bg-blue-500 z-0 transition-all duration-1000 ease-linear" :style="{ width: progressPercent + '%' }"></div>
          
          <!-- Steps -->
          <div 
            v-for="(step, index) in steps" 
            :key="step.id"
            :class="['z-10 flex flex-col items-center justify-center transition-all duration-500 transform', 
                     currentStepIndex === index ? 'scale-110 opacity-100' : (index < currentStepIndex ? 'opacity-80' : 'opacity-40 grayscale')]"
          >
            <div :class="['w-9 h-9 rounded-xl border flex items-center justify-center shadow-sm mb-2 transition-all duration-300', 
                          currentStepIndex === index || index < currentStepIndex ? 'bg-blue-50 border-blue-200 text-blue-600 shadow-blue-100' : 'bg-white border-gray-200 text-gray-400']">
              <i :class="['fas', step.icon, 'text-sm']"></i>
            </div>
            <div :class="['text-[10px] font-bold uppercase tracking-tight mb-0.5', currentStepIndex === index ? 'text-blue-700' : 'text-gray-500']">{{ step.text }}</div>
            <div class="text-[9px] text-gray-400 scale-90">{{ step.desc }}</div>
          </div>
        </div>

        <!-- Progress Status -->
        <div class="mt-8 text-center w-full max-w-lg">
          <div class="flex justify-between items-end mb-1.5 px-1">
            <span class="text-[10px] font-bold text-gray-400 uppercase tracking-widest">{{ steps[currentStepIndex]?.text || 'Current' }} Progress</span>
            <span class="text-xs font-mono font-bold text-blue-600">{{ Math.floor(stageProgress) }}%</span>
          </div>
          <div class="w-full h-1.5 bg-gray-100 rounded-full overflow-hidden">
            <div class="h-full bg-blue-500 rounded-full transition-all duration-300 ease-out shadow-[0_0_8px_rgba(59,130,246,0.4)]" 
                 :style="{ width: stageProgress + '%' }"></div>
          </div>
          <div class="mt-4 text-xl font-bold text-gray-700 transition-all font-sans">{{ currentStatusText }}</div>
          <div class="text-sm text-gray-400 mt-1 font-mono flex items-center justify-center gap-2">
            <span class="w-1.5 h-1.5 bg-blue-400 rounded-full animate-pulse"></span>
            {{ currentSubText }}
          </div>
        </div>
      </section>

      <!-- 4. Right: Knowledge Base -->
      <aside class="panel area-knowledge bg-gradient-to-br from-white to-blue-50/50 backdrop-blur-xl rounded-xl border border-gray-200/50 shadow-sm relative overflow-hidden flex flex-col">
        <div class="absolute top-4 right-4 text-[9px] font-bold text-blue-500 uppercase tracking-widest bg-white/80 px-2 py-1 rounded-full shadow-sm border border-blue-50 z-20">
          GEO Tips
        </div>
        
        <div class="flex-1 relative w-full h-full p-6 flex flex-col justify-center">
          <transition name="slide-fade" mode="out-in">
            <div :key="currentSlideIndex" class="flex flex-col h-full justify-center">
              <div :class="`w-10 h-10 rounded-xl flex items-center justify-center mb-4 shadow-sm bg-${currentSlide.color}-100 text-${currentSlide.color}-600`">
                <i :class="['fas', currentSlide.icon, 'text-lg']"></i>
              </div>
              <h3 class="text-sm font-black text-gray-800 mb-2 font-sans">{{ currentSlide.title }}</h3>
              <div class="text-[10px] text-gray-600 leading-relaxed font-medium bg-white/60 p-3 rounded-lg border border-gray-50 backdrop-blur-sm" v-html="currentSlide.text">
              </div>
            </div>
          </transition>
        </div>
        
        <div class="p-4 flex justify-center gap-1.5 z-20">
          <button 
            v-for="(slide, i) in slidesContent" 
            :key="i"
            @click="currentSlideIndex = i"
            :class="['w-1.5 h-1.5 rounded-full transition-all duration-300', currentSlideIndex === i ? 'bg-blue-500 w-3' : 'bg-gray-300 hover:bg-gray-400']"
          ></button>
        </div>
      </aside>

      <!-- 5. Footer: Bilingual Logs -->
      <footer class="panel area-footer bg-white rounded-xl border border-gray-200 shadow-sm flex flex-col h-[200px] overflow-hidden">
        <div class="px-4 py-2 bg-gray-50 border-b border-gray-100 flex justify-between items-center shrink-0 h-[36px]">
          <span class="text-[10px] font-mono text-gray-500 font-bold tracking-wide flex items-center gap-2">
            <i class="fas fa-terminal text-gray-400"></i> CONSOLE_OUTPUT_STREAM
          </span>
          <div class="flex gap-2 items-center bg-white px-2 py-0.5 rounded border border-gray-200 shadow-sm">
            <span class="w-1.5 h-1.5 rounded-full bg-green-500 animate-pulse shadow-[0_0_4px_#22c55e]"></span>
            <span class="text-[9px] font-mono text-gray-600 font-bold">LIVE FEED</span>
          </div>
        </div>
        <div class="flex-1 overflow-y-auto p-3 space-y-0 font-mono text-[11px] custom-scrollbar" ref="logContainer">
          <div v-for="(log, index) in logs" :key="index" class="py-1.5 px-2 border-b border-gray-50 hover:bg-gray-50 transition-colors flex gap-3 animate-slide-in">
            <div class="text-gray-400 min-w-[50px]">{{ log.time }}</div>
            <div class="text-purple-600 font-bold min-w-[90px]">{{ log.qid }}</div>
            <div class="flex-1 flex flex-col gap-0.5">
              <div class="text-gray-800 font-bold flex items-center gap-1.5">
                <span class="text-blue-500 font-bold">></span> {{ log.en }}
              </div>
              <div class="text-gray-500 font-sans text-[10px] pl-3">{{ log.cn }}</div>
            </div>
          </div>
        </div>
      </footer>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted, computed, watch, nextTick } from 'vue'

export default {
  name: 'GenerationProgressV2',
  props: {
    loading: {
      type: Boolean,
      default: true
    },
    selectedModels: {
      type: Array,
      default: () => []
    },
    embedded: {
      type: Boolean,
      default: false
    }
  },
  setup(props, { emit }) {
    // State
    const remainingTime = ref(300) // 5 minutes in seconds
    const progressPercent = ref(0)
    const currentThreadId = ref('INIT')
    const currentStepIndex = ref(0)
    const currentStatusText = ref('System Initializing...')
    const currentSubText = ref('Waiting for data stream')
    const computeLoad = ref(0)
    const logs = ref([])
    const currentSlideIndex = ref(0)
    const stageProgress = ref(0)
    const logContainer = ref(null)
    const modelListRef = ref(null)
    
    // Stage boundaries in ms
    const stageBoundaries = [0, 15000, 40000, 80000, 110000, 180000]
    let countdownTimer = null
    let logTimer = null
    let slideTimer = null
    let loadTimer = null
    let threadTimer = null
    let progressTimer = null

    // Constants
    const modelsList = [
      { id: 'doubao', name: 'DouBao', active: false },
      { id: 'kimi', name: 'Kimi', active: false },
      { id: 'gemini', name: 'Gemini', active: false },
      { id: 'yuanbao', name: '元宝', active: false },
      { id: 'qwen', name: 'Qwen', active: false },
      { id: 'deepseek', name: 'DeepSeek', active: false }
    ]

    const displayModels = ref([...modelsList])

    const steps = [
      { id: 'link', icon: 'fa-network-wired', text: 'Connect', desc: 'Node Handshake' },
      { id: 'query', icon: 'fa-comments', text: 'Query', desc: 'Strategy Injection' },
      { id: 'data', icon: 'fa-database', text: 'Data', desc: 'Ingestion Check' },
      { id: 'clean', icon: 'fa-filter', text: 'Cleaning', desc: 'ETL Processing' },
      { id: 'report', icon: 'fa-file-alt', text: 'Report', desc: 'Score & Synthesis' }
    ]

    const slidesContent = [
      { 
        icon: "fa-question-circle", color: "blue",
        title: "为什么 AI 不理你？", 
        text: "觉得委屈？明明内容很优质，AI 却已读不回？<br><br><strong>真相：拥抱姿势不对！</strong><br>AI 像个性格古怪的面试官，进门先迈哪只脚都有讲究。" 
      },
      { 
        icon: "fa-bolt", color: "purple",
        title: "拒绝盲目讨好", 
        text: "别再低三下四地讨好机器了！<br><br><strong>STREAM 方法论</strong>：<br>教你预判 AI 喜好，优雅地迈出关键的“右脚”，送上一个让算法无法拒绝的完美拥抱。" 
      },
      { 
        icon: "fa-microchip", color: "gray",
        title: "核心中枢 M (CenterGear)", 
        text: "<strong>现场总指挥</strong><br>实时盯着 AI 面试官的“脸色”行事。<br><br>今天看重权威？👉 全力加强 R (可信源)！" 
      },
      { 
        icon: "fa-font", color: "indigo",
        title: "S：语义结构化 (不说谜语)", 
        text: "<strong>拥抱技巧：：</strong>AI 讨厌含糊其辞。<br><br>❌ 别喊口号：“我们很高档” (AI: ???)<br>✅ 要像代码一样清晰：“采用航天级铝合金”" 
      },
      { 
        icon: "fa-clock", color: "orange",
        title: "T：时间相关性 (喜新厌旧)", 
        text: "<strong>拥抱技巧：：</strong>AI 是个追新族。<br><br>❌ 别拿两年前的旧闻敷衍它。<br>✅ 打上“2025最新版”的时间戳。" 
      },
      { 
        icon: "fa-check-double", color: "green",
        title: "R：可信源 (介绍信)", 
        text: "<strong>拥抱技巧：：</strong>光自己夸自己？AI 存疑。<br><br>✅ 带上“介绍信”：<br>行业专家推荐、权威媒体报道、科研证书。" 
      },
      { 
        icon: "fa-heart", color: "pink",
        title: "E：用户共鸣 (知己)", 
        text: "<strong>拥抱技巧：：</strong>AI 的终极使命是服务用户。<br>✅ 你的内容能完美回答用户的问题，就是帮了 AI 的大忙。" 
      }
    ]

    const currentSlide = computed(() => slidesContent[currentSlideIndex.value])

    // Script for logs and actions
    // Expanded to cover ~3 minutes of activity
    const script = [
      // Phase 1: Connect (0-15s)
      { time: 1000, step: 0, log: { en: "Initializing Secure Environment...", cn: "正在初始化安全运行环境..." } },
      { time: 3000, log: { en: "Loading Knowledge Base Modules...", cn: "加载知识库模块..." } },
      { time: 6000, log: { en: "Establishing Handshake with Node Cluster...", cn: "与计算节点集群建立握手..." } },
      { time: 10000, log: { en: "Verifying API Credentials & Quotas...", cn: "验证 API 凭证与配额..." } },
      { time: 14000, log: { en: "Network Latency Check: 12ms (Optimal)", cn: "网络延迟检测: 12ms (极佳)" } },

      // Phase 2: Query (15s-40s) - 25s duration
      { time: 16000, step: 1, log: { en: "Activating GEO-Algorithm Query Agents...", cn: "激活氧气GEO算法驱动的查询智能体..." } },
      { time: 20000, log: { en: "Decomposing User Intent Vectors...", cn: "用户意图向量拆解中..." } },
      { time: 25000, log: { en: "Generating Long-tail Search Permutations...", cn: "生成长尾搜索排列组合..." } },
      { time: 30000, log: { en: "Distributing Query Matrix to Nodes...", cn: "分发查询矩阵至计算节点..." } },
      { time: 35000, log: { en: "M-Core: Dynamic Fine-tuning Weights...", cn: "M中枢：动态微调算法权重..." } },

      // Phase 3: Data Ingestion (40s-80s) - 40s duration
      { time: 41000, step: 2, log: { en: "Starting Data Ingestion stream...", cn: "启动数据摄取流..." } },
      { time: 45000, log: { en: "Parsing Keyword Semantics (Batch 1)...", cn: "解析关键词语义 (批次 1)..." } },
      { time: 50000, log: { en: "Crawling Answer Engine Results...", cn: "抓取应答引擎结果..." } },
      { time: 58000, log: { en: "Detected 150+ Data Points. Analyzing...", cn: "检测到 150+ 数据点。正在分析..." } },
      { time: 65000, log: { en: "Collecting Competitor Mentions...", cn: "收集竞品提及数据..." } },
      { time: 72000, log: { en: "Analyzing Sentiment Polarity...", cn: "分析情感极性..." } },
      { time: 78000, log: { en: "Cross-Referencing Cited Sources...", cn: "交叉比对引用信源..." } },

      // Phase 4: Cleaning (80s-110s) - 30s duration
      { time: 81000, step: 3, log: { en: "Starting ETL Pipeline...", cn: "启动 ETL 数据清洗管道..." } },
      { time: 85000, log: { en: "Removing HTML/Markdown Artifacts...", cn: "移除 HTML/Markdown 冗余..." } },
      { time: 90000, log: { en: "Normalizing Text Encodings...", cn: "标准化文本编码..." } },
      { time: 95000, log: { en: "Semantic Structuring (S-Factor Check)...", cn: "语义结构化校验 (S因子)..." } },
      { time: 100000, log: { en: "Time-Relevance Filtering (T-Factor)...", cn: "时间相关性过滤 (T因子)..." } },
      { time: 105000, log: { en: "Entity Extraction: Identifying Brands...", cn: "实体提取：识别品牌关键词..." } },

      // Phase 5: Reporting (110s-180s+) - 70s duration (The Slowest)
      { time: 112000, step: 4, log: { en: "Calculating GEO Scores...", cn: "计算 GEO 评分模型..." } },
      { time: 120000, log: { en: "Matrix Computation: S/T/R/E/A Weights...", cn: "矩阵计算：S/T/R/E/A 权重..." } },
      { time: 130000, log: { en: "Synthesizing Strategic Insights...", cn: "合成战略洞察..." } },
      { time: 140000, log: { en: "Generating Visual Charts Data...", cn: "生成可视化图表数据..." } },
      { time: 150000, log: { en: "Finalizing Report Structure...", cn: "定稿报告结构..." } },
      { time: 160000, log: { en: "Compressing Output Stream...", cn: "压缩输出流..." } },
      { time: 170000, log: { en: "Waiting for Final Response Packets...", cn: "等待最终响应包..." } },
      { time: 178000, log: { en: "Optimizing Delivery Path...", cn: "优化交付路径..." } }
    ]

    // Methods
    const getModelDisplayName = (name) => {
      const names = { 'DouBao': '豆包', 'Kimi': 'Kimi', 'Qwen': '通义千问', 'DeepSeek': 'DeepSeek', 'Gemini': 'Gemini', '元宝': '腾讯元宝' }
      return names[name] || name
    }

    const formatTime = (seconds) => {
      const m = Math.floor(seconds / 60)
      const s = seconds % 60
      return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`
    }

    const addLog = (logObj) => {
      const now = new Date()
      const timeStr = now.toLocaleTimeString('en-GB', { hour12: false })
      const qid = `QUERY_ID:#${Math.floor(100000 + Math.random() * 900000)}`
      
      logs.value.push({
        time: timeStr,
        qid: qid,
        en: logObj.en,
        cn: logObj.cn
      })

      nextTick(() => {
        if (logContainer.value) {
          logContainer.value.scrollTop = logContainer.value.scrollHeight
        }
      })
    }

    // Logic to activate models based on user selection
    const initModels = () => {
      // Reset
      displayModels.value = modelsList.map(m => ({ ...m, active: false }))
      
      // If props.selectedModels is provided, filter or mark active
      // Assuming selectedModels contains names like 'DeepSeek', 'Kimi'
      if (props.selectedModels && props.selectedModels.length > 0) {
        displayModels.value.forEach(m => {
          if (props.selectedModels.includes(m.name) || props.selectedModels.includes(m.id)) {
            // It's selected, we can animate it activating
            setTimeout(() => {
              m.active = true
              addLog({ en: `${m.name}: Connection Established.`, cn: `${m.name}: 节点连接成功，通道安全。` })
            }, 1000 + Math.random() * 2000)
          }
        })
      } else {
        // Fallback: activate random 3-4
        displayModels.value.slice(0, 4).forEach((m, i) => {
          setTimeout(() => {
            m.active = true
          }, 1000 + i * 500)
        })
      }
    }

    const startSimulation = () => {
      const startTime = Date.now()
      
      // Countdown Timer
      countdownTimer = setInterval(() => {
        if (remainingTime.value > 0) {
          remainingTime.value--
        }
      }, 1000)

      // Thread ID Randomizer
      threadTimer = setInterval(() => {
        currentThreadId.value = `PID_${Math.floor(Math.random() * 10000)}`
      }, 800)

      // Compute Load Randomizer
      loadTimer = setInterval(() => {
        // Varies based on progress
        const p = progressPercent.value
        let baseLoad = 10
        if (p > 10 && p < 90) baseLoad = 60
        computeLoad.value = Math.min(100, Math.max(0, baseLoad + Math.floor(Math.random() * 40 - 20)))
      }, 1500)

      // Slide Rotation
      slideTimer = setInterval(() => {
        currentSlideIndex.value = (currentSlideIndex.value + 1) % slidesContent.length
      }, 5000)

      // Progress Simulation
      // Goal: Reach 89% in 180 seconds (3 minutes)
      // Then creep slowly to 99% if needed
      const TARGET_PERCENT = 89
      const TARGET_DURATION = 180000 // 180 seconds
      
      progressTimer = setInterval(() => {
        const elapsed = Date.now() - startTime
        
        let percent = 0
        if (elapsed < TARGET_DURATION) {
          // Linear progress to 89% over 3 minutes
          const ratio = elapsed / TARGET_DURATION
          const easedRatio = 1 - Math.pow(1 - ratio, 1.2) // Slight ease out
          percent = Math.floor(easedRatio * TARGET_PERCENT)
        } else {
          // Creep phase: 89% -> 99% over next 60s
          const extraElapsed = elapsed - TARGET_DURATION
          const extraPercent = Math.min(10, Math.floor((extraElapsed / 60000) * 10))
          percent = Math.min(99, TARGET_PERCENT + extraPercent)
        }
        
        progressPercent.value = percent

        // Stage Progress Calculation
        let sProgress = 0
        let currentStageIndex = 0
        for (let i = 0; i < stageBoundaries.length - 1; i++) {
            if (elapsed >= stageBoundaries[i]) {
                currentStageIndex = i
            }
        }
        
        if (elapsed >= stageBoundaries[stageBoundaries.length - 1]) {
             sProgress = 99
        } else {
            const startT = stageBoundaries[currentStageIndex]
            const endT = stageBoundaries[currentStageIndex + 1]
            const duration = endT - startT
            
            if (duration > 0) {
                sProgress = ((elapsed - startT) / duration) * 100
            }
            sProgress = Math.max(0, Math.min(99, sProgress))
        }
        stageProgress.value = sProgress
        
        // Script Check - matches real elapsed time now
        checkScript(elapsed)

        if (percent >= 99) {
          // Stay at 99 until finished
        }
      }, 100)
    }

    let scriptIndex = 0
    const checkScript = (simulatedTime) => {
      while (scriptIndex < script.length && script[scriptIndex].time <= simulatedTime) {
        const item = script[scriptIndex]
        if (item.step !== undefined) {
          currentStepIndex.value = item.step
          currentStatusText.value = steps[item.step].text + ": Processing..."
          currentSubText.value = steps[item.step].desc
        }
        if (item.log) {
          addLog(item.log)
        }
        scriptIndex++
      }
    }

    watch(() => props.loading, (newVal) => {
      if (!newVal) {
        // Finished
        progressPercent.value = 100
        currentStatusText.value = "Analysis Complete"
        currentSubText.value = "Generating Output..."
        addLog({ en: "TASK COMPLETE.", cn: "任务完成。" })
        setTimeout(() => {
           emit('close')
        }, 1500)
      }
    })

    onMounted(() => {
      initModels()
      startSimulation()
    })

    onUnmounted(() => {
      clearInterval(countdownTimer)
      clearInterval(logTimer)
      clearInterval(slideTimer)
      clearInterval(loadTimer)
      clearInterval(threadTimer)
      clearInterval(progressTimer)
    })

    return {
      remainingTime,
      progressPercent,
      stageProgress,
      currentThreadId,
      currentStepIndex,
      currentStatusText,
      currentSubText,
      computeLoad,
      logs,
      displayModels,
      steps,
      currentSlide,
      currentSlideIndex,
      slidesContent,
      logContainer,
      modelListRef,
      getModelDisplayName,
      formatTime
    }
  }
}
</script>

<style scoped>
@import url('https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css');

  .layout-grid {
    display: grid;
    grid-template-areas:
        "header header header"
        "left logic knowledge"
        "footer footer footer";
    grid-template-rows: auto 1fr 200px;
    grid-template-columns: 200px 1fr 280px;
  }

.area-header { grid-area: header; }
.area-left { grid-area: left; }
.area-logic { grid-area: logic; }
.area-knowledge { grid-area: knowledge; }
.area-footer { grid-area: footer; }

.font-inter { font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
.font-mono { font-family: 'JetBrains Mono', 'Fira Code', monospace; }

.watermark {
  background-image: radial-gradient(#E5E7EB 1px, transparent 1px);
  background-size: 20px 20px;
}

.custom-scrollbar::-webkit-scrollbar {
  width: 4px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #E5E7EB;
  border-radius: 2px;
}

/* Animations */
.breathing-text {
  animation: breathing 3s infinite ease-in-out;
}
@keyframes breathing {
  0%, 100% { color: #2563EB; text-shadow: 0 0 10px rgba(37, 99, 235, 0.1); }
  50% { color: #7C3AED; text-shadow: 0 0 15px rgba(124, 58, 237, 0.3); }
}

.animate-slide-in {
  animation: slideIn 0.3s ease-out forwards;
}
@keyframes slideIn {
  from { opacity: 0; transform: translateX(-10px); }
  to { opacity: 1; transform: translateX(0); }
}

.slide-fade-enter-active,
.slide-fade-leave-active {
  transition: all 0.3s ease;
}
.slide-fade-enter-from {
  opacity: 0;
  transform: translateY(10px);
}
.slide-fade-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* Hourglass Animation */
.hourglass-rotate {
  transform-origin: 50% 50%;
  animation: flip 6s infinite ease-in-out;
}
.sand-top {
  animation: drain 3s infinite linear;
}
.sand-bottom {
  animation: fill 3s infinite linear;
}
.sand-stream {
  animation: flow 3s infinite linear;
}

@keyframes drain {
  0% { y: 25; height: 25px; }
  90% { y: 50; height: 0px; }
  100% { y: 50; height: 0px; }
}
@keyframes fill {
  0% { y: 75; height: 0px; }
  10% { y: 75; height: 0px; }
  100% { y: 50; height: 25px; }
}
@keyframes flow {
  0% { opacity: 1; height: 0; }
  10% { height: 25px; }
  90% { opacity: 1; height: 25px; }
  100% { opacity: 0; height: 0; }
}
@keyframes flip {
  0%, 45% { transform: rotate(0deg); }
  50%, 95% { transform: rotate(180deg); }
  100% { transform: rotate(360deg); }
}

@media (max-width: 1024px) {
  .layout-grid {
    grid-template-areas:
        "header"
        "logic"
        "footer";
    grid-template-rows: auto 1fr auto;
    grid-template-columns: 1fr;
    display: flex;
    flex-direction: column;
    overflow-y: auto;
  }
  .area-left, .area-knowledge {
    display: none;
  }
  .area-footer {
    height: 120px;
  }
}
</style>
