// src/api/index.js
import axios from 'axios'
import { ElMessage } from 'element-plus'
import { getToken, removeToken } from '../utils/auth'

// 创建 axios 实例
const service = axios.create({
  baseURL: '/api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器
service.interceptors.request.use(
  (config) => {
    const token = getToken()
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  (error) => {
    console.error('Request error:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
service.interceptors.response.use(
  (response) => {
    const { data } = response

    // 如果是文件下载，直接返回
    if (response.headers['content-type']?.includes('application/octet-stream')) {
      return response
    }

    // 检查响应状态
    if (data.code !== undefined && data.code !== 200 && data.code !== 0) {
      ElMessage.error(data.message || '请求失败')
      return Promise.reject(new Error(data.message || 'Error'))
    }

    return data
  },
  (error) => {
    console.error('Response error:', error)

    const { response } = error

    if (response) {
      const { status, data } = response

      switch (status) {
        case 401:
          ElMessage.error('登录已过期，请重新登录')
          removeToken()
          window.location.href = '/login'
          break
        case 403:
          ElMessage.error('没有权限访问')
          break
        case 404:
          ElMessage.error('请求的资源不存在')
          break
        case 500:
          ElMessage.error('服务器错误')
          break
        default:
          ElMessage.error(data?.message || `请求失败 (${status})`)
      }
    } else if (error.code === 'ECONNABORTED') {
      ElMessage.error('请求超时')
    } else {
      ElMessage.error('网络错误')
    }

    return Promise.reject(error)
  }
)

// 导出 service
export default service

// 认证相关 API
export const authAPI = {
  login: (data) => service.post('/auth/login/', data),
  logout: () => service.post('/auth/logout/'),
  refresh: () => service.post('/auth/token/refresh/'),
  getUserInfo: () => service.get('/users/profile/'),
  changePassword: (data) => service.post('/auth/password/change/', data),
  resetPassword: (data) => service.post('/auth/password/reset/', data),
}

// 用户管理 API
export const userAPI = {
  getUsers: (params) => service.get('/users/', { params }),
  getUser: (id) => service.get(`/users/${id}/`),
  createUser: (data) => service.post('/users/', data),
  updateUser: (id, data) => service.put(`/users/${id}/`, data),
  deleteUser: (id) => service.delete(`/users/${id}/`),
  batchOperation: (data) => service.post('/users/batch/', data),
}

// 角色管理 API
export const roleAPI = {
  getRoles: (params) => service.get('/roles/', { params }),
  getRole: (id) => service.get(`/roles/${id}/`),
  createRole: (data) => service.post('/roles/', data),
  updateRole: (id, data) => service.put(`/roles/${id}/`, data),
  deleteRole: (id) => service.delete(`/roles/${id}/`),
}

// 部门管理 API
export const departmentAPI = {
  getDepartments: (params) => service.get('/organization/departments/', { params }),
  getDepartment: (id) => service.get(`/organization/departments/${id}/`),
  createDepartment: (data) => service.post('/organization/departments/', data),
  updateDepartment: (id, data) => service.put(`/organization/departments/${id}/`, data),
  deleteDepartment: (id) => service.delete(`/organization/departments/${id}/`),
  getDepartmentTree: () => service.get('/organization/departments/tree/'),
  getStatistics: () => service.get('/organization/statistics/'),
}

// 岗位管理 API
export const positionAPI = {
  getPositions: (params) => service.get('/organization/positions/', { params }),
  getPosition: (id) => service.get(`/organization/positions/${id}/`),
  createPosition: (data) => service.post('/organization/positions/', data),
  updatePosition: (id, data) => service.put(`/organization/positions/${id}/`, data),
  deletePosition: (id) => service.delete(`/organization/positions/${id}/`),
  getPositionRequirements: (id) => service.get(`/organization/positions/${id}/requirements/`),
}

// 课程管理 API
export const courseAPI = {
  getCourses: (params) => service.get('/training/courses/', { params }),
  getCourse: (id) => service.get(`/training/courses/${id}/`),
  createCourse: (data) => service.post('/training/courses/', data),
  updateCourse: (id, data) => service.put(`/training/courses/${id}/`, data),
  deleteCourse: (id) => service.delete(`/training/courses/${id}/`),
  getCourseWithMaterials: (id) => service.get(`/training/courses/${id}/materials/`),
  getCategories: (params) => service.get('/training/categories/', { params }),
  getCategoryTree: () => service.get('/training/categories/tree/'),
  getStatistics: () => service.get('/training/statistics/'),
}

// 培训计划 API
export const trainingPlanAPI = {
  getPlans: (params) => service.get('/training/plans/', { params }),
  getPlan: (id) => service.get(`/training/plans/${id}/`),
  getPlanDetails: (id) => service.get(`/training/plans/${id}/details/`),
  createPlan: (data) => service.post('/training/plans/', data),
  updatePlan: (id, data) => service.put(`/training/plans/${id}/`, data),
  deletePlan: (id) => service.delete(`/training/plans/${id}/`),
}

// 培训记录 API
export const trainingRecordAPI = {
  getRecords: (params) => service.get('/training/records/', { params }),
  getRecord: (id) => service.get(`/training/records/${id}/`),
  createRecord: (data) => service.post('/training/records/', data),
  updateRecord: (id, data) => service.put(`/training/records/${id}/`, data),
  deleteRecord: (id) => service.delete(`/training/records/${id}/`),
}

// 考试管理 API
export const examAPI = {
  getQuestionBanks: (params) => service.get('/examination/question-banks/', { params }),
  getQuestions: (params) => service.get('/examination/questions/', { params }),
  getExams: (params) => service.get('/examination/exams/', { params }),
  getExam: (id) => service.get(`/examination/exams/${id}/`),
  createExam: (data) => service.post('/examination/exams/', data),
  updateExam: (id, data) => service.put(`/examination/exams/${id}/`, data),
  deleteExam: (id) => service.delete(`/examination/exams/${id}/`),
  getExamResults: (params) => service.get('/examination/exam-results/', { params }),
  submitExam: (id, data) => service.post(`/examination/exams/${id}/submit/`, data),
}

// 能力管理 API
export const competencyAPI = {
  getCompetencies: (params) => service.get('/competency/competencies/', { params }),
  getCompetency: (id) => service.get(`/competency/competencies/${id}/`),
  getAssessments: (params) => service.get('/competency/assessments/', { params }),
  getCertificates: (params) => service.get('/competency/certificates/', { params }),
  getCertificate: (id) => service.get(`/competency/certificates/${id}/`),
}

// 报表 API
export const reportAPI = {
  getReports: (params) => service.get('/reporting/reports/', { params }),
  generateReport: (data) => service.post('/reporting/reports/generate/', data),
  downloadReport: (id) => service.get(`/reporting/reports/${id}/download/`, {
    responseType: 'blob'
  }),
  getTemplates: (params) => service.get('/reporting/templates/', { params }),
}

// 审计日志 API
export const auditLogAPI = {
  getLogs: (params) => service.get('/audit-logs/', { params }),
}

// 新增：trainingAPI 导出，解决 Dashboard.vue 引用报错
export const trainingAPI = {
  ...courseAPI,          // 课程相关
  ...trainingPlanAPI,    // 培训计划
  ...trainingRecordAPI,  // 培训记录
}