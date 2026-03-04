<script setup>
import { ref, onMounted, computed } from 'vue'
import http from '../api/http'
import { ElMessage } from 'element-plus'

const currentUser = ref(JSON.parse(localStorage.getItem('user') || 'null'))
const tab = ref('users')
const users = ref([])
const products = ref([])
const adminOrders = ref([])
const statusFilter = ref('全部')
const userForm = ref({ email: '', is_admin: false })
const createForm = ref({ username: '', email: '', password: '' })
const profileDialog = ref(false)
const profileData = ref(null)
const productForm = ref({ name: '', brand: '', category: '', price: null, ingredients: '', function: '', skin_match: '', image: '' })
const editingUserId = ref(null)
const editingProductId = ref(null)
const loading = ref(false)

const isAdmin = computed(() => {
  const u = currentUser.value
  if (!u) return false
  return Number(u.is_admin) === 1 || (u.username && u.username.toLowerCase() === 'admin')
})

const loadUsers = async () => {
  loading.value = true
  try {
    const { data } = await http.get('/api/admin/users', { params: { user_id: currentUser.value.user_id } })
    users.value = data
  } catch (e) {
    ElMessage.error('获取用户列表失败')
  } finally {
    loading.value = false
  }
}
const loadProducts = async () => {
  loading.value = true
  try {
    const { data } = await http.get('/api/products')
    products.value = data
  } finally {
    loading.value = false
  }
}
const loadAdminOrders = async () => {
  loading.value = true
  try {
    const params = { user_id: currentUser.value.user_id }
    if (statusFilter.value && statusFilter.value !== '全部') params.status = statusFilter.value
    const { data } = await http.get('/api/admin/orders', { params })
    adminOrders.value = Array.isArray(data) ? data : []
  } catch (e) {
    ElMessage.error('获取订单失败')
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  if (!isAdmin.value) return
  loadUsers()
  loadProducts()
  loadAdminOrders()
})
const seedDemoUsers = async () => {
  loading.value = true
  try {
    await http.post('/api/admin/seed-demo-users', {}, { params: { user_id: currentUser.value.user_id } })
    ElMessage.success('已生成示例用户')
    await loadUsers()
  } catch (e) {
    ElMessage.error('生成示例用户失败')
  } finally {
    loading.value = false
  }
}

const startEditUser = (u) => {
  editingUserId.value = u.user_id
  userForm.value.email = u.email || ''
  userForm.value.is_admin = u.is_admin === 1
}
const saveUser = async () => {
  if (!editingUserId.value) return
  await http.patch(`/api/admin/user/${editingUserId.value}`, userForm.value, { params: { user_id: currentUser.value.user_id } })
  editingUserId.value = null
  await loadUsers()
}
const createUser = async () => {
  if (!createForm.value.username || !createForm.value.password) {
    ElMessage.error('请填写用户名和密码')
    return
  }
  try {
    await http.post('/api/admin/user', createForm.value, { params: { user_id: currentUser.value.user_id } })
    ElMessage.success('新增用户成功')
    createForm.value = { username: '', email: '', password: '' }
    await loadUsers()
  } catch (e) {
    const status = e?.response?.status
    if (status === 403) {
      ElMessage.error('新增用户失败：需要管理员权限')
    } else if (status === 404) {
      ElMessage.error('新增用户失败：接口不存在或后端未更新，请重启后端')
    } else if (status === 409) {
      ElMessage.error('新增用户失败：用户名已存在')
    } else {
      ElMessage.error('新增用户失败')
    }
  }
}
const deleteUser = async (u) => {
  await http.delete(`/api/admin/user/${u.user_id}`, { params: { user_id: currentUser.value.user_id } })
  await loadUsers()
}
const viewProfile = async (u) => {
  try {
    const { data } = await http.get('/api/user/profile', { params: { user_id: u.user_id } })
    profileData.value = data
    profileDialog.value = true
  } catch (e) {
    ElMessage.error('获取用户档案失败')
  }
}

const startEditProduct = (p) => {
  editingProductId.value = p.product_id
  productForm.value = { name: p.name, brand: p.brand, category: p.category, price: p.price, ingredients: p.ingredients || '', function: p.function || '', skin_match: p.skin_match || '', image: p.image || '' }
}
const saveProduct = async () => {
  if (editingProductId.value) {
    await http.patch(`/api/admin/product/${editingProductId.value}`, productForm.value, { params: { user_id: currentUser.value.user_id } })
  } else {
    await http.post('/api/admin/products', productForm.value, { params: { user_id: currentUser.value.user_id } })
  }
  editingProductId.value = null
  productForm.value = { name: '', brand: '', category: '', price: null, ingredients: '', function: '', skin_match: '', image: '' }
  await loadProducts()
}
const deleteProduct = async (p) => {
  await http.delete(`/api/admin/product/${p.product_id}`, { params: { user_id: currentUser.value.user_id } })
  await loadProducts()
}

const setOrderStatus = async (o, s) => {
  loading.value = true
  try {
    await http.patch('/api/admin/order/status', { order_id: o.order_id, status: s }, { params: { user_id: currentUser.value.user_id } })
    ElMessage.success('订单状态已更新')
    await loadAdminOrders()
  } catch (e) {
    const status = e?.response?.status
    if (status === 403) ElMessage.error('需要管理员权限')
    else ElMessage.error('更新订单状态失败')
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="admin" v-if="isAdmin">
    <el-card class="card" shadow="hover">
      <h2>管理员控制台</h2>
      <el-tabs v-model="tab">
        <el-tab-pane label="用户管理" name="users">
          <div style="margin-bottom:10px; display:flex; gap:10px;">
            <el-input v-model="createForm.username" placeholder="用户名" style="width:180px" />
            <el-input v-model="createForm.email" placeholder="邮箱(可选)" style="width:220px" />
            <el-input v-model="createForm.password" placeholder="密码" type="password" style="width:200px" />
            <el-button type="primary" @click="createUser">新增用户</el-button>
          </div>
          <div class="split">
            <div class="left" v-if="users.length > 0">
              <el-table :data="users" v-loading="loading" border style="width: 100%">
                <el-table-column prop="user_id" label="ID" width="80" />
                <el-table-column prop="username" label="用户名" />
                <el-table-column prop="email" label="邮箱" />
                <el-table-column prop="is_admin" label="管理员" width="100">
                  <template #default="{ row }">
                    <el-tag :type="row.is_admin === 1 ? 'success' : 'info'">{{ row.is_admin === 1 ? '是' : '否' }}</el-tag>
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="320">
                  <template #default="{ row }">
                    <el-button size="small" @click="startEditUser(row)">编辑</el-button>
                    <el-button size="small" @click="viewProfile(row)">查看档案</el-button>
                    <el-button size="small" type="danger" @click="deleteUser(row)">删除</el-button>
                  </template>
                </el-table-column>
              </el-table>
            </div>
            <div class="right">
              <h3>编辑用户</h3>
              <el-form label-width="90px">
                <el-form-item label="邮箱">
                  <el-input v-model="userForm.email" placeholder="邮箱" />
                </el-form-item>
                <el-form-item label="管理员">
                  <el-switch v-model="userForm.is_admin" />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" :disabled="!editingUserId" @click="saveUser">保存</el-button>
                </el-form-item>
              </el-form>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane label="商品管理" name="products">
          <div class="split">
            <div class="left">
              <el-table :data="products" v-loading="loading" border>
                <el-table-column prop="product_id" label="ID" width="80" />
                <el-table-column prop="name" label="名称" />
                <el-table-column prop="brand" label="品牌" width="120" />
                <el-table-column prop="category" label="分类" width="120" />
                <el-table-column prop="price" label="价格" width="120">
                  <template #default="{ row }">¥ {{ Number(row.price).toFixed(2) }}</template>
                </el-table-column>
                <el-table-column label="操作" width="240">
                  <template #default="{ row }">
                    <el-button size="small" @click="startEditProduct(row)">编辑</el-button>
                    <el-button size="small" type="danger" @click="deleteProduct(row)">删除</el-button>
                  </template>
                </el-table-column>
              </el-table>
            </div>
            <div class="right">
              <h3>{{ editingProductId ? '编辑商品' : '新增商品' }}</h3>
              <el-form label-width="90px">
                <el-form-item label="名称">
                  <el-input v-model="productForm.name" />
                </el-form-item>
                <el-form-item label="品牌">
                  <el-input v-model="productForm.brand" />
                </el-form-item>
                <el-form-item label="分类">
                  <el-input v-model="productForm.category" />
                </el-form-item>
                <el-form-item label="价格">
                  <el-input v-model.number="productForm.price" />
                </el-form-item>
                <el-form-item label="成分">
                  <el-input type="textarea" v-model="productForm.ingredients" />
                </el-form-item>
                <el-form-item label="功效">
                  <el-input v-model="productForm.function" />
                </el-form-item>
                <el-form-item label="适用肤质">
                  <el-input v-model="productForm.skin_match" />
                </el-form-item>
                <el-form-item label="图片URL">
                  <el-input v-model="productForm.image" placeholder="https://..." />
                </el-form-item>
                <el-form-item>
                  <el-button type="primary" @click="saveProduct">{{ editingProductId ? '保存' : '新增' }}</el-button>
                </el-form-item>
              </el-form>
            </div>
          </div>
        </el-tab-pane>
        <el-tab-pane label="发货管理" name="orders">
          <div class="toolbar" style="margin-bottom:10px; display:flex; gap:10px;">
            <el-select v-model="statusFilter" placeholder="筛选状态" style="width: 160px" @change="loadAdminOrders">
              <el-option label="全部" value="全部" />
              <el-option label="待支付" value="pending" />
              <el-option label="已支付" value="paid" />
              <el-option label="已发货" value="shipped" />
              <el-option label="已完成" value="done" />
              <el-option label="已取消" value="cancel" />
            </el-select>
            <el-button @click="loadAdminOrders">刷新</el-button>
          </div>
          <el-table :data="adminOrders" v-loading="loading" border>
            <el-table-column prop="order_id" label="订单号" width="100" />
            <el-table-column prop="username" label="用户" width="160" />
            <el-table-column prop="total_price" label="金额" width="120">
              <template #default="{ row }">¥ {{ Number(row.total_price).toFixed(2) }}</template>
            </el-table-column>
            <el-table-column prop="payment_method" label="支付方式" width="120" />
            <el-table-column prop="status" label="状态" width="120">
              <template #default="{ row }">
                <el-tag :type="row.status==='pending'?'warning':row.status==='paid'?'success':row.status==='shipped'?'info':row.status==='done'?'':'danger'">
                  {{ {pending:'待支付', paid:'已支付', shipped:'已发货', done:'已完成', cancel:'已取消'}[row.status] }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="商品清单">
              <template #default="{ row }">
                <div style="display:flex; flex-wrap:wrap; gap:8px;">
                  <el-tag v-for="it in row.items" :key="it.product_id" effect="plain">
                    {{ it.name }} × {{ it.quantity }}
                  </el-tag>
                </div>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="260">
              <template #default="{ row }">
                <el-button size="small" type="primary" :disabled="!(row.status==='paid' || row.status==='pending')" @click="setOrderStatus(row, 'shipped')">发货</el-button>
                <el-button size="small" type="success" :disabled="row.status!=='shipped'" @click="setOrderStatus(row, 'done')">已送达</el-button>
                <el-button size="small" type="danger" :disabled="row.status==='done'" @click="setOrderStatus(row, 'cancel')">取消订单</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-card>
    <el-dialog v-model="profileDialog" title="用户档案" width="600px">
      <div v-if="profileData">
        <p><b>用户名：</b>{{ profileData.username }}</p>
        <p><b>邮箱：</b>{{ profileData.email || '—' }}</p>
        <p><b>皮肤类型：</b>{{ profileData.skin_type || '—' }}</p>
        <p><b>敏感程度：</b>{{ profileData.skin_sensitive || '—' }}</p>
        <div>
          <b>关注问题：</b>
          <el-tag v-for="(it,i) in profileData.skin_problem" :key="i" type="info" effect="plain" style="margin-right:6px">{{ it }}</el-tag>
          <span v-if="!profileData.skin_problem?.length">—</span>
        </div>
        <p><b>护理风格：</b>{{ profileData.care_style || '—' }}</p>
        <p><b>价格偏好：</b>{{ profileData.price_level || '—' }}</p>
        <div>
          <b>品牌偏好：</b>
          <el-tag v-for="(b,i) in profileData.brand_preference" :key="i" type="success" effect="plain" style="margin-right:6px">{{ b }}</el-tag>
          <span v-if="!profileData.brand_preference?.length">—</span>
        </div>
      </div>
      <template #footer>
        <el-button @click="profileDialog=false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
  <div v-else class="admin">
    <el-empty :description="currentUser ? '需要管理员权限' : '请先登录管理员账号'" />
  </div>
</template>

<style scoped>
.admin {
  max-width: 1200px;
  margin: 20px auto;
  padding: 0 20px;
}
.card h2 {
  margin-bottom: 16px;
}
.split {
  display: grid;
  grid-template-columns: 1fr 380px;
  gap: 20px;
}
.right h3 {
  margin-bottom: 12px;
}
</style>
