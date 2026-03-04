<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import http from '../api/http'
import { ElMessage } from 'element-plus'

const router = useRouter()
const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
const historyItems = ref([])
const loading = ref(true)

const loadHistory = async () => {
  if (!user.value?.user_id) {
    loading.value = false
    return
  }
  
  try {
    const { data } = await http.get('/api/user/actions', { params: { user_id: user.value.user_id } })
    // 过滤出浏览记录
    const viewActions = data.filter(action => action.action_type === 'view')
    
    // 获取商品详情
    const productIds = [...new Set(viewActions.map(action => action.product_id))]
    if (productIds.length > 0) {
      const { data: products } = await http.get('/api/products')
      const productMap = new Map(products.map(p => [p.product_id, p]))
      
      // 合并浏览记录和商品详情
      const historyWithProducts = viewActions.map(action => ({
        ...action,
        product: productMap.get(action.product_id)
      })).filter(item => item.product) // 过滤掉没有商品详情的记录
      
      // 按时间排序，最新的在前
      historyItems.value = historyWithProducts.sort((a, b) => 
        new Date(b.timestamp) - new Date(a.timestamp)
      )
    }
  } catch (e) {
    ElMessage.error('获取浏览历史失败')
  } finally {
    loading.value = false
  }
}

const goDetail = (product) => {
  router.push(`/products/${product.product_id}`)
}

const clearHistory = async () => {
  // 这里可以添加清空历史记录的API调用
  ElMessage.success('浏览历史已清空')
  historyItems.value = []
}

const goLogin = () => {
  router.push('/auth')
}

onMounted(loadHistory)
</script>

<template>
  <div class="history">
    <div class="container">
      <div class="page-header">
        <h1>浏览历史记录</h1>
        <p>查看您最近浏览的商品</p>
      </div>

      <div v-if="loading" class="loading">
        <el-skeleton :rows="3" animated />
      </div>

      <div v-else-if="!user">
        <el-empty description="请先登录">
          <el-button type="primary" @click="goLogin">去登录</el-button>
        </el-empty>
      </div>

      <div v-else-if="historyItems.length === 0">
        <el-empty description="暂无浏览历史" />
      </div>

      <div v-else>
        <div class="history-header">
          <span>共 {{ historyItems.length }} 条记录</span>
          <el-button type="text" @click="clearHistory">清空历史</el-button>
        </div>
        
        <div class="history-list">
          <el-card v-for="item in historyItems" :key="item.id" class="history-item">
            <div class="item-content">
              <div class="item-image">
                <el-image 
                  :src="item.product.image" 
                  style="width: 100px; height: 100px" 
                  fit="cover" 
                  @click="goDetail(item.product)"
                />
              </div>
              <div class="item-info" @click="goDetail(item.product)">
                <h3>{{ item.product.name }}</h3>
                <p class="brand">{{ item.product.brand }}</p>
                <p class="price">¥ {{ item.product.price.toFixed(2) }}</p>
                <p class="time">{{ new Date(item.timestamp).toLocaleString() }}</p>
              </div>
            </div>
          </el-card>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.history {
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

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.history-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
}

.history-item {
  cursor: pointer;
  transition: transform 0.3s;
}

.history-item:hover {
  transform: translateY(-5px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.item-content {
  display: flex;
  gap: 16px;
}

.item-image {
  flex-shrink: 0;
}

.item-info {
  flex: 1;
}

.item-info h3 {
  margin: 0 0 8px 0;
  font-size: 16px;
  font-weight: 500;
}

.brand {
  margin: 0 0 8px 0;
  font-size: 14px;
  color: #666;
}

.price {
  margin: 0 0 8px 0;
  font-size: 16px;
  font-weight: 600;
  color: #e91e63;
}

.time {
  margin: 0;
  font-size: 12px;
  color: #999;
}

.loading {
  margin-top: 20px;
}
</style>
