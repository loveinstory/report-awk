<script setup lang="ts">
import { computed } from 'vue'
import type { ReportData } from '../../types'

const props = defineProps<{ data: ReportData }>()

const reportDate = computed(() => props.data.patient.report_date || '-')
const phone = computed(() => props.data.patient.phone || '-')
</script>

<template>
  <div class="cover">
    <img class="bg" src="/assets/page_01_cover_bg.png" alt="" />

    <header class="header">
      <div class="header-left">
        <img v-if="data.brand.logoUrl" :src="data.brand.logoUrl" class="logo" />
        <span class="company">{{ data.brand.companyName }}</span>
      </div>
      <div class="header-center">健康评估报告</div>
      <div class="header-right">
        <span class="page-badge" :style="{ background: data.brand.primary }">01</span>
      </div>
    </header>

    <div class="patient-card">
      <div class="card-title">
        <span class="title-icon" :style="{ background: data.brand.primary }"></span>
        <span class="title-text" :style="{ color: data.brand.primary }">受检者信息</span>
      </div>
      <div class="card-grid">
        <div class="info-row">
          <span class="label">姓名：</span>
          <span class="value">{{ data.patient.name || '-' }}</span>
        </div>
        <div class="info-row">
          <span class="label">送检单位：</span>
          <span class="value">{{ data.patient.company || '-' }}</span>
        </div>
        <div class="info-row">
          <span class="label">性别：</span>
          <span class="value">{{ data.patient.gender || '-' }}</span>
        </div>
        <div class="info-row">
          <span class="label">样本编号：</span>
          <span class="value">{{ data.patient.sample_id || '-' }}</span>
        </div>
        <div class="info-row">
          <span class="label">年龄：</span>
          <span class="value">{{ data.patient.age ?? '-' }} 岁</span>
        </div>
        <div class="info-row">
          <span class="label">评估方法：</span>
          <span class="value">多项联合检测</span>
        </div>
        <div class="info-row">
          <span class="label">联系电话：</span>
          <span class="value">{{ phone }}</span>
        </div>
        <div class="info-row">
          <span class="label">报告日期：</span>
          <span class="value">{{ reportDate }}</span>
        </div>
      </div>
    </div>

    <footer class="footer" :style="{ borderTop: `1px solid ${data.brand.primary}` }">
      <div class="footer-name" :style="{ color: data.brand.primary }">
        {{ data.brand.companyFullName }}
      </div>
      <div class="footer-meta">
        {{ data.brand.website }} | {{ data.brand.phone }} | {{ data.brand.address }}
      </div>
      <div class="footer-page" :style="{ color: data.brand.primary }">01</div>
    </footer>
  </div>
</template>

<style scoped>
.cover {
  position: relative;
  width: 100%;
  height: 100%;
  font-family: var(--font-zh);
}

.bg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  z-index: 0;
}

.header {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 88px;
  padding: 0 56px;
  display: none;
  align-items: center;
  justify-content: space-between;
  z-index: 2;
}

.header-left { display: flex; align-items: center; gap: 12px; }
.logo { height: 36px; }
.company { font-weight: bold; font-size: 22px; color: var(--color-primary); }

.patient-card {
  position: absolute;
  bottom: 220px;
  left: 80px;
  right: 80px;
  background: rgba(255, 255, 255, 0.96);
  backdrop-filter: blur(6px);
  border-radius: 24px;
  padding: 32px 40px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.08);
  z-index: 2;
}

.card-title {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 20px;
}

.title-icon {
  display: inline-block;
  width: 6px;
  height: 24px;
  border-radius: 3px;
}

.title-text {
  font-size: 22px;
  font-weight: bold;
}

.card-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px 40px;
}

.info-row {
  display: flex;
  font-size: 18px;
  color: var(--color-text);
}

.info-row .label {
  color: #666;
  min-width: 90px;
}

.info-row .value {
  font-weight: 500;
  color: #222;
}

.footer {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  padding: 24px 80px;
  display: flex;
  flex-direction: column;
  align-items: center;
  z-index: 2;
  background: rgba(255, 255, 255, 0.92);
}

.footer-name {
  font-size: 16px;
  font-weight: bold;
  margin-bottom: 4px;
}

.footer-meta {
  font-size: 12px;
  color: var(--color-text-gray);
}

.footer-page {
  position: absolute;
  right: 80px;
  bottom: 24px;
  font-weight: bold;
}
</style>
