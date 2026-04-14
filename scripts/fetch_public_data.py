#!/usr/bin/env python3
"""
从公开数据源获取 BI 测试数据
优先级: Kaggle → UCI ML Repository → Google Dataset Search
"""

import argparse
import json
import os
import sys
import urllib.request
import urllib.error
from pathlib import Path
from typing import Optional, Dict, List, Tuple

# 场景到搜索关键词的映射
SCENE_KEYWORDS = {
    "ecommerce": ["e-commerce", "online retail", "sales transactions", "ecommerce"],
    "user_behavior": ["user behavior", "clickstream", "web events", "user actions"],
    "financial": ["financial", "accounting", "budget", "expenses"],
    "inventory": ["inventory", "warehouse", "supply chain", "stock"],
    "marketing": ["marketing", "campaign", "advertising", "customer acquisition"],
    "customer": ["customer", "demographic", "CRM", "churn"],
}

# UCI 数据集仓库的热门数据集
UCI_DATASETS = {
    "ecommerce": [
        {"name": "Online Retail", "url": "https://archive.ics.uci.edu/ml/machine-learning-databases/00352/Online%20Retail.xlsx"},
    ],
    "customer": [
        {"name": "Wholesale Customers", "url": "https://archive.ics.uci.edu/ml/machine-learning-databases/00292/Wholesale%20customers%20data.csv"},
    ],
    "financial": [
        {"name": "Default of Credit Card", "url": "https://archive.ics.uci.edu/ml/machine-learning-databases/00350/default%20of%20credit%20card%20clients.xls"},
    ],
}


def check_kaggle_auth() -> bool:
    """检查是否配置了 Kaggle API"""
    kaggle_json = Path.home() / ".kaggle" / "kaggle.json"
    return kaggle_json.exists()


def search_kaggle(query: str, max_results: int = 5) -> List[Dict]:
    """搜索 Kaggle 数据集"""
    if not check_kaggle_auth():
        print("⚠️  Kaggle API 未配置，跳过")
        return []
    
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
        api = KaggleApi()
        api.authenticate()
        
        datasets = api.dataset_list(search=query, sort_by="votes")
        results = []
        for ds in list(datasets)[:max_results]:
            # 安全获取属性，有些版本可能缺少某些字段
            result = {
                "ref": getattr(ds, 'ref', str(ds)),
                "title": getattr(ds, 'title', str(ds)),
                "source": "kaggle"
            }
            # 可选字段
            if hasattr(ds, 'size'):
                result["size"] = ds.size
            if hasattr(ds, 'votes'):
                result["votes"] = ds.votes
            if hasattr(ds, 'downloadCount'):
                result["downloads"] = ds.downloadCount
            results.append(result)
        return results
    except Exception as e:
        print(f"⚠️  Kaggle 搜索失败: {e}")
        return []


def download_kaggle_dataset(dataset_ref: str, output_dir: Path) -> Optional[Path]:
    """下载 Kaggle 数据集"""
    if not check_kaggle_auth():
        return None
    
    try:
        from kaggle.api.kaggle_api_extended import KaggleApi
        api = KaggleApi()
        api.authenticate()
        
        output_dir.mkdir(parents=True, exist_ok=True)
        api.dataset_download_files(dataset_ref, path=str(output_dir), unzip=True)
        
        # 找到下载的文件
        files = list(output_dir.iterdir())
        for f in files:
            if f.suffix in ['.csv', '.xlsx', '.xls']:
                return f
        return None
    except Exception as e:
        print(f"⚠️  Kaggle 下载失败: {e}")
        return None


def download_uci_dataset(url: str, output_dir: Path) -> Optional[Path]:
    """下载 UCI 数据集"""
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        filename = url.split('/')[-1]
        output_path = output_dir / filename
        
        print(f"📥 正在下载: {url}")
        urllib.request.urlretrieve(url, output_path)
        
        if output_path.exists():
            return output_path
        return None
    except Exception as e:
        print(f"⚠️  UCI 下载失败: {e}")
        return None


def get_uci_dataset(scene: str) -> Optional[Path]:
    """获取 UCI 数据集"""
    if scene not in UCI_DATASETS:
        return None
    
    datasets = UCI_DATASETS[scene]
    output_dir = Path.home() / ".workbuddy" / "skills" / "bi-test-data" / "downloads"
    
    for ds in datasets:
        print(f"🔍 尝试 UCI 数据集: {ds['name']}")
        result = download_uci_dataset(ds['url'], output_dir)
        if result:
            print(f"✅ 下载成功: {result}")
            return result
    
    return None


def search_and_fetch(scene: str, output_path: Path) -> Tuple[bool, str, Optional[Path]]:
    """
    搜索并获取数据
    返回: (成功, 来源描述, 文件路径)
    """
    keywords = SCENE_KEYWORDS.get(scene, [scene])
    temp_dir = Path.home() / ".workbuddy" / "skills" / "bi-test-data" / "downloads"
    
    # 1. 尝试 Kaggle
    print(f"🔍 正在 Kaggle 搜索: {keywords[0]}")
    kaggle_results = search_kaggle(keywords[0])
    
    if kaggle_results:
        best = kaggle_results[0]
        votes_info = best.get('votes', best.get('downloads', 'N/A'))
        print(f"📊 找到 Kaggle 数据集: {best['title']} (votes/downloads: {votes_info})")
        
        downloaded = download_kaggle_dataset(best['ref'], temp_dir)
        if downloaded:
            # 复制到目标位置
            final_path = output_path.with_suffix(downloaded.suffix)
            import shutil
            shutil.copy2(downloaded, final_path)
            return True, f"Kaggle - {best['title']}", final_path
    
    # 2. 尝试 UCI
    print(f"🔍 尝试 UCI ML Repository...")
    uci_result = get_uci_dataset(scene)
    
    if uci_result:
        final_path = output_path.with_suffix(uci_result.suffix)
        import shutil
        shutil.copy2(uci_result, final_path)
        return True, f"UCI - {uci_result.name}", final_path
    
    return False, "未找到公开数据", None


def main():
    parser = argparse.ArgumentParser(description="获取 BI 测试数据")
    parser.add_argument("--scene", required=True, help="数据场景: ecommerce, user_behavior, financial, inventory, marketing, customer")
    parser.add_argument("--output", required=True, help="输出文件路径")
    parser.add_argument("--min-rows", type=int, default=500, help="最小行数要求")
    
    args = parser.parse_args()
    
    output_path = Path(args.output)
    
    print(f"🎯 场景: {args.scene}")
    print(f"📁 输出: {output_path}")
    print("-" * 50)
    
    success, source, file_path = search_and_fetch(args.scene, output_path)
    
    if success:
        print(f"\n✅ 数据获取成功")
        print(f"来源: {source}")
        print(f"文件: {file_path}")
        
        # 输出 JSON 结果供调用者解析
        result = {
            "success": True,
            "source": source,
            "file_path": str(file_path),
            "scene": args.scene
        }
    else:
        print(f"\n❌ 未找到合适的公开数据")
        result = {
            "success": False,
            "source": None,
            "file_path": None,
            "scene": args.scene
        }
    
    print(json.dumps(result, ensure_ascii=False))
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())
