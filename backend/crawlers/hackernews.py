# -*- coding: utf-8 -*-
"""
Hacker News 爬虫
"""
import json
import urllib.request
from datetime import datetime
from typing import List, Dict

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import AI_KEYWORDS


class HackerNewsCrawler:
    """Hacker News API 爬虫"""

    def __init__(self):
        self.base_url = "https://hacker-news.firebaseio.com/v0"

    def fetch_json(self, url: str) -> Dict:
        """获取JSON数据"""
        try:
            with urllib.request.urlopen(url, timeout=10) as response:
                return json.loads(response.read().decode('utf-8'))
        except Exception as e:
            print(f"获取HN数据失败: {e}")
            return {}

    def get_top_stories(self, limit: int = 100) -> List[int]:
        """获取热门故事ID列表"""
        url = f"{self.base_url}/topstories.json"
        story_ids = self.fetch_json(url)
        return story_ids[:limit] if isinstance(story_ids, list) else []

    def get_story(self, story_id: int) -> Dict:
        """获取单个故事详情"""
        url = f"{self.base_url}/item/{story_id}.json"
        return self.fetch_json(url)

    def crawl(self, limit: int = 100) -> List[Dict]:
        """爬取Hacker News热门内容"""
        print("正在爬取 Hacker News...")

        story_ids = self.get_top_stories(limit)
        results = []

        for i, story_id in enumerate(story_ids):
            try:
                story = self.get_story(story_id)
                if not story:
                    continue

                item = {
                    'id': story.get('id'),
                    'title': story.get('title', ''),
                    'url': story.get('url', f"https://news.ycombinator.com/item?id={story_id}"),
                    'points': story.get('score', 0),
                    'author': story.get('by', ''),
                    'comments': story.get('descendants', 0),
                    'time': datetime.fromtimestamp(story.get('time', 0)).isoformat(),
                    'source': 'hackernews',
                    'crawl_time': datetime.now().isoformat()
                }
                results.append(item)

                if (i + 1) % 20 == 0:
                    print(f"  已获取 {i + 1}/{len(story_ids)} 条...")

            except Exception as e:
                continue

        # 按分数排序
        results.sort(key=lambda x: x.get('points', 0), reverse=True)

        print(f"Hacker News: 获取到 {len(results)} 条内容")
        return results

    def filter_ai_related(self, stories: List[Dict]) -> List[Dict]:
        """过滤AI相关内容"""
        ai_stories = []
        for story in stories:
            title = story.get('title', '').lower()

            for keyword in AI_KEYWORDS:
                if keyword.lower() in title:
                    story['matched_keyword'] = keyword
                    ai_stories.append(story)
                    break

        return ai_stories


def crawl_hackernews(limit: int = 15) -> List[Dict]:
    """爬取Hacker News入口函数 - 默认只取15条"""
    crawler = HackerNewsCrawler()
    stories = crawler.crawl(limit)
    ai_stories = crawler.filter_ai_related(stories)
    return ai_stories


if __name__ == '__main__':
    # 测试
    stories = crawl_hackernews(50)
    print(f"\n找到 {len(stories)} 条AI相关内容:")
    for i, story in enumerate(stories[:10], 1):
        print(f"{i}. {story['title'][:50]}... - {story['points']} pts")
