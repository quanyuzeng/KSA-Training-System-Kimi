<template>
  <div class="page-container">
    <div class="page-header">
      <h2>能力管理</h2>
    </div>
    <div class="page-content">
      <el-card>
        <el-result
          icon="info"
          title="能力管理"
          sub-title="请选择左侧菜单中的具体功能模块"
        >
          <template #extra>
            <el-button type="primary" @click="$router.push('/competencies')">
              能力库
            </el-button>
            <el-button type="primary" @click="$router.push('/assessments')">
              能力评估
            </el-button>
            <el-button type="primary" @click="$router.push('/certificates')">
              证书管理
            </el-button>
          </template>
        </el-result>
      </el-card>
    </div>
  </div>
</template>

<script setup>
// 能力管理首页
</script>
