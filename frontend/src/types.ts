export interface Patient {
  name?: string
  gender?: string
  age?: number
  company?: string
  sample_id?: string
  sample_date?: string
  report_date?: string
  phone?: string
}

export interface IndicatorJudge {
  status: 'normal' | 'high' | 'low' | 'danger' | 'unknown'
  label: string
  color: string
}

export interface Indicator {
  value: number
  arrow: '' | '↑' | '↓'
  ref: string
  unit: string
  judge?: IndicatorJudge
  items?: Record<string, string>
}

export interface Derived {
  // P01
  TG_HDL_RATIO?: number
  HOMA_IR?: number
  NON_HDL_C?: number
  APO_RATIO?: number
  // P02
  FC_DISPLAY?: string | number
  TOTAL_IGE_DISPLAY?: string | number
  IGE_POSITIVE_COUNT?: number
  IGE_TOTAL_ITEMS?: number
  // P05
  HPA_STATUS?: string
  THYROID_STATUS?: string
  THYROID_AUTOIMMUNE?: string
  THYROID_NOTE?: string
  SYMPATHETIC_TONE?: string
  CATECHOLAMINE_METABOLISM?: string
}

export interface RiskItem {
  score: number
  level: string
}

export interface Risks {
  // P01
  cardiovascular?: RiskItem
  metabolic?: RiskItem
  diabetes?: RiskItem
  // P02
  gut_inflammation?: RiskItem
  allergy?: RiskItem
  digestion?: RiskItem
}

export interface BrandConfig {
  primary: string
  secondary: string
  companyName: string
  companyFullName: string
  website: string
  phone: string
  address: string
  logoUrl?: string
}

export interface OcrConfig {
  useOcr: boolean
  aliyunAccessKeyId: string
  aliyunAccessKeySecret: string
}

export interface ImageGenConfig {
  baseUrl: string
  apiKey: string
  model: string
  size: string
}

export interface ReportData {
  package: 'p01' | 'p02' | 'p05' | 'p99'
  patient: Patient
  indicators: Record<string, Indicator>
  derived: Derived
  risks: Risks
  brand: BrandConfig
  ocr: OcrConfig
  imageGen: ImageGenConfig
}

export interface GeneratedPage {
  index: number
  page_num: string
  title: string
  filename: string
  url?: string
  status: 'pending' | 'running' | 'done' | 'error'
  error?: string
}

export const DEFAULT_BRAND: BrandConfig = {
  primary: '#1B6FB0',
  secondary: '#4A9D5E',
  companyName: '安为康医学检验',
  companyFullName: '合肥安为康医学检验实验室',
  website: 'www.anweikang.com',
  phone: '400-158-1959',
  address: '合肥市庐阳区临泉路7266号安创大楼',
}

export const DEFAULT_OCR: OcrConfig = {
  useOcr: true,
  aliyunAccessKeyId: '',
  aliyunAccessKeySecret: '',
}

export const DEFAULT_IMAGE_GEN: ImageGenConfig = {
  baseUrl: '',
  apiKey: '',
  model: 'gpt-image-2',
  size: '1024x1536',
}
