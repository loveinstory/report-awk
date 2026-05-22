# 压力激素与睡眠状态评估报告 - 页面Prompt框架

## 通用基础设定
```text
Professional medical health report content page. A4 portrait. iOS-inspired clean flat design. Pure white background.
COLOR SCHEME: Primary blue #3881B1, secondary green #509A45, card bg #F0F6FA, text #3C3C3C.
HEADER:
- TOP-LEFT: Logo and '合肥安为康医学检验中心' in #3881B1
- CENTER: '健康评估报告' gray
- TOP-RIGHT: Rounded badge #3881B1, white 'PAGE_NUM'
- Thin #3881B1 divider
```

## 页面详细规划
- **P01 (封面)**: 包含大标题、3D脑部视觉图、受检者信息卡片。
- **P02 (概览)**: 包含雷达图、健康评分及核心洞察。
- **P03 (HPA轴)**: 包含ACTH与皮质醇数据及平衡视觉图。
- **P04 (儿茶酚胺)**: 包含8项检测结果列表及神经递质视觉。
- **P05 (代谢平衡)**: 包含HVA/VMA代谢路径图。
- **P06 (甲状腺)**: 包含7项检测结果列表及甲状腺3D模型。
- **P07 (睡眠节律)**: 包含激素对睡眠的影响分析及节律视觉图。
- **P08 (营养补充)**: 包含针对性营养建议及食物图标。
- **P09 (生活方式)**: 包含呼吸法、运动及冥想建议图标。
- **P10 (科普封底)**: 包含科普知识、免责声明及联系信息。

## 提示词编写要点
- 始终包含 `Ensure all text is rendered clearly in Chinese` 以防止乱码。
- 引用 Logo 文件路径时，建议使用绝对路径或在 Prompt 中明确说明。
