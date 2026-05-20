<script setup lang="ts">
import { computed } from 'vue'
import type { GeneratedPage, Patient, Indicator, Derived, Risks } from '../types'

const props = defineProps<{
  pages: GeneratedPage[]
  generating: boolean
  pdfUrl: string | null
  pdfFilename: string | null
  error: string | null
  indicators: Record<string, Indicator>
  derived: Derived
  risks: Risks
  patient: Patient
}>()

const emit = defineEmits<{
  (e: 'retry'): void
}>()

const doneCount = computed(() => props.pages.filter((p) => p.status === 'done').length)
const totalCount = computed(() => props.pages.length || 10)
const errorPageCount = computed(() => props.pages.filter((p) => p.status === 'error').length)
const hasErrorPages = computed(() => errorPageCount.value > 0)

function indicatorRow(key: string, label: string) {
  const item = props.indicators[key]
  return {
    label,
    value: item?.value ?? '-',
    unit: item?.unit ?? '',
    ref: item?.ref ?? '-',
    status: item?.judge?.label ?? '-',
    color: item?.judge?.color ?? '#888',
  }
}

const indicatorList = computed(() => [
  indicatorRow('TG', '甘油三酯 (TG)'),
  indicatorRow('TCH', '总胆固醇 (TCH)'),
  indicatorRow('HDL_C', '高密度脂蛋白 (HDL-C)'),
  indicatorRow('LDL_C', '低密度脂蛋白 (LDL-C)'),
  indicatorRow('GLU', '空腹血糖 (GLU)'),
  indicatorRow('INS', '胰岛素 (Ins)'),
  indicatorRow('C_P', 'C肽 (C-P)'),
  indicatorRow('HBA1C', '糖化血红蛋白 A1C'),
  indicatorRow('APO_A1', '载脂蛋白 A1'),
  indicatorRow('APO_B', '载脂蛋白 B'),
  indicatorRow('ALB', '白蛋白 (ALB)'),
])
</script>

<template>
  <div class="container">
    <section v-if="!generating && pages.length === 0" class="placeholder">
      <h2>OCR 解析结果预览</h2>
      <div class="patient-card">
        <h3>受检者信息</h3>
        <div class="grid">
          <div><span>姓名：</span>{{ patient.name || '-' }}</div>
          <div><span>性别：</span>{{ patient.gender || '-' }}</div>
          <div><span>年龄：</span>{{ patient.age ?? '-' }}</div>
          <div><span>送检单位：</span>{{ patient.company || '-' }}</div>
          <div><span>样本编号：</span>{{ patient.sample_id || '-' }}</div>
          <div><span>报告日期：</span>{{ patient.report_date || '-' }}</div>
        </div>
      </div>

      <div class="indicators-card">
        <h3>检测指标</h3>
        <table>
          <thead>
            <tr>
              <th>项目</th>
              <th>实测值</th>
              <th>参考</th>
              <th>状态</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in indicatorList" :key="row.label">
              <td>{{ row.label }}</td>
              <td>
                <span :style="{ color: row.color, fontWeight: 600 }">
                  {{ row.value }}
                </span>
                <span class="unit">{{ row.unit }}</span>
              </td>
              <td>{{ row.ref }}</td>
              <td><span class="badge" :style="{ background: row.color }">{{ row.status }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="derived-card">
        <h3>衍生指标</h3>
        <ul>
          <li>TG/HDL-C 比值: <b>{{ derived.TG_HDL_RATIO ?? '-' }}</b></li>
          <li>HOMA-IR: <b>{{ derived.HOMA_IR ?? '-' }}</b></li>
          <li>非HDL-C: <b>{{ derived.NON_HDL_C ?? '-' }}</b></li>
          <li>APO-A1/APO-B 比值: <b>{{ derived.APO_RATIO ?? '-' }}</b></li>
        </ul>
      </div>

      <p class="hint">
        填写左侧 OCR 凭证 + gpt-image-2 配置后，上传 PDF 自动解析；点击「生成 10 页 A4 报告」开始生图。
      </p>
    </section>

    <section v-else>
      <header class="progress-header">
        <h2>报告生成进度</h2>
        <div class="progress-info">
          {{ doneCount }} / {{ totalCount }}
          <span v-if="generating" class="status-tag running">生成中</span>
          <span v-else-if="pdfUrl" class="status-tag done">已完成</span>
          <span v-else-if="error" class="status-tag error">出错</span>
        </div>
      </header>

      <div class="progress-bar">
        <div
          class="progress-fill"
          :style="{ width: `${(doneCount / totalCount) * 100}%` }"
        ></div>
      </div>

      <p v-if="error" class="error-msg">{{ error }}</p>

      <div v-if="pdfUrl" class="pdf-download">
        <a :href="pdfUrl" :download="pdfFilename ?? 'report.pdf'" class="download-btn">
          下载 PDF：{{ pdfFilename }}
        </a>
      </div>

      <div v-if="hasErrorPages && !generating" class="retry-section">
        <p class="retry-info">有 {{ errorPageCount }} 个页面生成失败</p>
        <button class="retry-btn" @click="emit('retry')">
          🔄 重试失败的页面
        </button>
      </div>

      <div class="page-grid">
        <div
          v-for="page in pages"
          :key="page.index"
          class="page-card"
          :class="page.status"
        >
          <div class="page-thumb">
            <img v-if="page.url" :src="page.url" :alt="page.title" />
            <div v-else-if="page.status === 'running'" class="loading">
              <div class="spinner"></div>
              <span>生成中...</span>
            </div>
            <div v-else-if="page.status === 'error'" class="error-thumb">
              <span>生成失败</span>
            </div>
            <div v-else class="pending">等待中</div>
          </div>
          <div class="page-meta">
            <span class="page-num">P{{ page.page_num }}</span>
            <span class="page-title">{{ page.title }}</span>
          </div>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.container {
  max-width: 1100px;
  margin: 0 auto;
}

.placeholder h2 {
  font-size: 18px;
  color: var(--color-primary);
  margin-bottom: 16px;
}

.patient-card,
.indicators-card,
.derived-card {
  background: white;
  border: 1px solid #E5E7EB;
  border-radius: 12px;
  padding: 16px;
  margin-bottom: 16px;
}

.patient-card h3,
.indicators-card h3,
.derived-card h3 {
  font-size: 15px;
  color: var(--color-primary);
  margin-bottom: 12px;
}

.patient-card .grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px 24px;
  font-size: 14px;
}

.patient-card .grid span {
  color: #666;
  margin-right: 4px;
}

.indicators-card table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.indicators-card th,
.indicators-card td {
  padding: 8px 10px;
  border-bottom: 1px solid #F0F0F0;
  text-align: left;
}

.indicators-card th {
  background: #F9FAFB;
  font-weight: 600;
  color: #555;
}

.unit {
  color: #999;
  margin-left: 4px;
  font-size: 12px;
}

.badge {
  color: white;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 12px;
}

.derived-card ul {
  list-style: none;
  padding: 0;
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px;
  font-size: 14px;
}

.hint {
  font-size: 13px;
  color: var(--color-text-gray);
  text-align: center;
  margin-top: 12px;
}

.progress-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.progress-header h2 {
  font-size: 18px;
  color: var(--color-primary);
}

.progress-info {
  font-size: 14px;
  color: #555;
}

.status-tag {
  margin-left: 10px;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 12px;
  color: white;
}

.status-tag.running { background: var(--color-primary); }
.status-tag.done { background: var(--color-secondary); }
.status-tag.error { background: var(--color-danger); }

.progress-bar {
  width: 100%;
  height: 8px;
  background: #E5E7EB;
  border-radius: 4px;
  overflow: hidden;
  margin-bottom: 16px;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--color-primary), var(--color-secondary));
  transition: width 0.4s ease;
}

.error-msg {
  background: #FCE8E8;
  color: var(--color-danger);
  padding: 10px 14px;
  border-radius: 8px;
  font-size: 13px;
  margin-bottom: 16px;
}

.pdf-download {
  margin-bottom: 16px;
}

.download-btn {
  display: inline-block;
  padding: 10px 18px;
  background: var(--color-secondary);
  color: white;
  border-radius: 8px;
  text-decoration: none;
  font-weight: 600;
  font-size: 14px;
}

.page-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 14px;
}

.page-card {
  background: white;
  border: 1px solid #E5E7EB;
  border-radius: 10px;
  overflow: hidden;
  transition: transform 0.2s, box-shadow 0.2s;
}

.page-card.done {
  border-color: var(--color-secondary);
}

.page-card.running {
  border-color: var(--color-primary);
  box-shadow: 0 0 0 3px rgba(27, 111, 176, 0.1);
}

.page-card.error {
  border-color: var(--color-danger);
}

.page-thumb {
  aspect-ratio: 2 / 3;
  background: #F9FAFB;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.page-thumb img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  cursor: zoom-in;
}

.loading,
.error-thumb,
.pending {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  color: #888;
  font-size: 12px;
}

.error-thumb {
  color: var(--color-danger);
}

.spinner {
  width: 24px;
  height: 24px;
  border: 3px solid #E5E7EB;
  border-top-color: var(--color-primary);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.page-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 10px;
  font-size: 12px;
  border-top: 1px solid #F0F0F0;
}

.page-num {
  color: var(--color-primary);
  font-weight: 600;
}

.page-title {
  color: #555;
  flex: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.retry-section {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: #FEF3E8;
  border: 1px solid #F5C78A;
  border-radius: 8px;
  margin-bottom: 16px;
}

.retry-info {
  font-size: 14px;
  color: #B45309;
  flex: 1;
}

.retry-btn {
  padding: 8px 16px;
  background: #F97316;
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 13px;
  cursor: pointer;
  font-weight: 600;
}

.retry-btn:hover {
  background: #EA580C;
}
</style>
