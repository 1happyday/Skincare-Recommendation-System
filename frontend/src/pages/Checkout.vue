<template>
  <div class="checkout">
    <el-card shadow="hover">
      <template #header>
        <div class="card-header">
          <span>结算</span>
        </div>
      </template>

      <div v-if="!user" class="notice">请先登录后再结算。</div>
      <div v-else>
        <el-steps :active="3" finish-status="success" align-center style="margin-bottom: 16px">
          <el-step title="购物车" />
          <el-step title="收货地址" />
          <el-step title="支付下单" />
        </el-steps>

        <section>
          <h3>购物车商品</h3>
          <el-empty v-if="cart.items.length === 0" description="购物车为空" />
          <el-table v-else :data="cart.items" style="width: 100%" size="small">
            <el-table-column prop="name" label="商品" />
            <el-table-column prop="quantity" label="数量" width="120" />
            <el-table-column label="单价" width="120">
              <template #default="{ row }">¥ {{ row.price.toFixed(2) }}</template>
            </el-table-column>
            <el-table-column label="小计" width="120">
              <template #default="{ row }">¥ {{ row.subtotal.toFixed(2) }}</template>
            </el-table-column>
          </el-table>
          <div class="total">商品总价：<strong>¥ {{ cart.total.toFixed(2) }}</strong></div>
        </section>

        <el-divider />

        <section class="addr">
          <h3>收货地址</h3>
          <el-radio-group v-model="addressId">
            <div class="addr-list">
              <el-card v-for="a in addresses" :key="a.id" class="addr-card" shadow="never">
                <div class="addr-row">
                  <el-radio :label="a.id">{{ a.receiver }} · {{ a.phone }}</el-radio>
                </div>
                <div class="addr-detail">{{ a.detail }}</div>
              </el-card>
            </div>
          </el-radio-group>

          <div class="addr-form">
            <h4>新增地址</h4>
            <el-form label-width="80px" :model="form" @submit.prevent>
              <el-form-item label="收件人">
                <el-input v-model="form.receiver" placeholder="收件人" />
              </el-form-item>
              <el-form-item label="手机号">
                <el-input v-model="form.phone" placeholder="手机号" />
              </el-form-item>
              <el-form-item label="详细地址">
                <el-input v-model="form.detail" placeholder="详细地址" />
              </el-form-item>
              <el-form-item>
                <el-button type="primary" @click="createAddress">保存地址</el-button>
              </el-form-item>
            </el-form>
          </div>
        </section>

        <el-divider />

        

        <div class="actions">
          <el-button type="success" :disabled="!canSubmit" @click="submitOrder">提交订单</el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import http from '../api/http'
import { ElMessage } from 'element-plus'

const route = useRoute()
const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
const cart = ref({ items: [], total: 0 })
const addresses = ref([])
const addressId = ref(null)
const form = ref({ receiver: '', phone: '', detail: '' })

const canSubmit = computed(() => cart.value.items.length > 0 && addressId.value)

const loadCart = async () => {
  if (!user.value?.user_id) return
  const { data } = await http.get('/api/cart', { params: { user_id: user.value.user_id } })
  
  let items = data?.items || []
  let total = data?.total || 0
  
  // Filter items if ids are present in query
  if (route.query.ids) {
    const ids = route.query.ids.split(',').map(Number)
    items = items.filter(item => ids.includes(item.id))
    total = items.reduce((sum, item) => sum + item.subtotal, 0)
  }
  
  cart.value = { items, total }
}

const loadAddresses = async () => {
  if (!user.value?.user_id) return
  const { data } = await http.get('/api/addresses', { params: { user_id: user.value.user_id } })
  addresses.value = Array.isArray(data) ? data : []
  if (addresses.value.length && !addressId.value) addressId.value = addresses.value[0].id
}

const createAddress = async () => {
  if (!user.value?.user_id) { ElMessage.error('未登录'); return }
  const { receiver, phone, detail } = form.value
  if (!receiver || !phone || !detail) { ElMessage.warning('请完整填写地址'); return }
  const { data } = await http.post('/api/address', { user_id: user.value.user_id, receiver, phone, detail })
  if (data?.id) {
    ElMessage.success('地址已保存')
    form.value = { receiver: '', phone: '', detail: '' }
    await loadAddresses()
    addressId.value = data.id
  } else {
    ElMessage.error('保存失败')
  }
}

const submitOrder = async () => {
  if (!user.value?.user_id) { ElMessage.error('未登录'); return }
  if (!addressId.value) { ElMessage.warning('请选择或新增地址'); return }
  try {
    const payload = {
      user_id: user.value.user_id,
      address_id: addressId.value,
    }
    // Pass item_ids if we are doing partial checkout
    if (route.query.ids) {
        payload.item_ids = cart.value.items.map(i => i.id)
    }
    
    const { data } = await http.post('/api/order/create', payload)
    if (data?.order_id) {
      ElMessage.success(`下单成功，订单号：${data.order_id}`)
      setTimeout(() => window.location.href = '/orders', 800)
    } else {
      ElMessage.error(data?.error || '下单失败')
    }
  } catch (e) {
    ElMessage.error('下单失败')
  }
}

onMounted(() => {
  if (user.value) {
    loadCart()
    loadAddresses()
  }
})
</script>

<style scoped>
.checkout { max-width: 980px; margin: 24px auto; }
.card-header { display: flex; justify-content: space-between; align-items: center; }
.total { text-align: right; margin: 10px 0; }
.addr-list { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 8px 0 16px; }
.addr-card { padding: 8px; }
.addr-row { display: flex; align-items: center; }
.addr-detail { color: #666; margin-top: 4px; }
.addr-form { margin-top: 10px; }
.actions { margin-top: 16px; text-align: right; }
.notice { color: #c00; }
</style>
