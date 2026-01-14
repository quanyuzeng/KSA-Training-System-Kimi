import request from './request'

// 培训计划API
export const trainingPlanAPI = {
  // 获取培训计划列表
  getPlans: (params) => request.get('/api/training/plans/', { params }),
  
  // 获取培训计划详情
  getPlanDetails: (id) => request.get(`/api/training/plans/${id}/`),
  
  // 创建培训计划
  createPlan: (data) => request.post('/api/training/plans/', data),
  
  // 更新培训计划
  updatePlan: (id, data) => request.put(`/api/training/plans/${id}/`, data),
  
  // 删除培训计划
  deletePlan: (id) => request.delete(`/api/training/plans/${id}/`),
  
  // 批准培训计划
  approvePlan: (id) => request.post(`/api/training/plans/${id}/approve/`)
}

// 培训记录API
export const trainingRecordAPI = {
  // 获取培训记录列表
  getRecords: (params) => request.get('/api/training/records/', { params }),
  
  // 获取培训记录详情
  getRecordDetails: (id) => request.get(`/api/training/records/${id}/`),
  
  // 创建培训记录
  createRecord: (data) => request.post('/api/training/records/', data),
  
  // 更新培训记录
  updateRecord: (id, data) => request.put(`/api/training/records/${id}/`, data),
  
  // 删除培训记录
  deleteRecord: (id) => request.delete(`/api/training/records/${id}/`),
  
  // 评估培训记录
  evaluateRecord: (id, data) => request.post(`/api/training/records/${id}/evaluate/`, data)
}

// 课程API
export const courseAPI = {
  // 获取课程列表
  getCourses: (params) => request.get('/api/training/courses/', { params }),
  
  // 获取课程详情
  getCourseDetails: (id) => request.get(`/api/training/courses/${id}/`),
  
  // 创建课程
  createCourse: (data) => request.post('/api/training/courses/', data),
  
  // 更新课程
  updateCourse: (id, data) => request.put(`/api/training/courses/${id}/`, data),
  
  // 删除课程
  deleteCourse: (id) => request.delete(`/api/training/courses/${id}/`),
  
  // 发布课程
  publishCourse: (id) => request.post(`/api/training/courses/${id}/publish/`)
}
