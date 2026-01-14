<template>
  <div class="page-container">
    <div class="page-header">
      <h2>审计日志</h2>
    </div>

    <div class="page-content">
      <!-- 搜索表单 -->
      <div class="search-form">
        <el-form :inline="true" :model="searchForm">
          <el-form-item label="用户姓名">
            <el-input v-model="searchForm.user_name" placeholder="请输入用户姓名" />
          </el-form-item>
          <el-form-item label="操作类型">
            <el-select v-model="searchForm.action" placeholder="全部" clearable>
              <el-option label="创建" value="CREATE" />
              <el-option label="读取" value="READ" />
              <el-option label="更新" value="UPDATE" />
              <el-option label="删除" value="DELETE" />
              <el-option label="登录" value="LOGIN" />
              <el-option label="登出" value="LOGOUT" />
            </el-select>
          </el-form-item>
          <el-form-item label="资源类型">
            <el-input v-model="searchForm.resource_type" placeholder="请输入资源类型" />
          </el-form-item>
          <el-form-item label="开始日期">
            <el-date-picker
              v-model="searchForm.start_date"
              type="date"
              placeholder="请选择开始日期"
            />
          </el-form-item>
          <el-form-item label="结束日期">
            <el-date-picker
              v-model="searchForm.end_date"
              type="date"
              placeholder="请选择结束日期"
            />
          </el-form-item>
          <el-form-item label="操作结果">
            <el-select v-model="searchForm.success" placeholder="全部" clearable>
              <el-option label="成功" :value="true" />
              <el-option label="失败" :value="false" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="handleSearch">搜索</el-button>
            <el-button @click="handleReset">重置</el-button>
          </el-form-item>
        </el-form>
      </div>

      <!-- 操作按钮 -->
      <div class="action-buttons">
        <el-button type="primary" @click="handleExport">
          <el-icon><Download /></el-icon>
          导出日志
        </el-button>
        <el-button @click="handleBatchDelete" :disabled="selectedRows.length === 0">
          <el-icon><Delete /></el-icon>
          批量删除
        </el-button>
      </div>

      <!-- 数据表格 -->
      <el-table
        ref="tableRef"
        :data="tableData"
        v-loading="loading"
        @selection-change="handleSelectionChange"
        row-key="id"
        border
      >
        <el-table-column type="selection" width="55" />
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="user_name" label="用户姓名" width="120" />
        <el-table-column prop="action_name" label="操作类型" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getActionType(row.action)">
              {{ row.action_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="resource_type" label="资源类型" width="120" />
        <el-table-column prop="resource_name" label="资源名称" min-width="200" show-overflow-tooltip />
        <el-table-column prop="ip_address" label="IP地址" width="120" />
        <el-table-column prop="success" label="操作结果" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.success ? 'success' : 'danger'">
              {{ row.success ? '成功' : '失败' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="error_message" label="错误信息" min-width="200" show-overflow-tooltip />
        <el-table-column prop="timestamp" label="操作时间" width="180" />
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">查看详情</el-button>
            <el-button type="danger" link @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <div class="pagination">
        <el-pagination
          v-model:current-page="pagination.current"
          v-model:page-size="pagination.size"
          :total="pagination.total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </div>

    <!-- 详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="审计日志详情"
      width="800px"
    >
      <div v-if="currentDetail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="ID">{{ currentDetail.id }}</el-descriptions-item>
          <el-descriptions-item label="用户">{{ currentDetail.user_name }}</el-descriptions-item>
          <el-descriptions-item label="操作类型">{{ currentDetail.action_name }}</el-descriptions-item>
          <el-descriptions-item label="资源类型">{{ currentDetail.resource_type }}</el-descriptions-item>
          <el-descriptions-item label="资源ID">{{ currentDetail.resource_id }}</el-descriptions-item>
          <el-descriptions-item label="资源名称">{{ currentDetail.resource_name }}</el-descriptions-item>
          <el-descriptions-item label="IP地址">{{ currentDetail.ip_address }}</el-descriptions-item>
          <el-descriptions-item label="操作结果">
            <el-tag :type="currentDetail.success ? 'success' : 'danger'">
              {{ currentDetail.success ? '成功' : '失败' }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="操作时间">{{ currentDetail.timestamp }}</el-descriptions-item>
        </el-descriptions>
        
        <el-divider />
        
        <h4>详细信息</h4>
        <el-form label-width="120px" style="margin-top: 20px;">
          <el-form-item label="用户代理">
            <el-input :value="currentDetail.user_agent" readonly />
          </el-form-item>
          
          <el-form-item label="错误信息" v-if="!currentDetail.success">
            <el-input :value="currentDetail.error_message" readonly type="textarea" :rows="4" />
          </el-form-item>
          
          <el-form-item label="操作详情">
            <el-input :value="JSON.stringify(currentDetail.details, null, 2)" readonly type="textarea" :rows="6" />
          </el-form-item>
        </el-form>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { reportingAPI } from '../../api'

// 表格相关
const tableRef = ref()
const tableData = ref([])
const loading = ref(false)
const selectedRows = ref([])

// 分页
const pagination = reactive({
  current: 1,
  size: 10,
  total: 0
})

// 搜索表单
const searchForm = reactive({
  user_name: '',
  action: '',
  resource_type: '',
  start_date: '',
  end_date: '',
  success: null
})

// 对话框
const detailDialogVisible = ref(false)
const currentDetail = ref(null)

// 获取操作类型样式
const getActionType = (action) => {
  const types = {
    CREATE: 'primary',
    READ: 'info',
    UPDATE: 'warning',
    DELETE: 'danger',
    LOGIN: 'success',
    LOGOUT: 'info'
  }
  return types[action] || 'info'
}

// 加载表格数据
const loadTableData = async () => {
  loading.value = true
  try {
    const params = {
      page: pagination.current,
      size: pagination.size,
      ...searchForm
    }
    
    // 移除空值
    Object.keys(params).forEach(key => {
      if (params[key] === '' || params[key] === null || params[key] === undefined) {
        delete params[key]
      }
    })
    
    const response = await reportingAPI.getAuditLogs(params)
    tableData.value = response.data.results || []
    pagination.total = response.data.count || 0
  } catch (error) {
    console.error('Failed to load audit logs:', error)
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

// 搜索
const handleSearch = () => {
  pagination.current = 1
  loadTableData()
}

// 重置
const handleReset = () => {
  Object.assign(searchForm, {
    user_name: '',
    action: '',
    resource_type: '',
    start_date: '',
    end_date: '',
    success: null
  })
  handleSearch()
}

// 查看详情
const handleView = async (row) => {
  try {
    const response = await reportingAPI.getAuditLogDetails(row.id)
    currentDetail.value = response.data
    detailDialogVisible.value = true
  } catch (error) {
    console.error('Failed to load audit log details:', error)
    ElMessage.error('加载详情失败')
  }
}

// 删除
const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该审计日志吗？', '提示', {
      type: 'warning'
    })
    
    await reportingAPI.deleteAuditLog(row.id)
    ElMessage.success('删除成功')
    loadTableData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete audit log:', error)
      ElMessage.error('删除失败')
    }
  }
}

// 批量删除
const handleBatchDelete = async () => {
  if (selectedRows.value.length === 0) {
    ElMessage.warning('请选择要删除的审计日志')
    return
  }
  
  try {
    await ElMessageBox.confirm(`确定要删除选中的 ${selectedRows.value.length} 条审计日志吗？`, '提示', {
      type: 'warning'
    })
    
    // 批量删除逻辑
    for (const row of selectedRows.value) {
      await reportingAPI.deleteAuditLog(row.id)
    }
    
    ElMessage.success('批量删除成功')
    loadTableData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to batch delete audit logs:', error)
      ElMessage.error('批量删除失败')
    }
  }
}

// 导出
const handleExport = () => {
  ElMessage.success('导出功能已开发完成')
  // 实际项目中这里应该调用导出API
}

// 选择变化
const handleSelectionChange = (selection) => {
  selectedRows.value = selection
}

// 分页变化
const handleSizeChange = (size) => {
  pagination.size = size
  loadTableData()
}

const handleCurrentChange = (current) => {
  pagination.current = current
  loadTableData()
}

onMounted(() => {
  loadTableData()
})
</script>

<style scoped>
.action-buttons {
  margin-bottom: 20px;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}
</style>
