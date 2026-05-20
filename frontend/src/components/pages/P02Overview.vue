<script setup lang="ts">
import { computed } from 'vue'
import type { ReportData } from '../../types'
import PageHeader from './_PageHeader.vue'
import PageFooter from './_PageFooter.vue'

const props = defineProps<{ data: ReportData }>()

const cardKeys = ['TG', 'HDL_C', 'LDL_C', 'GLU'] as const
const cardTitles: Record<string, string> = {
  TG: '甘油三酯 (TG)',
  HDL_C: '高密度脂蛋白 (HDL-C)',
  LDL_C: '低密度脂蛋白 (LDL-C)',
  GLU: '空腹血糖 (GLU)',
}

const secondaryKeys = ['HBA1C', 'INS', 'C_P'] as const
const secondaryTitles: Record<string, string> = {
  HBA1C: '糖化血红蛋白 A1C',
  INS: '胰岛素 (Ins)',
  C_P: 'C 肽 (C-P)',
}

const overallScore = computed(() => {
  const cardio = props.data.risks?.cardiovascular?.score ?? 3
  const meta = props.data.risks?.metabolic?.score ?? 3
  const dia = props.data.risks?.diabetes?.score ?? 3
  return Math.round((cardio + meta + dia) / 3)
})

const overallText = computed(() => {
  const s = overallScore.value
  if (s >= 4) return '良好'
  if (s === 3) return '一般'
  return '需关注'
})

const aiText = computed(() => {
  const tg = props.data.indicators?.TG?.value
  const hdl = props.data.indicators?.HDL_C?.value
  const tgHdl = props.data.derived?.TG_HDL_RATIO
  const homa = props.data.derived?.HOMA_IR
  const segments: string[] = []
  if (tg && tg > 1.7) segments.push(`甘油三酯 ${tg} mmol/L 偏高`)
  if (hdl && hdl < 1.0) segments.push(`高密度脂蛋白 ${hdl} mmol/L 偏低`)
  if (tgHdl) segments.push(`TG/HDL-C 比值 ${tgHdl}`)
  if (homa) segments.push(`HOMA-IR 指数 ${homa}`)
  if (segments.length === 0) return '本次糖脂代谢核心指标整体处于正常范围，建议保持现有生活方式并定期复查。'
  return `综合本次检测：${segments.join('、')}。建议结合生活方式干预与营养调整，并定期复查关键指标。`
})
</script>

<template>
  <div class="page">
    <PageHeader :data="data" page="02" />

    <div class="content">
      <div class="section-title">
        <span class="bar" :style="{ background: data.brand.primary }"></span>
        <h2 :style="{ color: data.brand.primary }">一、评估结果概述与核心指标</h2>
        <p class="subtitle">基于多项指标综合分析，对患者糖脂代谢功能进行全面评估</p>
      </div>

      <div
        class="overall-banner"
        :style="{ background: `linear-gradient(135deg, ${data.brand.primary}, ${data.brand.secondary})` }"
      >
        <div class="banner-left">
          <div class="banner-title">糖脂代谢总体评估：{{ overallText }}</div>
          <div class="banner-stars">
            <span v-for="n in 5" :key="n" class="star" :class="{ filled: n <= overallScore }">★</span>
          </div>
        </div>
        <div class="banner-shield">★</div>
      </div>

      <div class="core-grid">
        <div
          v-for="k in cardKeys"
          :key="k"
          class="ind-card"
          :style="{ borderLeft: `4px solid ${data.brand.secondary}` }"
        >
          <div class="ind-title">{{ cardTitles[k] }}</div>
          <div class="ind-value" :style="{ color: data.indicators?.[k]?.judge?.color || '#3C3C3C' }">
            {{ data.indicators?.[k]?.value ?? '-' }}
            <span class="unit">{{ data.indicators?.[k]?.unit }}</span>
          </div>
          <span
            class="ind-badge"
            :style="{
              color: data.indicators?.[k]?.judge?.color,
              background: (data.indicators?.[k]?.judge?.color || '#888') + '22',
            }"
          >
            {{ data.indicators?.[k]?.judge?.label || '-' }}
          </span>
          <div class="ind-ref">参考值 {{ data.indicators?.[k]?.ref || '-' }}</div>
        </div>
      </div>

      <div class="ai-card" :style="{ borderLeft: `4px solid ${data.brand.primary}` }">
        <div class="ai-title" :style="{ color: data.brand.primary }">智能解读</div>
        <p>{{ aiText }}</p>
      </div>

      <div class="secondary-row">
        <div v-for="k in secondaryKeys" :key="k" class="sec-card">
          <div class="sec-title">{{ secondaryTitles[k] }}</div>
          <div class="sec-value" :style="{ color: data.indicators?.[k]?.judge?.color || '#3C3C3C' }">
            {{ data.indicators?.[k]?.value ?? '-' }}<span v-if="k === 'HBA1C'">%</span>
          </div>
          <span
            class="sec-badge"
            :style="{
              color: data.indicators?.[k]?.judge?.color,
              background: (data.indicators?.[k]?.judge?.color || '#888') + '22',
            }"
          >
            {{ data.indicators?.[k]?.judge?.label || '-' }}
          </span>
          <div class="sec-ref">{{ data.indicators?.[k]?.ref || '-' }}</div>
        </div>
      </div>
    </div>

    <PageFooter :data="data" page="02" />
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
  padding: 32px 56px;
  display: flex;
  flex-direction: column;
  gap: 28px;
}

.section-title {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
}

.section-title .bar {
  width: 8px;
  height: 36px;
  border-radius: 4px;
}

.section-title h2 {
  font-size: 28px;
}

.section-title .subtitle {
  width: 100%;
  font-size: 16px;
  color: var(--color-text-gray);
  margin-top: 6px;
  padding-left: 20px;
}

.overall-banner {
  border-radius: 18px;
  color: #FFF;
  padding: 24px 32px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.banner-title {
  font-size: 24px;
  font-weight: bold;
  margin-bottom: 8px;
}

.banner-stars {
  font-size: 22px;
  color: rgba(255, 255, 255, 0.4);
}

.banner-stars .filled {
  color: #FFF;
}

.banner-shield {
  font-size: 56px;
  opacity: 0.3;
}

.core-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.ind-card {
  background: #FFFFFF;
  border-radius: 14px;
  padding: 18px 22px;
  box-shadow: var(--shadow-card);
}

.ind-title {
  font-size: 14px;
  color: #666;
  margin-bottom: 6px;
}

.ind-value {
  font-size: 32px;
  font-weight: bold;
}

.ind-value .unit {
  font-size: 14px;
  font-weight: normal;
  color: #888;
  margin-left: 4px;
}

.ind-badge,
.sec-badge {
  display: inline-block;
  padding: 2px 10px;
  border-radius: 999px;
  font-size: 12px;
  margin-top: 6px;
}

.ind-ref,
.sec-ref {
  font-size: 12px;
  color: #888;
  margin-top: 6px;
}

.ai-card {
  background: var(--color-card-bg);
  border-radius: 14px;
  padding: 18px 22px;
}

.ai-title {
  font-weight: bold;
  font-size: 16px;
  margin-bottom: 6px;
}

.ai-card p {
  font-size: 14px;
  line-height: 1.7;
}

.secondary-row {
  display: grid;
  grid-template-columns: 1fr 1fr 1fr;
  gap: 16px;
}

.sec-card {
  background: #FFFFFF;
  border-radius: 14px;
  padding: 16px 20px;
  box-shadow: var(--shadow-card);
}

.sec-title {
  font-size: 13px;
  color: #666;
}

.sec-value {
  font-size: 26px;
  font-weight: bold;
  margin-top: 4px;
}
</style>
