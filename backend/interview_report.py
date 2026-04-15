# -*- coding: utf-8 -*-
"""
面试数据生成和发送
"""
import os
import sys
import json
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from crawlers.interview import crawl_interview

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
INTERVIEW_DIR = os.path.join(DATA_DIR, 'interview')

print_lock = threading.Lock()

def safe_print(msg):
    with print_lock:
        print(msg)


def generate_interview_report():
    """生成面试数据报告"""
    safe_print(f"\n{'='*50}")
    safe_print(f"开始爬取AI面试题 - {datetime.now().strftime('%H:%M:%S')}")
    safe_print('='*50)

    # 爬取数据
    all_items = crawl_interview()

    # 按类型分类
    by_type = {
        'interview': [],  # 面试题
        'experience': [],  # 面经
        'article': [],    # 相关文章
        'repo': []        # GitHub仓库
    }

    for item in all_items:
        item_type = item.get('type', 'article')
        if item_type in by_type:
            by_type[item_type].append(item)

    # 按热度排序
    for key in by_type:
        by_type[key].sort(key=lambda x: x.get('likes', 0) + x.get('views', 0) / 100, reverse=True)

    # 生成报告
    report = {
        'date': datetime.now().strftime('%Y-%m-%d'),
        'generated_at': datetime.now().isoformat(),
        'stats': {
            'total_items': len(all_items),
            'by_type': {k: len(v) for k, v in by_type.items()}
        },
        'interview_questions': by_type['interview'][:20],
        'interview_experience': by_type['experience'][:15],
        'articles': by_type['article'][:15],
        'repos': by_type['repo'][:10],
        'all_items': all_items[:50]
    }

    # 保存
    os.makedirs(INTERVIEW_DIR, exist_ok=True)
    file_path = os.path.join(INTERVIEW_DIR, f"{report['date']}.json")

    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    safe_print(f"\n✅ 面试数据已保存: {file_path}")
    safe_print(f"   总条目: {len(all_items)}")
    safe_print(f"   面试题: {len(by_type['interview'])} | 面经: {len(by_type['experience'])}")

    return report


def send_interview_to_wecom():
    """发送面试摘要到企微"""
    from wecom_bot import send_markdown

    # 读取数据
    file_path = os.path.join(INTERVIEW_DIR, f"{datetime.now().strftime('%Y-%m-%d')}.json")

    if not os.path.exists(file_path):
        print("面试数据文件不存在")
        return False

    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    date = data.get('date', '')
    stats = data.get('stats', {})

    # 构建Markdown
    lines = [
        f"## 💼 AI面试日报 {date}",
        "",
        f"**收录**: {stats.get('total_items', 0)}条",
        "",
        "---",
        "",
        "### 📝 面试题精选",
        ""
    ]

    # 面试题
    for i, item in enumerate(data.get('interview_questions', [])[:5], 1):
        title = item['title'][:40]
        source = item.get('source', '')
        lines.append(f"**{i}. {title}**")
        lines.append(f"> {source} | 👍 {item.get('likes', 0)}")
        lines.append("")

    # 面经
    lines.append("---")
    lines.append("")
    lines.append("### 📖 面经分享")
    lines.append("")

    for i, item in enumerate(data.get('interview_experience', [])[:3], 1):
        title = item['title'][:40]
        lines.append(f"**{i}. {title}**")
        lines.append(f"> {item.get('source', '')} | 👍 {item.get('likes', 0)}")
        lines.append("")

    lines.append("---")
    lines.append("💡 来源: 掘金, 知乎, GitHub")

    content = '\n'.join(lines)
    return send_markdown(content)


if __name__ == '__main__':
    generate_interview_report()
