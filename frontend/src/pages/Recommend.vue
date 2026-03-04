<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import http from '../api/http'
import { ElMessage } from 'element-plus'

const router = useRouter()
const assets = import.meta.glob('../assets/images/*.{png,jpg,jpeg,webp}', { eager: true, as: 'url' })
const getProductImage = (name) => {
  const entries = Object.entries(assets)
  const m = entries.find(([p]) => {
    const b = p.split('/').pop()
    const n = b.replace(/\.(png|jpg|jpeg|webp)$/i, '')
    return n === name
  })
  return m ? m[1] : null
}
const getMetrics = (p) => {
  const base = (p.product_id || Array.from(p.name || '').reduce((s, c) => s + c.charCodeAt(0), 0)) || 1
  const sales = (base * 131) % 320 + 80
  const rate = 90 + ((base * 17) % 10)
  return { salesText: `月销 ${sales}+`, rateText: `${rate}% 好评` }
}
const recommendProducts = ref([])
const loading = ref(true)
const hasSurvey = ref(false)
const currentUser = ref(null)
const categories = ['全部', '洁面', '爽肤水', '精华', '面霜', '防晒', '乳液']
const activeCategory = ref('全部')

onMounted(async () => {
  const userStr = localStorage.getItem('user')
  if (userStr) {
    currentUser.value = JSON.parse(userStr)
    await fetchRecommendations()
  } else {
    loading.value = false
  }
})

const fetchRecommendations = async () => {
  try {
    // Check if user has survey data (implicitly check by seeing if we get results or specific error, 
    // but here our backend returns empty list or list. 
    // Ideally backend should tell us if survey exists, but we can infer from results for now or just show empty.)
    // Actually, let's just fetch.
    const { data } = await http.get('/api/recommend', {
      params: { user_id: currentUser.value.user_id }
    })
    
    if (data && data.length > 0) {
      recommendProducts.value = data
      hasSurvey.value = true
    } else {
      // If empty, maybe no survey or no match. 
      // We can assume if it's empty, user might need to take survey or check preferences.
      // For this simple app, we'll assume empty means "take survey" or "no matches".
    }
  } catch (e) {
    console.error('Failed to fetch recommendations', e)
    ElMessage.error('获取推荐失败')
  } finally {
    loading.value = false
  }
}

const filteredProducts = computed(() => {
  if (activeCategory.value === '全部') return recommendProducts.value
  return recommendProducts.value.filter(p => p.category === activeCategory.value)
})

const goDetail = (p) => {
  router.push(`/products/${p.product_id}`)
}

const goSurvey = () => {
  router.push('/survey')
}

const goLogin = () => {
  router.push('/auth')
}
</script>

<template>
  <div class="recommend-page">
    <div class="container">
      <div class="page-header">
        <h1>为您推荐</h1>
        <p>基于您的肤质档案 AI 严选</p>
      </div>

      <!-- Loading -->
      <div v-if="loading" class="loading-state">
        <el-skeleton :rows="3" animated />
      </div>

      <!-- Not Logged In -->
      <div v-else-if="!currentUser" class="empty-state">
        <div class="icon">🔒</div>
        <h3>请先登录</h3>
        <p>登录后才能查看您的专属推荐</p>
        <el-button type="primary" @click="goLogin">去登录</el-button>
      </div>

      <!-- No Recommendations (likely no survey) -->
      <div v-else-if="recommendProducts.length === 0" class="empty-state">
        <div class="icon">📋</div>
        <h3>暂无推荐数据</h3>
        <p>您可能还没有建立肤质档案，或者没有匹配的商品。</p>
        <el-button type="primary" @click="goSurvey">去建立肤质档案</el-button>
      </div>

      <!-- Product Grid -->
      <div v-else class="product-grid">
        <el-alert
          title="以下是根据您的肤质测试结果生成的推荐列表"
          type="success"
          :closable="false"
          class="mb-20"
        />
        
        <div class="subnav">
          <div 
            v-for="cat in categories" 
            :key="cat" 
            class="pill" 
            :class="{ active: activeCategory === cat }"
            @click="activeCategory = cat"
          >
            {{ cat }}
          </div>
        </div>
        
        <el-row :gutter="20">
          <el-col :xs="24" :sm="12" :md="8" :lg="6" v-for="(p, index) in filteredProducts" :key="p.product_id">
            <el-card class="product-card" :body-style="{ padding: '0px' }" shadow="hover" @click="goDetail(p)">
              <div class="product-image">
                <img v-if="getProductImage(p.name)" :src="getProductImage(p.name)" :alt="p.name" style="width:100%;height:100%;object-fit:cover;" />
                <div v-else class="placeholder-img"><span>{{ p.name.charAt(0) }}</span></div>
                <div class="reco-badge" v-if="index < 3">TOP {{ index + 1 }}</div>
              </div>
              <div class="card-body">
                <h4>{{ p.name }}</h4>
                <p class="brand">{{ p.brand }}</p>
                <div class="tags">
                  <el-tag size="small" effect="plain">{{ p.function }}</el-tag>
                  <el-tag size="small" type="success" v-if="p.skin_match">{{ p.skin_match }}</el-tag>
                </div>
                <div class="price-row">
                  <span class="price">¥{{ p.price }}</span>
                </div>
                <div class="trust-row">
                  <span class="sales">{{ getMetrics(p).salesText }}</span>
                  <span class="rate">{{ getMetrics(p).rateText }}</span>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>
      </div>
    </div>
  </div>
</template>

<style scoped>
.recommend-page {
  padding: 40px 0;
  min-height: 80vh;
  background: #f9f9f9;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

.page-header {
  text-align: center;
  margin-bottom: 40px;
}

.page-header h1 {
  font-size: 32px;
  color: #333;
  margin-bottom: 10px;
}

.page-header p {
  color: #666;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
}

.empty-state .icon {
  font-size: 48px;
  margin-bottom: 20px;
}

.empty-state h3 {
  margin-bottom: 10px;
  color: #333;
}

.empty-state p {
  color: #666;
  margin-bottom: 20px;
}

.mb-20 {
  margin-bottom: 20px;
}

.subnav {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
  overflow-x: auto;
  padding-bottom: 6px;
}

.pill {
  padding: 8px 16px;
  border: 1px solid #e0e0e0;
  border-radius: 999px;
  background: #fff;
  color: #666;
  cursor: pointer;
  transition: all 0.2s ease;
  white-space: nowrap;
}

.pill:hover {
  border-color: #e91e63;
  color: #e91e63;
}

.pill.active {
  background: #e91e63;
  border-color: #e91e63;
  color: #fff;
  box-shadow: 0 6px 16px rgba(233, 30, 99, 0.15);
}

.product-card {
  cursor: pointer;
  transition: transform 0.3s;
  border: none;
  margin-bottom: 20px;
  position: relative;
}

.product-card:hover {
  transform: translateY(-5px);
}

.product-image {
  height: 220px;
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

.reco-badge {
  position: absolute;
  top: 10px;
  left: 10px;
  background: linear-gradient(45deg, #ff9a9e 0%, #fad0c4 99%, #fad0c4 100%);
  color: white;
  padding: 4px 10px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: bold;
  box-shadow: 0 2px 6px rgba(0,0,0,0.1);
}

.card-body {
  padding: 15px;
  background: white;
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

.tags {
  display: flex;
  gap: 5px;
  margin-bottom: 10px;
  flex-wrap: wrap;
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
.trust-row {
  display: flex;
  gap: 12px;
  align-items: center;
  margin-top: 6px;
  color: #909399;
  font-size: 12px;
}
.trust-row .sales {
  color: #f56c6c;
  font-weight: 600;
}
.trust-row .rate {
  color: #67c23a;
  font-weight: 600;
}
</style>
