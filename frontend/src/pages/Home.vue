<script setup>
import { ref, onMounted } from 'vue'
import http from '../api/http'
import { useRouter } from 'vue-router'
const bannerUrl = new URL('../assets/images/banner2.jpg', import.meta.url).href

const router = useRouter()
const backendOk = ref(null)

onMounted(async () => {
  // Check backend health
  try {
    const { data } = await http.get('/health')
    backendOk.value = data?.status === 'ok'
  } catch (e) {
    backendOk.value = false
  }
})

const goProducts = () => {
  router.push('/products')
}

const goSurvey = () => {
  router.push('/survey')
}
</script>

<template>
  <div class="home-container">
    <!-- Hero Section -->
    <section class="hero" :style="{ backgroundImage: `url(${bannerUrl})`, backgroundPosition: 'center 35%' }">
      <div class="hero-content">
        <h1>发现你的完美肌肤</h1>
        <p>基于 AI 智能推荐，为您量身定制护肤方案</p>
        <div class="hero-actions">
          <el-button type="primary" size="large" class="cta-button" @click="goSurvey">
            立即开启肤质测试
          </el-button>
          <el-button size="large" class="secondary-button" @click="goProducts">
            浏览商品
          </el-button>
        </div>
      </div>
      <!-- Decoration -->
      <div class="hero-decoration"></div>
    </section>

    <!-- Features Section -->

    <!-- Features Section -->
    <section class="features">
      <div class="container">
        <el-row :gutter="40">
          <el-col :xs="24" :sm="8">
            <div class="feature-card">
              <div class="icon">🔍</div>
              <h3>智能分析</h3>
              <p>通过科学问卷与算法，精准分析您的肤质需求。</p>
            </div>
          </el-col>
          <el-col :xs="24" :sm="8">
            <div class="feature-card">
              <div class="icon">✨</div>
              <h3>严选好物</h3>
              <p>精选全球优质护肤品牌，正品保证。</p>
            </div>
          </el-col>
          <el-col :xs="24" :sm="8">
            <div class="feature-card">
              <div class="icon">🚀</div>
              <h3>极速配送</h3>
              <p>专业的物流配送体系，让美丽无需等待。</p>
            </div>
          </el-col>
        </el-row>
      </div>
    </section>

    <!-- System Status (Debug) -->
    <section class="status-section" v-if="backendOk !== null">
      <el-alert
        v-if="backendOk"
        title="系统运行正常"
        type="success"
        show-icon
        :closable="false"
        center
      />
      <el-alert
        v-else
        title="后端服务连接失败"
        type="error"
        show-icon
        :closable="false"
        description="请检查后端服务是否已启动"
        center
      />
    </section>
  </div>
</template>

<style scoped>
.home-container {
  width: 100%;
}

.hero {
  padding: 100px 20px;
  text-align: center;
  position: relative;
  overflow: hidden;
  background-size: cover;
  background-position: center;
}

/* overlay for readability */
.hero::before {
  content: '';
  position: absolute;
  inset: 0;
  background: rgba(255,255,255,0.35);
  z-index: 0;
}

.hero-content {
  position: relative;
  z-index: 1;
  max-width: 800px;
  margin: 0 auto;
}

.hero h1 {
  font-size: 3.5rem;
  margin-bottom: 20px;
  color: #2c3e50;
  font-weight: 800;
  letter-spacing: -1px;
}

.hero p {
  font-size: 1.25rem;
  color: #606266;
  margin-bottom: 40px;
}

.cta-button {
  padding: 25px 50px;
  font-size: 1.2rem;
  border-radius: 50px;
  transition: transform 0.3s ease;
}

.cta-button:hover {
  transform: translateY(-2px);
}

.hero-actions {
  display: flex;
  gap: 15px;
  justify-content: center;
  margin-top: 30px;
}

.secondary-button {
  padding: 25px 50px;
  font-size: 1.2rem;
  border-radius: 50px;
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid #e0e0e0;
  color: #666;
  transition: all 0.3s ease;
}

.secondary-button:hover {
  background: white;
  border-color: #e91e63;
  color: #e91e63;
  box-shadow: 0 8px 20px rgba(233, 30, 99, 0.1);
  transform: translateY(-2px);
}

.recommend-section {
  padding: 60px 0;
  background: #fff;
}

.section-header {
  text-align: center;
  margin-bottom: 40px;
}

.section-header h2 {
  font-size: 28px;
  color: #333;
  margin-bottom: 10px;
}

.section-header p {
  color: #666;
  font-size: 16px;
}

.product-card {
  cursor: pointer;
  transition: transform 0.3s;
  border: none;
  margin-bottom: 20px;
}

.product-card:hover {
  transform: translateY(-5px);
}

.product-image {
  height: 200px;
  background: #f8f9fa;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.placeholder-img {
  font-size: 48px;
  color: #ccc;
  font-weight: bold;
}

.reco-tag {
  position: absolute;
  top: 10px;
  right: 10px;
  background: #ff4757;
  color: white;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: bold;
}

.card-body {
  padding: 15px;
}

.card-body h4 {
  margin: 0 0 5px 0;
  font-size: 16px;
  color: #333;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.brand {
  color: #999;
  font-size: 12px;
  margin-bottom: 10px;
}

.price-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.price {
  color: #e91e63;
  font-weight: bold;
  font-size: 18px;
}

.features {
  padding: 60px 0;
  background: #fff;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
}

.feature-card {
  text-align: center;
  padding: 40px 20px;
  transition: all 0.3s ease;
  border-radius: 16px;
}

.feature-card:hover {
  background: #fff;
  box-shadow: 0 10px 30px rgba(0,0,0,0.05);
  transform: translateY(-5px);
}

.icon {
  font-size: 48px;
  margin-bottom: 20px;
}

.feature-card h3 {
  font-size: 1.5rem;
  margin-bottom: 15px;
  color: #303133;
}

.feature-card p {
  color: #909399;
  line-height: 1.6;
}

.status-section {
  max-width: 600px;
  margin: 20px auto;
  padding: 0 20px;
}

@media (max-width: 768px) {
  .hero h1 {
    font-size: 2.5rem;
  }
}
</style>
