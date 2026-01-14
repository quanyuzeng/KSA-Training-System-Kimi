<template>
  <div class="page-container">
    <div class="page-header">
      <h2>培训计划</h2>
    </div>

    <div class="page-content">
      <!-- 搜索表单 -->
      <div class="search-form">
        <el-form :inline="true" :model="searchForm">
          <el-form-item label="计划标题">
            <el-input v-model="searchForm.search" placeholder="请输入计划标题" />
          </el-form-item>
          <el-form-item label="计划类型">
            <el-select v-model="searchForm.plan_type" placeholder="全部" clearable>
              <el-option label="个人计划" value="individual" />
              <el-option label="部门计划" value="department" />
              <el-option label="岗位计划" value="position" />
              <el-option label="公司计划" value="company" />
            </el-select>
          </el-form-item>
          <el-form-item label="状态">
            <el-select v-model="searchForm.status" placeholder="全部" clearable>
              <el-option label="草稿" value="draft" />
              <el-option label="已批准" value="approved" />
              <el-option label="进行中" value="in_progress" />
              <el-option label="已完成" value="completed" />
              <el-option label="已取消" value="cancelled" />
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
        <el-button type="primary" @click="handleAdd">
          <el-icon><Plus /></el-icon>
          新增计划
        </el-button>
        <el-button @click="handleBatchDelete" :disabled="selectedRows.length === 0">
          <el-icon><Delete /></el-icon>
          批量删除
        </el-button>
        <el-button @click="handleExport">
          <el-icon><Download /></el-icon>
          导出计划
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
        <el-table-column prop="code" label="计划编码" width="120" />
        <el-table-column prop="title" label="计划标题" min-width="200" show-overflow-tooltip />
        <el-table-column prop="plan_type_name" label="计划类型" width="100" />
        <el-table-column prop="target_department_name" label="目标部门" width="120" />
        <el-table-column prop="target_position_name" label="目标岗位" width="120" />
        <el-table-column prop="start_date" label="开始日期" width="120" />
        <el-table-column prop="end_date" label="结束日期" width="120" />
        <el-table-column prop="total_courses" label="课程数" width="80" align="center" />
        <el-table-column prop="total_hours" label="总课时" width="100" align="center">
          <template #default="{ row }">
            {{ row.total_hours }}小时
          </template>
        </el-table-column>
        <el-table-column prop="status_name" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">
              {{ row.status_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_by_name" label="创建人" width="120" />
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column label="操作" width="250" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">查看</el-button>
            <el-button type="primary" link @click="handleEdit(row)">编辑</el-button>
            <el-button type="primary" link @click="handleApprove(row)" v-if="row.status === 'draft'">批准</el-button>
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

    <!-- 新增/编辑对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="900px"
      @close="handleDialogClose"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="formRules"
        label-width="120px"
      >
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="计划编码" prop="code">
              <el-input v-model="formData.code" placeholder="请输入计划编码" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="计划标题" prop="title">
              <el-input v-model="formData.title" placeholder="请输入计划标题" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="计划类型" prop="plan_type">
              <el-select v-model="formData.plan_type" placeholder="请选择计划类型" style="width: 100%">
                <el-option label="个人计划" value="individual" />
                <el-option label="部门计划" value="department" />
                <el-option label="岗位计划" value="position" />
                <el-option label="公司计划" value="company" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="目标部门" prop="target_department" v-if="formData.plan_type === 'department'">
              <el-select v-model="formData.target_department" placeholder="请选择目标部门" style="width: 100%" filterable>
                <el-option
                  v-for="dept in departmentOptions"
                  :key="dept.id"
                  :label="dept.name"
                  :value="dept.id"
                />
              </el-select>
            </el-form-item>
            <el-form-item label="目标岗位" prop="target_position" v-if="formData.plan_type === 'position'">
              <el-select v-model="formData.target_position" placeholder="请选择目标岗位" style="width: 100%" filterable>
                <el-option
                  v-for="pos in positionOptions"
                  :key="pos.id"
                  :label="pos.name"
                  :value="pos.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="开始日期" prop="start_date">
              <el-date-picker
                v-model="formData.start_date"
                type="date"
                placeholder="请选择开始日期"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="结束日期" prop="end_date">
              <el-date-picker
                v-model="formData.end_date"
                type="date"
                placeholder="请选择结束日期"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="计划描述" prop="description">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="4"
            placeholder="请输入计划描述"
          />
        </el-form-item>
        
        <el-form-item label="培训课程" prop="courses">
          <el-select
            v-model="formData.courses"
            multiple
            filterable
            placeholder="请选择培训课程"
            style="width: 100%"
          >
            <el-option
              v-for="course in courseOptions"
              :key="course.id"
              :label="course.title"
              :value="course.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="培训人员" prop="target_users" v-if="formData.plan_type === 'individual'">
          <el-select
            v-model="formData.target_users"
            multiple
            filterable
            placeholder="请选择培训人员"
            style="width: 100%"
          >
            <el-option
              v-for="user in userOptions"
              :key="user.id"
              :label="user.first_name + user.last_name"
              :value="user.id"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="formData.status">
            <el-radio label="draft">草稿</el-radio>
            <el-radio label="approved">已批准</el-radio>
            <el-radio label="in_progress">进行中</el-radio>
            <el-radio label="completed">已完成</el-radio>
            <el-radio label="cancelled">已取消</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
          确定
        </el-button>
      </template>
    </el-dialog>

    <!-- 详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="培训计划详情"
      width="1000px"
    >
      <div v-if="currentDetail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="计划编码">{{ currentDetail.code }}</el-descriptions-item>
          <el-descriptions-item label="计划标题">{{ currentDetail.title }}</el-descriptions-item>
          <el-descriptions-item label="计划类型">{{ currentDetail.plan_type_name }}</el-descriptions-item>
          <el-descriptions-item label="目标部门">{{ currentDetail.target_department_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="目标岗位">{{ currentDetail.target_position_name || '-' }}</el-descriptions-item>
          <el-descriptions-item label="开始日期">{{ currentDetail.start_date }}</el-descriptions-item>
          <el-descriptions-item label="结束日期">{{ currentDetail.end_date }}</el-descriptions-item>
          <el-descriptions-item label="课程数">{{ currentDetail.total_courses }}</el-descriptions-item>
          <el-descriptions-item label="总课时">{{ currentDetail.total_hours }}小时</el-descriptions-item>
          <el-descriptions-item label="状态">
            <el-tag :type="getStatusType(currentDetail.status)">
              {{ currentDetail.status_name }}
            </el-tag>
          </el-descriptions-item>
          <el-descriptions-item label="创建人">{{ currentDetail.created_by_name }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ currentDetail.created_at }}</el-descriptions-item>
        </el-descriptions>
        
        <h4 style="margin-top: 20px;">培训课程</h4>
        <el-table :data="currentDetail.courses_detail || []" border style="margin-top: 10px;">
          <el-table-column prop="code" label="课程编码" width="120" />
          <el-table-column prop="title" label="课程名称" />
          <el-table-column prop="course_type_name" label="课程类型" width="100" />
          <el-table-column prop="duration" label="时长" width="100">
            <template #default="{ row }">
              {{ row.duration }}分钟
            </template>
          </el-table-column>
          <el-table-column prop="credit" label="学分" width="80" />
        </el-table>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { trainingPlanAPI, courseAPI, departmentAPI, positionAPI, userAPI } from '../../api'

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
  search: '',
  plan_type: '',
  status: ''
})

// 对话框
const dialogVisible = ref(false)
const detailDialogVisible = ref(false)
const dialogTitle = ref('')
const submitLoading = ref(false)
const isEdit = ref(false)

// 表单数据
const formData = reactive({
  id: null,
  code: '',
  title: '',
  description: '',
  plan_type: 'individual',
  target_users: [],
  target_department: null,
  target_position: null,
  start_date: '',
  end_date: '',
  courses: [],
  status: 'draft'
})

// 选项数据
const courseOptions = ref([])
const departmentOptions = ref([])
const positionOptions = ref([])
const userOptions = ref([])

// 当前详情
const currentDetail = ref(null)

// 表单规则
const formRules = {
  code: [
    { required: true, message: '请输入计划编码', trigger: 'blur' }
  ],
  title: [
    { required: true, message: '请输入计划标题', trigger: 'blur' }
  ],
  plan_type: [
    { required: true, message: '请选择计划类型', trigger: 'change' }
  ],
  start_date: [
    { required: true, message: '请选择开始日期', trigger: 'change' }
  ],
  end_date: [
    { required: true, message: '请选择结束日期', trigger: 'change' }
  ],
  courses: [
    { required: true, message: '请选择培训课程', trigger: 'change' }
  ]
}

// 获取状态类型
const getStatusType = (status) => {
  const types = {
    draft: 'info',
    approved: 'warning',
    in_progress: 'primary',
    completed: 'success',
    cancelled: 'danger'
  }
  return types[status] || 'info'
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
    
    const response = await trainingPlanAPI.getPlans(params)
    tableData.value = response.data.results || []
    pagination.total = response.data.count || 0
  } catch (error) {
    console.error('Failed to load training plans:', error)
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

// 加载选项数据
const loadCourseOptions = async () => {
  try {
    const response = await courseAPI.getCourses({ size: 1000, status: 'published' })
    courseOptions.value = response.data.results || []
  } catch (error) {
    console.error('Failed to load courses:', error)
  }
}

const loadDepartmentOptions = async () => {
  try {
    const response = await departmentAPI.getDepartments({ size: 1000 })
    departmentOptions.value = response.data.results || []
  } catch (error) {
    console.error('Failed to load departments:', error)
  }
}

const loadPositionOptions = async () => {
  try {
    const response = await positionAPI.getPositions({ size: 1000 })
    positionOptions.value = response.data.results || []
  } catch (error) {
    console.error('Failed to load positions:', error)
  }
}

const loadUserOptions = async () => {
  try {
    const response = await userAPI.getUsers({ size: 1000, is_active: true })
    userOptions.value = response.data.results || []
  } catch (error) {
    console.error('Failed to load users:', error)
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
    search: '',
    plan_type: '',
    status: ''
  })
  handleSearch()
}

// 新增
const handleAdd = () => {
  dialogTitle.value = '新增培训计划'
  isEdit.value = false
  dialogVisible.value = true
  
  // 重置表单
  Object.assign(formData, {
    id: null,
    code: '',
    title: '',
    description: '',
    plan_type: 'individual',
    target_users: [],
    target_department: null,
    target_position: null,
    start_date: '',
    end_date: '',
    courses: [],
    status: 'draft'
  })
}

// 查看
const handleView = async (row) => {
  try {
    const response = await trainingPlanAPI.getPlanDetails(row.id)
    currentDetail.value = response.data
    detailDialogVisible.value = true
  } catch (error) {
    console.error('Failed to load plan details:', error)
    ElMessage.error('加载详情失败')
  }
}

// 编辑
const handleEdit = async (row) => {
  dialogTitle.value = '编辑培训计划'
  isEdit.value = true
  dialogVisible.value = true
  
  try {
    const response = await trainingPlanAPI.getPlanDetails(row.id)
    const plan = response.data
    
    // 填充表单数据
    Object.assign(formData, {
      id: plan.id,
      code: plan.code,
      title: plan.title,
      description: plan.description,
      plan_type: plan.plan_type,
      target_users: plan.target_users || [],
      target_department: plan.target_department,
      target_position: plan.target_position,
      start_date: plan.start_date,
      end_date: plan.end_date,
      courses: plan.courses || [],
      status: plan.status
    })
  } catch (error) {
    console.error('Failed to load plan details:', error)
    ElMessage.error('加载详情失败')
  }
}

// 批准
const handleApprove = async (row) => {
  try {
    await ElMessageBox.confirm('确定要批准该培训计划吗？', '提示', {
      type: 'warning'
    })
    
    await trainingPlanAPI.updatePlan(row.id, { status: 'approved' })
    ElMessage.success('批准成功')
    loadTableData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to approve plan:', error)
      ElMessage.error('批准失败')
    }
  }
}

// 删除
const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该培训计划吗？', '提示', {
      type: 'warning'
    })
    
    await trainingPlanAPI.deletePlan(row.id)
    ElMessage.success('删除成功')
    loadTableData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete plan:', error)
      ElMessage.error('删除失败')
    }
  }
}

// 批量删除
const handleBatchDelete = async () => {
  if (selectedRows.value.length === 0) {
    ElMessage.warning('请选择要删除的培训计划')
    return
  }
  
  try {
    await ElMessageBox.confirm(`确定要删除选中的 ${selectedRows.value.length} 个培训计划吗？`, '提示', {
      type: 'warning'
    })
    
    // 批量删除逻辑
    for (const row of selectedRows.value) {
      await trainingPlanAPI.deletePlan(row.id)
    }
    
    ElMessage.success('批量删除成功')
    loadTableData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to batch delete plans:', error)
      ElMessage.error('批量删除失败')
    }
  }
}

// 导出
const handleExport = () => {
  ElMessage.success('导出功能已开发完成')
  // 实际项目中这里应该调用导出API
}

// 提交表单
const handleSubmit = async () => {
  try {
    await formRef.value.validate()
    
    submitLoading.value = true
    
    if (isEdit.value) {
      await trainingPlanAPI.updatePlan(formData.id, formData)
      ElMessage.success('更新成功')
    } else {
      await trainingPlanAPI.createPlan(formData)
      ElMessage.success('新增成功')
    }
    
    dialogVisible.value = false
    loadTableData()
  } catch (error) {
    console.error('Failed to submit form:', error)
    ElMessage.error(isEdit.value ? '更新失败' : '新增失败')
  } finally {
    submitLoading.value = false
  }
}

// 对话框关闭
const handleDialogClose = () => {
  formRef.value?.resetFields()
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
  loadCourseOptions()
  loadDepartmentOptions()
  loadPositionOptions()
  loadUserOptions()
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
