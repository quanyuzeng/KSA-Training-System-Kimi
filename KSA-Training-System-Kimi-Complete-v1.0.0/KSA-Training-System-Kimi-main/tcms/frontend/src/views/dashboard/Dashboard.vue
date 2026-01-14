<template>
  <div class="dashboard">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stat-cards">
      <el-col :xs="24" :sm="12" :md="6" v-for="card in statCards" :key="card.title">
        <el-card class="stat-card" shadow="hover">
          <div class="stat-card-content">
            <el-icon :size="48" :color="card.color">
              <component :is="card.icon" />
            </el-icon>
            <div class="stat-card-info">
              <div class="stat-card-title">{{ card.title }}</div>
              <div class="stat-card-value">{{ card.value }}</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" class="chart-section">
      <el-col :xs="24" :lg="12">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>培训完成率趋势</span>
              <el-date-picker
                v-model="trainingDateRange"
                type="daterange"
                range-separator="至"
                start-placeholder="开始日期"
                end-placeholder="结束日期"
                size="small"
                style="width: 240px"
              />
            </div>
          </template>
          <div ref="trainingChart" class="chart-container"></div>
        </el-card>
      </el-col>
      
      <el-col :xs="24" :lg="12">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>考试成绩分布</span>
              <el-select v-model="examFilter" size="small" style="width: 120px">
                <el-option label="全部考试" value="all" />
                <el-option label="本月" value="month" />
                <el-option label="本周" value="week" />
              </el-select>
            </div>
          </template>
          <div ref="examChart" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 快捷操作和待办事项 -->
    <el-row :gutter="20" class="bottom-section">
      <el-col :xs="24" :lg="12">
        <el-card class="quick-actions">
          <template #header>
            <span>快捷操作</span>
          </template>
          <el-row :gutter="20">
            <el-col :span="8" v-for="action in quickActions" :key="action.title">
              <div class="quick-action-item" @click="handleQuickAction(action)">
                <el-icon :size="32" :color="action.color">
                  <component :is="action.icon" />
                </el-icon>
                <span>{{ action.title }}</span>
              </div>
            </el-col>
          </el-row>
        </el-card>
      </el-col>
      
      <el-col :xs="24" :lg="12">
        <el-card class="todo-list">
          <template #header>
            <span>待办事项</span>
            <el-badge :value="todoCount" class="todo-badge" />
          </template>
          <el-timeline>
            <el-timeline-item
              v-for="todo in todoList"
              :key="todo.id"
              :timestamp="todo.timestamp"
              :type="todo.type"
            >
              {{ todo.content }}
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { courseAPI, examAPI, trainingAPI } from '../../api'

const router = useRouter()

// 统计数据
const statCards = ref([
  { title: '总课程数', value: '0', icon: 'Notebook', color: '#409EFF' },
  { title: '培训人数', value: '0', icon: 'User', color: '#67C23A' },
  { title: '考试次数', value: '0', icon: 'EditPen', color: '#E6A23C' },
  { title: '证书数量', value: '0', icon: 'Certificate', color: '#909399' }
])

// 图表相关
const trainingChart = ref()
const examChart = ref()
let trainingChartInstance = null
let examChartInstance = null

const trainingDateRange = ref([])
const examFilter = ref('all')

// 快捷操作
const quickActions = ref([
  { title: '新增课程', icon: 'Plus', color: '#409EFF', action: 'course' },
  { title: '创建培训', icon: 'Calendar', color: '#67C23A', action: 'training' },
  { title: '安排考试', icon: 'Edit', color: '#E6A23C', action: 'exam' },
  { title: '能力评估', icon: 'Star', color: '#909399', action: 'assessment' }
])

// 待办事项
const todoCount = ref(3)
const todoList = ref([
  { id: 1, content: '审批新的培训计划', timestamp: '2024-01-15', type: 'warning' },
  { id: 2, content: '发布下月培训课程', timestamp: '2024-01-16', type: 'primary' },
  { id: 3, content: '审核员工能力评估', timestamp: '2024-01-17', type: 'info' }
])

// 初始化图表
const initCharts = () => {
  // 培训完成率趋势图
  trainingChartInstance = echarts.init(trainingChart.value)
  const trainingOption = {
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: ['完成率', '参与人数']
    },
    xAxis: {
      type: 'category',
      data: ['1月', '2月', '3月', '4月', '5月', '6月']
    },
    yAxis: [
      {
        type: 'value',
        name: '完成率(%)',
        min: 0,
        max: 100
      },
      {
        type: 'value',
        name: '参与人数',
        min: 0
      }
    ],
    series: [
      {
        name: '完成率',
        type: 'line',
        yAxisIndex: 0,
        data: [85, 88, 92, 89, 94, 96],
        itemStyle: { color: '#409EFF' }
      },
      {
        name: '参与人数',
        type: 'bar',
        yAxisIndex: 1,
        data: [120, 132, 101, 134, 90, 230],
        itemStyle: { color: '#67C23A' }
      }
    ]
  }
  trainingChartInstance.setOption(trainingOption)

  // 考试成绩分布图
  examChartInstance = echarts.init(examChart.value)
  const examOption = {
    tooltip: {
      trigger: 'item'
    },
    legend: {
      orient: 'vertical',
      left: 'left'
    },
    series: [
      {
        name: '成绩分布',
        type: 'pie',
        radius: '50%',
        data: [
          { value: 35, name: '优秀(90-100分)', itemStyle: { color: '#67C23A' } },
          { value: 45, name: '良好(80-89分)', itemStyle: { color: '#409EFF' } },
          { value: 15, name: '及格(60-79分)', itemStyle: { color: '#E6A23C' } },
          { value: 5, name: '不及格(0-59分)', itemStyle: { color: '#F56C6C' } }
        ],
        emphasis: {
          itemStyle: {
            shadowBlur: 10,
            shadowOffsetX: 0,
            shadowColor: 'rgba(0, 0, 0, 0.5)'
          }
        }
      }
    ]
  }
  examChartInstance.setOption(examOption)
}

// 加载统计数据
const loadStatistics = async () => {
  try {
    // 这里可以调用实际的API获取统计数据
    // 暂时使用模拟数据
    statCards.value = [
      { title: '总课程数', value: '156', icon: 'Notebook', color: '#409EFF' },
      { title: '培训人数', value: '1,234', icon: 'User', color: '#67C23A' },
      { title: '考试次数', value: '892', icon: 'EditPen', color: '#E6A23C' },
      { title: '证书数量', value: '567', icon: 'Certificate', color: '#909399' }
    ]
  } catch (error) {
    console.error('Failed to load statistics:', error)
  }
}

// 处理快捷操作
const handleQuickAction = (action) => {
  switch (action.action) {
    case 'course':
      router.push('/courses')
      break
    case 'training':
      router.push('/training-plans')
      break
    case 'exam':
      router.push('/exams')
      break
    case 'assessment':
      router.push('/assessments')
      break
  }
}

// 响应式图表
const handleResize = () => {
  if (trainingChartInstance) {
    trainingChartInstance.resize()
  }
  if (examChartInstance) {
    examChartInstance.resize()
  }
}

onMounted(() => {
  loadStatistics()
  initCharts()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  if (trainingChartInstance) {
    trainingChartInstance.dispose()
  }
  if (examChartInstance) {
    examChartInstance.dispose()
  }
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.dashboard {
  padding: 20px;
}

.stat-cards {
  margin-bottom: 20px;
}

.stat-card {
  margin-bottom: 20px;
  transition: transform 0.3s;
}

.stat-card:hover {
  transform: translateY(-5px);
}

.stat-card-content {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px;
}

.stat-card-info {
  text-align: right;
}

.stat-card-title {
  font-size: 14px;
  color: #909399;
  margin-bottom: 8px;
}

.stat-card-value {
  font-size: 24px;
  font-weight: bold;
  color: #303133;
}

.chart-section {
  margin-bottom: 20px;
}

.chart-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.chart-container {
  height: 300px;
}

.bottom-section {
  margin-bottom: 20px;
}

.quick-actions {
  margin-bottom: 20px;
}

.quick-action-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px;
  cursor: pointer;
  border-radius: 8px;
  transition: background-color 0.3s;
}

.quick-action-item:hover {
  background-color: #f5f7fa;
}

.quick-action-item span {
  margin-top: 10px;
  font-size: 14px;
  color: #606266;
}

.todo-list {
  margin-bottom: 20px;
}

.todo-badge {
  margin-left: 10px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .dashboard {
    padding: 10px;
  }
  
  .chart-container {
    height: 250px;
  }
  
  .quick-action-item {
    padding: 15px;
  }
}
</style>
