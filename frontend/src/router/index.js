import { createRouter, createWebHistory } from 'vue-router'

const Home = () => import('../pages/Home.vue')
const Auth = () => import('../pages/Auth.vue')
const Products = () => import('../pages/Products.vue')
const ProductDetail = () => import('../pages/ProductDetail.vue')
const Cart = () => import('../pages/Cart.vue')
const Checkout = () => import('../pages/Checkout.vue')
const Orders = () => import('../pages/Orders.vue')
const Survey = () => import('../pages/Survey.vue')
const Recommend = () => import('../pages/Recommend.vue')
const UserProfile = () => import('../pages/UserProfile.vue')
const History = () => import('../pages/History.vue')
const Admin = () => import('../pages/Admin.vue')

const routes = [
  { path: '/', name: 'home', component: Home },
  { path: '/auth', name: 'auth', component: Auth },
  { path: '/products', name: 'products', component: Products },
  { path: '/products/:id', name: 'product-detail', component: ProductDetail },
  { path: '/cart', name: 'cart', component: Cart },
  { path: '/checkout', name: 'checkout', component: Checkout },
  { path: '/orders', name: 'orders', component: Orders },
  { path: '/survey', name: 'survey', component: Survey },
  { path: '/recommend', name: 'recommend', component: Recommend },
  { path: '/profile', name: 'profile', component: UserProfile },
  { path: '/history', name: 'history', component: History },
  { path: '/admin', name: 'admin', component: Admin },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
