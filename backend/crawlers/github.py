# -*- coding: utf-8 -*-
"""
GitHub Trending 爬虫 - 简化版
"""
import re
import json
from datetime import datetime
from typing import List, Dict
import urllib.request
import urllib.error

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import AI_KEYWORDS


class GitHubCrawler:
    """GitHub Trending 爬虫"""

    def __init__(self):
        self.url = "https://github.com/trending"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
            'Accept': 'text/html,application/xhtml+xml',
            'Accept-Language': 'en-US,en;q=0.9',
        }

    def fetch_page(self, url: str) -> str:
        """获取页面内容"""
        try:
            req = urllib.request.Request(url, headers=self.headers)
            with urllib.request.urlopen(req, timeout=30) as response:
                return response.read().decode('utf-8')
        except Exception as e:
            print(f"获取页面失败: {e}")
            return ""

    def crawl(self) -> List[Dict]:
        """爬取GitHub Trending"""
        print("正在爬取 GitHub Trending...")

        html = self.fetch_page(self.url)
        if not html:
            return []

        results = []

        # 简化解析：提取所有仓库链接
        # 格式: href="/owner/repo"
        repo_pattern = r'href="/([^"/]+/[^"/]+)"'
        all_links = re.findall(repo_pattern, html)

        # 过滤掉非仓库链接（如 /about, /pricing, /trending/xxx 等）
        repos = {}
        for link in all_links:
            # 跳过包含问号、特殊字符的链接
            if '?' in link or '&' in link or '=' in link:
                continue
            # 跳过常见的非仓库路径
            skip_prefixes = ['trending/', 'explore/', 'notifications', 'settings',
                           'repositories', 'organizations', 'new', 'login', 'join',
                           'about', 'pricing', 'features', 'security', 'contact',
                           'site/', 'topics/', 'collections/', 'sponsors']
            if any(link.startswith(p) for p in skip_prefixes):
                continue

            if '/' in link:
                parts = link.split('/')
                if len(parts) >= 2 and parts[0] and parts[1]:
                    repo_name = f"{parts[0]}/{parts[1]}"
                    if repo_name not in repos and len(parts[0]) > 1 and len(parts[1]) > 1:
                        repos[repo_name] = True

        # 获取前30个仓库
        for repo_name in list(repos.keys())[:30]:
            repo = {
                'name': repo_name,
                'url': f"https://github.com/{repo_name}",
                'source': 'github',
                'crawl_time': datetime.now().isoformat(),
                'stars': 0,
                'stars_today': 0,
                'description': ''
            }
            results.append(repo)

        print(f"GitHub: 获取到 {len(results)} 个仓库")
        return results

    def filter_ai_related(self, repos: List[Dict]) -> List[Dict]:
        """过滤AI相关项目"""
        ai_repos = []
        for repo in repos:
            # 仓库名和描述（如果有）
            text = repo.get('name', '').lower()

            for keyword in AI_KEYWORDS:
                if keyword.lower() in text:
                    repo['matched_keyword'] = keyword
                    ai_repos.append(repo)
                    break

        return ai_repos


def crawl_github() -> List[Dict]:
    """爬取GitHub Trending入口函数"""
    crawler = GitHubCrawler()
    repos = crawler.crawl()
    ai_repos = crawler.filter_ai_related(repos)
    return ai_repos


if __name__ == '__main__':
    repos = crawl_github()
    print(f"\n找到 {len(repos)} 个AI相关项目")
    for i, repo in enumerate(repos[:10], 1):
        print(f"{i}. {repo['name']}")
