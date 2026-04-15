# -*- coding: utf-8 -*-
"""
AI面试题爬虫 - 多平台面试题获取
"""
import re
import json
import urllib.request
from datetime import datetime
from typing import List, Dict

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# AI开发相关关键词
AI_INTERVIEW_KEYWORDS = [
    '机器学习', '深度学习', '神经网络', 'NLP', '自然语言处理',
    '计算机视觉', 'CV', 'LLM', '大模型', 'GPT', 'Transformer',
    'PyTorch', 'TensorFlow', '推荐系统', '知识图谱', 'RAG',
    '向量数据库', 'Embedding', 'Fine-tuning', 'Prompt',
    'Agent', '多模态', 'Diffusion', '强化学习',
    'machine learning', 'deep learning', 'neural network',
    'attention', 'bert', 'gpt', 'llm', 'rag', 'agent'
]


class InterviewCrawler:
    """面试题爬虫"""

    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'application/json, text/plain, */*',
        }

    def fetch_json(self, url: str, data: dict = None) -> Dict:
        """获取JSON数据"""
        try:
            if data:
                req = urllib.request.Request(
                    url,
                    data=json.dumps(data).encode('utf-8'),
                    headers={**self.headers, 'Content-Type': 'application/json'}
                )
            else:
                req = urllib.request.Request(url, headers=self.headers)

            with urllib.request.urlopen(req, timeout=15) as response:
                return json.loads(response.read().decode('utf-8'))
        except Exception as e:
            print(f"请求失败: {e}")
            return {}

    def crawl_juejin_interview(self, limit: int = 20) -> List[Dict]:
        """爬取掘金面试题"""
        print("正在爬取掘金面试题...")

        results = []
        # 掘金面试题API
        url = "https://api.juejin.cn/recommend_api/v1/article/recommend_cate_feed"

        try:
            data = {
                "id_type": 2,
                "sort_type": 200,
                "cate_id": "6809637773935378440",  # AI分类
                "cursor": "0",
                "limit": limit
            }

            resp = self.fetch_json(url, data)

            if resp.get('data'):
                for item in resp['data']:
                    article_info = item.get('article_info', {})
                    title = article_info.get('title', '')

                    # 检查是否是面试相关
                    interview_keywords = ['面试', '面经', '真题', 'offer', 'interview', '问答']
                    is_interview = any(kw in title.lower() for kw in interview_keywords)

                    # 检查是否是AI相关
                    is_ai = any(kw in title.lower() for kw in AI_INTERVIEW_KEYWORDS)

                    if is_interview or is_ai:
                        results.append({
                            'title': title,
                            'url': f"https://juejin.cn/post/{item.get('article_id')}",
                            'views': article_info.get('view_count', 0),
                            'likes': article_info.get('like_count', 0),
                            'comments': article_info.get('comment_count', 0),
                            'author': item.get('author_user_info', {}).get('user_name', ''),
                            'source': 'juejin',
                            'type': 'interview' if is_interview else 'article',
                            'crawl_time': datetime.now().isoformat()
                        })

        except Exception as e:
            print(f"掘金爬取失败: {e}")

        print(f"掘金面试: 获取到 {len(results)} 条")
        return results

    def crawl_zhihu_interview(self, limit: int = 15) -> List[Dict]:
        """爬取知乎面试经验"""
        print("正在爬取知乎面试经验...")

        results = []

        # 知乎AI面试话题
        url = f"https://www.zhihu.com/api/v3/topics/19551275/feeds/essence?limit={limit}&offset=0"

        try:
            headers = {**self.headers, 'x-api-version': '3.0.40'}
            req = urllib.request.Request(url, headers=headers)

            with urllib.request.urlopen(req, timeout=15) as response:
                resp = json.loads(response.read().decode('utf-8'))

                if resp.get('data'):
                    for item in resp['data']:
                        target = item.get('target', {})
                        title = target.get('title', '')

                        interview_keywords = ['面试', '面经', '真题', 'offer', '薪资', '跳槽']
                        is_interview = any(kw in title for kw in interview_keywords)

                        if is_interview:
                            results.append({
                                'title': title,
                                'url': f"https://zhuanlan.zhihu.com/p/{target.get('id')}",
                                'likes': target.get('voteup_count', 0),
                                'comments': target.get('comment_count', 0),
                                'author': target.get('author', {}).get('name', ''),
                                'source': 'zhihu',
                                'type': 'experience',
                                'crawl_time': datetime.now().isoformat()
                            })

        except Exception as e:
            print(f"知乎爬取失败: {e}")

        print(f"知乎面试: 获取到 {len(results)} 条")
        return results

    def crawl_github_interview(self) -> List[Dict]:
        """爬取GitHub面试题仓库"""
        print("正在爬取GitHub面试题...")

        results = []

        # GitHub面试题搜索
        search_keywords = [
            'AI-interview-questions',
            'machine-learning-interview',
            'deep-learning-interview',
            'LLM-interview',
            '算法工程师面试'
        ]

        for keyword in search_keywords:
            try:
                url = f"https://api.github.com/search/repositories?q={keyword}&sort=stars&order=desc"
                req = urllib.request.Request(url, headers=self.headers)

                with urllib.request.urlopen(req, timeout=15) as response:
                    resp = json.loads(response.read().decode('utf-8'))

                    if resp.get('items'):
                        for item in resp['items'][:3]:
                            results.append({
                                'title': f"[面试题库] {item['full_name']}",
                                'url': item['html_url'],
                                'description': item.get('description', ''),
                                'stars': item.get('stargazers_count', 0),
                                'language': item.get('language', ''),
                                'source': 'github',
                                'type': 'repo',
                                'crawl_time': datetime.now().isoformat()
                            })
                break  # 只搜索一次

            except Exception as e:
                print(f"GitHub搜索失败: {e}")
                continue

        print(f"GitHub面试: 获取到 {len(results)} 条")
        return results

    def crawl(self) -> List[Dict]:
        """爬取所有面试相关内容"""
        all_items = []

        # 并行爬取
        from concurrent.futures import ThreadPoolExecutor, as_completed

        tasks = [
            ('掘金', self.crawl_juejin_interview),
            ('知乎', self.crawl_zhihu_interview),
            ('GitHub', self.crawl_github_interview)
        ]

        with ThreadPoolExecutor(max_workers=3) as executor:
            futures = {executor.submit(task): name for name, task in tasks}

            for future in as_completed(futures, timeout=60):
                name = futures[future]
                try:
                    items = future.result(timeout=45)
                    all_items.extend(items)
                except Exception as e:
                    print(f"{name} 爬取超时或失败: {e}")

        return all_items


def crawl_interview() -> List[Dict]:
    """爬取面试题入口函数"""
    crawler = InterviewCrawler()
    return crawler.crawl()


if __name__ == '__main__':
    items = crawl_interview()
    print(f"\n共获取 {len(items)} 条面试相关内容")
    for item in items[:5]:
        print(f"  - [{item['source']}] {item['title'][:40]}...")
