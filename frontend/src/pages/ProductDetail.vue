<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import http from '../api/http'
import { ElMessage, ElRate } from 'element-plus'
 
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

const route = useRoute()
const product = ref(null)
const qty = ref(1)

const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
const comments = ref([])
const loadingComments = ref(false)

const load = async () => {
  const id = route.params.id
  const { data } = await http.get(`/api/products/${id}`)
  product.value = data
  if (user.value?.user_id && product.value?.product_id) {
    try {
      await http.post('/api/action', { user_id: user.value.user_id, product_id: product.value.product_id, action_type: 'view' })
    } catch {}
  }
  // Load comments
  loadComments()
}

const loadComments = async () => {
  if (!product.value?.product_id) return
  loadingComments.value = true
  try {
    const { data } = await http.get(`/api/products/${product.value.product_id}/comments`)
    comments.value = data
  } catch (e) {
    console.error('Failed to load comments', e)
  } finally {
    loadingComments.value = false
  }
}

const addCart = async () => {
  if (!user.value?.user_id) {
    ElMessage.error('请先登录后再加入购物车')
    return
  }
  await http.post('/api/cart/add', {
    user_id: user.value.user_id,
    product_id: product.value.product_id,
    quantity: qty.value,
  })
  ElMessage.success('已加入购物车')
  window.dispatchEvent(new CustomEvent('cart:updated'))
}

const collect = async () => {
  if (!user.value?.user_id) {
    ElMessage.error('请先登录后再收藏')
    return
  }
  await http.post('/api/action', { user_id: user.value.user_id, product_id: product.value.product_id, action_type: 'collect' })
  ElMessage.success('已收藏')
}

onMounted(load)
</script>

<template>
  <div class="detail-container" v-if="product">
    <div class="product-layout">
      <!-- Left: Image -->
      <div class="image-section">
        <div class="image-wrapper">
          <img v-if="getProductImage(product.name)" :src="getProductImage(product.name)" :alt="product.name" />
          <div v-else class="placeholder">
            <span>{{ product.name.charAt(0) }}</span>
          </div>
        </div>
      </div>

      <!-- Right: Info -->
      <div class="info-section">
        <h1 class="title">{{ product.name }}</h1>
        <div class="brand">品牌：{{ product.brand }}</div>
        
        <div class="tags">
          <el-tag effect="dark" size="small">{{ product.function }}</el-tag>
          <el-tag effect="plain" size="small">{{ product.skin_match }}</el-tag>
        </div>

        <div class="price-box">
          <span class="currency">¥</span>
          <span class="amount">{{ product.price.toFixed(2) }}</span>
        </div>
        <div class="trust-row">
          <span class="sales">{{ getMetrics(product).salesText }}</span>
          <span class="rate">{{ getMetrics(product).rateText }}</span>
        </div>

        <div class="description">
          <h4>核心成分</h4>
          <p>{{ product.ingredients || '—' }}</p>
        </div>

        <div class="actions">
          <el-input-number v-model="qty" :min="1" :max="99" size="large" />
          <el-button type="primary" size="large" @click="addCart" class="add-btn">
            加入购物车
          </el-button>
          <el-button size="large" @click="collect">
            收藏
          </el-button>
        </div>
      </div>
    </div>
    
    <!-- Comments Section -->
    <div class="comments-section" style="margin-top: 40px; padding-top: 40px; border-top: 1px solid #e0e0e0">
      <h3 style="margin-bottom: 20px">商品评价</h3>
      
      <div v-if="loadingComments" style="text-align: center; padding: 40px">
        <el-icon class="is-loading"><svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"></path></svg></el-icon>
        <p style="margin-top: 10px">加载评论中...</p>
      </div>
      
      <div v-else-if="comments.length === 0" style="text-align: center; padding: 40px; color: #999">
        <p>暂无评论</p>
      </div>
      
      <div v-else class="comment-list">
        <div v-for="comment in comments" :key="comment.id" class="comment-item" style="padding: 20px; border-bottom: 1px solid #f0f0f0">
          <div class="comment-header" style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px">
            <div class="comment-user" style="font-weight: bold">{{ comment.username }}</div>
            <div class="comment-rating">
              <el-rate v-model="comment.rating" :max="5" disabled show-score />
            </div>
          </div>
          <div class="comment-content" style="margin-bottom: 10px">{{ comment.content }}</div>
          <div class="comment-time" style="font-size: 12px; color: #999">{{ new Date(comment.timestamp).toLocaleString() }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.detail-container {
  max-width: 1200px;
  margin: 40px auto;
  padding: 0 20px;
}

.product-layout {
  display: flex;
  gap: 60px;
  background: #fff;
  padding: 40px;
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0,0,0,0.05);
}

.image-section {
  flex: 1;
  max-width: 500px;
}

.image-wrapper {
  width: 100%;
  padding-bottom: 100%; /* 1:1 Aspect Ratio */
  position: relative;
  background: #f8f9fa;
  border-radius: 12px;
  overflow: hidden;
}

.image-wrapper img {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.placeholder {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 80px;
  color: #dee2e6;
  font-weight: bold;
}

.info-section {
  flex: 1;
  padding-top: 20px;
}

.title {
  font-size: 2rem;
  color: #2c3e50;
  margin: 0 0 10px;
}

.brand {
  font-size: 1rem;
  color: #868e96;
  margin-bottom: 20px;
}

.tags {
  display: flex;
  gap: 10px;
  margin-bottom: 30px;
}

.price-box {
  color: #e91e63;
  margin-bottom: 30px;
  display: flex;
  align-items: baseline;
}

.currency {
  font-size: 1.5rem;
  margin-right: 4px;
}

.amount {
  font-size: 2.5rem;
  font-weight: 700;
}
.trust-row {
  display: flex;
  gap: 12px;
  align-items: center;
  margin: 8px 0 20px;
  color: #909399;
  font-size: 14px;
}
.trust-row .sales {
  color: #f56c6c;
  font-weight: 600;
}
.trust-row .rate {
  color: #67c23a;
  font-weight: 600;
}

.description {
  margin-bottom: 40px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 8px;
}

.description h4 {
  margin: 0 0 10px;
  color: #495057;
}

.description p {
  margin: 0;
  color: #6c757d;
  line-height: 1.6;
}

.actions {
  display: flex;
  gap: 20px;
}

.add-btn {
  flex: 1;
  max-width: 200px;
}

@media (max-width: 768px) {
  .product-layout {
    flex-direction: column;
    padding: 20px;
    gap: 30px;
  }
}
</style>
