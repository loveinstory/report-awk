<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { parseLabPdf, parseLabPdfWithProgress, testOcrCredentials, testImageGen, restartServer, loadConfig, saveConfig } from '../api'
import type { ReportData } from '../types'

const props = defineProps<{ data: ReportData }>()
const emit = defineEmits<{
  (e: 'parsed', data: any): void
  (e: 'generate'): void
  (e: 'updateLogo', base64: string): void
}>()

const uploading = ref(false)
const errorMsg = ref('')
const lastFile = ref<File | null>(null)
const generating = ref(false)
const parseProgress = ref(0)
const parseProgressMsg = ref('')

const ocrSavedFlag = ref(false)
const ocrTesting = ref(false)
const ocrTestMsg = ref<{ type: 'ok' | 'err'; text: string } | null>(null)

const imgSavedFlag = ref(false)
const imgTesting = ref(false)
const imgTestMsg = ref<{ type: 'ok' | 'err'; text: string } | null>(null)

const logoSavedFlag = ref(false)
const brandSavedFlag = ref(false)

const restarting = ref(false)
const restartMsg = ref<{ type: 'ok' | 'err'; text: string } | null>(null)

defineExpose({ setGenerating: (v: boolean) => (generating.value = v) })

const OCR_KEY = 'health-report-ocr'
const IMG_KEY = 'health-report-imagegen'
const LOGO_KEY = 'health-report-logo'

onMounted(async () => {
  // 优先从后端加载配置
  try {
    const cfg = await loadConfig()
    if (cfg.ocr) Object.assign(props.data.ocr, cfg.ocr)
    if (cfg.imageGen) Object.assign(props.data.imageGen, cfg.imageGen)
    if (cfg.brand) Object.assign(props.data.brand, cfg.brand)
  } catch {
    // 后端配置读取失败时，尝试 localStorage
    try {
      const ocr = localStorage.getItem(OCR_KEY)
      if (ocr) Object.assign(props.data.ocr, JSON.parse(ocr))
      const img = localStorage.getItem(IMG_KEY)
      if (img) Object.assign(props.data.imageGen, JSON.parse(img))
      const logo = localStorage.getItem(LOGO_KEY)
      if (logo) Object.assign(props.data.brand, JSON.parse(logo))
    } catch {
      /* ignore corrupted state */
    }
  }
})

function saveOcr() {
  localStorage.setItem(OCR_KEY, JSON.stringify(props.data.ocr))
  saveConfig({
    ocr: props.data.ocr,
    imageGen: props.data.imageGen,
    brand: props.data.brand,
  }).catch(() => {})
  ocrSavedFlag.value = true
  setTimeout(() => (ocrSavedFlag.value = false), 1800)
}

async function testOcr() {
  if (!props.data.ocr.aliyunAccessKeyId || !props.data.ocr.aliyunAccessKeySecret) {
    ocrTestMsg.value = { type: 'err', text: '请先填写 AccessKey ID 与 Secret' }
    return
  }
  ocrTesting.value = true
  ocrTestMsg.value = null
  try {
    const r = await testOcrCredentials(
      props.data.ocr.aliyunAccessKeyId,
      props.data.ocr.aliyunAccessKeySecret,
    )
    ocrTestMsg.value = { type: 'ok', text: `连通正常 (HTTP ${r.status_code})` }
  } catch (err: any) {
    ocrTestMsg.value = {
      type: 'err',
      text: err?.response?.data?.detail ?? err?.message ?? '测试失败',
    }
  } finally {
    ocrTesting.value = false
  }
}

function saveImageGen() {
  localStorage.setItem(IMG_KEY, JSON.stringify(props.data.imageGen))
  saveConfig({
    ocr: props.data.ocr,
    imageGen: props.data.imageGen,
    brand: props.data.brand,
  }).catch(() => {})
  imgSavedFlag.value = true
  setTimeout(() => (imgSavedFlag.value = false), 1800)
}

function saveLogo() {
  localStorage.setItem(LOGO_KEY, JSON.stringify(props.data.brand))
  saveConfig({
    ocr: props.data.ocr,
    imageGen: props.data.imageGen,
    brand: props.data.brand,
  }).catch(() => {})
  logoSavedFlag.value = true
  setTimeout(() => (logoSavedFlag.value = false), 1800)
}

function saveBrand() {
  localStorage.setItem(LOGO_KEY, JSON.stringify(props.data.brand))
  saveConfig({
    ocr: props.data.ocr,
    imageGen: props.data.imageGen,
    brand: props.data.brand,
  }).catch(() => {})
  brandSavedFlag.value = true
  setTimeout(() => (brandSavedFlag.value = false), 1800)
}

async function testImg() {
  if (!props.data.imageGen.baseUrl || !props.data.imageGen.apiKey) {
    imgTestMsg.value = { type: 'err', text: '请先填写 Base URL 与 API Key' }
    return
  }
  imgTesting.value = true
  imgTestMsg.value = null
  try {
    const r = await testImageGen(props.data.imageGen.baseUrl, props.data.imageGen.apiKey)
    imgTestMsg.value = { type: 'ok', text: `连通正常 (HTTP ${r.status_code})` }
  } catch (err: any) {
    imgTestMsg.value = {
      type: 'err',
      text: err?.response?.data?.detail ?? err?.message ?? '测试失败',
    }
  } finally {
    imgTesting.value = false
  }
}

async function restartBackend() {
  restarting.value = true
  restartMsg.value = null
  try {
    await restartServer()
    restartMsg.value = { type: 'ok', text: '重启命令已发送，3秒后刷新页面...' }
    setTimeout(() => window.location.reload(), 3000)
  } catch (err: any) {
    restartMsg.value = {
      type: 'err',
      text: err?.response?.data?.detail ?? err?.message ?? '重启失败',
    }
    restarting.value = false
  }
}

async function onFileChange(e: Event) {
  const target = e.target as HTMLInputElement
  const file = target.files?.[0]
  if (!file) return
  lastFile.value = file
  await runParse(file)
}

async function reparse() {
  if (!lastFile.value) {
    errorMsg.value = '请先选择 PDF 文件'
    return
  }
  await runParse(lastFile.value)
}

async function runParse(file: File) {
  uploading.value = true
  errorMsg.value = ''
  parseProgress.value = 0
  parseProgressMsg.value = '准备解析...'
  try {
    const data = await parseLabPdfWithProgress(
      file,
      {
        useOcr: props.data.ocr.useOcr,
        aliyunAccessKeyId: props.data.ocr.aliyunAccessKeyId,
        aliyunAccessKeySecret: props.data.ocr.aliyunAccessKeySecret,
        package: props.data.package,
      },
      (progress: { total: number; current: number; message: string }) => {
        parseProgress.value = progress.total > 0 ? Math.round((progress.current / progress.total) * 100) : 0
        parseProgressMsg.value = progress.message
      },
    )
    console.log('[DataForm] runParse parsed data keys:', Object.keys(data))
    console.log('[DataForm] runParse indicators:', JSON.stringify(data.indicators ?? {}))
    console.log('[DataForm] runParse patient:', JSON.stringify(data.patient))
    emit('parsed', data)
  } catch (err: any) {
    errorMsg.value = err?.response?.data?.detail ?? err?.message ?? '解析失败'
    console.error('[DataForm] runParse error:', err)
  } finally {
    uploading.value = false
    parseProgress.value = 0
    parseProgressMsg.value = ''
  }
}

function onLogoChange(e: Event) {
  const target = e.target as HTMLInputElement
  const file = target.files?.[0]
  console.log('[onLogoChange] file:', file)
  if (!file) return
  const reader = new FileReader()
  reader.onload = () => {
    const base64 = reader.result as string
    console.log('[onLogoChange] base64 len:', base64.length)
    // 通知父组件更新 logo（避免直接修改 props 触达性问题）
    emit('updateLogo', base64)
  }
  reader.readAsDataURL(file)
}
</script>

<template>
  <div class="form">
    <section class="card">
      <h3>0. 报告套餐</h3>
      <label>选择套餐
        <select v-model="props.data.package">
          <option value="p01">糖脂代谢综合评估健康管理报告</option>
          <option value="p02">肠道功能综合评估健康管理报告</option>
          <option value="p05">压力激素与睡眠状态评估健康管理报告</option>
          <option value="p99">深度肠道菌群健康管理评估报告</option>
        </select>
      </label>
    </section>

    <section class="card">
      <h3>1. OCR 凭证（阿里云）</h3>
      <label class="checkbox">
        <input type="checkbox" v-model="props.data.ocr.useOcr" />
        启用 OCR（关闭则使用 PDF 内置文本提取）
      </label>
      <label>AccessKey ID
        <input type="password" v-model="props.data.ocr.aliyunAccessKeyId" placeholder="LTAI..." />
      </label>
      <label>AccessKey Secret
        <input type="password" v-model="props.data.ocr.aliyunAccessKeySecret" />
      </label>
      <div class="btn-row">
        <button class="btn-save" @click="saveOcr">
          {{ ocrSavedFlag ? '✓ 已保存' : '保存' }}
        </button>
        <button class="btn-test" :disabled="ocrTesting" @click="testOcr">
          {{ ocrTesting ? '测试中...' : '测试' }}
        </button>
      </div>
      <p v-if="ocrTestMsg" :class="['feedback', ocrTestMsg.type]">{{ ocrTestMsg.text }}</p>
      <p class="hint-muted">保存至程序目录，重启后自动加载</p>
    </section>

    <section class="card">
      <h3>2. 图像生成（gpt-image-2）</h3>
      <label>Base URL
        <input type="text" v-model="props.data.imageGen.baseUrl" placeholder="https://your-endpoint/v1" />
      </label>
      <label>API Key
        <input type="password" v-model="props.data.imageGen.apiKey" />
      </label>
      <label>模型
        <input type="text" v-model="props.data.imageGen.model" />
      </label>
      <label>尺寸
        <select v-model="props.data.imageGen.size">
          <option value="1024x1536">1024x1536（A4 竖版）</option>
          <option value="1024x1024">1024x1024</option>
          <option value="1536x1024">1536x1024</option>
        </select>
      </label>
      <div class="btn-row">
        <button class="btn-save" @click="saveImageGen">
          {{ imgSavedFlag ? '✓ 已保存' : '保存' }}
        </button>
        <button class="btn-test" :disabled="imgTesting" @click="testImg">
          {{ imgTesting ? '测试中...' : '测试' }}
        </button>
      </div>
      <p v-if="imgTestMsg" :class="['feedback', imgTestMsg.type]">{{ imgTestMsg.text }}</p>
    </section>

    <section class="card">
      <h3>3. 上传体检 PDF</h3>
      <input type="file" accept="application/pdf" @change="onFileChange" />
      <button class="secondary" v-if="lastFile" :disabled="uploading" @click="reparse">
        重新解析
      </button>
      <div v-if="uploading" class="parse-progress">
        <div class="progress-bar-bg">
          <div class="progress-bar-fill" :style="{ width: parseProgress + '%' }"></div>
        </div>
        <span class="progress-text">{{ parseProgressMsg }}</span>
      </div>
      <p v-if="errorMsg" class="error">{{ errorMsg }}</p>
    </section>

    <section class="card">
      <h3>4. 品牌配置</h3>
      <label>主色调 <input type="color" v-model="props.data.brand.primary" /></label>
      <label>辅色调 <input type="color" v-model="props.data.brand.secondary" /></label>
      <label>Logo 上传
        <input type="file" accept="image/*" @change="onLogoChange" />
      </label>
      <button class="btn-save" @click="saveLogo">
        {{ logoSavedFlag ? '✓ 已保存' : '保存 Logo' }}
      </button>
      <label>公司名称 <input type="text" v-model="props.data.brand.companyName" /></label>
      <label>公司全称 <input type="text" v-model="props.data.brand.companyFullName" /></label>
      <label>联系电话 <input type="text" v-model="props.data.brand.phone" /></label>
      <label>网址 <input type="text" v-model="props.data.brand.website" /></label>
      <label>地址 <input type="text" v-model="props.data.brand.address" /></label>
      <button class="btn-save" @click="saveBrand">
        {{ brandSavedFlag ? '✓ 已保存' : '保存品牌信息' }}
      </button>
    </section>

    <button class="generate-btn" :disabled="generating" @click="emit('generate')">
      {{ generating ? '正在生成...' : '生成 10 页 A4 报告' }}
    </button>

    <button class="restart-btn" :disabled="restarting" @click="restartBackend">
      {{ restarting ? '重启中...' : '🔄 重启后端服务' }}
    </button>
    <p v-if="restartMsg" :class="['feedback', restartMsg.type]">{{ restartMsg.text }}</p>
  </div>
</template>

<style scoped>
.form {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.card {
  background: #F9FAFB;
  border-radius: 12px;
  padding: 14px;
  border: 1px solid #E5E7EB;
}

.card h3 {
  font-size: 14px;
  color: var(--color-primary);
  margin-bottom: 10px;
}

label {
  display: flex;
  flex-direction: column;
  font-size: 12px;
  color: #555;
  margin-bottom: 8px;
  gap: 4px;
}

label.checkbox {
  flex-direction: row;
  align-items: center;
  gap: 6px;
}

input[type="text"],
input[type="number"],
input[type="date"],
input[type="password"],
select {
  padding: 6px 8px;
  border: 1px solid #D1D5DB;
  border-radius: 6px;
  font-size: 13px;
}

input[type="color"] {
  width: 60px;
  height: 28px;
  padding: 0;
  border: 1px solid #D1D5DB;
  border-radius: 6px;
}

.btn-row {
  display: flex;
  gap: 8px;
  margin-top: 4px;
}

.btn-save,
.btn-test {
  flex: 1;
  padding: 6px 10px;
  border-radius: 6px;
  font-size: 12px;
  cursor: pointer;
  border: 1px solid;
  background: #FFFFFF;
}

.btn-save {
  border-color: var(--color-secondary);
  color: var(--color-secondary);
}

.btn-test {
  border-color: var(--color-primary);
  color: var(--color-primary);
}

.btn-save:hover { background: #ECF7EE; }
.btn-test:hover { background: #EAF2FA; }

.btn-test:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.feedback {
  margin-top: 8px;
  padding: 6px 8px;
  border-radius: 6px;
  font-size: 12px;
}

.feedback.ok {
  background: #E8F5E9;
  color: var(--color-secondary);
}

.feedback.err {
  background: #FCE8E8;
  color: var(--color-danger);
}

.hint {
  font-size: 12px;
  color: var(--color-primary);
  margin-top: 6px;
}

.hint-muted {
  font-size: 11px;
  color: #9CA3AF;
  margin-top: 6px;
}

.error {
  font-size: 12px;
  color: var(--color-danger);
  margin-top: 6px;
}

.secondary {
  margin-top: 8px;
  padding: 6px 12px;
  background: #FFFFFF;
  border: 1px solid var(--color-primary);
  color: var(--color-primary);
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
}

.parse-progress {
  margin-top: 8px;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.progress-bar-bg {
  height: 8px;
  background: #E5E7EB;
  border-radius: 4px;
  overflow: hidden;
}

.progress-bar-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--color-primary), var(--color-secondary));
  transition: width 0.3s ease;
  border-radius: 4px;
}

.progress-text {
  font-size: 12px;
  color: var(--color-primary);
}

.generate-btn {
  padding: 12px;
  background: linear-gradient(135deg, var(--color-primary), var(--color-secondary));
  color: white;
  border: none;
  border-radius: 10px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  margin-top: 8px;
}

.generate-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.restart-btn {
  padding: 8px 12px;
  background: #FFFFFF;
  border: 1px solid #9CA3AF;
  color: #555;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  margin-top: 6px;
}

.restart-btn:hover {
  background: #F3F4F6;
}

.restart-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}
</style>
