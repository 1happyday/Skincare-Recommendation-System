<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import http from '../api/http'
import { ElMessage } from 'element-plus'

const router = useRouter()
const user = ref(JSON.parse(localStorage.getItem('user') || 'null'))
const cart = ref({ items: [], total: 0 })
const loading = ref(false)
const selectedIds = ref([])

const loadCart = async () => {
  if (!user.value?.user_id) return
  loading.value = true
  try {
    const { data } = await http.get('/api/cart', { params: { user_id: user.value.user_id } })
    cart.value = data
  } finally {
    loading.value = false
  }
}

const updateQty = async (row) => {
  await http.patch(`/api/cart/item/${row.id}`, { quantity: row.quantity })
  await loadCart()
}

const removeSelected = async () => {
  if (selectedIds.value.length === 0) return
  await http.delete('/api/cart/items', { data: { ids: selectedIds.value } })
  ElMessage.success('已删除选中商品')
  selectedIds.value = []
  await loadCart()
}

const selectedTotal = computed(() => {
  if (selectedIds.value.length === 0) return cart.value.total
  return cart.value.items
    .filter(i => selectedIds.value.includes(i.id))
    .reduce((sum, i) => sum + i.subtotal, 0)
})

const checkoutTo = computed(() => {
  if (selectedIds.value.length > 0) {
    return { name: 'checkout', query: { ids: selectedIds.value.join(',') } }
  }
  return { name: 'checkout' }
})

onMounted(loadCart)
</script>

<template>
  <div class="cart">
    <el-card>
      <h3>购物车</h3>
      <div v-if="!user || !user.user_id" class="hint">请先登录后查看购物车</div>
      <div v-else>
        <div class="toolbar">
          <el-button type="danger" @click="removeSelected" :disabled="selectedIds.length===0">批量删除</el-button>
        </div>
        <el-table :data="cart.items" v-loading="loading" @selection-change="sel => selectedIds = sel.map(i => i.id)" style="width: 100%">
          <el-table-column type="selection" width="55" />
          <el-table-column label="图片" width="80">
            <template #default="{ row }">
              <el-image :src="row.image" style="width: 50px; height: 50px" fit="cover" />
            </template>
          </el-table-column>
          <el-table-column prop="name" label="商品" />
          <el-table-column prop="brand" label="品牌" width="120" />
          <el-table-column prop="price" label="单价" width="120">
            <template #default="{ row }">¥ {{ row.price.toFixed(2) }}</template>
          </el-table-column>
          <el-table-column label="数量" width="160">
            <template #default="{ row }">
              <el-input-number v-model="row.quantity" :min="1" :max="99" @change="() => updateQty(row)" />
            </template>
          </el-table-column>
          <el-table-column prop="subtotal" label="小计" width="120">
            <template #default="{ row }">¥ {{ row.subtotal.toFixed(2) }}</template>
          </el-table-column>
        </el-table>
        <div class="total">
          <span>合计：<b>¥ {{ selectedTotal.toFixed(2) }}</b></span>
          <el-button type="primary" style="margin-left: 20px;" @click="router.push(checkoutTo)">去结算</el-button>
        </div>
      </div>
    </el-card>
  </div>
</template>

<style scoped>
.cart { max-width: 980px; margin: 30px auto; }
.toolbar { margin: 8px 0; }
.total { text-align: right; margin-top: 12px; font-size: 16px; }
.hint { color: #888; }
</style>