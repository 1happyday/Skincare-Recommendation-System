<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import http from '../api/http'
import { ElMessage } from 'element-plus'

const router = useRouter()
const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
const loading = ref(true)
const profile = ref(null)

const fetchProfile = async () => {
  if (!user.value?.user_id) {
    loading.value = false
    return
  }
  try {
    const { data } = await http.get('/api/user/profile', { params: { user_id: user.value.user_id } })
    profile.value = data
  } catch (e) {
    ElMessage.error('获取个人数据失败')
  } finally {
    loading.value = false
  }
}

onMounted(fetchProfile)

const goLogin = () => {
  router.push('/auth')
}
</script>

<template>
  <div class="profile">
    <div class="container">
      <div class="page-header">
        <h1>个人肤质数据</h1>
        <p>基于问卷生成的个人档案与偏好</p>
      </div>

      <div v-if="loading" class="loading">
        <el-skeleton :rows="3" animated />
      </div>

      <div v-else-if="!user">
        <el-empty description="请先登录">
          <el-button type="primary" @click="goLogin">去登录</el-button>
        </el-empty>
      </div>

      <div v-else-if="!profile">
        <el-empty description="暂无档案数据，请先完成肤质测试">
          <router-link to="/survey">
            <el-button type="primary">去测试</el-button>
          </router-link>
        </el-empty>
      </div>

      <div v-else class="grid">
        <el-card shadow="hover" class="card">
          <h3>基础信息</h3>
          <div class="row"><span>用户名：</span><b>{{ profile.username }}</b></div>
          <div class="row"><span>邮箱：</span><b>{{ profile.email || '—' }}</b></div>
        </el-card>

        <el-card shadow="hover" class="card">
          <h3>肤质特性</h3>
          <div class="row"><span>皮肤类型：</span><b>{{ profile.skin_type || '—' }}</b></div>
          <div class="row"><span>敏感程度：</span><b>{{ profile.skin_sensitive || '—' }}</b></div>
          <div class="row wrap">
            <span>关注问题：</span>
            <div class="tags">
              <el-tag v-for="(it, i) in profile.skin_problem" :key="i" type="info" effect="plain">{{ it }}</el-tag>
              <span v-if="!profile.skin_problem?.length">—</span>
            </div>
          </div>
        </el-card>

        <el-card shadow="hover" class="card">
          <h3>护理偏好</h3>
          <div class="row"><span>护理风格：</span><b>{{ profile.care_style || '—' }}</b></div>
          <div class="row"><span>价格偏好：</span><b>{{ profile.price_level || '—' }}</b></div>
          <div class="row wrap">
            <span>品牌偏好：</span>
            <div class="tags">
              <el-tag v-for="(b, i) in profile.brand_preference" :key="i" type="success" effect="plain">{{ b }}</el-tag>
              <span v-if="!profile.brand_preference?.length">—</span>
            </div>
          </div>
        </el-card>
      </div>
    </div>
  </div>
  </template>

<style scoped>
.profile {
  padding: 20px 0 40px;
}
.container {
  max-width: 1080px;
  margin: 0 auto;
  padding: 0 20px;
}
.page-header {
  margin: 10px 0 20px;
}
.page-header h1 {
  margin: 0;
}
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
  gap: 16px;
}
.card h3 {
  margin-bottom: 12px;
}
.row {
  display: flex;
  align-items: center;
  margin: 6px 0;
  color: #555;
}
.row span {
  width: 100px;
  color: #666;
}
.row b {
  color: #222;
}
.row.wrap {
  align-items: flex-start;
}
.tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
.loading {
  margin-top: 20px;
}
</style>
