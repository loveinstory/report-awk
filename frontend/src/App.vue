<script setup lang="ts">
import { reactive, ref, onMounted } from 'vue'
import DataForm from './components/DataForm.vue'
import GenerateProgress from './components/GenerateProgress.vue'
import {
  DEFAULT_BRAND,
  DEFAULT_OCR,
  DEFAULT_IMAGE_GEN,
  type ReportData,
  type GeneratedPage,
} from './types'
import { ping, startGenerate, streamGenerate, retryGenerate } from './api'

const reportData = reactive<ReportData>({
  package: 'p01',
  patient: {
    name: '',
    gender: '男',
    age: undefined,
    company: '',
    sample_id: '',
    sample_date: '',
    report_date: '',
    phone: '',
  },
  indicators: {},
  derived: {},
  risks: {
    cardiovascular: { score: 3, level: '中等风险' },
    metabolic: { score: 3, level: '中等风险' },
    diabetes: { score: 5, level: '极低风险' },
  },
  brand: { ...DEFAULT_BRAND },
  ocr: { ...DEFAULT_OCR },
  imageGen: { ...DEFAULT_IMAGE_GEN },
})

const dataFormRef = ref<InstanceType<typeof DataForm> | null>(null)
const generating = ref(false)
const pages = ref<GeneratedPage[]>([])
const pdfUrl = ref<string | null>(null)
const pdfFilename = ref<string | null>(null)
const generateError = ref<string | null>(null)
const currentTaskId = ref<string | null>(null)
const retryTaskId = ref<string | null>(null)
const backendPort = ref<number | null>(null)

onMounted(async () => {
  try {
    const data = await ping()
    backendPort.value = data.port ?? null
  } catch {
    backendPort.value = null
  }
})

function onParsed(data: any) {
  console.log('[App] onParsed called, keys:', Object.keys(data))
  console.log('[App] onParsed patient:', JSON.stringify(data.patient))
  console.log('[App] onParsed indicators:', JSON.stringify(data.indicators ?? {}))
  console.log('[App] onParsed derived:', JSON.stringify(data.derived ?? {}))
  console.log('[App] onParsed risks:', JSON.stringify(data.risks ?? {}))
  Object.assign(reportData.patient, data.patient ?? {})
  reportData.indicators = data.indicators ?? {}
  reportData.derived = data.derived ?? {}
  reportData.risks = data.risks ?? reportData.risks
}

function initPages() {
  const p01Titles: string[] = [
    '封面', '评估结果概述', '血糖代谢与胰岛功能', '血脂全谱评估',
    '代谢平衡指数', '疾病风险评估', '饮食管理', '运动与生活方式',
    '营养素与功能医学', '知识科普与免责声明',
  ]
  const p02Titles: string[] = [
    '封面', '评估结果概览', '肠道微生态深度评估', '肠道屏障功能分析',
    '肠道炎症与免疫功能', '消化吸收功能综合评估', '饮食管理',
    '运动与生活方式', '营养素补充与功能医学', '知识科普与长期健康管理',
  ]
  const p05Titles: string[] = [
    '封面', '评估结果概览', '压力轴深度评估', '儿茶酚胺谱分析',
    '代谢效率评估', '甲状腺功能评估', '睡眠与节律分析',
    '精准干预·营养补充', '精准干预·生活方式', '知识科普与封底',
  ]
  const p99Titles: string[] = [
    '深度肠道健康管理评估报告封面', '综合评估结论', '核心指标仪表盘',
    'GMHI深度解读', '肠型、多样性与肠龄', '肠道微生物组分分析',
    '重点菌属解读', '疾病与功能风险评估', '营养代谢与短链脂肪酸能力',
    '免疫炎症与症状关联', '多维综合评估总结', '精准干预方案：饮食与营养',
    '益生菌、生活方式与复评计划', '机制科普：肠道菌群如何影响全身健康', '长期健康管理建议与免责声明',
  ]
  let titles: string[]
  if (reportData.package === 'p02') {
    titles = p02Titles
  } else if (reportData.package === 'p05') {
    titles = p05Titles
  } else if (reportData.package === 'p99') {
    titles = p99Titles
  } else {
    titles = p01Titles
  }
  pages.value = titles.map((title, idx) => ({
    index: idx,
    page_num: String(idx + 1).padStart(2, '0'),
    title,
    filename: '',
    status: 'pending',
  }))
}

async function onGenerate() {
  console.log('[生成报告] 开始生成报告')
  console.log('[生成报告] imageGen:', reportData.imageGen)
  console.log('[生成报告] patient:', reportData.patient)
  console.log('[生成报告] indicators:', reportData.indicators)
  console.log('[生成报告] derived:', reportData.derived)
  console.log('[生成报告] risks:', reportData.risks)
  console.log('[生成报告] brand:', reportData.brand)
  console.log('[生成报告] brand.logoUrl:', reportData.brand?.logoUrl ? `base64 length=${reportData.brand.logoUrl.length}` : 'EMPTY/null')

  if (!reportData.imageGen.baseUrl || !reportData.imageGen.apiKey) {
    generateError.value = '请先填写图像生成 base_url 和 API Key'
    console.log('[生成报告] 缺少图像生成配置，终止')
    return
  }
  generating.value = true
  dataFormRef.value?.setGenerating(true)
  pdfUrl.value = null
  pdfFilename.value = null
  generateError.value = null
  initPages()

  try {
    console.log('[生成报告] 调用 startGenerate API...')
    const { task_id } = await startGenerate({
      package: reportData.package,
      patient: reportData.patient,
      indicators: reportData.indicators,
      derived: reportData.derived,
      risks: reportData.risks,
      brand: reportData.brand,
      image_base_url: reportData.imageGen.baseUrl,
      image_api_key: reportData.imageGen.apiKey,
      image_model: reportData.imageGen.model,
      image_size: reportData.imageGen.size,
    })
    console.log('[生成报告] startGenerate 成功，task_id:', task_id)
    currentTaskId.value = task_id
    retryTaskId.value = null

    streamGenerate(
      task_id,
      (ev) => {
        console.log('[SSE 事件]', JSON.stringify(ev))
        if (ev.type === 'page_start' || ev.type === 'page_retry_start') {
          console.log('[SSE] 第', ev.index, '页开始生成:', ev.title)
          const p = pages.value[ev.index]
          if (p) p.status = 'running'
        } else if (ev.type === 'page_done') {
          console.log('[SSE] 第', ev.index, '页生成完成:', ev.filename)
          const p = pages.value[ev.index]
          if (p) {
            p.status = 'done'
            p.filename = ev.filename
            p.url = ev.url
          }
        } else if (ev.type === 'page_error') {
          console.log('[SSE] 第', ev.index, '页生成失败:', ev.error)
          const p = pages.value[ev.index]
          if (p) {
            p.status = 'error'
            p.error = ev.error
          }
          generateError.value = ev.error
        } else if (ev.type === 'complete') {
          console.log('[SSE] 全部完成，pdf:', ev.pdf_filename, ev.pdf_url)
          pdfUrl.value = ev.pdf_url
          pdfFilename.value = ev.pdf_filename
          generating.value = false
          dataFormRef.value?.setGenerating(false)
        } else if (ev.type === 'error') {
          console.log('[SSE] 任务错误:', ev.error)
          generateError.value = ev.error
          generating.value = false
          dataFormRef.value?.setGenerating(false)
        }
      },
      () => {
        console.log('[生成报告] SSE 连接结束')
        if (pdfUrl.value) {
          generating.value = false
          dataFormRef.value?.setGenerating(false)
        }
      },
    )
  } catch (err: any) {
    console.error('[生成报告] startGenerate 异常:', err?.response?.data ?? err?.message ?? err)
    generating.value = false
    dataFormRef.value?.setGenerating(false)
    generateError.value = err?.response?.data?.detail ?? err?.message ?? '启动失败'
    generating.value = false
    dataFormRef.value?.setGenerating(false)
  }
}

async function retryFailed() {
  const failedIndices = pages.value
    .map((p, i) => (p.status === 'error' ? i : -1))
    .filter(i => i >= 0)

  generateError.value = null
  pdfUrl.value = null
  pdfFilename.value = null

  if (failedIndices.length === 0) {
    generateError.value = '没有失败的页面需要重试'
    return
  }

  if (!currentTaskId.value) {
    generateError.value = '没有可重试的任务'
    return
  }

  if (!reportData.imageGen.baseUrl || !reportData.imageGen.apiKey) {
    generateError.value = '请先填写图像生成配置'
    return
  }

  console.log('[生成报告] 重试失败页面:', failedIndices)

  try {
    generating.value = true
    dataFormRef.value?.setGenerating(true)
    const res = await retryGenerate({
      package: reportData.package,
      task_id: currentTaskId.value,
      failed_indices: failedIndices,
      patient: reportData.patient,
      indicators: reportData.indicators,
      derived: reportData.derived,
      risks: reportData.risks,
      brand: reportData.brand,
      image_base_url: reportData.imageGen.baseUrl,
      image_api_key: reportData.imageGen.apiKey,
      image_model: reportData.imageGen.model,
      image_size: reportData.imageGen.size,
    })
    console.log('[生成报告] retryGenerate 成功:', res)
    retryTaskId.value = currentTaskId.value

    streamGenerate(
      currentTaskId.value,
      (ev) => {
        console.log('[SSE 重试事件]', JSON.stringify(ev))
        if (ev.type === 'page_start' || ev.type === 'page_retry_start') {
          const p = pages.value[ev.index]
          if (p) p.status = 'running'
        } else if (ev.type === 'page_done') {
          const p = pages.value[ev.index]
          if (p) {
            p.status = 'done'
            p.filename = ev.filename
            p.url = ev.url
          }
        } else if (ev.type === 'page_error') {
          const p = pages.value[ev.index]
          if (p) {
            p.status = 'error'
            p.error = ev.error
          }
          generateError.value = ev.error
        } else if (ev.type === 'complete') {
          console.log('[SSE 重试] 全部完成，pdf:', ev.pdf_filename, ev.pdf_url)
          pdfUrl.value = ev.pdf_url
          pdfFilename.value = ev.pdf_filename
          generating.value = false
          dataFormRef.value?.setGenerating(false)
        } else if (ev.type === 'error') {
          generateError.value = ev.error
          generating.value = false
          dataFormRef.value?.setGenerating(false)
        }
      },
      () => {
        console.log('[生成报告] 重试 SSE 连接结束')
        if (pdfUrl.value) {
          generating.value = false
          dataFormRef.value?.setGenerating(false)
        }
      },
    )
  } catch (err: any) {
    console.error('[生成报告] retryGenerate 异常:', err)
    generateError.value = err?.response?.data?.detail ?? err?.message ?? '重试失败'
  }
}
</script>

<template>
  <div class="app-layout">
    <aside class="sidebar">
      <header class="sidebar-header">
        <h1>{{ reportData.package === 'p02' ? '肠道功能' : reportData.package === 'p05' ? '压力激素' : reportData.package === 'p99' ? '深度肠道菌群' : '糖脂代谢' }}健康报告生成工具</h1>
        <p class="subtitle">后端: <span :class="backendPort ? 'backend-ok' : 'backend-unknown'">{{ backendPort ? `端口 ${backendPort}` : '未连接' }}</span> · OCR 解析 → gpt-image-2 生成报告</p>
      </header>
      <DataForm
        ref="dataFormRef"
        :data="reportData"
        @parsed="onParsed"
        @generate="onGenerate"
        @updateLogo="(b64) => { console.log('[App] updateLogo, len=', b64.length); reportData.brand.logoUrl = b64 }"
      />
    </aside>
    <main class="preview-area">
      <GenerateProgress
        :pages="pages"
        :generating="generating"
        :pdf-url="pdfUrl"
        :pdf-filename="pdfFilename"
        :error="generateError"
        :indicators="reportData.indicators"
        :derived="reportData.derived"
        :risks="reportData.risks"
        :patient="reportData.patient"
        :package="reportData.package"
        @retry="retryFailed"
      />
    </main>
  </div>
</template>

<style scoped>
.app-layout {
  display: flex;
  height: 100vh;
}

.sidebar {
  width: 420px;
  background: #FFFFFF;
  border-right: 1px solid #E5E7EB;
  overflow-y: auto;
  padding: 20px;
  flex-shrink: 0;
}

.sidebar-header {
  margin-bottom: 16px;
}

.sidebar-header h1 {
  font-size: 18px;
  color: var(--color-primary);
}

.subtitle {
  font-size: 13px;
  color: var(--color-text-gray);
  margin-top: 4px;
}

.backend-ok {
  color: #2BA471;
  font-weight: 600;
}

.backend-unknown {
  color: #E8732A;
  font-weight: 600;
}

.preview-area {
  flex: 1;
  overflow: auto;
  padding: 24px;
}
</style>
