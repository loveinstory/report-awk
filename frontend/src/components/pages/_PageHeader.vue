<script setup lang="ts">
import type { ReportData } from '../../types'
defineProps<{ data: ReportData; page: string }>()
</script>

<template>
  <header class="header">
    <div class="header-left">
      <img v-if="data.brand.logoUrl" :src="data.brand.logoUrl" class="logo" />
      <span class="company" :style="{ color: data.brand.primary }">{{ data.brand.companyName }}</span>
    </div>
    <div class="header-center">健康评估报告</div>
    <div class="header-right">
      <span class="page-badge" :style="{ background: data.brand.primary }">{{ page }}</span>
    </div>
  </header>
  <div class="header-divider" :style="{ background: data.brand.primary }"></div>
</template>

<style scoped>
.header {
  height: 64px;
  padding: 0 48px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-shrink: 0;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.logo { height: 28px; }

.company {
  font-weight: bold;
  font-size: 16px;
}

.header-center {
  font-size: 14px;
  color: #888;
}

.page-badge {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-width: 36px;
  height: 28px;
  padding: 0 10px;
  border-radius: 999px;
  color: #FFF;
  font-size: 14px;
  font-weight: bold;
}

.header-divider {
  height: 1px;
  margin: 0 48px;
  flex-shrink: 0;
  opacity: 0.6;
}
</style>
