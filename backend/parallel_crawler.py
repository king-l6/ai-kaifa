# -*- coding: utf-8 -*-
"""
并行爬虫管理器 - 多线程爬取 + 进度显示
"""
import os
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import List, Dict
import threading

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import SOURCES
from scorer import score_all_items, get_elite_items

# 预先导入所有爬虫模块
from crawlers.github import crawl_github
from crawlers.hackernews import crawl_hackernews
from crawlers.arxiv import crawl_arxiv
from crawlers.domestic import crawl_domestic

# 打印锁，避免输出混乱
print_lock = threading.Lock()


def safe_print(msg):
    """线程安全的打印"""
    with print_lock:
        print(msg)


def crawl_github_task():
    """GitHub爬取任务"""
    safe_print("  [GitHub] 开始爬取...")
    try:
        items = crawl_github()
        safe_print(f"  [GitHub] ✓ 完成，获取 {len(items)} 条")
        return 'github', items
    except Exception as e:
        safe_print(f"  [GitHub] ✗ 失败: {e}")
        return 'github', []


def crawl_hackernews_task():
    """Hacker News爬取任务"""
    safe_print("  [HN] 开始爬取...")
    try:
        items = crawl_hackernews(30)  # 减少到30条
        safe_print(f"  [HN] ✓ 完成，获取 {len(items)} 条")
        return 'hackernews', items
    except Exception as e:
        safe_print(f"  [HN] ✗ 失败: {e}")
        return 'hackernews', []


def crawl_arxiv_task():
    """arXiv爬取任务"""
    safe_print("  [arXiv] 开始爬取...")
    try:
        items = crawl_arxiv(20)  # 减少到20条
        safe_print(f"  [arXiv] ✓ 完成，获取 {len(items)} 条")
        return 'arxiv', items
    except Exception as e:
        safe_print(f"  [arXiv] ✗ 失败: {e}")
        return 'arxiv', []


def crawl_domestic_task():
    """国内平台爬取任务"""
    safe_print("  [国内] 开始爬取...")
    try:
        items = crawl_domestic()
        safe_print(f"  [国内] ✓ 完成，获取 {len(items)} 条")
        return 'domestic', items
    except Exception as e:
        safe_print(f"  [国内] ✗ 失败: {e}")
        return 'domestic', []


def fetch_all_parallel() -> List[Dict]:
    """并行爬取所有数据源"""
    safe_print(f"\n{'='*50}")
    safe_print(f"开始并行爬取 - {datetime.now().strftime('%H:%M:%S')}")
    safe_print('='*50)

    # 定义任务
    tasks = []
    if SOURCES['github']['enabled']:
        tasks.append(('GitHub', crawl_github_task))
    if SOURCES['hackernews']['enabled']:
        tasks.append(('Hacker News', crawl_hackernews_task))
    if SOURCES['arxiv']['enabled']:
        tasks.append(('arXiv', crawl_arxiv_task))
    if SOURCES['domestic']['enabled']:
        tasks.append(('国内平台', crawl_domestic_task))

    total = len(tasks)
    all_items = []

    # 使用线程池并行执行
    with ThreadPoolExecutor(max_workers=4) as executor:
        futures = {executor.submit(task): name for name, task in tasks}

        for future in as_completed(futures):
            name = futures[future]
            try:
                # 每个来源最多等待60秒
                source, items = future.result(timeout=60)
                all_items.extend(items)
            except Exception as e:
                safe_print(f"  [{name}] ✗ 超时或失败: {e}")

    safe_print(f"\n{'='*50}")
    safe_print(f"爬取完成 - 共 {len(all_items)} 条")
    safe_print('='*50)

    return all_items


def generate_report_fast() -> Dict:
    """快速生成报告（并行版）"""
    import json

    # 并行爬取
    all_items = fetch_all_parallel()

    # 评分
    safe_print("\n正在评分...")
    scored_items = score_all_items(all_items)
    elite_items = get_elite_items(all_items)

    # 按来源分组
    by_source = {}
    for item in scored_items:
        source = item.get('source', 'unknown')
        if source not in by_source:
            by_source[source] = []
        by_source[source].append(item)

    # 生成报告
    report = {
        'date': datetime.now().strftime('%Y-%m-%d'),
        'generated_at': datetime.now().isoformat(),
        'stats': {
            'total_items': len(all_items),
            'elite_items': len(elite_items),
            'by_source': {k: len(v) for k, v in by_source.items()}
        },
        'elite': elite_items[:50],
        'all_items': scored_items[:100],
        'by_source': {k: v[:20] for k, v in by_source.items()}
    }

    # 保存
    DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'daily')
    os.makedirs(DATA_DIR, exist_ok=True)

    file_path = os.path.join(DATA_DIR, f"{report['date']}.json")
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    safe_print(f"\n✅ 报告已保存: {file_path}")
    safe_print(f"   总条目: {len(all_items)}")
    safe_print(f"   精华条目: {len(elite_items)}")

    return report


if __name__ == '__main__':
    generate_report_fast()
