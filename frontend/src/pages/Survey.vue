<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import http from '../api/http'

const router = useRouter()
const step = ref(1)
const totalSteps = 6

// Form Data
const form = ref({
  skin_type: '',
  skin_sensitive: '',
  skin_problem: [],
  care_style: '',
  price_level: '',
  brand_preference: []
})

// Questions Configuration
const questions = [
  {
    id: 1,
    title: '您的皮肤整体状态更接近以下哪一种？',
    field: 'skin_type',
    type: 'single',
    options: [
      { label: 'A. 干性皮肤 (紧绷、脱皮)', value: '干性' },
      { label: 'B. 油性皮肤 (全脸油光、毛孔大)', value: '油性' },
      { label: 'C. 混合性皮肤 (T区油两颊干)', value: '混合性' },
      { label: 'D. 中性皮肤 (水油平衡)', value: '中性' }
    ]
  },
  {
    id: 2,
    title: '您的皮肤是否容易出现泛红、刺痛或过敏反应？',
    field: 'skin_sensitive',
    type: 'single',
    options: [
      { label: 'A. 非常容易', value: '高' },
      { label: 'B. 偶尔', value: '中' },
      { label: 'C. 基本不会', value: '低' }
    ]
  },
  {
    id: 3,
    title: '您目前最关注的肌肤问题是？(可多选)',
    field: 'skin_problem',
    type: 'multiple',
    options: [
      { label: 'A. 干燥缺水', value: '干燥缺水' },
      { label: 'B. 油脂分泌旺盛', value: '油脂分泌旺盛' },
      { label: 'C. 痘痘/闭口', value: '痘痘/闭口' },
      { label: 'D. 色斑/暗沉', value: '色斑/暗沉' },
      { label: 'E. 毛孔粗大', value: '毛孔粗大' },
      { label: 'F. 细纹/初老', value: '细纹/初老' }
    ]
  },
  {
    id: 4,
    title: '您更倾向于哪种护肤方式？',
    field: 'care_style',
    type: 'single',
    options: [
      { label: 'A. 成分温和、基础护理', value: '温和型' },
      { label: 'B. 功效型护理（美白/抗老等）', value: '功效型' },
      { label: 'C. 快速见效型产品', value: '快速见效型' }
    ]
  },
  {
    id: 5,
    title: '您通常能接受的单件护肤品价格是？',
    field: 'price_level',
    type: 'single',
    options: [
      { label: 'A. 100 元以下', value: '低' },
      { label: 'B. 100–300 元', value: '中' },
      { label: 'C. 300–500 元', value: '中高' },
      { label: 'D. 500 元以上', value: '高' }
    ]
  },
  {
    id: 6,
    title: '您更偏好哪些品牌类型？(可多选)',
    field: 'brand_preference',
    type: 'multiple',
    options: [
      { label: 'A. 国货品牌', value: '国货' },
      { label: 'B. 日韩品牌', value: '日韩' },
      { label: 'C. 欧美品牌', value: '欧美' },
      { label: 'D. 无明显偏好', value: '无偏好' }
    ]
  }
]

const currentQuestion = computed(() => questions[step.value - 1])

const nextStep = () => {
  const field = currentQuestion.value.field
  const val = form.value[field]
  
  if (!val || (Array.isArray(val) && val.length === 0)) {
    ElMessage.warning('请选择一个选项')
    return
  }
  
  if (step.value < totalSteps) {
    step.value++
  } else {
    submit()
  }
}

const prevStep = () => {
  if (step.value > 1) step.value--
}

const submit = async () => {
  const user = JSON.parse(localStorage.getItem('user'))
  if (!user || !user.user_id) {
    ElMessage.error('请先登录')
    router.push('/login')
    return
  }
  
  try {
    await http.post('/api/survey', {
      user_id: user.user_id,
      ...form.value
    })
    ElMessage.success('肤质档案建立成功！为您生成专属推荐...')
    router.push('/')
  } catch (e) {
    ElMessage.error('提交失败，请重试')
  }
}
</script>

<template>
  <div class="survey-container">
    <div class="survey-card">
      <div class="progress-bar">
        <div class="progress-fill" :style="{ width: (step / totalSteps) * 100 + '%' }"></div>
      </div>
      
      <div class="question-header">
        <span class="step-indicator">Q{{ step }}</span>
        <h2>{{ currentQuestion.title }}</h2>
      </div>
      
      <div class="options-list">
        <!-- Single Choice -->
        <template v-if="currentQuestion.type === 'single'">
          <div 
            v-for="opt in currentQuestion.options" 
            :key="opt.value"
            class="option-item"
            :class="{ active: form[currentQuestion.field] === opt.value }"
            @click="form[currentQuestion.field] = opt.value"
          >
            {{ opt.label }}
          </div>
        </template>
        
        <!-- Multiple Choice -->
        <template v-else>
          <div 
            v-for="opt in currentQuestion.options" 
            :key="opt.value"
            class="option-item"
            :class="{ active: form[currentQuestion.field].includes(opt.value) }"
            @click="() => {
              const arr = form[currentQuestion.field]
              if (arr.includes(opt.value)) {
                form[currentQuestion.field] = arr.filter(v => v !== opt.value)
              } else {
                form[currentQuestion.field].push(opt.value)
              }
            }"
          >
            <span class="checkbox-icon">{{ form[currentQuestion.field].includes(opt.value) ? '✓' : '' }}</span>
            {{ opt.label }}
          </div>
        </template>
      </div>
      
      <div class="actions">
        <el-button v-if="step > 1" @click="prevStep">上一步</el-button>
        <el-button type="primary" @click="nextStep">
          {{ step === totalSteps ? '生成肤质报告' : '下一题' }}
        </el-button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.survey-container {
  min-height: 80vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #fdfbfb 0%, #ebedee 100%);
  padding: 20px;
}

.survey-card {
  background: white;
  width: 100%;
  max-width: 600px;
  padding: 40px;
  border-radius: 20px;
  box-shadow: 0 10px 30px rgba(0,0,0,0.05);
  position: relative;
  overflow: hidden;
}

.progress-bar {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 6px;
  background: #f0f0f0;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #ff9a9e 0%, #fad0c4 99%, #fad0c4 100%);
  transition: width 0.3s ease;
}

.question-header {
  margin-bottom: 30px;
  text-align: center;
}

.step-indicator {
  display: inline-block;
  background: #fff0f6;
  color: #e91e63;
  padding: 4px 12px;
  border-radius: 20px;
  font-weight: bold;
  font-size: 14px;
  margin-bottom: 10px;
}

h2 {
  font-size: 20px;
  color: #333;
  line-height: 1.5;
}

.options-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
  margin-bottom: 40px;
}

.option-item {
  padding: 15px 20px;
  border: 2px solid #f0f0f0;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s;
  font-size: 16px;
  display: flex;
  align-items: center;
}

.option-item:hover {
  border-color: #ffdce0;
  background: #fffbfc;
}

.option-item.active {
  border-color: #e91e63;
  background: #fff0f6;
  color: #e91e63;
  font-weight: 500;
}

.checkbox-icon {
  width: 20px;
  height: 20px;
  border: 2px solid #ddd;
  border-radius: 4px;
  margin-right: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  color: white;
}

.option-item.active .checkbox-icon {
  background: #e91e63;
  border-color: #e91e63;
}

.actions {
  display: flex;
  justify-content: space-between;
}

.actions .el-button {
  min-width: 120px;
  height: 44px;
  font-size: 16px;
}
</style>
