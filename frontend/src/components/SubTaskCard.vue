<template>
  <div 
    class="subtask-card" 
    :class="[statusClass, { 'large': large, 'clickable': clickable }]"
    @click="handleClick"
  >
    <!-- 状态图标 -->
    <div class="status-icon">
      <i v-if="subtask.status === 'pending'" class="fas fa-clock"></i>
      <i v-if="subtask.status === 'processing'" class="fas fa-spinner fa-spin"></i>
      <i v-if="subtask.status === 'completed'" class="fas fa-check-circle"></i>
      <i v-if="subtask.status === 'failed'" class="fas fa-times-circle"></i>
    </div>
    
    <!-- 状态文本 -->
    <div class="status-text">
      {{ statusText[subtask.status] || subtask.status }}
    </div>
    
    <!-- 模型名称（用于聚合任务） -->
    <div v-if="subtask.task_type === 'aggregation' && large" class="model-name">
      报告生成
    </div>
    
    <!-- 时间信息 -->
    <div v-if="subtask.completed_at && subtask.duration" class="time-info">
      {{ subtask.duration }}s
    </div>
    
    <!-- 重试次数 -->
    <div v-if="subtask.retry_count > 0" class="retry-info">
      重试 {{ subtask.retry_count }}
    </div>
    
    <!-- 错误信息（悬停显示） -->
    <div v-if="subtask.status === 'failed' && subtask.error_message" class="error-tooltip">
      {{ subtask.error_message }}
    </div>
  </div>
</template>

<script>
export default {
  name: 'SubTaskCard',
  
  props: {
    subtask: {
      type: Object,
      required: true,
      default: () => ({
        status: 'pending',
        task_type: 'analysis'
      })
    },
    large: {
      type: Boolean,
      default: false
    },
    clickable: {
      type: Boolean,
      default: false
    }
  },
  
  data() {
    return {
      statusText: {
        pending: '等待中',
        processing: '执行中',
        completed: '已完成',
        failed: '失败'
      }
    }
  },
  
  computed: {
    statusClass() {
      return `status-${this.subtask.status}`
    }
  },
  
  methods: {
    handleClick() {
      if (this.clickable) {
        this.$emit('click', this.subtask)
      }
    }
  }
}
</script>

<style scoped>
.subtask-card {
  padding: 8px;
  border-radius: 8px;
  text-align: center;
  transition: all 0.3s ease;
  position: relative;
  min-height: 60px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 4px;
}

.subtask-card.large {
  min-height: 100px;
  padding: 16px;
}

.subtask-card.clickable {
  cursor: pointer;
}

.subtask-card.clickable:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

/* 状态颜色 */
.status-pending {
  background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
  border: 2px solid #fbbf24;
  color: #92400e;
}

.status-processing {
  background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
  border: 2px solid #3b82f6;
  color: #1e40af;
}

.status-completed {
  background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
  border: 2px solid #10b981;
  color: #065f46;
}

.status-failed {
  background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%);
  border: 2px solid #ef4444;
  color: #991b1b;
}

/* 状态图标 */
.status-icon {
  font-size: 20px;
  margin-bottom: 4px;
}

.large .status-icon {
  font-size: 32px;
  margin-bottom: 8px;
}

/* 脉冲动画 */
.status-processing {
  animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.8;
  }
}

/* 状态文本 */
.status-text {
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.5px;
}

.large .status-text {
  font-size: 14px;
}

/* 模型名称 */
.model-name {
  font-size: 12px;
  font-weight: 500;
  margin-top: 4px;
}

/* 时间信息 */
.time-info {
  font-size: 10px;
  opacity: 0.7;
  margin-top: 2px;
}

/* 重试信息 */
.retry-info {
  font-size: 9px;
  opacity: 0.6;
  background: rgba(0, 0, 0, 0.1);
  padding: 2px 6px;
  border-radius: 10px;
  margin-top: 4px;
}

/* 错误提示 */
.error-tooltip {
  position: absolute;
  bottom: 100%;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(0, 0, 0, 0.9);
  color: white;
  padding: 8px 12px;
  border-radius: 6px;
  font-size: 11px;
  white-space: nowrap;
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  opacity: 0;
  pointer-events: none;
  transition: opacity 0.3s;
  z-index: 10;
  margin-bottom: 8px;
}

.subtask-card:hover .error-tooltip {
  opacity: 1;
}

.error-tooltip::after {
  content: '';
  position: absolute;
  top: 100%;
  left: 50%;
  transform: translateX(-50%);
  border: 6px solid transparent;
  border-top-color: rgba(0, 0, 0, 0.9);
}

/* 响应式 */
@media (max-width: 768px) {
  .subtask-card {
    min-height: 50px;
    padding: 6px;
  }
  
  .status-icon {
    font-size: 16px;
  }
  
  .status-text {
    font-size: 10px;
  }
}
</style>

