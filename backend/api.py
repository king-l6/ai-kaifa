# -*- coding: utf-8 -*-
"""
AI前沿日报 - Flask API服务
"""
import os
import json
from datetime import datetime, timedelta
from typing import Dict, List
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS

# 添加项目根目录到路径
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import API_CONFIG, SOURCES
from crawlers import crawl_github, crawl_hackernews, crawl_arxiv, crawl_domestic
from scorer import score_all_items, get_elite_items

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)

# 数据存储路径
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
DAILY_DIR = os.path.join(DATA_DIR, 'daily')


def get_today_file() -> str:
    """获取今日数据文件路径"""
    today = datetime.now().strftime('%Y-%m-%d')
    return os.path.join(DAILY_DIR, f'{today}.json')


def load_today_data() -> Dict:
    """加载今日数据"""
    file_path = get_today_file()
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return None


def save_today_data(data: Dict):
    """保存今日数据"""
    os.makedirs(DAILY_DIR, exist_ok=True)
    file_path = get_today_file()
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def fetch_all_sources() -> List[Dict]:
    """从所有数据源抓取内容"""
    all_items = []

    # GitHub Trending
    if SOURCES['github']['enabled']:
        try:
            print("正在抓取 GitHub Trending...")
            items = crawl_github()
            all_items.extend(items)
            print(f"GitHub: {len(items)} 条")
        except Exception as e:
            print(f"GitHub 抓取失败: {e}")

    # Hacker News
    if SOURCES['hackernews']['enabled']:
        try:
            print("正在抓取 Hacker News...")
            items = crawl_hackernews(SOURCES['hackernews']['top_stories_limit'])
            all_items.extend(items)
            print(f"Hacker News: {len(items)} 条")
        except Exception as e:
            print(f"Hacker News 抓取失败: {e}")

    # arXiv
    if SOURCES['arxiv']['enabled']:
        try:
            print("正在抓取 arXiv...")
            items = crawl_arxiv(SOURCES['arxiv']['max_results'])
            all_items.extend(items)
            print(f"arXiv: {len(items)} 条")
        except Exception as e:
            print(f"arXiv 抓取失败: {e}")

    # 国内平台
    if SOURCES['domestic']['enabled']:
        try:
            print("正在抓取国内平台...")
            items = crawl_domestic()
            all_items.extend(items)
            print(f"国内平台: {len(items)} 条")
        except Exception as e:
            print(f"国内平台 抓取失败: {e}")

    return all_items


def generate_daily_report() -> Dict:
    """生成每日报告"""
    print(f"\n{'='*50}")
    print(f"开始生成 {datetime.now().strftime('%Y-%m-%d')} 日报...")
    print('='*50)

    # 抓取所有数据源
    all_items = fetch_all_sources()

    # 评分
    print("\n正在评分...")
    scored_items = score_all_items(all_items)

    # 获取精华内容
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
        'elite': elite_items[:50],  # Top 50 精华
        'all_items': scored_items[:100],  # Top 100 全部
        'by_source': {k: v[:20] for k, v in by_source.items()}  # 每个来源 Top 20
    }

    # 保存
    save_today_data(report)

    print(f"\n报告生成完成!")
    print(f"总条目: {len(all_items)}")
    print(f"精华条目: {len(elite_items)}")

    return report


# ============ API 路由 ============

@app.route('/')
def index():
    """主页"""
    return send_from_directory('../frontend', 'index.html')


@app.route('/api/daily')
def api_daily():
    """获取今日日报"""
    data = load_today_data()

    if not data:
        # 如果没有今日数据，自动生成
        data = generate_daily_report()

    return jsonify({
        'success': True,
        'data': data
    })


@app.route('/api/refresh')
def api_refresh():
    """手动刷新数据"""
    try:
        data = generate_daily_report()
        return jsonify({
            'success': True,
            'message': '刷新成功',
            'data': data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@app.route('/api/history')
def api_history():
    """获取历史日报列表"""
    files = []
    if os.path.exists(DAILY_DIR):
        for filename in sorted(os.listdir(DAILY_DIR), reverse=True):
            if filename.endswith('.json'):
                file_path = os.path.join(DAILY_DIR, filename)
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                files.append({
                    'date': data.get('date'),
                    'stats': data.get('stats')
                })

    return jsonify({
        'success': True,
        'data': files
    })


@app.route('/api/history/<date>')
def api_history_date(date):
    """获取指定日期的日报"""
    file_path = os.path.join(DAILY_DIR, f'{date}.json')

    if not os.path.exists(file_path):
        return jsonify({
            'success': False,
            'message': '该日期没有数据'
        }), 404

    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    return jsonify({
        'success': True,
        'data': data
    })


@app.route('/api/stats')
def api_stats():
    """获取统计信息"""
    data = load_today_data()

    if not data:
        return jsonify({
            'success': True,
            'data': {
                'total_items': 0,
                'elite_items': 0,
                'by_source': {}
            }
        })

    return jsonify({
        'success': True,
        'data': data.get('stats', {})
    })


# ============ 启动服务 ============

def run_server():
    """启动Flask服务器"""
    print(f"\n{'='*50}")
    print("AI前沿日报系统启动")
    print(f"访问地址: http://localhost:{API_CONFIG['port']}")
    print('='*50 + '\n')

    app.run(
        host=API_CONFIG['host'],
        port=API_CONFIG['port'],
        debug=API_CONFIG['debug']
    )


if __name__ == '__main__':
    run_server()
