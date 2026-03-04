<script setup>
import { ref, onMounted, computed } from 'vue'
import http from '../api/http'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'

const getMetrics = (p) => {
  const base = (p.product_id || Array.from(p.name || '').reduce((s, c) => s + c.charCodeAt(0), 0)) || 1
  const sales = (base * 131) % 320 + 80
  const rate = 90 + ((base * 17) % 10)
  return { salesText: `月销 ${sales}+`, rateText: `${rate}% 好评` }
}

const products = ref([])
const loading = ref(false)
const q = ref('')
const router = useRouter()
const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
const categories = ['全部', '洁面', '爽肤水', '精华', '面霜', '防晒', '乳液']
const activeCategory = ref('全部')
const displayedProducts = computed(() => {
  if (activeCategory.value === '全部') return products.value
  return products.value.filter(p => p.category === activeCategory.value)
})

const fetchProducts = async () => {
  loading.value = true
  try {
    const params = { q: q.value || undefined }
    if (activeCategory.value && activeCategory.value !== '全部') {
      params.category = activeCategory.value
    }
    const { data } = await http.get('/api/products', { params })
    products.value = data
  } finally {
    loading.value = false
  }
}

onMounted(fetchProducts)

const goDetail = (p) => router.push(`/products/${p.product_id}`)

const addCart = async (p) => {
  if (!user.value?.user_id) {
    ElMessage.error('请先登录后再加入购物车')
    return
  }
  await http.post('/api/cart/add', { user_id: user.value.user_id, product_id: p.product_id, quantity: 1 })
  ElMessage.success('已加入购物车')
  window.dispatchEvent(new CustomEvent('cart:updated'))
}

const switchCategory = (cat) => {
  activeCategory.value = cat
  fetchProducts()
}
</script>

<template>
  <div class="products-container">
    <div class="header-section">
      <h2>全线产品</h2>
      <div class="toolbar">
        <el-input 
          v-model="q" 
          placeholder="搜索您感兴趣的护肤品..." 
          class="search-input"
          @keyup.enter="fetchProducts"
        >
          <template #append>
            <el-button @click="fetchProducts" :loading="loading">搜索</el-button>
          </template>
        </el-input>
      </div>
    </div>

    <div class="subnav">
      <div 
        v-for="cat in categories" 
        :key="cat" 
        class="pill" 
        :class="{ active: activeCategory === cat }"
        @click="switchCategory(cat)"
      >
        {{ cat }}
      </div>
    </div>

    <el-empty v-if="!loading && products.length === 0" description="暂无商品" />

    <el-row :gutter="24" v-else v-loading="loading">
      <el-col :xs="24" :sm="12" :md="8" :lg="6" v-for="p in displayedProducts" :key="p.product_id">
        <el-card class="product-card" :body-style="{ padding: '0px' }" shadow="hover">
          <div class="product-image" @click="goDetail(p)">
            <img v-if="p.image" :src="p.image" :alt="p.name" class="real-img" />
            <div v-else class="placeholder-img">
              <span>{{ p.name.charAt(0) }}</span>
            </div>
          </div>
          <div class="product-info">
            <div class="brand-tag">{{ p.brand }}</div>
            <h3 class="product-title" @click="goDetail(p)" :title="p.name">{{ p.name }}</h3>
            <div class="product-meta">
              <el-tag size="small" effect="plain" round>{{ p.function }}</el-tag>
            </div>
          <div class="trust-row">
            <span class="sales">{{ getMetrics(p).salesText }}</span>
            <span class="rate">{{ getMetrics(p).rateText }}</span>
          </div>
            <div class="product-bottom">
              <div class="price">¥ {{ p.price.toFixed(2) }}</div>
              <el-button type="primary" circle size="small" @click="addCart(p)">
                <span style="font-size: 16px;">+</span>
              </el-button>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<style scoped>
.products-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 40px 20px;
  background: #f9f9f9;
}

.header-section {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  flex-wrap: wrap;
  gap: 20px;
}

.header-section h2 {
  font-size: 24px;
  color: #303133;
  margin: 0;
}

.search-input {
  width: 300px;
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
  margin-bottom: 24px;
  transition: transform 0.3s;
  border: none;
  border-radius: 12px;
  overflow: hidden;
}

.product-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 12px 24px rgba(0,0,0,0.1);
}

.product-image {
  height: 200px;
  background-color: #f5f7fa;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
}

.real-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.5s ease;
}

.product-card:hover .real-img {
  transform: scale(1.05);
}

.placeholder-img {
  width: 80px;
  height: 80px;
  background: #e0e5eb;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  color: #909399;
  font-weight: bold;
}

.product-info {
  padding: 16px;
}

.brand-tag {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.product-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 8px;
  line-height: 1.4;
  height: 44px; /* Limit to 2 lines */
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  cursor: pointer;
}

.product-title:hover {
  color: #409eff;
}

.product-meta {
  margin-bottom: 12px;
}
.trust-row {
  display: flex;
  gap: 12px;
  align-items: center;
  margin-top: 4px;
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

.product-bottom {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 8px;
}

.price {
  color: #f56c6c;
  font-weight: 700;
  font-size: 18px;
}
</style>
