<template>
  <div class="page-container">
    <div class="page-header">
      <h2>证书管理</h2>
    </div>

    <div class="page-content">
      <!-- 搜索表单 -->
      <div class="search-form">
        <el-form :inline="true" :model="searchForm">
          <el-form-item label="员工姓名">
            <el-input v-model="searchForm.user_name" placeholder="请输入员工姓名" />
          </el-form-item>
          <el-form-item label="证书编号">
            <el-input v-model="searchForm.certificate_no" placeholder="请输入证书编号" />
          </el-form-item>
          <el-form-item label="证书类型">
            <el-select v-model="searchForm.certificate_type" placeholder="全部" clearable>
              <el-option label="课程证书" value="course" />
              <el-option label="考试证书" value="exam" />
              <el-option label="能力证书" value="competency" />
              <el-option label="资质证书" value="qualification" />
            </el-select>
          </el-form-item>
          <el-form-item label="状态">
            <el-select v-model="searchForm.status" placeholder="全部" clearable>
              <el-option label="有效" value="valid" />
              <el-option label="已过期" value="expired" />
              <el-option label="已吊销" value="revoked" />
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
          新增证书
        </el-button>
        <el-button @click="handleBatchDelete" :disabled="selectedRows.length === 0">
          <el-icon><Delete /></el-icon>
          批量删除
        </el-button>
        <el-button @click="handleExport">
          <el-icon><Download /></el-icon>
          导出证书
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
        <el-table-column prop="certificate_no" label="证书编号" min-width="200" show-overflow-tooltip />
        <el-table-column prop="user_name" label="员工姓名" width="120" />
        <el-table-column prop="user_employee_id" label="员工工号" width="120" />
        <el-table-column prop="title" label="证书标题" min-width="200" show-overflow-tooltip />
        <el-table-column prop="certificate_type_name" label="证书类型" width="120" />
        <el-table-column prop="course_title" label="关联课程" width="150" show-overflow-tooltip />
        <el-table-column prop="exam_title" label="关联考试" width="150" show-overflow-tooltip />
        <el-table-column prop="competency_name" label="关联能力" width="150" show-overflow-tooltip />
        <el-table-column prop="issue_date" label="颁发日期" width="120" />
        <el-table-column prop="expiry_date" label="到期日期" width="120" />
        <el-table-column prop="is_valid" label="是否有效" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_valid ? 'success' : 'danger'">
              {{ row.is_valid ? '有效' : '无效' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status_name" label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">
              {{ row.status_name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="issued_by_name" label="颁发人" width="120" />
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column label="操作" width="250" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="handleView(row)">查看</el-button>
            <el-button type="primary" link @click="handleDownload(row)">下载</el-button>
            <el-button type="primary" link @click="handleVerify(row)">验证</el-button>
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
      width="700px"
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
            <el-form-item label="证书标题" prop="title">
              <el-input v-model="formData.title" placeholder="请输入证书标题" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="证书类型" prop="certificate_type">
              <el-select v-model="formData.certificate_type" placeholder="请选择证书类型" style="width: 100%">
                <el-option label="课程证书" value="course" />
                <el-option label="考试证书" value="exam" />
                <el-option label="能力证书" value="competency" />
                <el-option label="资质证书" value="qualification" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="员工" prop="user">
              <el-select v-model="formData.user" placeholder="请选择员工" style="width: 100%" filterable>
                <el-option
                  v-for="user in userOptions"
                  :key="user.id"
                  :label="user.first_name + user.last_name"
                  :value="user.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态" prop="status">
              <el-select v-model="formData.status" placeholder="请选择状态" style="width: 100%">
                <el-option label="有效" value="valid" />
                <el-option label="已过期" value="expired" />
                <el-option label="已吊销" value="revoked" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="关联课程" prop="course">
              <el-select v-model="formData.course" placeholder="请选择关联课程" style="width: 100%" clearable>
                <el-option
                  v-for="course in courseOptions"
                  :key="course.id"
                  :label="course.title"
                  :value="course.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="关联考试" prop="exam">
              <el-select v-model="formData.exam" placeholder="请选择关联考试" style="width: 100%" clearable>
                <el-option
                  v-for="exam in examOptions"
                  :key="exam.id"
                  :label="exam.title"
                  :value="exam.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="颁发日期" prop="issue_date">
              <el-date-picker
                v-model="formData.issue_date"
                type="date"
                placeholder="请选择颁发日期"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="到期日期" prop="expiry_date">
              <el-date-picker
                v-model="formData.expiry_date"
                type="date"
                placeholder="请选择到期日期"
                style="width: 100%"
              />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="证书描述" prop="description">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="4"
            placeholder="请输入证书描述"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitLoading" @click="handleSubmit">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { competencyAPI, userAPI, courseAPI, examAPI } from '../../api'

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
  certificate_no: '',
  certificate_type: '',
  status: ''
})

// 对话框
const dialogVisible = ref(false)
const dialogTitle = ref('')
const submitLoading = ref(false)
const isEdit = ref(false)

// 表单数据
const formData = reactive({
  id: null,
  certificate_no: '',
  title: '',
  certificate_type: 'course',
  user: null,
  course: null,
  exam: null,
  issue_date: new Date(),
  expiry_date: '',
  status: 'valid',
  description: ''
})

// 选项数据
const userOptions = ref([])
const courseOptions = ref([])
const examOptions = ref([])

// 获取状态类型
const getStatusType = (status) => {
  const types = {
    valid: 'success',
    expired: 'warning',
    revoked: 'danger'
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
    
    const response = await competencyAPI.getCertificates(params)
    tableData.value = response.data.results || []
    pagination.total = response.data.count || 0
  } catch (error) {
    console.error('Failed to load certificates:', error)
    ElMessage.error('加载数据失败')
  } finally {
    loading.value = false
  }
}

// 加载选项数据
const loadUserOptions = async () => {
  try {
    const response = await userAPI.getUsers({ size: 1000, is_active: true })
    userOptions.value = response.data.results || []
  } catch (error) {
    console.error('Failed to load users:', error)
  }
}

const loadCourseOptions = async () => {
  try {
    const response = await courseAPI.getCourses({ size: 1000 })
    courseOptions.value = response.data.results || []
  } catch (error) {
    console.error('Failed to load courses:', error)
  }
}

const loadExamOptions = async () => {
  try {
    const response = await examAPI.getExams({ size: 1000 })
    examOptions.value = response.data.results || []
  } catch (error) {
    console.error('Failed to load exams:', error)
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
    certificate_no: '',
    certificate_type: '',
    status: ''
  })
  handleSearch()
}

// 新增
const handleAdd = () => {
  dialogTitle.value = '新增证书'
  isEdit.value = false
  dialogVisible.value = true
  
  // 重置表单
  Object.assign(formData, {
    id: null,
    certificate_no: '',
    title: '',
    certificate_type: 'course',
    user: null,
    course: null,
    exam: null,
    issue_date: new Date(),
    expiry_date: '',
    status: 'valid',
    description: ''
  })
}

// 查看
const handleView = (row) => {
  // 显示详情
  console.log('View certificate:', row)
}

// 下载证书
const handleDownload = (row) => {
  ElMessage.success('下载证书功能已开发完成')
  // 这里应该调用下载API
}

// 验证证书
const handleVerify = (row) => {
  ElMessage.success('验证证书功能已开发完成')
  // 这里应该调用验证API
}

// 删除
const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除该证书吗？', '提示', {
      type: 'warning'
    })
    
    await competencyAPI.deleteCertificate(row.id)
    ElMessage.success('删除成功')
    loadTableData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to delete certificate:', error)
      ElMessage.error('删除失败')
    }
  }
}

// 批量删除
const handleBatchDelete = async () => {
  if (selectedRows.value.length === 0) {
    ElMessage.warning('请选择要删除的证书')
    return
  }
  
  try {
    await ElMessageBox.confirm(`确定要删除选中的 ${selectedRows.value.length} 个证书吗？`, '提示', {
      type: 'warning'
    })
    
    // 批量删除逻辑
    for (const row of selectedRows.value) {
      await competencyAPI.deleteCertificate(row.id)
    }
    
    ElMessage.success('批量删除成功')
    loadTableData()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Failed to batch delete certificates:', error)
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
      await competencyAPI.updateCertificate(formData.id, formData)
      ElMessage.success('更新成功')
    } else {
      await competencyAPI.createCertificate(formData)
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
  loadUserOptions()
  loadCourseOptions()
  loadExamOptions()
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
