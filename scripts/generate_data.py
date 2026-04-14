#!/usr/bin/env python3
"""
生成 BI 测试数据（合成数据）
当公开数据不可用时作为 fallback
"""

import argparse
import random
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Any
import string

# 尝试导入 pandas，如果失败则使用纯 Python
try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False
    print("⚠️  pandas 未安装，使用 CSV 格式输出")


# 场景定义
SCENARIOS = {
    "ecommerce": {
        "columns": ["order_id", "product_name", "category", "price", "quantity", 
                   "order_date", "customer_id", "region", "payment_method"],
        "categories": ["电子产品", "服装", "食品", "家居", "美妆", "运动"],
        "products": {
            "电子产品": ["iPhone 15", "MacBook Pro", "AirPods", "iPad", "小米手环"],
            "服装": ["T恤", "牛仔裤", "连衣裙", "运动鞋", "羽绒服"],
            "食品": ["巧克力", "坚果", "咖啡豆", "蜂蜜", "橄榄油"],
            "家居": ["四件套", "收纳盒", "台灯", "抱枕", "地毯"],
            "美妆": ["口红", "面膜", "眼霜", "粉底液", "香水"],
            "运动": ["瑜伽垫", "哑铃", "跑步机", "篮球", "泳镜"]
        },
        "regions": ["北京", "上海", "广州", "深圳", "杭州", "成都", "武汉", "西安"],
        "payment_methods": ["支付宝", "微信支付", "信用卡", "花呗"]
    },
    "user_behavior": {
        "columns": ["event_id", "user_id", "event_type", "page", "timestamp", 
                   "device", "browser", "session_duration"],
        "event_types": ["page_view", "click", "add_to_cart", "purchase", "search", "login"],
        "pages": ["/home", "/product", "/cart", "/checkout", "/search", "/profile"],
        "devices": ["mobile", "desktop", "tablet"],
        "browsers": ["Chrome", "Safari", "Firefox", "Edge"]
    },
    "financial": {
        "columns": ["transaction_id", "date", "account", "category", "amount", 
                   "type", "department", "description"],
        "categories": ["办公用品", "差旅费", "市场推广", "人力成本", "设备采购", "租金"],
        "departments": ["销售部", "技术部", "市场部", "人事部", "财务部", "运营部"],
        "types": ["收入", "支出"]
    },
    "inventory": {
        "columns": ["sku", "product_name", "warehouse", "quantity", "unit_cost", 
                   "last_updated", "supplier", "reorder_level"],
        "warehouses": ["北京仓", "上海仓", "广州仓", "成都仓"],
        "suppliers": ["供应商A", "供应商B", "供应商C", "供应商D"],
        "products": ["手机壳", "数据线", "充电器", "耳机", "屏幕保护膜", "充电宝"]
    },
    "marketing": {
        "columns": ["campaign_id", "channel", "start_date", "end_date", "budget", 
                   "impressions", "clicks", "conversions", "revenue"],
        "channels": ["微信朋友圈", "抖音", "百度", "小红书", "微博", "知乎"],
    },
    "customer": {
        "columns": ["customer_id", "age", "gender", "city", "registration_date", 
                   "membership_level", "total_spent", "last_purchase"],
        "genders": ["男", "女"],
        "cities": ["北京", "上海", "广州", "深圳", "杭州", "成都", "南京", "武汉"],
        "membership_levels": ["普通", "银卡", "金卡", "白金"]
    }
}


def generate_id(prefix: str, length: int = 8) -> str:
    """生成随机 ID"""
    chars = string.ascii_uppercase + string.digits
    return f"{prefix}_{''.join(random.choices(chars, k=length))}"


def random_date(start: datetime, end: datetime) -> datetime:
    """生成随机日期"""
    delta = end - start
    random_days = random.randint(0, delta.days)
    return start + timedelta(days=random_days)


def generate_ecommerce_row(scene_config: Dict) -> Dict:
    """生成电商数据行"""
    category = random.choice(scene_config["categories"])
    product = random.choice(scene_config["products"][category])
    quantity = random.randint(1, 5)
    price = round(random.uniform(50, 5000), 2)
    
    return {
        "order_id": generate_id("ORD"),
        "product_name": product,
        "category": category,
        "price": price,
        "quantity": quantity,
        "order_date": random_date(datetime(2023, 1, 1), datetime(2024, 12, 31)).strftime("%Y-%m-%d"),
        "customer_id": generate_id("CUST", 6),
        "region": random.choice(scene_config["regions"]),
        "payment_method": random.choice(scene_config["payment_methods"])
    }


def generate_user_behavior_row(scene_config: Dict) -> Dict:
    """生成用户行为数据行"""
    event_type = random.choice(scene_config["event_types"])
    base_time = datetime(2024, 1, 1)
    
    return {
        "event_id": generate_id("EVT"),
        "user_id": generate_id("USER", 6),
        "event_type": event_type,
        "page": random.choice(scene_config["pages"]),
        "timestamp": (base_time + timedelta(minutes=random.randint(0, 525600))).strftime("%Y-%m-%d %H:%M:%S"),
        "device": random.choice(scene_config["devices"]),
        "browser": random.choice(scene_config["browsers"]),
        "session_duration": random.randint(10, 3600)
    }


def generate_financial_row(scene_config: Dict) -> Dict:
    """生成财务数据行"""
    trans_type = random.choice(scene_config["types"])
    amount = round(random.uniform(100, 50000), 2)
    
    return {
        "transaction_id": generate_id("TXN"),
        "date": random_date(datetime(2024, 1, 1), datetime(2024, 12, 31)).strftime("%Y-%m-%d"),
        "account": f"{random.randint(1000, 9999)}",
        "category": random.choice(scene_config["categories"]),
        "amount": amount if trans_type == "收入" else -amount,
        "type": trans_type,
        "department": random.choice(scene_config["departments"]),
        "description": f"{trans_type}记录"
    }


def generate_inventory_row(scene_config: Dict) -> Dict:
    """生成库存数据行"""
    quantity = random.randint(0, 1000)
    
    return {
        "sku": generate_id("SKU"),
        "product_name": random.choice(scene_config["products"]),
        "warehouse": random.choice(scene_config["warehouses"]),
        "quantity": quantity,
        "unit_cost": round(random.uniform(10, 500), 2),
        "last_updated": random_date(datetime(2024, 1, 1), datetime(2024, 12, 31)).strftime("%Y-%m-%d %H:%M:%S"),
        "supplier": random.choice(scene_config["suppliers"]),
        "reorder_level": random.randint(20, 100)
    }


def generate_marketing_row(scene_config: Dict) -> Dict:
    """生成营销数据行"""
    start = random_date(datetime(2024, 1, 1), datetime(2024, 10, 1))
    end = start + timedelta(days=random.randint(7, 30))
    budget = round(random.uniform(10000, 1000000), 2)
    impressions = random.randint(10000, 10000000)
    clicks = int(impressions * random.uniform(0.01, 0.05))
    conversions = int(clicks * random.uniform(0.02, 0.1))
    revenue = conversions * random.uniform(50, 500)
    
    return {
        "campaign_id": generate_id("CAMP"),
        "channel": random.choice(scene_config["channels"]),
        "start_date": start.strftime("%Y-%m-%d"),
        "end_date": end.strftime("%Y-%m-%d"),
        "budget": budget,
        "impressions": impressions,
        "clicks": clicks,
        "conversions": conversions,
        "revenue": round(revenue, 2)
    }


def generate_customer_row(scene_config: Dict) -> Dict:
    """生成客户数据行"""
    reg_date = random_date(datetime(2020, 1, 1), datetime(2024, 1, 1))
    last_purchase = reg_date + timedelta(days=random.randint(1, 1000))
    
    return {
        "customer_id": generate_id("CUST", 6),
        "age": random.randint(18, 65),
        "gender": random.choice(scene_config["genders"]),
        "city": random.choice(scene_config["cities"]),
        "registration_date": reg_date.strftime("%Y-%m-%d"),
        "membership_level": random.choice(scene_config["membership_levels"]),
        "total_spent": round(random.uniform(0, 50000), 2),
        "last_purchase": last_purchase.strftime("%Y-%m-%d")
    }


# 生成器映射
GENERATORS = {
    "ecommerce": generate_ecommerce_row,
    "user_behavior": generate_user_behavior_row,
    "financial": generate_financial_row,
    "inventory": generate_inventory_row,
    "marketing": generate_marketing_row,
    "customer": generate_customer_row
}


def inject_anomalies(data: List[Dict], anomaly_rate: float = 0.05) -> List[Dict]:
    """注入异常值"""
    if not data:
        return data
    
    columns = list(data[0].keys())
    num_anomalies = int(len(data) * anomaly_rate)
    
    for i in random.sample(range(len(data)), min(num_anomalies, len(data))):
        col = random.choice(columns)
        val = data[i][col]
        
        # 根据类型注入异常
        if isinstance(val, (int, float)) and col not in ["order_id", "customer_id"]:
            if random.random() < 0.5:
                data[i][col] = None  # 缺失值
            else:
                data[i][col] = val * random.randint(10, 100)  # 异常大值
        elif isinstance(val, str) and random.random() < 0.3:
            data[i][col] = ""  # 空字符串
    
    return data


def generate_data(scene: str, rows: int, add_anomalies: bool = False) -> List[Dict]:
    """生成数据"""
    if scene not in SCENARIOS:
        raise ValueError(f"未知场景: {scene}。可用: {list(SCENARIOS.keys())}")
    
    scene_config = SCENARIOS[scene]
    generator = GENERATORS[scene]
    
    data = [generator(scene_config) for _ in range(rows)]
    
    if add_anomalies:
        data = inject_anomalies(data)
    
    return data


def save_to_excel(data: List[Dict], output_path: Path) -> Path:
    """保存为 Excel"""
    if not HAS_PANDAS:
        raise ImportError("pandas 未安装，无法生成 Excel")
    
    df = pd.DataFrame(data)
    output_path = output_path.with_suffix('.xlsx')
    df.to_excel(output_path, index=False, engine='openpyxl')
    return output_path


def save_to_csv(data: List[Dict], output_path: Path) -> Path:
    """保存为 CSV"""
    output_path = output_path.with_suffix('.csv')
    
    if HAS_PANDAS:
        df = pd.DataFrame(data)
        df.to_csv(output_path, index=False, encoding='utf-8-sig')
    else:
        import csv
        with open(output_path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)
    
    return output_path


def main():
    parser = argparse.ArgumentParser(description="生成 BI 测试数据")
    parser.add_argument("--scene", required=True, help="数据场景")
    parser.add_argument("--rows", type=int, default=1000, help="数据行数")
    parser.add_argument("--output", required=True, help="输出文件路径")
    parser.add_argument("--format", choices=["xlsx", "csv"], default="xlsx", help="输出格式")
    parser.add_argument("--anomalies", action="store_true", help="添加异常值")
    
    args = parser.parse_args()
    
    output_path = Path(args.output)
    
    print(f"🎯 场景: {args.scene}")
    print(f"📊 行数: {args.rows}")
    print(f"📁 输出: {output_path}")
    print(f"🔧 格式: {args.format}")
    print("-" * 50)
    
    try:
        # 生成数据
        data = generate_data(args.scene, args.rows, args.anomalies)
        
        # 保存
        if args.format == "xlsx":
            final_path = save_to_excel(data, output_path)
        else:
            final_path = save_to_csv(data, output_path)
        
        print(f"\n✅ 数据生成成功")
        print(f"文件: {final_path}")
        print(f"行数: {len(data)}")
        print(f"列数: {len(data[0]) if data else 0}")
        
        # 输出 JSON 结果
        result = {
            "success": True,
            "file_path": str(final_path),
            "rows": len(data),
            "columns": len(data[0]) if data else 0,
            "scene": args.scene,
            "source": "synthetic"
        }
        print(json.dumps(result, ensure_ascii=False))
        return 0
        
    except Exception as e:
        print(f"\n❌ 生成失败: {e}")
        result = {
            "success": False,
            "error": str(e),
            "scene": args.scene
        }
        print(json.dumps(result, ensure_ascii=False))
        return 1


if __name__ == "__main__":
    exit(main())
