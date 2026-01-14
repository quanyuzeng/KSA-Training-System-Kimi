<template>
  <el-container class="main-layout">
    <!-- 侧边栏 -->
    <el-aside :width="sidebarWidth" class="sidebar">
      <div class="logo">
        <img src="/logo.png" alt="TCMS" v-if="!sidebarCollapsed" />
        <span v-if="!sidebarCollapsed">TCMS 培训系统</span>
        <el-icon v-else><Setting /></el-icon>
      </div>
      
      <el-scrollbar class="menu-scroll">
        <el-menu
          :default-active="$route.path"
          class="sidebar-menu"
          :collapse="sidebarCollapsed"
          :collapse-transition="false"
          @select="handleMenuSelect"
        >
          <template v-for="route in menuRoutes" :key="route.path">
            <el-sub-menu
              v-if="route.children && route.children.length > 0"
              :index="route.path"
            >
              <template #title>
                <el-icon><component :is="route.meta.icon" /></el-icon>
                <span>{{ $t(`nav.${route.name.toLowerCase()}`) }}</span>
              </template>
              <el-menu-item
                v-for="child in route.children"
                :key="child.path"
                :index="child.path"
              >
                <el-icon><component :is="child.meta.icon" /></el-icon>
                <span>{{ $t(`nav.${child.name.toLowerCase()}`) }}</span>
              </el-menu-item>
            </el-sub-menu>
            
            <el-menu-item
              v-else
              :index="route.path"
            >
              <el-icon><component :is="route.meta.icon" /></el-icon>
              <span>{{ $t(`nav.${route.name.toLowerCase()}`) }}</span>
            </el-menu-item>
          </template>
        </el-menu>
      </el-scrollbar>
    </el-aside>

    <!-- 主容器 -->
    <el-container>
      <!-- 顶部导航 -->
      <el-header class="header">
        <div class="header-left">
          <el-button
            type="text"
            @click="toggleSidebar"
            class="collapse-btn"
          >
            <el-icon><Expand v-if="sidebarCollapsed" /><Fold v-else /></el-icon>
          </el-button>
          
          <el-breadcrumb separator="/">
            <el-breadcrumb-item
              v-for="item in breadcrumbs"
              :key="item.path"
              :to="{ path: item.path }"
            >
              {{ item.title }}
            </el-breadcrumb-item>
          </el-breadcrumb>
        </div>

        <div class="header-right">
          <!-- 语言切换 -->
          <el-dropdown @command="handleLanguageChange">
            <el-button type="text">
              <el-icon><Globe /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="zh-CN">中文</el-dropdown-item>
                <el-dropdown-item command="en-US">English</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>

          <!-- 全屏 -->
          <el-button type="text" @click="toggleFullscreen">
            <el-icon><FullScreen /></el-icon>
          </el-button>

          <!-- 用户菜单 -->
          <el-dropdown @command="handleUserCommand">
            <el-avatar :size="32" :src="userAvatar" class="user-avatar">
              <el-icon><User /></el-icon>
            </el-avatar>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><Avatar /></el-icon>
                  {{ $t('nav.profile') }}
                </el-dropdown-item>
                <el-dropdown-item command="settings">
                  <el-icon><Setting /></el-icon>
                  系统设置
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>
                  {{ $t('auth.logout') }}
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>

      <!-- 主内容区 -->
      <el-main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>

      <!-- 页脚 -->
      <el-footer class="footer">
        <div class="footer-content">
          <span>&copy; 2024 TCMS Training & Competency Management System</span>
        </div>
      </el-footer>
    </el-container>
  </el-container>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '../../store/auth'
import { useAppStore } from '../../store/app'
import screenfull from 'screenfull'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const appStore = useAppStore()

// 计算属性
const sidebarCollapsed = computed(() => appStore.sidebarCollapsed)
const sidebarWidth = computed(() => sidebarCollapsed.value ? '64px' : '250px')
const userAvatar = computed(() => authStore.user?.avatar || '')

// 菜单路由
const menuRoutes = ref([
  {
    path: '/dashboard',
    name: 'Dashboard',
    meta: { icon: 'Dashboard', title: '仪表盘' }
  },
  {
    path: '/organization',
    name: 'Organization',
    meta: { icon: 'OfficeBuilding', title: '组织管理' },
    children: [
      { path: '/departments', name: 'Departments', meta: { icon: 'OfficeBuilding', title: '部门管理' } },
      { path: '/positions', name: 'Positions', meta: { icon: 'User', title: '岗位管理' } }
    ]
  },
  {
    path: '/training',
    name: 'Training',
    meta: { icon: 'Reading', title: '培训管理' },
    children: [
      { path: '/courses', name: 'Courses', meta: { icon: 'Notebook', title: '课程管理' } },
      { path: '/training-plans', name: 'TrainingPlans', meta: { icon: 'Calendar', title: '培训计划' } },
      { path: '/training-records', name: 'TrainingRecords', meta: { icon: 'Document', title: '培训记录' } }
    ]
  },
  {
    path: '/examination',
    name: 'Examination',
    meta: { icon: 'EditPen', title: '考试管理' },
    children: [
      { path: '/question-banks', name: 'QuestionBanks', meta: { icon: 'Collection', title: '题库管理' } },
      { path: '/exams', name: 'Exams', meta: { icon: 'Edit', title: '考试管理' } },
      { path: '/exam-results', name: 'ExamResults', meta: { icon: 'Trophy', title: '考试成绩' } }
    ]
  },
  {
    path: '/competency',
    name: 'Competency',
    meta: { icon: 'Medal', title: '能力管理' },
    children: [
      { path: '/competencies', name: 'Competencies', meta: { icon: 'Star', title: '能力库' } },
      { path: '/assessments', name: 'Assessments', meta: { icon: 'Check', title: '能力评估' } },
      { path: '/certificates', name: 'Certificates', meta: { icon: 'Certificate', title: '证书管理' } }
    ]
  },
  {
    path: '/reporting',
    name: 'Reporting',
    meta: { icon: 'DataAnalysis', title: '报表管理' },
    children: [
      { path: '/reports', name: 'Reports', meta: { icon: 'Document', title: '报表中心' } }
    ]
  },
  {
    path: '/users',
    name: 'Users',
    meta: { icon: 'User', title: '用户管理' }
  },
  {
    path: '/roles',
    name: 'Roles',
    meta: { icon: 'UserFilled', title: '角色管理' }
  }
])

// 面包屑
const breadcrumbs = ref([])

// 生成面包屑
const generateBreadcrumbs = () => {
  const matched = route.matched
  breadcrumbs.value = matched.map(item => ({
    path: item.path,
    title: item.meta?.title || 'Unknown'
  }))
}

// 监听路由变化
watch(() => route.path, generateBreadcrumbs, { immediate: true })

// 方法
const toggleSidebar = () => {
  appStore.toggleSidebar()
}

const handleMenuSelect = (index) => {
  router.push(index)
}

const handleLanguageChange = (lang) => {
  appStore.setLanguage(lang)
  // 这里可以添加i18n的语言切换逻辑
}

const toggleFullscreen = () => {
  if (screenfull.isEnabled) {
    screenfull.toggle()
  }
}

const handleUserCommand = (command) => {
  switch (command) {
    case 'profile':
      router.push('/profile')
      break
    case 'settings':
      // 跳转到设置页面
      break
    case 'logout':
      authStore.logoutAction().then(() => {
        router.push('/login')
      })
      break
  }
}

// 初始化
appStore.initializeTheme()
appStore.initializeLanguage()
</script>

<style scoped>
.main-layout {
  height: 100vh;
}

.sidebar {
  background-color: #304156;
  transition: width 0.3s;
  overflow: hidden;
}

.logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 18px;
  font-weight: bold;
  background-color: #263445;
}

.logo img {
  width: 32px;
  height: 32px;
  margin-right: 10px;
}

.menu-scroll {
  height: calc(100vh - 60px);
}

.sidebar-menu {
  border-right: none;
}

.header {
  background-color: white;
  box-shadow: 0 1px 4px rgba(0, 21, 41, 0.08);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  height: 60px;
}

.header-left {
  display: flex;
  align-items: center;
}

.collapse-btn {
  margin-right: 20px;
  font-size: 18px;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 15px;
}

.user-avatar {
  cursor: pointer;
}

.main-content {
  background-color: #f5f5f5;
  padding: 0;
  overflow: auto;
}

.footer {
  background-color: white;
  display: flex;
  align-items: center;
  justify-content: center;
  height: 50px;
  font-size: 12px;
  color: #666;
}

/* 过渡动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
