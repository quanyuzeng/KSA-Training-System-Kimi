import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../store/auth'
import NProgress from 'nprogress'
import 'nprogress/nprogress.css'

NProgress.configure({ showSpinner: false })

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/auth/Login.vue'),
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/',
    name: 'Layout',
    component: () => import('../components/layout/MainLayout.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('../views/dashboard/Dashboard.vue'),
        meta: { title: '仪表盘', icon: 'dashboard' }
      },
      // 组织管理
      {
        path: 'organization',
        name: 'Organization',
        component: () => import('../views/organization/Organization.vue'),
        meta: { title: '组织管理', icon: 'office-building' }
      },
      {
        path: 'departments',
        name: 'Departments',
        component: () => import('../views/organization/Departments.vue'),
        meta: { title: '部门管理', icon: 'office-building' }
      },
      {
        path: 'positions',
        name: 'Positions',
        component: () => import('../views/organization/Positions.vue'),
        meta: { title: '岗位管理', icon: 'user' }
      },
      // 培训管理
      {
        path: 'training',
        name: 'Training',
        component: () => import('../views/training/Training.vue'),
        meta: { title: '培训管理', icon: 'reading' }
      },
      {
        path: 'courses',
        name: 'Courses',
        component: () => import('../views/training/Courses.vue'),
        meta: { title: '课程管理', icon: 'notebook' }
      },
      {
        path: 'training-plans',
        name: 'TrainingPlans',
        component: () => import('../views/training/TrainingPlans.vue'),
        meta: { title: '培训计划', icon: 'calendar' }
      },
      {
        path: 'training-records',
        name: 'TrainingRecords',
        component: () => import('../views/training/TrainingRecords.vue'),
        meta: { title: '培训记录', icon: 'document' }
      },
      // 考试管理
      {
        path: 'examination',
        name: 'Examination',
        component: () => import('../views/examination/Examination.vue'),
        meta: { title: '考试管理', icon: 'edit-pen' }
      },
      {
        path: 'question-banks',
        name: 'QuestionBanks',
        component: () => import('../views/examination/QuestionBanks.vue'),
        meta: { title: '题库管理', icon: 'collection' }
      },
      {
        path: 'exams',
        name: 'Exams',
        component: () => import('../views/examination/Exams.vue'),
        meta: { title: '考试管理', icon: 'edit' }
      },
      {
        path: 'exam-results',
        name: 'ExamResults',
        component: () => import('../views/examination/ExamResults.vue'),
        meta: { title: '考试成绩', icon: 'trophy' }
      },
      // 能力管理
      {
        path: 'competency',
        name: 'Competency',
        component: () => import('../views/competency/Competency.vue'),
        meta: { title: '能力管理', icon: 'medal' }
      },
      {
        path: 'competencies',
        name: 'Competencies',
        component: () => import('../views/competency/Competencies.vue'),
        meta: { title: '能力库', icon: 'star' }
      },
      {
        path: 'certificates',
        name: 'Certificates',
        component: () => import('../views/competency/Certificates.vue'),
        meta: { title: '证书管理', icon: 'certificate' }
      },
      {
        path: 'assessments',
        name: 'Assessments',
        component: () => import('../views/competency/Assessments.vue'),
        meta: { title: '能力评估', icon: 'check' }
      },
      // 报表管理
      {
        path: 'reporting',
        name: 'Reporting',
        component: () => import('../views/reporting/Reporting.vue'),
        meta: { title: '报表管理', icon: 'data-analysis' }
      },
      {
        path: 'reports',
        name: 'Reports',
        component: () => import('../views/reporting/Reports.vue'),
        meta: { title: '报表中心', icon: 'document' }
      },
      // 系统管理
      {
        path: 'users',
        name: 'Users',
        component: () => import('../views/system/Users.vue'),
        meta: { title: '用户管理', icon: 'user' }
      },
      {
        path: 'roles',
        name: 'Roles',
        component: () => import('../views/system/Roles.vue'),
        meta: { title: '角色管理', icon: 'user-filled' }
      },
      {
        path: 'audit-logs',
        name: 'AuditLogs',
        component: () => import('../views/system/AuditLogs.vue'),
        meta: { title: '审计日志', icon: 'warning' }
      },
      // 个人中心
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('../views/profile/Profile.vue'),
        meta: { title: '个人中心', icon: 'avatar' }
      },
      {
        path: 'my-training',
        name: 'MyTraining',
        component: () => import('../views/profile/MyTraining.vue'),
        meta: { title: '我的培训', icon: 'reading' }
      },
      {
        path: 'my-exams',
        name: 'MyExams',
        component: () => import('../views/profile/MyExams.vue'),
        meta: { title: '我的考试', icon: 'edit-pen' }
      },
      {
        path: 'my-certificates',
        name: 'MyCertificates',
        component: () => import('../views/profile/MyCertificates.vue'),
        meta: { title: '我的证书', icon: 'certificate' }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('../views/error/NotFound.vue'),
    meta: { title: '404', requiresAuth: false }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach(async (to, from, next) => {
  NProgress.start()
  
  const authStore = useAuthStore()
  
  // 检查是否需要认证
  if (to.meta.requiresAuth !== false) {
    if (!authStore.isAuthenticated) {
      // 尝试从本地存储恢复认证状态
      await authStore.initializeAuth()
      
      if (!authStore.isAuthenticated) {
        next('/login')
        return
      }
    }
    
    // 检查权限
    if (to.meta.requiredRoles && !authStore.hasRoles(to.meta.requiredRoles)) {
      next('/')
      return
    }
  } else {
    // 不需要认证的页面，如果已登录则跳转到首页
    if (authStore.isAuthenticated && to.path === '/login') {
      next('/')
      return
    }
  }
  
  next()
})

router.afterEach(() => {
  NProgress.done()
})

export default router
