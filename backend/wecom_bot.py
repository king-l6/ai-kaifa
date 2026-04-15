# -*- coding: utf-8 -*-
"""
企业微信机器人发送
"""
import json
import urllib.request
import urllib.error


WEBHOOK_URL = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=61b004af-549d-48bb-bf9d-af9ca210f832"


def send_markdown(content: str) -> bool:
    """发送Markdown消息"""
    data = {
        "msgtype": "markdown",
        "markdown": {
            "content": content
        }
    }

    try:
        req = urllib.request.Request(
            WEBHOOK_URL,
            data=json.dumps(data).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result.get('errcode') == 0
    except Exception as e:
        print(f"发送失败: {e}")
        return False


def send_text(content: str, mentioned_list: list = None) -> bool:
    """发送文本消息"""
    data = {
        "msgtype": "text",
        "text": {
            "content": content
        }
    }
    if mentioned_list:
        data["text"]["mentioned_list"] = mentioned_list

    try:
        req = urllib.request.Request(
            WEBHOOK_URL,
            data=json.dumps(data).encode('utf-8'),
            headers={'Content-Type': 'application/json'}
        )
        with urllib.request.urlopen(req, timeout=10) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result.get('errcode') == 0
    except Exception as e:
        print(f"发送失败: {e}")
        return False


def send_daily_report(report: dict) -> bool:
    """发送日报摘要"""
    date = report.get('date', '')
    stats = report.get('stats', {})
    elite_items = report.get('elite', [])[:10]  # 只取前10条

    # 构建Markdown内容
    lines = [
        f"## 🚀 AI前沿日报 {date}",
        "",
        f"**今日收录**: {stats.get('total_items', 0)} 条 | **精华**: {stats.get('elite_items', 0)} 条",
        "",
        "---",
        ""
    ]

    # 添加精华内容
    for i, item in enumerate(elite_items, 1):
        title = item.get('title') or item.get('name', '未知')
        source = item.get('source', '')
        score = item.get('final_score', 0)
        url = item.get('url', '')

        # 来源图标
        source_icon = {
            'github': '🐙',
            'hackernews': '📰',
            'arxiv': '📄',
            'juejin': '💎',
            'zhihu': '💬'
        }.get(source, '📌')

        # 截断标题
        if len(title) > 50:
            title = title[:50] + '...'

        lines.append(f"**{i}. {title}**")
        lines.append(f"> {source_icon} {source.upper()} | 评分: {score}")
        if url:
            lines.append(f"> [查看原文]({url})")
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("💡 数据来源: GitHub Trending, Hacker News, arXiv, 掘金, 知乎")

    content = '\n'.join(lines)
    return send_markdown(content)


if __name__ == '__main__':
    # 测试发送
    test_report = {
        'date': '2026-04-14',
        'stats': {'total_items': 100, 'elite_items': 20},
        'elite': [
            {'title': 'Test Item', 'source': 'github', 'final_score': 85, 'url': 'https://github.com'}
        ]
    }
    send_daily_report(test_report)
