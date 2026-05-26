import axios from 'axios'

const client = axios.create({
  baseURL: '/api',
  timeout: 120000,
})

export interface AppConfig {
  ocr: {
    useOcr: boolean
    aliyunAccessKeyId: string
    aliyunAccessKeySecret: string
  }
  imageGen: {
    baseUrl: string
    apiKey: string
    model: string
    size: string
  }
  brand: {
    primary: string
    secondary: string
    logoUrl?: string
    companyName: string
    companyFullName: string
    phone: string
    website: string
    address: string
  }
}

export async function loadConfig(): Promise<AppConfig> {
  const res = await client.get<AppConfig>('/config')
  return res.data
}

export async function saveConfig(cfg: AppConfig): Promise<void> {
  await client.post('/config', cfg)
}

export interface ParseOptions {
  useOcr: boolean
  ocrProvider?: string
  aliyunAccessKeyId?: string
  aliyunAccessKeySecret?: string
  package?: string
}

export async function parseLabPdf(file: File, opts: ParseOptions) {
  const form = new FormData()
  form.append('file', file)
  form.append('use_ocr', String(opts.useOcr))
  form.append('ocr_provider', opts.ocrProvider ?? 'aliyun')
  if (opts.aliyunAccessKeyId) form.append('aliyun_access_key_id', opts.aliyunAccessKeyId)
  if (opts.aliyunAccessKeySecret) form.append('aliyun_access_key_secret', opts.aliyunAccessKeySecret)
  form.append('package', opts.package ?? 'p01')
  console.log('[API] parseLabPdf 请求:', { package: opts.package, useOcr: opts.useOcr, fileName: file.name })
  const res = await client.post('/parse', form, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
  console.log('[API] parseLabPdf 响应 keys:', Object.keys(res.data))
  console.log('[API] parseLabPdf indicators keys:', Object.keys(res.data.indicators ?? {}))
  console.log('[API] parseLabPdf patient:', JSON.stringify(res.data.patient))
  return res.data
}

export interface ParseProgress {
  total: number
  current: number
  message: string
}

export async function parseLabPdfWithProgress(
  file: File,
  opts: ParseOptions,
  onProgress: (progress: ParseProgress) => void,
): Promise<any> {
  return new Promise((resolve, reject) => {
    const form = new FormData()
    form.append('file', file)
    form.append('use_ocr', String(opts.useOcr))
    if (opts.aliyunAccessKeyId) form.append('aliyun_access_key_id', opts.aliyunAccessKeyId)
    if (opts.aliyunAccessKeySecret) form.append('aliyun_access_key_secret', opts.aliyunAccessKeySecret)
    form.append('package', opts.package ?? 'p01')

    // Step 1: POST /parse/start → get task_id + params
    fetch('/api/parse/start', {
      method: 'POST',
      body: form,
    })
      .then((res) => {
        if (!res.ok) throw new Error(`解析启动失败: ${res.status}`)
        return res.json()
      })
      .then(({ task_id, params }) => {
        // Step 2: Open SSE with task_id + all params in query string
        const qs = new URLSearchParams({
          use_ocr: String(opts.useOcr),
          package: opts.package ?? 'p01',
          ...(opts.aliyunAccessKeyId ? { aliyun_access_key_id: opts.aliyunAccessKeyId } : {}),
          ...(opts.aliyunAccessKeySecret ? { aliyun_access_key_secret: opts.aliyunAccessKeySecret } : {}),
        })
        const es = new EventSource(`/api/parse/stream/${task_id}?${qs}`)

        es.onmessage = (e) => {
          console.log('[API parse SSE onmessage]', e.data)
          try {
            const data = JSON.parse(e.data)
            if (data.type === 'done') {
              es.close()
              resolve(data.result)
            } else if (data.type === 'error') {
              es.close()
              reject(new Error(data.error))
            } else {
              onProgress(data as ParseProgress)
            }
          } catch (err) {
            console.error('[API parse SSE JSON解析失败]', err, '原始数据:', e.data)
          }
        }

        es.onerror = (err) => {
          console.error('[API parse SSE error]', err)
          es.close()
          reject(new Error('SSE 连接失败'))
        }
      })
      .catch((err) => {
        reject(err)
      })
  })
}

export interface GenerateStartPayload {
  package: string
  patient: any
  indicators: any
  derived: any
  risks: any
  brand: any
  image_base_url: string
  image_api_key: string
  image_model: string
  image_size: string
}

export async function startGenerate(payload: GenerateStartPayload) {
  console.log('[API] startGenerate 请求:', JSON.stringify(payload, null, 2))
  const res = await client.post('/generate/start', payload)
  console.log('[API] startGenerate 响应状态:', res.status, '数据:', JSON.stringify(res.data))
  return res.data as { task_id: string }
}

export function streamGenerate(
  taskId: string,
  onEvent: (ev: any) => void,
  onEnd: () => void,
): EventSource {
  console.log('[API] 建立 SSE 连接:', `/api/generate/stream/${taskId}`)
  const es = new EventSource(`/api/generate/stream/${taskId}`)
  es.onmessage = (e) => {
    console.log('[SSE onmessage]', e.data)
    try {
      onEvent(JSON.parse(e.data))
    } catch (err) {
      console.error('[SSE JSON解析失败]', err, '原始数据:', e.data)
    }
  }
  es.addEventListener('end', () => {
    console.log('[SSE] end 事件')
    es.close()
    onEnd()
  })
  es.onerror = (err) => {
    console.error('[SSE error]', err)
    es.close()
    onEnd()
  }
  return es
}

export async function testOcrCredentials(accessKeyId: string, accessKeySecret: string) {
  const res = await client.post('/test/ocr', {
    aliyun_access_key_id: accessKeyId,
    aliyun_access_key_secret: accessKeySecret,
  })
  return res.data as { ok: boolean; status_code: number; request_id?: string }
}

export async function testImageGen(baseUrl: string, apiKey: string) {
  const res = await client.post('/test/image-gen', {
    base_url: baseUrl,
    api_key: apiKey,
  })
  return res.data as { ok: boolean; status_code: number }
}

export async function ping() {
  const res = await client.get('/health')
  return res.data
}

export async function restartServer() {
  const res = await client.post('/restart')
  return res.data
}

export interface GenerateRetryPayload {
  package: string
  task_id: string
  failed_indices: number[]
  patient: any
  indicators: any
  derived: any
  risks: any
  brand: any
  image_base_url: string
  image_api_key: string
  image_model: string
  image_size: string
}

export async function retryGenerate(payload: GenerateRetryPayload) {
  console.log('[API] retryGenerate 请求:', JSON.stringify(payload, null, 2))
  const res = await client.post('/generate/retry', payload)
  console.log('[API] retryGenerate 响应:', res.status, JSON.stringify(res.data))
  return res.data as { ok: boolean; task_id: string; retry_count: number }
}
