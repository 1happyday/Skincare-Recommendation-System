<template>
  <div class="orders">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>我的订单</span>
        </div>
      </template>

      <div v-if="!user" class="notice">请先登录查看订单。</div>
      <div v-else>
        <el-empty v-if="orders.length === 0" description="暂无订单" />
        <div v-else class="order-list">
          <el-card v-for="o in orders" :key="o.order_id" class="order" shadow="never">
            <div class="header">
              <div class="left">
                <span class="no">订单号：{{ o.order_id }}</span>
                <el-tag :type="statusType(o.status)" effect="plain">{{ statusMap[o.status] || o.status }}</el-tag>
              </div>
              <div class="right">
                <span>总价：<b>¥ {{ o.total_price.toFixed(2) }}</b></span>
                <el-tag type="info" effect="plain" style="margin-right: 10px">{{ payMap[o.payment_method] || o.payment_method }}</el-tag>
                <el-button v-if="o.status === 'pending'" type="primary" size="small" @click="payOrder(o)">去支付</el-button>
                <el-button v-if="o.status === 'shipped'" type="success" size="small" @click="confirmReceipt(o)">确认收货</el-button>
              </div>
            </div>
            <el-table :data="o.items" size="small" style="width: 100%">
              <el-table-column label="图片" width="80">
                <template #default="{ row }">
                  <el-image :src="row.image" style="width: 50px; height: 50px" fit="cover" />
                </template>
              </el-table-column>
              <el-table-column prop="name" label="商品" />
              <el-table-column prop="quantity" label="数量" width="120" />
              <el-table-column label="单价" width="120">
                <template #default="{ row }">¥ {{ row.price.toFixed(2) }}</template>
              </el-table-column>
              <el-table-column label="操作" width="100">
                <template #default="{ row }">
                  <el-button v-if="o.status === 'done'" type="primary" size="small" @click="openCommentDialog(o, row)">评论</el-button>
                </template>
              </el-table-column>
            </el-table>
          </el-card>
        </div>
      </div>
    </el-card>
  </div>
  
  <!-- Comment Dialog -->
  <el-dialog v-model="commentDialog" title="商品评论" width="500px">
    <div v-if="currentProduct">
      <div class="product-info" style="margin-bottom: 20px">
        <el-image :src="currentProduct.image" style="width: 80px; height: 80px; margin-right: 15px" fit="cover" />
        <div>
          <h4>{{ currentProduct.name }}</h4>
          <p style="color: #666">订单号：{{ currentOrder.order_id }}</p>
        </div>
      </div>
      
      <div class="rating-section" style="margin-bottom: 20px">
        <span style="margin-right: 10px">评分：</span>
        <el-rate v-model="commentRating" :max="5" show-score />
      </div>
      
      <div class="content-section">
        <span style="display: block; margin-bottom: 10px">评论内容：</span>
        <el-input
          v-model="commentContent"
          type="textarea"
          :rows="4"
          placeholder="请输入您的评论..."
        />
      </div>
    </div>
    
    <template #footer>
      <span class="dialog-footer">
        <el-button @click="commentDialog = false">取消</el-button>
        <el-button type="primary" @click="submitComment">提交评论</el-button>
      </span>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import http from '../api/http'
import { ElMessage, ElMessageBox, ElDialog, ElRate, ElInput } from 'element-plus'

const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
const orders = ref([])
const statusMap = { pending: '待支付', paid: '已支付', shipped: '已发货', done: '已完成', cancel: '已取消' }
const payMap = { wechat: '微信', alipay: '支付宝', card: '银行卡', auto: '系统默认' }

// Comment dialog state
const commentDialog = ref(false)
const currentOrder = ref(null)
const currentProduct = ref(null)
const commentContent = ref('')
const commentRating = ref(5)

const statusType = (s) => ({ pending: 'warning', paid: 'success', shipped: 'info', done: '', cancel: 'danger' }[s] || '')

const load = async () => {
  if (!user.value?.user_id) return
  const { data } = await http.get('/api/orders', { params: { user_id: user.value.user_id } })
  orders.value = Array.isArray(data) ? data : []
}

const payOrder = async (order) => {
  try {
    await ElMessageBox.confirm('确认支付该订单？', '提示', { confirmButtonText: '确定', cancelButtonText: '取消' })
    await http.patch('/api/order/status', { order_id: order.order_id, status: 'paid' })
    ElMessage.success('支付成功')
    load()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('支付失败')
  }
}

const confirmReceipt = async (order) => {
  try {
    await ElMessageBox.confirm('确认已收到商品？', '提示', { confirmButtonText: '确定', cancelButtonText: '取消' })
    await http.patch('/api/order/status', { order_id: order.order_id, status: 'done' })
    ElMessage.success('确认收货成功')
    load()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('操作失败')
  }
}

const openCommentDialog = (order, product) => {
  currentOrder.value = order
  currentProduct.value = product
  commentContent.value = ''
  commentRating.value = 5
  commentDialog.value = true
}

const submitComment = async () => {
  if (!commentContent.value.trim()) {
    ElMessage.warning('请输入评论内容')
    return
  }
  
  if (!currentOrder.value || !currentProduct.value) {
    ElMessage.error('评论信息不完整')
    return
  }
  
  try {
    console.log('提交评论请求:', {
      user_id: user.value.user_id,
      product_id: currentProduct.value.product_id,
      order_id: currentOrder.value.order_id,
      content: commentContent.value,
      rating: commentRating.value
    })
    
    const response = await http.post('/api/comments', {
      user_id: user.value.user_id,
      product_id: currentProduct.value.product_id,
      order_id: currentOrder.value.order_id,
      content: commentContent.value,
      rating: commentRating.value
    })
    
    console.log('评论成功响应:', response.data)
    ElMessage.success('评论成功')
    commentDialog.value = false
  } catch (e) {
    console.error('评论失败:', e)
    const errorMessage = e.response?.data?.error || e.message || '评论失败'
    ElMessage.error(`评论失败: ${errorMessage}`)
  }
}

onMounted(load)
</script>

<style scoped>
.orders { max-width: 980px; margin: 24px auto; }
.order-list { display: flex; flex-direction: column; gap: 12px; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 8px; }
.left { display: flex; align-items: center; gap: 10px; }
.right { display: flex; align-items: center; gap: 12px; }
.no { color: #666; }
.notice { color: #c00; }
</style>