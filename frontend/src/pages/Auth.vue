<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import http from '../api/http'

const router = useRouter()
const tab = ref('login')
const loginForm = ref({ username: '', password: '' })
const registerForm = ref({ username: '', email: '', password: '' })
const message = ref('')

const doLogin = async () => {
  message.value = ''
  try {
    const { data } = await http.post('/api/login', loginForm.value)
    // message.value = `登录成功：${data.username}`
    ElMessage.success(`登录成功，欢迎回来 ${data.username}`)
    localStorage.setItem('user', JSON.stringify(data))
    
    // 跳转到首页
    setTimeout(() => {
      router.push('/')
    }, 500)
  } catch (e) {
    message.value = '登录失败：请检查用户名或密码'
    ElMessage.error('登录失败：请检查用户名或密码')
  }
}

const doRegister = async () => {
  message.value = ''
  try {
    const { data } = await http.post('/api/register', registerForm.value)
    message.value = `注册成功：${data.username}`
    localStorage.setItem('user', JSON.stringify(data))
    setTimeout(() => {
      router.push('/')
    }, 500)
    tab.value = 'login'
    loginForm.value.username = registerForm.value.username
  } catch (e) {
    message.value = '注册失败：用户名可能已存在'
  }
}
</script>

<template>
  <div class="auth">
    <el-card shadow="hover">
      <h3>用户登录 / 注册</h3>
      <el-tabs v-model="tab">
        <el-tab-pane label="登录" name="login">
          <el-form label-width="80px">
            <el-form-item label="用户名">
              <el-input v-model="loginForm.username" placeholder="输入用户名" />
            </el-form-item>
            <el-form-item label="密码">
              <el-input v-model="loginForm.password" type="password" placeholder="输入密码" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="doLogin">登录</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
        <el-tab-pane label="注册" name="register">
          <el-form label-width="80px">
            <el-form-item label="用户名">
              <el-input v-model="registerForm.username" placeholder="输入用户名" />
            </el-form-item>
            <el-form-item label="邮箱">
              <el-input v-model="registerForm.email" placeholder="输入邮箱(可选)" />
            </el-form-item>
            <el-form-item label="密码">
              <el-input v-model="registerForm.password" type="password" placeholder="设置密码" />
            </el-form-item>
            <el-form-item>
              <el-button type="success" @click="doRegister">注册</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>
      </el-tabs>
      <div v-if="message" class="msg">{{ message }}</div>
    </el-card>
  </div>
</template>

<style scoped>
.auth { max-width: 720px; margin: 30px auto; }
.msg { margin-top: 10px; color: #666; }
</style>
