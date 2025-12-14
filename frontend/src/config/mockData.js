// 模拟数据配置文件

// 十大品类定义
export const CATEGORIES = [
  '美妆护肤',
  '消费电子',
  '食品饮料',
  '母婴用品',
  '家居生活',
  '服饰时尚',
  '运动户外',
  '汽车出行',
  '金融理财',
  '医疗健康'
];

// 品类与关键词映射（用于匹配）
export const KEYWORD_MAPPING = {
  '美妆护肤': ['口红', '粉底', '防晒', '护肤', '美白', '面膜', '化妆品'],
  '消费电子': ['手机', '耳机', '电脑', '笔记本', '相机', '智能手表', '键盘', 'AI'],
  '食品饮料': ['咖啡', '奶茶', '零食', '饮料', '酒', '牛奶', '巧克力'],
  '母婴用品': ['奶粉', '纸尿裤', '婴儿车', '玩具', '孕妇', '童装'],
  '家居生活': ['沙发', '床', '灯具', '收纳', '厨房', '家具', '装修'],
  '服饰时尚': ['连衣裙', '外套', '鞋子', '包包', '珠宝', '手表', '潮流'],
  '运动户外': ['跑步', '瑜伽', '露营', '帐篷', '登山', '滑雪', '运动鞋'],
  '汽车出行': ['汽车', '电动车', 'SUV', '轿车', '轮胎', '保养', '导航'],
  '金融理财': ['股票', '基金', '保险', '理财', '贷款', '信用卡'],
  '医疗健康': ['感冒', '维生素', '保健品', '体检', '药品', '口罩']
};

// 默认品类
export const DEFAULT_CATEGORY = '消费电子';

// 信源数据配置 (每个品类的信源占比)
export const SOURCE_DATA = {
  '美妆护肤': [
    { name: '小红书', value: 45, color: '#FF2442' },
    { name: '微博', value: 20, color: '#E6162D' },
    { name: '抖音', value: 15, color: '#000000' },
    { name: '微信公众号', value: 10, color: '#07C160' },
    { name: '知乎', value: 5, color: '#0084FF' },
    { name: '百度', value: 5, color: '#2932E1' }
  ],
  '消费电子': [
    { name: '知乎', value: 30, color: '#0084FF' },
    { name: 'Bilibili', value: 25, color: '#00A1D6' },
    { name: '什么值得买', value: 15, color: '#E2231A' },
    { name: '微博', value: 10, color: '#E6162D' },
    { name: '百度', value: 10, color: '#2932E1' },
    { name: '今日头条', value: 10, color: '#EA4245' }
  ],
  '食品饮料': [
    { name: '小红书', value: 35, color: '#FF2442' },
    { name: '大众点评', value: 25, color: '#F66F08' },
    { name: '抖音', value: 20, color: '#000000' },
    { name: '微博', value: 10, color: '#E6162D' },
    { name: '下厨房', value: 10, color: '#F15642' }
  ],
  '母婴用品': [
    { name: '宝宝树', value: 30, color: '#FF6B81' },
    { name: '小红书', value: 25, color: '#FF2442' },
    { name: '知乎', value: 15, color: '#0084FF' },
    { name: '微信群/私域', value: 20, color: '#07C160' },
    { name: '京东评价', value: 10, color: '#E1251B' }
  ],
  // ... 其他品类可以使用默认配置或者复制上述结构
  'default': [
    { name: '百度搜索', value: 30, color: '#2932E1' },
    { name: '知乎问答', value: 20, color: '#0084FF' },
    { name: '微信公众号', value: 15, color: '#07C160' },
    { name: '今日头条', value: 15, color: '#EA4245' },
    { name: '新浪微博', value: 10, color: '#E6162D' },
    { name: '小红书', value: 10, color: '#FF2442' }
  ]
};

// 模拟搜索量数据 (GEO Search Volume)
export const SEARCH_VOLUME_DATA = {
  'AI': 12500000,
  '手机': 8500000,
  '防晒': 5200000,
  '露营': 3800000,
  '咖啡': 6400000,
  // 品类数据
  '美妆护肤': 15000000,
  '消费电子': 25000000,
  '食品饮料': 18000000,
  '母婴用品': 8000000,
  '家居生活': 12000000,
  '服饰时尚': 22000000,
  '运动户外': 9500000,
  '汽车出行': 30000000,
  '金融理财': 15000000,
  '医疗健康': 28000000,
  '默认': 1000000
};

// 模拟Tracking数据 (随时间变化的指数)
// 生成最近12个月的数据
const months = ['1月', '2月', '3月', '4月', '5月', '6月', '7月', '8月', '9月', '10月', '11月', '12月'];

export const TRACKING_DATA = {
  'AI': {
    labels: months,
    data: [45, 52, 68, 85, 92, 88, 90, 95, 98, 100, 96, 99],
    trend: '+125%'
  },
  '手机': {
    labels: months,
    data: [70, 65, 75, 72, 78, 85, 80, 82, 95, 90, 88, 85],
    trend: '+21%'
  },
  // 品类数据
  '美妆护肤': { labels: months, data: [60, 65, 75, 80, 85, 95, 90, 88, 92, 96, 98, 95], trend: '+58%' },
  '消费电子': { labels: months, data: [70, 72, 75, 78, 82, 90, 88, 92, 95, 98, 100, 96], trend: '+37%' },
  '食品饮料': { labels: months, data: [55, 58, 62, 65, 70, 75, 80, 85, 82, 88, 90, 92], trend: '+67%' },
  '母婴用品': { labels: months, data: [65, 68, 70, 72, 75, 78, 80, 82, 85, 88, 90, 92], trend: '+41%' },
  '家居生活': { labels: months, data: [50, 52, 55, 58, 60, 65, 70, 75, 80, 85, 88, 90], trend: '+80%' },
  '服饰时尚': { labels: months, data: [60, 62, 65, 70, 75, 80, 85, 90, 92, 95, 98, 100], trend: '+66%' },
  '运动户外': { labels: months, data: [45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 98], trend: '+117%' },
  '汽车出行': { labels: months, data: [75, 78, 80, 82, 85, 88, 90, 92, 95, 98, 99, 100], trend: '+33%' },
  '金融理财': { labels: months, data: [60, 62, 65, 68, 70, 72, 75, 78, 80, 82, 85, 88], trend: '+46%' },
  '医疗健康': { labels: months, data: [80, 82, 85, 88, 90, 92, 95, 98, 99, 100, 98, 96], trend: '+20%' },
  '默认': {
    labels: months,
    data: [50, 55, 53, 58, 62, 65, 60, 68, 72, 75, 70, 78],
    trend: '+56%'
  }
};

// 工具函数：根据关键词获取品类
export const getCategoryByKeyword = (keyword) => {
  if (!keyword) return DEFAULT_CATEGORY;
  
  for (const [category, keywords] of Object.entries(KEYWORD_MAPPING)) {
    if (keywords.some(k => keyword.includes(k))) {
      return category;
    }
  }
  
  // 如果没匹配到，简单根据哈希值分配一个，保证同一个词每次分配的一样
  let hash = 0;
  for (let i = 0; i < keyword.length; i++) {
    hash = ((hash << 5) - hash) + keyword.charCodeAt(i);
    hash = hash & hash;
  }
  const index = Math.abs(hash) % CATEGORIES.length;
  return CATEGORIES[index];
};

// 工具函数：获取信源数据
export const getSourceData = (category) => {
  return SOURCE_DATA[category] || SOURCE_DATA['default'];
};

// 工具函数：获取搜索量
export const getSearchVolume = (keyword) => {
  // 优先完全匹配
  if (SEARCH_VOLUME_DATA[keyword]) return SEARCH_VOLUME_DATA[keyword];
  
  // 其次模糊匹配
  for (const k of Object.keys(SEARCH_VOLUME_DATA)) {
    if (keyword.includes(k)) return SEARCH_VOLUME_DATA[k];
  }
  
  // 随机生成一个 10w - 500w 的数字
  let hash = 0;
  for (let i = 0; i < keyword.length; i++) {
    hash = ((hash << 5) - hash) + keyword.charCodeAt(i);
    hash = hash & hash;
  }
  return (Math.abs(hash) % 4900000) + 100000;
};

// 工具函数：获取Tracking数据
export const getTrackingData = (keyword) => {
  // 优先完全匹配
  if (TRACKING_DATA[keyword]) return TRACKING_DATA[keyword];
  
  // 其次模糊匹配
  for (const k of Object.keys(TRACKING_DATA)) {
    if (keyword.includes(k)) return TRACKING_DATA[k];
  }
  
  // 生成随机曲线
  const data = [];
  let prev = 50;
  for (let i = 0; i < 12; i++) {
    const change = (Math.random() - 0.4) * 20; // -8 to +12
    let val = prev + change;
    val = Math.max(10, Math.min(100, val));
    data.push(Math.round(val));
    prev = val;
  }
  
  return {
    labels: months,
    data: data,
    trend: (data[11] > data[0] ? '+' : '') + Math.round(((data[11] - data[0]) / data[0]) * 100) + '%'
  };
};

