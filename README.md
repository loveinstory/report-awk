# 糖脂代谢健康管理报告生成工具

将上传的体检 PDF 自动解析为结构化数据，按 1:1 复刻原 PDF 视觉的方式渲染 10 页 A4 健康管理报告。

## 项目结构

```
health-report-tool/
├── backend/                     FastAPI 后端
│   ├── app/
│   │   ├── parser.py            体检 PDF 解析（pdfplumber + 正则规则）
│   │   ├── metrics.py           衍生指标计算 + 状态判定 + 风险评估
│   │   └── main.py              FastAPI 入口（CORS、上传、解析）
│   └── requirements.txt
└── frontend/                    Vue 3 + Vite + TypeScript 前端
    ├── public/assets/           原 PNG 资源（封面/尾页底图、Logo）
    └── src/
        ├── api.ts               与后端的 axios 通讯
        ├── types.ts             TS 类型定义
        ├── App.vue              左表单 + 右预览两栏布局
        ├── components/
        │   ├── DataForm.vue
        │   ├── ReportPreview.vue
        │   └── pages/           P01-P10 各页组件
        └── styles/              tokens.css + global.css
```

## 启动

### 后端

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate          # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

后端起在 http://127.0.0.1:8000，健康检查 GET /api/health。

### 前端

```bash
cd frontend
npm install
npm run dev
```

前端起在 http://127.0.0.1:5173，已配置 /api 反代到后端 8000。

## 已完成

- [x] 后端 PDF 解析（14 项指标准确抽取）
- [x] 衍生指标（TG/HDL、HOMA-IR、非HDL-C、APO 比值）
- [x] 三项风险评估（心血管、代谢综合征、糖尿病）
- [x] 前端骨架（Vue 3 + Vite + TS）
- [x] P01 封面页（PNG 底图 + HTML 信息卡叠加）
- [x] P02 评估概览页（核心指标 4 卡 + AI 解读 + 次要指标 3 卡）
- [x] P03 血糖代谢页（指标表 + 胰岛功能子卡 + 小结）

## 待实现

- [ ] P04-P09 六页（血脂、平衡指数、风险、饮食、运动、营养）
- [ ] P10 尾页（PNG 底图 + 联系信息叠加）
- [ ] PDF 导出（jsPDF + html2canvas 或 puppeteer）
- [ ] 干预方案文本（饮食/运动/营养）规则模板
