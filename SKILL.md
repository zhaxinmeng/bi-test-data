---
name: bi-test-data
description: |
  为 AI+BI 产品测试提供高质量数据集。优先从公开数据源(Kaggle/UCI/Google Dataset)获取真实数据，
  当公开数据不可用时，智能生成符合业务场景的合成数据。支持电商、金融、用户行为、库存等常见 BI 场景。
  当用户需要测试数据、示例数据、mock数据、或提到"给我一些数据做测试"时，使用此 skill。
compatibility: |
  - Python 3.8+
  - 可选: Kaggle API (需要 ~/.kaggle/kaggle.json)
---

# BI 测试数据获取器

## 核心流程

1. **理解需求** → 明确数据场景、字段要求、数据量
2. **搜索公开数据** → Kaggle → UCI → Google Dataset Search
3. **数据验证** → 检查字段完整性、数据质量
4. **生成合成数据** (fallback) → 当公开数据不可用时自动生成
5. **输出交付** → 保存为 .xlsx 或 .csv

## 支持的数据场景

| 场景 | 典型字段 | 公开数据源关键词 |
|------|----------|------------------|
| 电商销售 | 订单ID、商品、金额、时间、用户 | e-commerce, sales, retail |
| 用户行为 | 用户ID、行为类型、时间、页面 | user behavior, clickstream, events |
| 财务报表 | 科目、金额、日期、部门 | financial, accounting, budget |
| 库存管理 | SKU、数量、仓库、出入库时间 | inventory, warehouse, supply chain |
| 营销活动 | 活动ID、渠道、花费、转化 | marketing, campaign, ads |
| 客户画像 | 年龄、性别、地域、消费等级 | customer, demographic, CRM |

## 使用方式

用户输入示例：
- "给我一些电商销售数据做测试，大概5000条"
- "需要用户行为数据，包含点击和购买事件"
- "生成一份财务报表数据，要有异常值"
- "找一份公开的客户流失数据集"

## 执行步骤

### Step 1: 解析需求
从用户输入中提取：
- **场景**: 电商/金融/用户行为/库存/营销/客户画像
- **数据量**: 默认 1000 条
- **格式**: 默认 .xlsx
- **特殊要求**: 异常值、缺失值、时间范围等

### Step 2: 搜索公开数据

运行脚本搜索公开数据源：
```bash
python ~/.workbuddy/skills/bi-test-data/scripts/fetch_public_data.py --scene <场景> --output <路径>
```

脚本会依次尝试：
1. **Kaggle** (需要配置 API)
2. **UCI ML Repository** (无需认证)
3. **Google Dataset Search** (网页抓取)

### Step 3: 验证数据质量

检查获取的数据是否满足：
- ✅ 行数 >= 要求的 80%
- ✅ 包含场景核心字段
- ✅ 无明显质量问题（全空列、格式错误等）

### Step 4: 生成合成数据 (Fallback)

如果公开数据获取失败或质量不达标，运行生成脚本：
```bash
python ~/.workbuddy/skills/bi-test-data/scripts/generate_data.py --scene <场景> --rows <数量> --output <路径>
```

生成逻辑：
- 基于场景模板定义字段和数据分布
- 支持注入异常值、缺失值（用于测试数据清洗能力）
- 保持字段间的业务逻辑一致性（如订单金额 = 单价 × 数量）

### Step 5: 输出交付

- 保存为 .xlsx (默认) 或 .csv
- 提供数据概览：行数、列数、字段说明、样本数据
- 告知数据来源（公开数据集名称 / 合成生成）

## 数据源配置

### Kaggle API (可选)
如需从 Kaggle 下载数据：
1. 访问 https://www.kaggle.com/settings/account
2. 创建 API Token，下载 kaggle.json
3. 放置到 ~/.kaggle/kaggle.json

## 输出示例

```
✅ 数据准备完成

来源: Kaggle - "E-commerce Data" 
文件: /Users/zara/Downloads/ecommerce_test_data.xlsx
行数: 5,421
列数: 8

字段说明:
- order_id: 订单编号
- product_name: 商品名称
- category: 品类
- price: 单价
- quantity: 数量
- order_date: 下单日期
- customer_id: 客户编号
- region: 地区

样本数据 (前5行):
[表格预览]
```

## 注意事项

1. **数据隐私**: 公开数据仅用于测试，不包含真实个人信息
2. **网络依赖**: 获取公开数据需要网络连接
3. **Kaggle 限制**: 未认证用户有每日下载限额
4. **合成数据标识**: 生成的数据会添加 _synthetic 后缀避免混淆
