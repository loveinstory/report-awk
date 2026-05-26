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
  package?: 'p01' | 'p02' | 'p05' | 'p99'
}>()

const emit = defineEmits<{
  (e: 'retry'): void
}>()

const doneCount = computed(() => props.pages.filter((p) => p.status === 'done').length)
const totalCount = computed(() => props.pages.length || 10)
const errorPageCount = computed(() => props.pages.filter((p) => p.status === 'error').length)
const hasErrorPages = computed(() => errorPageCount.value > 0)

const isP01 = computed(() => props.package === 'p01' || !props.package)
const isP02 = computed(() => props.package === 'p02')
const isP05 = computed(() => props.package === 'p05')
const isP99 = computed(() => props.package === 'p99')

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

const p01IndicatorList = computed(() => [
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

const p02IndicatorList = computed(() => [
  indicatorRow('FC', '粪便钙卫蛋白 (FC)'),
  indicatorRow('TOTAL_IGE', '特异性总IgE'),
])

const p05IndicatorList = computed(() => [
  indicatorRow('ACTH', '促肾上腺皮质激素 (ACTH)'),
  indicatorRow('CORT', '皮质醇 (CORT)'),
  indicatorRow('NE', '去甲肾上腺素 (NE)'),
  indicatorRow('E', '肾上腺素 (E)'),
  indicatorRow('DA', '多巴胺 (DA)'),
  indicatorRow('HVA', '高香草酸 (HVA)'),
  indicatorRow('VMA', '香草扁桃酸 (VMA)'),
  indicatorRow('MN', '3-甲氧基肾上腺素 (MN)'),
  indicatorRow('NMN', '3-甲氧基去甲肾上腺素 (NMN)'),
  indicatorRow('MT_3', '3-甲氧基酪胺 (MT_3)'),
  indicatorRow('FT3', '游离T3 (FT3)'),
  indicatorRow('FT4', '游离T4 (FT4)'),
  indicatorRow('T3', '总T3 (T3)'),
  indicatorRow('T4', '总T4 (T4)'),
  indicatorRow('TSH', '促甲状腺激素 (TSH)'),
  indicatorRow('TGAb', '甲状腺球蛋白抗体 (TGAb)'),
  indicatorRow('TPOAb', '甲状腺过氧化物酶抗体 (TPOAb)'),
])

const igeAllergenList = computed(() => {
  // IGE_ALL has items: Record<string, string> not a standard Indicator
  const raw = (props.indicators as any)['IGE_ALL']
  if (!raw?.items) return []
  return Object.entries(raw.items).map(([key, val]) => {
    const labels: Record<string, string> = {
      IGE_01: '户尘螨/粉尘螨', IGE_02: '矮豚草/蒿', IGE_03: '猫/狗毛皮屑',
      IGE_04: '蟑螂/霉菌', IGE_05: '鸡蛋白/牛奶', IGE_06: '鱼/虾/蟹',
      IGE_07: '牛/羊肉', IGE_08: '芒果/小麦', IGE_09: '腰果/花生/黄豆',
      IGE_10: '其他A', IGE_11: '其他B', IGE_12: '其他C',
      IGE_13: '其他D', IGE_14: '其他E',
    }
    return { label: labels[key] || key, value: val as string }
  })
})

const igePositiveCount = computed(() =>
  igeAllergenList.value.filter(i => i.value === '阳性').length
)

const igeAllergenRows = computed(() => {
  const total = igeAllergenList.value.length
  return Array.from({ length: Math.ceil(total / 2) })
})

const riskItems = computed(() => {
  const r = props.risks as unknown as Record<string, { score?: number | string; level?: string }>
  return [
    { key: 'gut_inflammation', label: '肠道炎症风险', score: r.gut_inflammation?.score ?? '-', level: r.gut_inflammation?.level ?? '-' },
    { key: 'allergy', label: '过敏风险', score: r.allergy?.score ?? '-', level: r.allergy?.level ?? '-' },
    { key: 'digestion', label: '消化吸收风险', score: r.digestion?.score ?? '-', level: r.digestion?.level ?? '-' },
  ]
})

const p05RiskItems = computed(() => {
  const r = props.risks as unknown as Record<string, { score?: number | string; level?: string }>
  return [
    { key: 'stress_axis', label: '压力轴风险', score: r.stress_axis?.score ?? '-', level: r.stress_axis?.level ?? '-' },
    { key: 'thyroid', label: '甲状腺功能风险', score: r.thyroid?.score ?? '-', level: r.thyroid?.level ?? '-' },
    { key: 'autonomic', label: '自主神经功能风险', score: r.autonomic?.score ?? '-', level: r.autonomic?.level ?? '-' },
  ]
})

const p05DerivedItems = computed(() => [
  { label: 'HPA轴状态', value: props.derived.HPA_STATUS ?? '-' },
  { label: '甲状腺状态', value: props.derived.THYROID_STATUS ?? '-' },
  { label: '甲状腺自身免疫', value: props.derived.THYROID_AUTOIMMUNE ?? '-' },
  { label: '交感张力', value: props.derived.SYMPATHETIC_TONE ?? '-' },
  { label: '儿茶酚胺代谢', value: props.derived.CATECHOLAMINE_METABOLISM ?? '-' },
])

// P99 肠道菌群
const p99IndicatorList = computed(() => {
  const gmhi = props.indicators['GMHI']
  const shannon = props.indicators['SHANNON_INDEX']
  const beIdx = props.indicators['BE_INDEX']
  const fbRatio = props.indicators['FB_RATIO']
  return [
    { label: 'GMHI 指数', value: gmhi?.value ?? '-', unit: '', ref: '≥60 正常，40-60 预警', status: gmhi?.value >= 60 ? '正常' : gmhi?.value >= 40 ? '预警' : '异常', color: gmhi?.value >= 60 ? '#4CAF50' : gmhi?.value >= 40 ? '#FF9800' : '#f44336' },
    { label: 'Shannon 多样性指数', value: shannon?.value ?? '-', unit: '', ref: '≥3.5 正常，2.5-3.5 偏低，<2.5 显著偏低', status: shannon?.value >= 3.5 ? '正常' : shannon?.value >= 2.5 ? '偏低' : shannon?.value ? '显著偏低' : '-', color: shannon?.value >= 3.5 ? '#4CAF50' : shannon?.value >= 2.5 ? '#FF9800' : '#f44336' },
    { label: 'B/E 指数', value: beIdx?.value ?? '-', unit: '', ref: '>1 正常', status: beIdx?.value > 1 ? '正常' : beIdx?.value > 0.01 ? '一度损伤' : beIdx?.value > 0.001 ? '二度损伤' : '三度损伤', color: beIdx?.value > 1 ? '#4CAF50' : beIdx?.value > 0.01 ? '#FF9800' : '#f44336' },
    { label: 'F/B 比值', value: fbRatio?.value != null ? fbRatio.value.toFixed(4) : '-', unit: '', ref: '0.1-1.0', status: '-', color: '#888' },
  ]
})

const p99PhylumItems = computed(() => {
  const raw = (props.indicators as any)['PHYLUM']
  if (!raw?.items) return []
  return raw.items.map((item: any) => ({
    name: item.name,
    latin: item.latin,
    abundance: item.abundance,
  }))
})

const p99GenusItems = computed(() => {
  const raw = (props.indicators as any)['GENUS']
  if (!raw?.items) return []
  return raw.items.map((item: any) => ({
    name: item.name,
    latin: item.latin,
    abundance: item.abundance,
  }))
})

const p99BeneficialItems = computed(() => {
  const raw = (props.indicators as any)['BENEFICIAL_BACTERIA']
  if (!raw?.items) return []
  return raw.items.map((item: any) => {
    const val = item.value
    const inRange = item.ref_low != null && item.ref_high != null && val != null && val >= item.ref_low && val <= item.ref_high
    return {
      name: item.name || '-',
      latin: item.latin || '-',
      value: val,
      ref: item.ref_low != null && item.ref_high != null ? `${item.ref_low}-${item.ref_high}` : '-',
      status: val == null ? '未检出' : inRange ? '正常' : '偏离',
      statusColor: val == null ? '#9E9E9E' : inRange ? '#4CAF50' : '#FF9800',
    }
  })
})

const p99HarmfulItems = computed(() => {
  const raw = (props.indicators as any)['HARMFUL_BACTERIA']
  if (!raw?.items) return []
  return raw.items.map((item: any) => {
    const val = item.value
    return {
      name: item.name || '-',
      latin: item.latin || '-',
      value: val,
      ref: item.ref_low != null && item.ref_high != null ? `${item.ref_low}-${item.ref_high}` : '-',
      status: val == null ? '未检出' : '-',
      statusColor: '#888',
    }
  })
})

const p99NeutralItems = computed(() => {
  const raw = (props.indicators as any)['NEUTRAL_BACTERIA']
  if (!raw?.items) return []
  return raw.items.map((item: any) => {
    const val = item.value
    return {
      name: item.name || '-',
      latin: item.latin || '-',
      value: val,
      ref: item.ref_low != null && item.ref_high != null ? `${item.ref_low}-${item.ref_high}` : '-',
      status: val == null ? '未检出' : '-',
      statusColor: '#888',
    }
  })
})

const p99DiseaseRisks = computed(() => {
  const raw = (props.indicators as any)['DISEASE_RISKS']
  if (!raw?.items) return []
  return raw.items.map((item: any) => {
    const val = item.value
    const level = item.level || '-'
    return {
      id: item.id,
      name: item.name || '-',
      type: item.type || '-',
      value: val,
      level,
      levelColor: level === '高风险' ? '#f44336' : level === '中风险' ? '#FF9800' : level === '注意' ? '#2196F3' : '#888',
      valueColor: val == null ? '#888' : val > 0.7 ? '#f44336' : val > 0.5 ? '#FF9800' : '#4CAF50',
    }
  })
})

const p99RiskItems = computed(() => {
  const r = props.risks as unknown as Record<string, { score?: number | string; level?: string }>
  return [
    { key: 'gut_health', label: '肠道健康', score: r.gut_health?.score ?? '-', level: r.gut_health?.level ?? '-' },
    { key: 'microbiome', label: '微生物组', score: r.microbiome?.score ?? '-', level: r.microbiome?.level ?? '-' },
    { key: 'immune', label: '免疫力', score: r.immune?.score ?? '-', level: r.immune?.level ?? '-' },
  ]
})

const p99DerivedItems = computed(() => {
  const d = props.derived as any
  const ia = (props.indicators as any)['INTESTINAL_AGE']
  const imm = (props.indicators as any)['IMMUNITY']
  const et = (props.indicators as any)['ENTEROTYPE']
  const fb = (props.indicators as any)['FB_RATIO']
  return [
    { label: 'GMHI 状态', value: d.GMHI_LEVEL?.label ?? d.GMHI_STATUS ?? '-' },
    { label: 'Shannon 状态', value: d.SHANNON_LEVEL?.label ?? d.SHANNON_STATUS ?? '-' },
    { label: '肠型', value: et?.value ?? '-' },
    { label: '肠道年龄', value: ia ? `${ia.age}岁（时序${ia.chronological_age}岁，偏差${ia.deviation > 0 ? '+' : ''}${ia.deviation}）` : '-' },
    { label: '肠道年龄状态', value: d.INTESTINAL_AGE_LEVEL?.label ?? '-' },
    { label: 'F/B 比值', value: fb?.value != null ? fb.value.toFixed(4) : '-' },
    { label: 'B/E 状态', value: d.BE_LEVEL?.label ?? d.BE_STATUS ?? '-' },
    { label: '菌群失调', value: d.DYSBIOSIS_LEVEL ?? '-' },
    { label: '肠道免疫力', value: imm?.intestinal_immunity != null ? imm.intestinal_immunity.toFixed(2) : '-' },
    { label: '抗炎能力', value: imm?.intestinal_anti_inflammatory != null ? imm.intestinal_anti_inflammatory.toFixed(2) : '-' },
  ]
})
</script>

<template>
  <div class="container">
    <section v-if="!generating && pages.length === 0" class="placeholder">
      <h2>OCR 解析结果预览</h2>

      <!-- P01 糖脂代谢 -->
      <template v-if="isP01">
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
              <tr><th>项目</th><th>实测值</th><th>参考</th><th>状态</th></tr>
            </thead>
            <tbody>
              <tr v-for="row in p01IndicatorList" :key="row.label">
                <td>{{ row.label }}</td>
                <td><span :style="{ color: row.color, fontWeight: 600 }">{{ row.value }}</span><span class="unit">{{ row.unit }}</span></td>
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
      </template>

      <!-- P02 肠道功能 -->
      <template v-else-if="isP02">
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
          <h3>核心指标</h3>
          <table>
            <thead>
              <tr><th>项目</th><th>实测值</th><th>参考</th><th>状态</th></tr>
            </thead>
            <tbody>
              <tr v-for="row in p02IndicatorList" :key="row.label">
                <td>{{ row.label }}</td>
                <td><span :style="{ color: row.color, fontWeight: 600 }">{{ row.value }}</span><span class="unit">{{ row.unit }}</span></td>
                <td>{{ row.ref }}</td>
                <td><span class="badge" :style="{ background: row.color }">{{ row.status }}</span></td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="indicators-card" v-if="igeAllergenList.length > 0">
          <h3>过敏原检测（14项）</h3>
          <table class="ige-table">
            <thead>
              <tr><th>过敏原</th><th>结果</th><th>过敏原</th><th>结果</th></tr>
            </thead>
            <tbody>
              <tr v-for="(row, i) in igeAllergenRows" :key="i">
                <td>{{ igeAllergenList[i * 2]?.label }}</td>
                <td>
                  <span class="badge" :style="{ background: igeAllergenList[i * 2]?.value === '阳性' ? '#D94040' : '#52A867' }">
                    {{ igeAllergenList[i * 2]?.value }}
                  </span>
                </td>
                <td>{{ igeAllergenList[i * 2 + 1]?.label }}</td>
                <td>
                  <span v-if="igeAllergenList[i * 2 + 1]" class="badge" :style="{ background: igeAllergenList[i * 2 + 1]?.value === '阳性' ? '#D94040' : '#52A867' }">
                    {{ igeAllergenList[i * 2 + 1]?.value }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
          <p class="ige-summary">
            <span v-if="igePositiveCount > 0" class="ige-warn">
              阳性 {{ igePositiveCount }} 项 → 存在过敏风险，建议关注
            </span>
            <span v-else>全部阴性 → 未检测到特异性过敏原</span>
          </p>
        </div>

        <div class="derived-card">
          <h3>风险评估</h3>
          <ul>
            <li v-for="item in riskItems" :key="item.key">
              {{ item.label }}: <b>{{ item.level }}（评分 {{ item.score }}）</b>
            </li>
          </ul>
        </div>
      </template>

      <!-- P05 压力激素与睡眠状态评估 -->
      <template v-else-if="isP05">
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
          <h3>核心指标</h3>
          <table>
            <thead>
              <tr><th>项目</th><th>实测值</th><th>参考</th><th>状态</th></tr>
            </thead>
            <tbody>
              <tr v-for="row in p05IndicatorList" :key="row.label">
                <td>{{ row.label }}</td>
                <td><span :style="{ color: row.color, fontWeight: 600 }">{{ row.value }}</span><span class="unit">{{ row.unit }}</span></td>
                <td>{{ row.ref }}</td>
                <td><span class="badge" :style="{ background: row.color }">{{ row.status }}</span></td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="derived-card">
          <h3>派生指标</h3>
          <ul>
            <li v-for="item in p05DerivedItems" :key="item.label">
              {{ item.label }}: <b>{{ item.value }}</b>
            </li>
          </ul>
        </div>

        <div class="derived-card">
          <h3>风险评估</h3>
          <ul>
            <li v-for="item in p05RiskItems" :key="item.key">
              {{ item.label }}: <b>{{ item.level }}（评分 {{ item.score }}）</b>
            </li>
          </ul>
        </div>
      </template>

      <!-- P99 深度肠道菌群健康管理评估 -->
      <template v-else-if="isP99">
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
          <h3>核心指数</h3>
          <table>
            <thead>
              <tr><th>项目</th><th>实测值</th><th>参考范围</th><th>状态</th></tr>
            </thead>
            <tbody>
              <tr v-for="row in p99IndicatorList" :key="row.label">
                <td>{{ row.label }}</td>
                <td><span :style="{ color: row.color, fontWeight: 600 }">{{ row.value }}</span><span class="unit">{{ row.unit }}</span></td>
                <td>{{ row.ref }}</td>
                <td><span class="badge" :style="{ background: row.color }">{{ row.status }}</span></td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="derived-card">
          <h3>派生指标</h3>
          <ul>
            <li v-for="item in p99DerivedItems" :key="item.label">
              {{ item.label }}: <b>{{ item.value }}</b>
            </li>
          </ul>
        </div>

        <div class="indicators-card" v-if="p99PhylumItems.length > 0">
          <h3>门级菌群组成（Top 5）</h3>
          <table>
            <thead>
              <tr><th>#</th><th>菌门</th><th>拉丁名</th><th>丰度</th></tr>
            </thead>
            <tbody>
              <tr v-for="(item, idx) in p99PhylumItems" :key="item.latin">
                <td>{{ idx + 1 }}</td>
                <td>{{ item.name }}</td>
                <td class="latin">{{ item.latin }}</td>
                <td><span class="abundance">{{ item.abundance }}%</span></td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="indicators-card" v-if="p99GenusItems.length > 0">
          <h3>属级菌群组成（Top 15）</h3>
          <table>
            <thead>
              <tr><th>#</th><th>菌属</th><th>拉丁名</th><th>丰度</th></tr>
            </thead>
            <tbody>
              <tr v-for="(item, idx) in p99GenusItems" :key="item.latin">
                <td>{{ idx + 1 }}</td>
                <td>{{ item.name }}</td>
                <td class="latin">{{ item.latin }}</td>
                <td><span class="abundance">{{ item.abundance }}%</span></td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="indicators-card" v-if="p99BeneficialItems.length > 0">
          <h3>有益菌检测 ({{ p99BeneficialItems.length }} 项)</h3>
          <table>
            <thead>
              <tr><th>微生物名</th><th>拉丁名</th><th>检测值(%)</th><th>参考范围(%)</th><th>状态</th></tr>
            </thead>
            <tbody>
              <tr v-for="item in p99BeneficialItems" :key="item.latin">
                <td>{{ item.name }}</td>
                <td class="latin">{{ item.latin }}</td>
                <td><span :style="{ color: item.value == null ? '#9E9E9E' : '#0052D9', fontWeight: 600 }">{{ item.value != null ? item.value.toFixed(4) : 'ND' }}</span></td>
                <td>{{ item.ref }}</td>
                <td><span class="badge" :style="{ background: item.statusColor }">{{ item.status }}</span></td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="indicators-card" v-if="p99HarmfulItems.length > 0">
          <h3>有害菌检测 ({{ p99HarmfulItems.length }} 项)</h3>
          <table>
            <thead>
              <tr><th>微生物名</th><th>拉丁名</th><th>检测值(%)</th><th>参考范围(%)</th><th>状态</th></tr>
            </thead>
            <tbody>
              <tr v-for="item in p99HarmfulItems" :key="item.latin">
                <td>{{ item.name }}</td>
                <td class="latin">{{ item.latin }}</td>
                <td><span :style="{ color: item.value == null ? '#9E9E9E' : '#0052D9', fontWeight: 600 }">{{ item.value != null ? item.value.toFixed(4) : 'ND' }}</span></td>
                <td>{{ item.ref }}</td>
                <td><span class="badge" :style="{ background: item.statusColor }">{{ item.status }}</span></td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="indicators-card" v-if="p99NeutralItems.length > 0">
          <h3>中性菌检测 ({{ p99NeutralItems.length }} 项)</h3>
          <table>
            <thead>
              <tr><th>微生物名</th><th>拉丁名</th><th>检测值(%)</th><th>参考范围(%)</th><th>状态</th></tr>
            </thead>
            <tbody>
              <tr v-for="item in p99NeutralItems" :key="item.latin">
                <td>{{ item.name }}</td>
                <td class="latin">{{ item.latin }}</td>
                <td><span :style="{ color: item.value == null ? '#9E9E9E' : '#0052D9', fontWeight: 600 }">{{ item.value != null ? item.value.toFixed(4) : 'ND' }}</span></td>
                <td>{{ item.ref }}</td>
                <td><span class="badge" :style="{ background: item.statusColor }">{{ item.status }}</span></td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="derived-card" v-if="p99DiseaseRisks.length > 0">
          <h3>疾病风险评估（{{ p99DiseaseRisks.length }} 项）</h3>
          <table>
            <thead>
              <tr><th>#</th><th>疾病类型</th><th>疾病名</th><th>风险值</th><th>等级</th></tr>
            </thead>
            <tbody>
              <tr v-for="item in p99DiseaseRisks" :key="item.id">
                <td>{{ item.id }}</td>
                <td>{{ item.type }}</td>
                <td>{{ item.name }}</td>
                <td><span :style="{ color: item.valueColor, fontWeight: 600 }">{{ item.value != null ? item.value.toFixed(3) : '-' }}</span></td>
                <td><span class="badge" :style="{ background: item.levelColor }">{{ item.level }}</span></td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="derived-card">
          <h3>风险评估</h3>
          <ul>
            <li v-for="item in p99RiskItems" :key="item.key">
              {{ item.label }}: <b>{{ item.level }}（评分 {{ item.score }}）</b>
            </li>
          </ul>
        </div>
      </template>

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

.ige-summary {
  margin-top: 10px;
  font-size: 13px;
  color: #555;
  text-align: right;
}

.ige-warn {
  color: #D94040;
  font-weight: 600;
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

.latin {
  font-size: 12px;
  color: #666;
  font-style: italic;
}

.abundance {
  font-weight: 600;
  color: var(--color-primary);
}
</style>
