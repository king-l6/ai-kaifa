#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成手机HTML并发送日报到企微
"""
import os
import sys
import json
from datetime import datetime

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_DIR, 'backend'))

DATA_FILE = os.path.join(PROJECT_DIR, 'data', 'daily', f'{datetime.now().strftime("%Y-%m-%d")}.json')
MOBILE_TEMPLATE = os.path.join(PROJECT_DIR, 'frontend', 'mobile.html')
MOBILE_OUTPUT = os.path.join(PROJECT_DIR, 'data', 'daily', f'{datetime.now().strftime("%Y-%m-%d")}.html')


def generate_mobile_html():
    """生成手机HTML文件"""
    # 读取数据
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # 读取模板
    with open(MOBILE_TEMPLATE, 'r', encoding='utf-8') as f:
        template = f.read()

    # 嵌入数据
    html = template.replace('__DATA_PLACEHOLDER__', json.dumps(data, ensure_ascii=False))

    # 保存输出
    os.makedirs(os.path.dirname(MOBILE_OUTPUT), exist_ok=True)
    with open(MOBILE_OUTPUT, 'w', encoding='utf-8') as f:
        f.write(html)

    print(f"✅ 手机HTML已生成: {MOBILE_OUTPUT}")
    return MOBILE_OUTPUT


def send_to_wecom():
    """发送日报摘要到企微"""
    from wecom_bot import send_markdown

    # 读取数据
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        data = json.load(f)

    date = data.get('date', '')
    stats = data.get('stats', {})
    elite_items = data.get('elite', [])[:8]  # 只取前8条

    # 构建Markdown内容
    lines = [
        f"## 🚀 AI前沿日报 {date}",
        "",
        f"**收录**: {stats.get('total_items', 0)}条 | **精华**: {stats.get('elite_items', 0)}条",
        "",
        "---",
        ""
    ]

    source_icons = {
        'github': '🐙',
        'hackernews': '📰',
        'arxiv': '📄',
        'juejin': '💎',
        'zhihu': '💬'
    }

    for i, item in enumerate(elite_items, 1):
        title = (item.get('title') or item.get('name', '未知'))[:45]
        source = item.get('source', '')
        score = item.get('final_score', 0)
        icon = source_icons.get(source, '📌')

        lines.append(f"**{i}. {title}**")
        lines.append(f"> {icon} {source.upper()} | 评分{score}")
        lines.append("")

    lines.append("---")
    lines.append("💡 来源: GitHub, HN, arXiv, 掘金")

    content = '\n'.join(lines)

    # 发送
    success = send_markdown(content)
    if success:
        print("✅ 已发送到企微机器人")
    else:
        print("❌ 发送失败")

    return success


if __name__ == '__main__':
    print(f"\n{'='*50}")
    print("生成手机HTML并发送企微日报")
    print('='*50 + '\n')

    # 生成HTML
    html_path = generate_mobile_html()

    # 发送到企微
    send_to_wecom()

    print(f"\n{'='*50}")
    print("完成!")
    print('='*50)
