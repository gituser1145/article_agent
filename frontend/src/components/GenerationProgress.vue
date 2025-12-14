<template>
  <div class="fixed inset-0 z-[100] bg-[#F9F9F7] font-sans flex items-center justify-center p-4 overflow-hidden">
    <!-- 背景动态层 -->
    <div ref="jargonContainer" class="absolute inset-0 overflow-hidden z-0 pointer-events-none"></div>

    <div class="w-full max-w-6xl h-[85vh] flex flex-col md:flex-row gap-4 relative z-10">
      <!-- 左侧：视觉监控窗 (25%) -->
      <section class="relative glass-panel rounded-xl p-4 flex flex-col z-10 overflow-hidden md:flex-[25] flex-[30]">
        <!-- 紧凑型顶部 -->
        <div class="flex flex-col gap-2 mb-4 border-b border-gray-200 pb-2">
          <div class="flex items-center gap-2">
            <div class="relative w-2 h-2">
              <div class="w-2 h-2 rounded-full bg-red-500 absolute"></div>
              <div class="w-2 h-2 rounded-full bg-red-500 absolute animate-ping"></div>
            </div>
            <span class="text-[10px] font-bold tracking-widest text-gray-500 uppercase">VISUAL CORE</span>
          </div>
          <div class="flex justify-between items-end">
            <div class="text-[10px] font-mono text-gray-400">SYNC_RATE: <span class="text-black">100%</span></div>
            <div class="text-[10px] font-mono text-gray-400">{{ timerDisplay }}</div>
          </div>
        </div>

        <!-- 视觉主舞台 -->
        <div ref="visualStage" class="flex-1 bg-white/40 rounded-lg border border-gray-100 relative flex items-center justify-center overflow-hidden shadow-inner">
          <div class="text-gray-300 font-mono text-xs animate-pulse text-center px-4">Initialize<br>Visual Link...</div>
        </div>

        <!-- 底部简单状态 -->
        <div class="mt-3 flex justify-center gap-1">
          <span 
            v-for="(step, index) in 8" 
            :key="index"
            class="step-dot w-1.5 h-1.5 rounded-full transition-all duration-500"
            :class="getDotClass(index)"
          ></span>
        </div>

        <div class="scanline rounded-xl"></div>
      </section>

      <!-- 右侧：核心控制台 (75%) -->
      <section class="glass-panel rounded-xl p-6 flex flex-col z-10 relative overflow-hidden md:flex-[75] flex-[70]">
        
        <!-- 宽屏顶部：标题与仪表盘 -->
        <div class="flex flex-col md:flex-row justify-between items-start md:items-end border-b border-gray-200 pb-5 mb-2 gap-4">
          <!-- 标题区 -->
          <div class="max-w-2xl">
            <div class="flex items-center gap-2 mb-1">
              <span class="text-[10px] bg-black text-white px-2 py-0.5 rounded font-mono uppercase">{{ currentStageSubtitle || 'SYSTEM READY' }}</span>
              <span class="text-[10px] text-gray-400 font-mono tracking-wider">/// SEMANTIC INFERENCE ENGINE</span>
            </div>
            <h2 class="text-2xl md:text-3xl font-black tracking-tight text-gray-900 transition-all duration-300 leading-tight">
              {{ currentStageTitle || '正在初始化 AI 推理引擎...' }}
            </h2>
          </div>

          <!-- 数据区 -->
          <div class="flex items-center gap-6 bg-gray-50 px-4 py-2 rounded-lg border border-gray-100">
            <div class="flex flex-col">
              <span class="text-[10px] text-gray-400 uppercase">Process ID</span>
              <span class="text-sm font-bold font-mono text-gray-700 transition-colors duration-100" :class="{ 'text-blue-600': isProcessIdHighlight }">{{ processId }}</span>
            </div>
            <div class="w-px h-6 bg-gray-200"></div>
            <div class="flex flex-col text-right">
              <span class="text-[10px] text-gray-400 uppercase">Confidence</span>
              <span class="text-xl font-black text-gray-900 leading-none">{{ confidenceScore }}%</span>
            </div>
            <div class="w-px h-6 bg-gray-200"></div>
            <div class="flex flex-col text-right">
              <span class="text-[10px] text-gray-400 uppercase">Sys Clock</span>
              <span class="text-xs font-mono text-gray-500">{{ sysClock }}</span>
            </div>
          </div>
        </div>

        <!-- 宽屏日志流 -->
        <div class="flex-1 flex flex-col relative min-h-0">
          <div class="absolute top-0 right-0 text-[10px] font-mono text-gray-300 select-none">TERMINAL_OUTPUT_WIDE_MODE</div>
          
          <div ref="logContainerRef" class="flex-1 overflow-y-auto no-scrollbar space-y-2 pr-2 pb-2 mt-2">
            <div 
              v-for="(log, index) in logs" 
              :key="index"
              class="log-entry-enter flex items-center gap-4 border-b border-gray-100 pb-2 px-2 hover:bg-white/40 transition-colors rounded"
            >
              <div 
                class="w-5 h-5 rounded text-[10px] flex items-center justify-center text-white flex-shrink-0 font-mono font-bold shadow-sm"
                :class="getLogColor(log.type)"
              >
                <i v-if="log.type === 'info'" class="fas fa-info"></i>
                <i v-else-if="log.type === 'warn'" class="fas fa-exclamation"></i>
                <i v-else-if="log.type === 'success'" class="fas fa-check"></i>
                <i v-else-if="log.type === 'data'" class="fas fa-bolt"></i>
                <span v-else>></span>
              </div>
              
              <div class="flex-1 flex items-baseline justify-between gap-4 overflow-hidden">
                <span class="font-bold text-sm truncate" :class="getLogTextColor(log.type)">{{ log.cn }}</span>
                <div class="flex items-center gap-4 opacity-50 flex-shrink-0 hidden md:flex">
                  <span class="text-[10px] text-gray-500 font-tc border-r border-gray-300 pr-4">{{ log.tc }}</span>
                  <span class="text-[10px] text-gray-400 italic font-mono w-32 truncate text-right">{{ log.fr }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 底部总进度条 -->
        <div class="mt-4 pt-2 border-t border-gray-100 flex items-center gap-4">
          <span class="text-[10px] font-mono text-gray-400 whitespace-nowrap">SEQUENCE PROGRESS</span>
          <div class="w-full bg-gray-200 rounded-full h-1.5 overflow-hidden">
            <div 
              class="bg-gray-800 h-1.5 rounded-full w-0 transition-all duration-300 ease-out"
              :style="{ width: progress + '%' }"
            ></div>
          </div>
          <span class="text-[10px] font-mono text-gray-800 font-bold whitespace-nowrap">{{ Math.floor(progress) }}%</span>
        </div>
      </section>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, onUnmounted, nextTick, watch } from 'vue'

export default {
  name: 'GenerationProgress',
  props: {
    loading: {
      type: Boolean,
      default: true
    }
  },
  setup(props) {
    // Refs
    const jargonContainer = ref(null)
    const visualStage = ref(null)
    const logContainerRef = ref(null)
    
    // State
    const logs = ref([])
    const currentStageTitle = ref('')
    const currentStageSubtitle = ref('')
    const processId = ref('8X-2930')
    const confidenceScore = ref('0.0')
    const sysClock = ref('00:00:00')
    const timerDisplay = ref('00.00s')
    const progress = ref(0)
    const currentStageIndex = ref(-1)
    const isProcessIdHighlight = ref(false)
    const dynamicDataCount = ref('5.2M')

    let currentProcessNum = 2930
    let globalStartTime = Date.now()
    let clockInterval = null
    let animationStopped = false

    // Config
    const BASE_STAGE_DURATION = 3800
    const jargonList = [
      "Transformer", "Knowledge Graph", "Sentiment Analysis", "Monte Carlo", 
      "Vector DB", "Neural Network", "Distillation", "Zero-shot", 
      "NLP", "Semantic Layer", "Inference", "Deep Learning"
    ]

    // Helper functions
    const fuzzData = (baseValue, isInt = false) => {
      const variation = 0.05 + Math.random() * 0.03
      const sign = Math.random() > 0.5 ? 1 : -1
      let newValue = baseValue * (1 + (variation * sign))
      if (baseValue <= 100 && newValue > 100) newValue = 99.9
      return isInt ? Math.floor(newValue).toLocaleString() : newValue.toFixed(1)
    }

    // Generated Values
    const val_noise = fuzzData(34.2)
    const val_match = fuzzData(98.5)
    const val_sim = fuzzData(1600, true)
    const val_elim = fuzzData(525, true)
    const val_score = fuzzData(94, true)

    const scenario = [
      {
        id: 1,
        title: "DATA INGESTION",
        subtitle: "GLOBAL NETWORK SYNC",
        visual: 'globe',
        logs: [
          { type: 'info', cn: "[INIT] 正在初始化全网舆情监听节点...", tc: "正在初始化全網輿情監聽節點...", fr: "[INIT] Initialisation des nœuds..." },
          { type: 'data', cn: "正在接入全球社媒真实互动数据流...", tc: "正在接入全球社媒真實互動數據流...", fr: "Connexion aux flux de données mondiaux." },
          { type: 'warn', cn: `剔除 ${val_noise}% 无效水军数据与营销噪音`, tc: `剔除 ${val_noise}% 無效水軍數據`, fr: `Suppression de ${val_noise}% de bruit.` },
          { type: 'success', cn: "同步行业最新白皮书与 2025 趋势报告...", tc: "同步行業最新白皮書與 2025 趨勢報告", fr: "Synchronisation des livres blancs." }
        ]
      },
      {
        id: 2,
        title: "MARKET SCAN",
        subtitle: "COMPETITOR MATRIX",
        visual: 'graph', // Reuse graph but we'll adapt visuals conceptually
        logs: [
          { type: 'info', cn: "正在扫描 TOP50 竞品市场布局...", tc: "正在掃描 TOP50 競品市場佈局...", fr: "Analyse des 50 meilleurs concurrents..." },
          { type: 'data', cn: "检测到 3 个被忽视的利基市场空白点", tc: "檢測到 3 個被忽視的利基市場空白點", fr: "3 niches de marché détectées." },
          { type: 'warn', cn: "发现竞品“价格”与“价值”认知偏差", tc: "發現競品「價格」與「價值」認知偏差", fr: "Écart de perception prix/valeur." },
          { type: 'success', cn: "完成竞品营销话术特征提取", tc: "完成競品營銷話術特徵提取", fr: "Extraction des scripts marketing." }
        ]
      },
      {
        id: 3,
        title: "USER PROFILING",
        subtitle: "PERSONA DECODING",
        visual: 'persona',
        logs: [
          { type: 'info', cn: "启动自然语言情感分析 (NLP)...", tc: "啟動自然語言情感分析 (NLP)...", fr: "Lancement de l'analyse (NLP)..." },
          { type: 'success', cn: "识别画像：“精致抠搜党” 与 “成分考据派”", tc: "識別畫像：「精緻摳搜黨」 與 「成分考據派」", fr: "Profils: 'Chercheurs de valeur' & 'Experts'." },
          { type: 'warn', cn: "痛点解码：检测到“智商税”与“安全性”焦虑", tc: "痛點解碼：「智商稅」與「安全性」焦慮", fr: "Points douloureux: 'Taxe QI' et sécurité." },
          { type: 'data', cn: "锁定场景：xxx", tc: "鎖定場景：xxx", fr: "Scènes: 'Solitude' et 'Social'." }
        ]
      },
      {
        id: 4,
        title: "SEMANTIC EXPANSION",
        subtitle: "INTENT MAPPING",
        visual: 'globe', // Reuse globe for "expansion" feel
        logs: [
          { type: 'info', cn: "正在裂变 500+ 长尾关键词变体...", tc: "正在裂變 500+ 長尾關鍵詞變體...", fr: "Extension de 500+ mots-clés..." },
          { type: 'data', cn: "映射用户搜索意图：信息型 -> 交易型", tc: "映射用戶搜索意圖：信息型 -> 交易型", fr: "Cartographie de l'intention utilisateur." },
          { type: 'warn', cn: "过滤低相关性与低转化率查询", tc: "過濾低相關性與低轉化率查詢", fr: "Filtrage des requêtes faibles." },
          { type: 'success', cn: "构建高潜长尾词语义网络", tc: "構建高潛長尾詞語義網絡", fr: "Réseau sémantique construit." }
        ]
      },
      {
        id: 5,
        title: "STRATEGIC INFERENCE",
        subtitle: "KOTLER MODEL MAPPING",
        visual: 'graph',
        logs: [
          { type: 'info', cn: "构建全维度营销知识图谱 (9-Nodes)...", tc: "構建全維度營銷知識圖譜 (9-Nodes)...", fr: "Construction du graphe de connaissances..." },
          { type: 'warn', cn: "计算决策链路：问询(Ask) 转化率偏低", tc: "計算決策鏈路：問詢(Ask) 轉化率偏低", fr: "Calcul: Taux de conversion 'Ask' faible." },
          { type: 'success', cn: `匹配卖点：“极简成分” 匹配度 ${val_match}%`, tc: `匹配賣點：「極簡成分」 匹配度 ${val_match}%`, fr: `USP: 'Ingrédients minimalistes' ${val_match}%.` },
          { type: 'data', cn: "GEO 策略：布局“避坑指南”类长尾词", tc: "GEO 策略：佈局「避坑指南」類長尾詞", fr: "Stratégie GEO: Mots-clés 'Guide'." }
        ]
      },
      {
        id: 6,
        title: "MONTE CARLO SIM",
        subtitle: "ALGORITHMIC BATTLE",
        visual: 'sim',
        logs: [
          { type: 'info', cn: `正在进行 ${val_sim} 次 蒙特卡洛模拟...`, tc: `正在進行 ${val_sim} 次 蒙特卡洛模擬...`, fr: `${val_sim} simulations de Monte Carlo...` },
          { type: 'warn', cn: `已淘汰 ${val_elim} 种低转化率的营销话术`, tc: `已淘汰 ${val_elim} 種低轉化率的營銷話術`, fr: `Élimination de ${val_elim} scripts.` },
          { type: 'data', cn: "针对 LLM 算法权重进行对抗测试", tc: "針對 LLM 算法權重進行對抗測試", fr: "Test contradictoire IA (LLM)." },
          { type: 'success', cn: `当前生成内容 GEO 穿透指数：S级 (${val_score}/100)`, tc: `當前生成內容 GEO 穿透指數：S級 (${val_score}/100)`, fr: `Indice GEO actuel: Niveau S (${val_score}).` }
        ]
      },
      {
        id: 7,
        title: "SAFETY CHECK",
        subtitle: "COMPLIANCE VERIFICATION",
        visual: 'sim', // Reuse sim for check visualization
        logs: [
          { type: 'info', cn: "启动多维内容安全合规性审查...", tc: "啟動多維內容安全合規性審查...", fr: "Vérification de la conformité..." },
          { type: 'data', cn: "对抗性攻击防御检测：0 漏洞", tc: "對抗性攻擊防禦檢測：0 漏洞", fr: "Défense contre les attaques: 0 faille." },
          { type: 'warn', cn: "验证广告法合规性与虚假宣传风险", tc: "驗證廣告法合規性與虛假宣傳風險", fr: "Vérification loi publicité." },
          { type: 'success', cn: "内容幻觉检测通过：真实性 100%", tc: "內容幻覺檢測通過：真實性 100%", fr: "Détection d'hallucinations: 100%." }
        ]
      },
      {
        id: 8,
        title: "FINAL RENDERING",
        subtitle: "OUTPUT GENERATION",
        visual: 'render',
        logs: [
          { type: 'info', cn: "正在根据高优策略生成种草文案...", tc: "正在根據高優策略生成種草文案...", fr: "Génération de textes optimisés..." },
          { type: 'success', cn: "全流程质量审计：通过 (Pass)", tc: "全流程質量審計：通過 (Pass)", fr: "Audit qualité: Réussi." },
          { type: 'info', cn: "正在渲染最终策略报告 PDF...", tc: "正在渲染最終策略報告 PDF...", fr: "Rendu du rapport final..." },
          { type: 'data', cn: "系统任务完成。准备就绪。", tc: "系統任務完成。準備就緒。", fr: "Tâche terminée. Prêt." }
        ]
      }
    ]

    const initBackground = () => {
      if (!jargonContainer.value) return
      jargonList.forEach((word) => {
        const el = document.createElement('div')
        el.innerText = word
        el.className = 'jargon-float'
        el.style.top = `${Math.random() * 100}%`
        el.style.animationDuration = `${20 + Math.random() * 20}s`
        el.style.animationDelay = `${Math.random() * -10}s`
        jargonContainer.value.appendChild(el)
      })
    }

    const incrementProcessId = () => {
      const increment = Math.random() > 0.6 ? 3 : 1
      currentProcessNum += increment
      processId.value = `8X-${currentProcessNum}`
      isProcessIdHighlight.value = true
      setTimeout(() => {
        isProcessIdHighlight.value = false
      }, 100)
    }

    const renderLogEntry = async (log) => {
      let cnText = log.cn
      let tcText = log.tc
      
      // Stage 1 special handling
      if (log.type === 'data' && cnText.includes("接入")) {
        cnText = `已接入 ${dynamicDataCount.value}+ 条社媒真实互动数据`
        tcText = `已接入 ${dynamicDataCount.value}+ 條社媒真實互動數據`
      }

      logs.value.push({ ...log, cn: cnText, tc: tcText })
      
      await nextTick()
      if (logContainerRef.value) {
        logContainerRef.value.scrollTo({
          top: logContainerRef.value.scrollHeight,
          behavior: 'smooth'
        })
      }
      incrementProcessId()
    }

    const renderVisual = (type) => {
      if (!visualStage.value) return
      
      let content = ''
      const wrapperClass = "transform scale-[0.65] origin-center w-full h-full flex items-center justify-center"

      if (type === 'globe') {
        const randomVal = (Math.random() * 4 + 4).toFixed(1)
        dynamicDataCount.value = `${randomVal}M`
        content = `
          <div class="${wrapperClass}">
             <div class="absolute w-64 h-64 border border-gray-200 rounded-full animate-[spin_20s_linear_infinite] opacity-30"></div>
             <div class="absolute w-48 h-48 border border-dashed border-gray-300 rounded-full animate-[spin_30s_linear_infinite_reverse]"></div>
             <div class="relative z-10 animate-pulse text-gray-300">
                 <i class="fas fa-globe w-32 h-32 text-8xl"></i>
             </div>
             <div class="absolute top-0 left-0 bg-white/90 px-3 py-1 rounded shadow-lg border-l-2 border-blue-500 backdrop-blur">
                <div class="text-[10px] text-gray-500 uppercase">Inflow</div>
                <div class="text-lg font-black">${dynamicDataCount.value}</div>
             </div>
          </div>`
      } else if (type === 'persona') {
        content = `
          <div class="${wrapperClass} flex-col gap-4">
              <div class="w-40 bg-white border border-gray-200 rounded-xl p-3 shadow-xl flex flex-col gap-2 relative overflow-hidden">
                  <div class="w-full h-20 bg-gray-100 rounded flex items-center justify-center"><i class="fas fa-user w-8 h-8 text-3xl text-gray-300"></i></div>
                  <div class="h-1.5 w-3/4 bg-gray-200 rounded"></div>
                  <div class="h-1.5 w-1/2 bg-gray-200 rounded"></div>
                  <div class="text-[10px] text-red-500 font-bold bg-red-50 p-1 rounded text-center">消费者: 神经网络分析</div>
                  <div class="absolute inset-0 bg-gradient-to-b from-transparent via-blue-500/10 to-transparent h-1/2 w-full -translate-y-full animate-[scan_2s_linear_infinite]"></div>
              </div>
          </div>
          <style>@keyframes scan { 0% { transform: translateY(-100%); } 100% { transform: translateY(200%); } }</style>`
      } else if (type === 'graph') {
        const nodes = [
            { t: 'USP', c: 'blue' }, { t: 'GEO', c: 'purple' }, { t: 'BRAND', c: 'indigo' },
            { t: 'CAT', c: 'pink' }, { t: 'USER', c: 'green' }, { t: 'PROD', c: 'orange' },
            { t: 'PRICE', c: 'red' }, { t: 'PROMO', c: 'yellow' }, { t: 'CHAN', c: 'teal' }
        ]
        let nodesHTML = ''
        const radius = 100
        nodes.forEach((node, i) => {
            const angle = (i / nodes.length) * 2 * Math.PI
            const x = Math.cos(angle) * radius
            const y = Math.sin(angle) * radius
            const delay = Math.random() * 2
            nodesHTML += `
                <div class="absolute w-12 h-12 bg-white border-2 border-${node.c}-500 rounded-full flex items-center justify-center shadow-md text-[8px] font-bold z-10 animate-[nodePulse_3s_ease-in-out_infinite]" style="transform: translate(${x}px, ${y}px); animation-delay: ${delay}s;">
                    ${node.t}
                </div>
                <div class="absolute w-[100px] h-[1px] bg-${node.c}-200 origin-left" style="top: 50%; left: 50%; transform: rotate(${angle}rad); z-index: 0;"></div>
            `
        })
        content = `
          <div class="${wrapperClass}">
              <div class="relative w-64 h-64 flex items-center justify-center">
                  <div class="absolute w-16 h-16 bg-black text-white rounded-full z-20 flex items-center justify-center text-[10px] font-mono shadow-xl animate-pulse">
                      CORE
                  </div>
                  ${nodesHTML}
              </div>
          </div>`
      } else if (type === 'sim') {
        content = `
          <div class="${wrapperClass} flex-col gap-6">
               <div class="flex flex-col items-center gap-1 opacity-50">
                  <div class="text-[10px] font-bold text-gray-400">DISCARDED</div>
                  <div class="w-16 h-20 bg-red-50 border border-red-200 rounded flex items-center justify-center text-red-300 text-2xl font-black">X</div>
               </div>
               <i class="fas fa-arrow-down w-6 h-6 text-gray-300 text-2xl"></i>
               <div class="flex flex-col items-center gap-1 scale-110">
                  <div class="text-[10px] font-bold text-green-600">OPTIMIZED</div>
                  <div class="w-24 h-32 bg-white border-2 border-green-500 rounded shadow-lg flex flex-col items-center justify-center">
                      <i class="fas fa-magic w-8 h-8 text-yellow-400 mb-1 text-3xl"></i>
                      <div class="text-sm font-black text-gray-800">S-TIER</div>
                  </div>
               </div>
          </div>`
      } else if (type === 'render') {
        content = `
          <div class="${wrapperClass} flex-col gap-4">
              <div class="relative transform transition-all duration-1000 scale-90 opacity-0" id="final-doc-anim">
                  <div class="w-32 h-44 bg-white border border-gray-200 shadow-2xl rounded p-3 relative flex flex-col">
                      <div class="w-8 h-8 bg-blue-600 rounded-full flex items-center justify-center text-white mb-2 shadow-lg">
                          <i class="fas fa-file-circle-check w-4 h-4"></i>
                      </div>
                      <div class="h-2 w-2/3 bg-gray-800 mb-2 rounded-sm"></div>
                      <div class="space-y-1">
                          <div class="h-1 w-full bg-gray-100"></div>
                          <div class="h-1 w-full bg-gray-100"></div>
                          <div class="h-1 w-full bg-gray-100"></div>
                      </div>
                      <div class="mt-auto pt-2 border-t border-gray-100">
                          <div class="px-1 py-0.5 bg-green-100 text-green-700 text-[8px] font-bold rounded text-center">APPROVED</div>
                      </div>
                  </div>
                  <div class="absolute -right-3 -bottom-3 bg-green-500 text-white rounded-full p-2 shadow-xl scale-0 animate-[pop_0.5s_ease-out_1s_forwards]">
                      <i class="fas fa-check w-4 h-4"></i>
                  </div>
              </div>
          </div>
          <style>@keyframes pop { to { transform: scale(1); } }</style>`
        setTimeout(() => {
            const el = document.getElementById('final-doc-anim')
            if(el) el.classList.remove('scale-90', 'opacity-0')
        }, 100)
      }

      visualStage.value.innerHTML = content
    }

    const playStage = async (stageIndex) => {
      if (animationStopped) return
      
      // If sequence finished but still loading, show "Almost done" state
      if (stageIndex >= scenario.length) {
        if (props.loading) {
          await renderLogEntry({ type: 'info', cn: "正在进行最终优化...", tc: "正在進行最終優化...", fr: "Optimisation finale..." })
          // Loop wait state
          const waitMessages = [
            { type: 'data', cn: "等待生成结果返回...", tc: "等待生成結果返回...", fr: "En attente des résultats..." },
            { type: 'info', cn: "任务即将完成，请稍候...", tc: "任務即將完成，請稍候...", fr: "Tâche presque terminée..." }
          ]
          let i = 0
          while (props.loading && !animationStopped) {
            await new Promise(r => setTimeout(r, 2000))
            if (!props.loading || animationStopped) break
            await renderLogEntry(waitMessages[i % 2])
            i++
          }
        }
        return
      }

      const stage = scenario[stageIndex]
      currentStageIndex.value = stageIndex
      currentStageTitle.value = stage.title
      currentStageSubtitle.value = stage.subtitle
      
      renderVisual(stage.visual)

      const randomDuration = BASE_STAGE_DURATION + (Math.random() * 1500 - 500)
      const logInterval = randomDuration / stage.logs.length

      for (let i = 0; i < stage.logs.length; i++) {
        if (!props.loading) {
          animationStopped = true
          return // Stop if loading finished early
        }
        
        const log = stage.logs[i]
        await renderLogEntry(log)

        const targetScore = ((stageIndex * 4 + i) / (scenario.length * 4)) * 98
        confidenceScore.value = (targetScore + Math.random()).toFixed(1)

        let pauseTime = logInterval * 0.8
        if (log.type === 'warn') pauseTime += 500
        
        await new Promise(r => setTimeout(r, pauseTime))
      }

      progress.value = ((stageIndex + 1) / scenario.length) * 100
      
      playStage(stageIndex + 1)
    }

    const getDotClass = (index) => {
      if (index === currentStageIndex.value) return 'bg-black scale-125'
      if (index < currentStageIndex.value) return 'bg-black scale-125' // Completed dots also dark
      return 'bg-gray-300'
    }

    const getLogColor = (type) => {
      if(type === 'info') return 'bg-blue-500'
      if(type === 'warn') return 'bg-amber-500'
      if(type === 'success') return 'bg-green-500'
      if(type === 'data') return 'bg-purple-500'
      return 'bg-gray-400'
    }

    const getLogTextColor = (type) => {
      if(type === 'info') return 'text-blue-900'
      if(type === 'warn') return 'text-amber-900'
      if(type === 'success') return 'text-green-900'
      if(type === 'data') return 'text-purple-900'
      return 'text-gray-800'
    }

    onMounted(() => {
      initBackground()
      
      clockInterval = setInterval(() => {
        const now = new Date()
        sysClock.value = now.toLocaleTimeString('en-US', {hour12: false})
        const realElapsed = (Date.now() - globalStartTime) / 1000
        const jitter = (Math.random() * 0.05).toFixed(2)
        if(realElapsed < 60) { // Keep updating a bit longer
            timerDisplay.value = (realElapsed + parseFloat(jitter)).toFixed(2) + 's'
        }
      }, 50)

      setTimeout(() => {
        playStage(0)
      }, 500)
    })

    onUnmounted(() => {
      animationStopped = true
      if (clockInterval) clearInterval(clockInterval)
    })

    return {
      jargonContainer,
      visualStage,
      logContainerRef,
      logs,
      currentStageTitle,
      currentStageSubtitle,
      processId,
      confidenceScore,
      sysClock,
      timerDisplay,
      progress,
      getDotClass,
      getLogColor,
      getLogTextColor,
      isProcessIdHighlight
    }
  }
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Inter:wght@400;600;800&family=Noto+Sans+SC:wght@400;700&family=Noto+Sans+TC:wght@400&display=swap');

/* Basic setup overrides */
.glass-panel {
  background: rgba(255, 255, 255, 0.65);
  backdrop-filter: blur(16px);
  border: 1px solid rgba(0, 0, 0, 0.08);
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.04);
}

.log-entry-enter {
  animation: slideUp 0.3s cubic-bezier(0.2, 0.8, 0.2, 1) forwards;
  opacity: 0;
  transform: translateY(10px);
}

@keyframes slideUp {
  to { opacity: 1; transform: translateY(0); }
}

.scanline {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: linear-gradient(to bottom, transparent 50%, rgba(0, 0, 0, 0.02) 51%);
  background-size: 100% 4px;
  pointer-events: none;
  z-index: 20;
}

@keyframes nodePulse {
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.1); opacity: 0.8; }
}

:deep(.jargon-float) {
  position: absolute;
  white-space: nowrap;
  opacity: 0.04;
  font-weight: 900;
  font-size: 3rem;
  color: #111;
  animation: floatLeft 30s linear infinite;
  pointer-events: none;
  z-index: 0;
}

@keyframes floatLeft {
  from { transform: translateX(100vw); }
  to { transform: translateX(-100%); }
}

.no-scrollbar::-webkit-scrollbar { display: none; }
.no-scrollbar { -ms-overflow-style: none; scrollbar-width: none; }
</style>
