# -*- coding: utf-8 -*-
"""
国内平台爬虫（知乎、掘金）
"""
import json
import urllib.request
import re
from datetime import datetime
from typing import List, Dict

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import AI_KEYWORDS


class DomesticCrawler:
    """国内平台爬虫"""

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json, text/plain, */*',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        }

    def fetch_json(self, url: str, headers: dict = None) -> Dict:
        """获取JSON数据"""
        try:
            req_headers = headers or self.headers
            req = urllib.request.Request(url, headers=req_headers)
            with urllib.request.urlopen(req, timeout=30) as response:
                return json.loads(response.read().decode('utf-8'))
        except Exception as e:
            print(f"获取数据失败: {e}")
            return {}

    def crawl_juejin(self, limit: int = 50) -> List[Dict]:
        """爬取掘金AI相关文章"""
        print("正在爬取掘金...")

        results = []
        # 掘金AI标签文章API
        url = f"https://api.juejin.cn/recommend_api/v1/article/recommend_cate_feed"

        try:
            data = {
                "id_type": 2,
                "sort_type": 200,
                "cate_id": "6809637773935378440",  # AI分类ID
                "cursor": "0",
                "limit": limit
            }

            req = urllib.request.Request(
                url,
                data=json.dumps(data).encode('utf-8'),
                headers={
                    **self.headers,
                    'Content-Type': 'application/json'
                }
            )

            with urllib.request.urlopen(req, timeout=30) as response:
                resp = json.loads(response.read().decode('utf-8'))

                if resp.get('data'):
                    for item in resp['data']:
                        article = {
                            'title': item.get('article_info', {}).get('title', ''),
                            'url': f"https://juejin.cn/post/{item.get('article_id')}",
                            'views': item.get('article_info', {}).get('view_count', 0),
                            'likes': item.get('article_info', {}).get('like_count', 0),
                            'comments': item.get('article_info', {}).get('comment_count', 0),
                            'author': item.get('author_user_info', {}).get('user_name', ''),
                            'source': 'juejin',
                            'crawl_time': datetime.now().isoformat()
                        }
                        if article['title']:
                            results.append(article)

        except Exception as e:
            print(f"爬取掘金失败: {e}")

        print(f"掘金: 获取到 {len(results)} 篇文章")
        return results

    def crawl_zhihu(self, limit: int = 50) -> List[Dict]:
        """爬取知乎AI话题"""
        print("正在爬取知乎...")

        results = []
        # 知乎AI话题热榜
        url = f"https://www.zhihu.com/api/v3/topics/19551275/feeds/essence?limit={limit}&offset=0"

        try:
            headers = {
                **self.headers,
                'x-api-version': '3.0.40',
                'x-zse-83': '3_2.0',
            }

            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=30) as response:
                resp = json.loads(response.read().decode('utf-8'))

                if resp.get('data'):
                    for item in resp['data']:
                        target = item.get('target', {})
                        article = {
                            'title': target.get('title', ''),
                            'url': f"https://zhuanlan.zhihu.com/p/{target.get('id')}",
                            'likes': target.get('voteup_count', 0),
                            'comments': target.get('comment_count', 0),
                            'author': target.get('author', {}).get('name', ''),
                            'source': 'zhihu',
                            'crawl_time': datetime.now().isoformat()
                        }
                        if article['title']:
                            results.append(article)

        except Exception as e:
            print(f"爬取知乎失败: {e} (可能需要登录)")

        print(f"知乎: 获取到 {len(results)} 条内容")
        return results

    def crawl(self, sources: List[str] = None) -> List[Dict]:
        """爬取所有国内平台"""
        if sources is None:
            sources = ['juejin', 'zhihu']

        all_results = []

        if 'juejin' in sources:
            juejin_results = self.crawl_juejin()
            all_results.extend(juejin_results)

        if 'zhihu' in sources:
            zhihu_results = self.crawl_zhihu()
            all_results.extend(zhihu_results)

        return all_results

    def filter_ai_related(self, items: List[Dict]) -> List[Dict]:
        """过滤AI相关内容"""
        ai_items = []
        for item in items:
            title = item.get('title', '').lower()

            for keyword in AI_KEYWORDS:
                if keyword.lower() in title:
                    item['matched_keyword'] = keyword
                    ai_items.append(item)
                    break

        return ai_items


def crawl_domestic() -> List[Dict]:
    """爬取国内平台入口函数"""
    crawler = DomesticCrawler()
    items = crawler.crawl()
    ai_items = crawler.filter_ai_related(items)
    return ai_items


if __name__ == '__main__':
    # 测试
    items = crawl_domestic()
    print(f"\n找到 {len(items)} 条AI相关内容:")
    for i, item in enumerate(items[:10], 1):
        print(f"{i}. [{item['source']}] {item['title'][:40]}...")
