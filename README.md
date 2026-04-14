# bi-test-data Skill

一个为 AI+BI 产品测试提供高质量数据集的工具 skill。优先从公开数据源获取真实数据，当公开数据不可用时，智能生成符合业务场景的合成数据。

## 🎯 支持的数据场景

| 场景 | 典型字段 |
|------|----------|
| **电商销售** | 订单 ID、商品、金额、时间、用户 |
| **用户行为** | 用户 ID、行为类型、时间、页面 |
| **财务报表** | 科目、金额、日期、部门 |
| **库存管理** | SKU、数量、仓库、出入库时间 |
| **营销活动** | 活动 ID、渠道、花费、转化 |
| **客户画像** | 年龄、性别、地域、消费等级 |

## 📦 安装与使用

### 前提条件

- Python 3.8+
- (可选) Kaggle API Token（用于从 Kaggle 下载数据）

### 快速开始

```bash
# 1. 设置技能目录（如果尚未设置）
export SKILL_PATH=~/.agents/skills/bi-test-data

# 2. 安装依赖
pip install pandas openpyxl

# 3. 生成合成数据
python $SKILL_PATH/scripts/generate_data.py --scene ecommerce --rows 5000 --output ~/Downloads/test_data

# 4. 或从公开数据源获取（需要配置 Kaggle API）
python $SKILL_PATH/scripts/fetch_public_data.py --scene ecommerce --output ~/Downloads/public_data
```

### 参数说明

#### `generate_data.py`

```bash
--scene       # 数据场景：ecommerce, user_behavior, financial, inventory, marketing, customer
--rows        # 数据行数（默认 1000）
--output      # 输出文件路径
--format      # 输出格式：xlsx 或 csv（默认 xlsx）
--anomalies   # 添加异常值（用于测试数据清洗能力）
```

#### `fetch_public_data.py`

```bash
--scene       # 数据场景（同上）
--output      # 输出文件路径
--min-rows    # 最小行数要求（默认 500）
```

## 🔍 数据源优先级

1. **Kaggle** - 需要配置 API Token
2. **UCI ML Repository** - 无需认证
3. **合成数据生成** - Fallback 方案

### 配置 Kaggle API（可选）

```bash
# 1. 访问 https://www.kaggle.com/settings/account
# 2. 创建 API Token，下载 kaggle.json
# 3. 放置到 ~/.kaggle/kaggle.json
mkdir -p ~/.kaggle
cp kaggle.json ~/.kaggle/
chmod 600 ~/.kaggle/kaggle.json
```

## 📊 输出示例

生成的 Excel 文件包含：

```
✅ 数据生成成功

来源：synthetic (e-commerce)
文件：/Users/zara/Downloads/test_data.xlsx
行数：5,000
列数：9

字段说明:
- order_id: 订单编号
- product_name: 商品名称
- category: 品类（电子产品、服装、食品等）
- price: 单价
- quantity: 数量
- order_date: 下单日期
- customer_id: 客户编号
- region: 地区
- payment_method: 支付方式
```

## 🧪 评估测试

内置的评估测试文件位于 `evals/evals.json`，包含 4 个典型的测试用例：

1. 电商销售数据生成（5000 条）
2. 用户行为数据生成（1000 条）
3. 客户流失数据集搜索
4. 带异常值的财务数据生成（2000 行）

## ⚠️ 注意事项

1. **数据隐私**: 公开数据仅用于测试，不包含真实个人信息
2. **网络依赖**: 获取公开数据需要网络连接
3. **Kaggle 限制**: 未认证用户有每日下载限额
4. **合成数据标识**: 生成的数据不会添加特殊后缀，请自行区分

## 📄 License

MIT License

---

*Created for OpenClaw AI Agent Skills Ecosystem*
