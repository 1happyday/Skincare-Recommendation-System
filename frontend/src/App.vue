<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import http from './api/http'

const router = useRouter()
const currentUser = ref(JSON.parse(localStorage.getItem('user') || 'null'))
const cartCount = ref(0)
const isAdmin = computed(() => {
  const u = currentUser.value
  if (!u) return false
  return Number(u.is_admin) === 1 || (u.username && u.username.toLowerCase() === 'admin')
})
const updateUser = () => {
  currentUser.value = JSON.parse(localStorage.getItem('user') || 'null')
}
const updateCartCount = async () => {
  if (!currentUser.value?.user_id) {
    cartCount.value = 0
    return
  }
  try {
    const { data } = await http.get('/api/cart', { params: { user_id: currentUser.value.user_id } })
    cartCount.value = (data.items || []).reduce((s, it) => s + (it.quantity || 0), 0)
  } catch {
    cartCount.value = 0
  }
}
onMounted(() => {
  updateUser()
  updateCartCount()
  router.afterEach(() => {
    updateUser()
    updateCartCount()
  })
  const listener = () => updateCartCount()
  window.addEventListener('cart:updated', listener)
  onUnmounted(() => window.removeEventListener('cart:updated', listener))
})
const handleUserCommand = (cmd) => {
  if (cmd === 'logout') {
    localStorage.removeItem('user')
    updateUser()
    updateCartCount()
    router.push('/')
  } else if (cmd === 'profile') {
    router.push('/profile')
  } else if (cmd === 'history') {
    router.push('/history')
  }
}
</script>

<template>
  <el-container class="layout-container">
    <el-header class="header">
      <div class="header-inner">
        <div class="brand">
          <router-link to="/">🧴 护肤品推荐商城</router-link>
        </div>
        <el-menu mode="horizontal" :router="true" :ellipsis="false" class="nav-menu">
          <el-menu-item index="/">首页</el-menu-item>
          <el-menu-item index="/products">全部商品</el-menu-item>
          <el-menu-item index="/recommend">❤️ 为您推荐</el-menu-item>
          <el-menu-item index="/survey">✨ 肤质测试</el-menu-item>
          <el-menu-item index="/cart">
            <el-badge v-if="cartCount > 0" :value="cartCount" type="danger" :offset="[10, 10]" :max="99">
              <span style="display:inline-block">购物车</span>
            </el-badge>
            <span v-else>购物车</span>
          </el-menu-item>
          <el-menu-item index="/orders">我的订单</el-menu-item>
          <div class="flex-grow" />
          <template v-if="!currentUser">
            <el-menu-item index="/auth">登录 / 注册</el-menu-item>
          </template>
          <template v-else>
            <template v-if="isAdmin">
              <el-menu-item index="/admin">管理员</el-menu-item>
            </template>
            <div class="user-dropdown">
              <el-dropdown @command="handleUserCommand">
                <span class="user-name">
                  {{ currentUser.username }}
                </span>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item command="profile">个人肤质数据</el-dropdown-item>
                    <el-dropdown-item command="history">浏览历史记录</el-dropdown-item>
                    <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </template>
        </el-menu>
      </div>
    </el-header>
    
    <el-main class="main-content">
      <router-view v-slot="{ Component }">
        <transition name="fade" mode="out-in">
          <component :is="Component" />
        </transition>
      </router-view>
    </el-main>

    <el-footer class="footer">
      <div class="footer-inner">
        <div class="footer-col">
          <h3>关于我们</h3>
          <p>专注于为您提供最适合的护肤方案，基于AI算法推荐。</p>
        </div>
        <div class="footer-col">
          <h3>快速链接</h3>
          <router-link to="/products">浏览商品</router-link>
          <router-link to="/cart">购物车</router-link>
        </div>
        <div class="footer-col">
          <h3>联系方式</h3>
          <p>Email: support@skincare.com</p>
        </div>
      </div>
      <div class="copyright">
        © 2025 护肤品推荐商城 版权所有
      </div>
    </el-footer>
  </el-container>
</template>

<style scoped>
.layout-container {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  position: sticky;
  top: 0;
  z-index: 100;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
  padding: 0;
  height: 60px;
}

.header-inner {
  max-width: 1200px;
  margin: 0 auto;
  height: 100%;
  display: flex;
  align-items: center;
  padding: 0 20px;
}

.brand a {
  font-size: 20px;
  font-weight: 700;
  color: #333;
  text-decoration: none;
  display: flex;
  align-items: center;
  gap: 8px;
}

.nav-menu {
  border-bottom: none !important;
  background: transparent !important;
  flex: 1;
  margin-left: 40px;
}

.flex-grow {
  flex-grow: 1;
}

.user-dropdown {
  padding: 0 10px;
}
.user-name {
  display: inline-flex;
  align-items: center;
  height: 60px;
  padding: 0 12px;
  border-radius: 8px;
  background: rgba(0,0,0,0.03);
  cursor: pointer;
}

.main-content {
  flex: 1;
  padding: 0;
  width: 100%;
  margin: 0 auto;
}

.footer {
  background: #2c3e50;
  color: #fff;
  padding: 40px 0 20px;
  height: auto;
}

.footer-inner {
  max-width: 1200px;
  margin: 0 auto;
  display: flex;
  justify-content: space-between;
  padding: 0 20px;
  flex-wrap: wrap;
  gap: 30px;
}

.footer-col h3 {
  font-size: 16px;
  margin-bottom: 15px;
  color: #fff;
}

.footer-col p, .footer-col a {
  color: #b0b8c1;
  font-size: 14px;
  display: block;
  margin-bottom: 8px;
  text-decoration: none;
  transition: color 0.3s;
}

.footer-col a:hover {
  color: #fff;
}

.copyright {
  text-align: center;
  margin-top: 40px;
  padding-top: 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.1);
  color: #6c757d;
  font-size: 13px;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
