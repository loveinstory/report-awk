<script setup lang="ts">
import { computed } from 'vue'
import type { ReportData } from '../../types'
import PageHeader from './_PageHeader.vue'
import PageFooter from './_PageFooter.vue'

const props = defineProps<{ data: ReportData }>()

const tableKeys = ['GLU', 'HBA1C', 'AVG_GLU', 'GSP', 'HBA1'] as const
const tableLabels: Record<string, string> = {
  GLU: '空腹血糖 (GLU)',
  HBA1C: '糖化血红蛋白 A1C',
  AVG_GLU: '平均血糖',
  GSP: '糖化血清蛋白 (GSP)',
  HBA1: '糖化血红蛋白 A1',
}

const summaryItems = computed(() => {
  const items: string[] = []
  const ind = props.data.indicators ?? {}
  const homa = props.data.derived?.HOMA_IR
  if (ind.GLU) items.push(`空腹血糖 ${ind.GLU.value} mmol/L，${ind.GLU.judge?.label}`)
  if (ind.HBA1C) items.push(`糖化血红蛋白 A1C ${ind.HBA1C.value}%，${ind.HBA1C.judge?.label}`)
  if (ind.INS) items.push(`胰岛素 ${ind.INS.value} uU/mL，${ind.INS.judge?.label}`)
  if (homa) {
    const level = homa < 2.0 ? '正常' : homa < 2.5 ? '临界' : homa < 5 ? '轻度抗性' : '重度抗性'
    items.push(`HOMA-IR 指数 ${homa}，${level}`)
  }
  return items.slice(0, 4)
})

const tipText = computed(() => {
  const homa = props.data.derived?.HOMA_IR
  if (homa && homa >= 2.5) return '建议加强生活方式干预，关注胰岛素抵抗的早期改善。'
  return '当前血糖代谢水平整体良好，建议保持均衡饮食与规律运动。'
})
</script>

<template>
  <div class="page">
    <PageHeader :data="data" page="03" />

    <div class="content">
      <div class="section-title">
        <span class="bar" :style="{ background: data.brand.primary }"></span>
        <h2 :style="{ color: data.brand.primary }">二、血糖代谢与胰岛功能深度评估</h2>
      </div>

      <div class="card-block" :style="{ background: 'var(--color-card-bg)', borderLeft: `4px solid ${data.brand.primary}` }">
        <div class="card-title">
          <span class="badge" :style="{ background: data.brand.primary }">1</span>
          <span :style="{ color: data.brand.primary }">血糖相关指标详解</span>
        </div>
        <table class="data-table">
          <thead>
            <tr :style="{ background: data.brand.primary }">
              <th>检测项目</th>
              <th>实测值</th>
              <th>参考范围</th>
              <th>单位</th>
              <th>状态</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="k in tableKeys" :key="k">
              <td>{{ tableLabels[k] }}</td>
              <td class="value-col">{{ data.indicators?.[k]?.value ?? '-' }}</td>
              <td>{{ data.indicators?.[k]?.ref || '-' }}</td>
              <td>{{ data.indicators?.[k]?.unit || '-' }}</td>
              <td>
                <span
                  class="status-badge"
                  :style="{
                    color: data.indicators?.[k]?.judge?.color,
                    background: (data.indicators?.[k]?.judge?.color || '#888') + '22',
                  }"
                >
                  {{ data.indicators?.[k]?.judge?.label || '-' }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div
        class="card-block"
        :style="{ background: 'var(--color-card-bg-green)', borderLeft: `4px solid ${data.brand.secondary}` }"
      >
        <div class="card-title">
          <span class="badge" :style="{ background: data.brand.secondary }">2</span>
          <span :style="{ color: data.brand.secondary }">胰岛功能评估</span>
        </div>
        <div class="sub-cards">
          <div class="sub-card" :style="{ borderTop: `3px solid ${data.brand.primary}` }">
            <div class="sub-title" :style="{ color: data.brand.primary }">胰岛素 (Ins)</div>
            <div class="sub-value" :style="{ color: data.indicators?.INS?.judge?.color || '#3C3C3C' }">
              {{ data.indicators?.INS?.value ?? '-' }}
              <span class="unit">uU/mL</span>
            </div>
            <span
              class="sub-badge"
              :style="{
                color: data.indicators?.INS?.judge?.color,
                background: (data.indicators?.INS?.judge?.color || '#888') + '22',
              }"
            >
              {{ data.indicators?.INS?.judge?.label || '-' }}
            </span>
            <div class="sub-ref">参考值: {{ data.indicators?.INS?.ref || '3-25 uU/mL' }}</div>
          </div>
          <div class="sub-card" :style="{ borderTop: `3px solid ${data.brand.secondary}` }">
            <div class="sub-title" :style="{ color: data.brand.secondary }">C 肽 (C-P)</div>
            <div class="sub-value" :style="{ color: data.indicators?.C_P?.judge?.color || '#3C3C3C' }">
              {{ data.indicators?.C_P?.value ?? '-' }}
              <span class="unit">ng/mL</span>
            </div>
            <span
              class="sub-badge"
              :style="{
                color: data.indicators?.C_P?.judge?.color,
                background: (data.indicators?.C_P?.judge?.color || '#888') + '22',
              }"
            >
              {{ data.indicators?.C_P?.judge?.label || '-' }}
            </span>
            <div class="sub-ref">参考值: {{ data.indicators?.C_P?.ref || '0.81-3.85 ng/mL' }}</div>
          </div>
        </div>
      </div>

      <div class="card-block" :style="{ background: 'var(--color-card-bg)', borderLeft: `4px solid ${data.brand.primary}` }">
        <div class="card-title">
          <span class="badge" :style="{ background: data.brand.primary }">3</span>
          <span :style="{ color: data.brand.primary }">血糖代谢小结</span>
        </div>
        <ul class="check-list">
          <li v-for="(item, i) in summaryItems" :key="i">
            <span class="check" :style="{ color: data.brand.secondary }">✓</span>
            <span>{{ item }}</span>
          </li>
        </ul>
        <div class="tip-box" :style="{ background: 'var(--color-tip-bg)', borderLeft: `3px solid ${data.brand.secondary}` }">
          {{ tipText }}
        </div>
      </div>
    </div>

    <PageFooter :data="data" page="03" />
  </div>
</template>

<style scoped>
.page {
  width: 100%;
  height: 100%;
  background: #FFFFFF;
  display: flex;
  flex-direction: column;
}

.content {
  flex: 1;
  padding: 24px 56px;
  display: flex;
  flex-direction: column;
  gap: 22px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 12px;
}

.section-title .bar {
  width: 8px;
  height: 32px;
  border-radius: 4px;
}

.section-title h2 {
  font-size: 26px;
}

.card-block {
  border-radius: 14px;
  padding: 20px 24px;
}

.card-title {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 18px;
  font-weight: bold;
  margin-bottom: 14px;
}

.badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  color: #FFF;
  font-size: 14px;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  border-radius: 8px;
  overflow: hidden;
  font-size: 14px;
}

.data-table th {
  color: #FFF;
  padding: 10px 12px;
  text-align: left;
  font-weight: 500;
}

.data-table td {
  padding: 10px 12px;
  background: #FFF;
}

.data-table tr:nth-child(even) td {
  background: #F8FAFC;
}

.data-table .value-col {
  font-weight: bold;
}

.status-badge {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 999px;
  font-size: 12px;
}

.sub-cards {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
}

.sub-card {
  background: #FFF;
  border-radius: 12px;
  padding: 16px 20px;
  box-shadow: var(--shadow-card);
}

.sub-title {
  font-weight: bold;
  font-size: 16px;
}

.sub-value {
  font-size: 28px;
  font-weight: bold;
  margin-top: 6px;
}

.sub-value .unit {
  font-size: 13px;
  color: #888;
  margin-left: 4px;
  font-weight: normal;
}

.sub-badge {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 999px;
  font-size: 12px;
  margin-top: 6px;
}

.sub-ref {
  margin-top: 6px;
  font-size: 12px;
  color: #888;
}

.check-list {
  list-style: none;
  padding: 0;
  margin: 0 0 12px 0;
}

.check-list li {
  display: flex;
  gap: 8px;
  font-size: 14px;
  margin-bottom: 8px;
  line-height: 1.6;
}

.check-list .check {
  font-weight: bold;
}

.tip-box {
  padding: 12px 16px;
  border-radius: 8px;
  font-size: 13px;
  line-height: 1.6;
}
</style>
