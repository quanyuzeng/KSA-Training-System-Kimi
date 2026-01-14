import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useAppStore = defineStore('app', () => {
  // 状态
  const sidebarCollapsed = ref(false)
  const theme = ref('light') // light or dark
  const language = ref('zh-CN')
  const isLoading = ref(false)
  const loadingText = ref('')

  // 计算属性
  const currentTheme = computed(() => theme.value)
  const currentLanguage = computed(() => language.value)

  // 方法
  const toggleSidebar = () => {
    sidebarCollapsed.value = !sidebarCollapsed.value
  }

  const setSidebarCollapsed = (collapsed) => {
    sidebarCollapsed.value = collapsed
  }

  const setTheme = (newTheme) => {
    theme.value = newTheme
    document.documentElement.setAttribute('data-theme', newTheme)
    localStorage.setItem('theme', newTheme)
  }

  const setLanguage = (newLanguage) => {
    language.value = newLanguage
    localStorage.setItem('language', newLanguage)
  }

  const showLoading = (text = '加载中...') => {
    isLoading.value = true
    loadingText.value = text
  }

  const hideLoading = () => {
    isLoading.value = false
    loadingText.value = ''
  }

  const initializeTheme = () => {
    const savedTheme = localStorage.getItem('theme') || 'light'
    setTheme(savedTheme)
  }

  const initializeLanguage = () => {
    const savedLanguage = localStorage.getItem('language') || 'zh-CN'
    setLanguage(savedLanguage)
  }

  return {
    // 状态
    sidebarCollapsed,
    theme,
    language,
    isLoading,
    loadingText,
    
    // 计算属性
    currentTheme,
    currentLanguage,
    
    // 方法
    toggleSidebar,
    setSidebarCollapsed,
    setTheme,
    setLanguage,
    showLoading,
    hideLoading,
    initializeTheme,
    initializeLanguage
  }
})
