# -*- coding: utf-8 -*-
"""
arXiv 论文爬虫
"""
import urllib.request
import urllib.parse
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import List, Dict
import re

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from config import AI_KEYWORDS


class ArxivCrawler:
    """arXiv API 爬虫"""

    def __init__(self):
        self.base_url = "http://export.arxiv.org/api/query"

    def fetch_xml(self, url: str) -> str:
        """获取XML数据"""
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                return response.read().decode('utf-8')
        except Exception as e:
            print(f"获取arXiv数据失败: {e}")
            return ""

    def parse_entry(self, entry: ET.Element) -> Dict:
        """解析单个论文条目"""
        paper = {}

        # 标题
        title_elem = entry.find('{http://www.w3.org/2005/Atom}title')
        if title_elem is not None:
            paper['title'] = title_elem.text.strip().replace('\n', ' ')

        # 摘要
        summary_elem = entry.find('{http://www.w3.org/2005/Atom}summary')
        if summary_elem is not None:
            paper['abstract'] = summary_elem.text.strip().replace('\n', ' ')[:500]

        # 作者
        authors = []
        for author in entry.findall('{http://www.w3.org/2005/Atom}author'):
            name = author.find('{http://www.w3.org/2005/Atom}name')
            if name is not None:
                authors.append(name.text)
        paper['authors'] = authors[:5]  # 只保留前5个作者

        # 链接
        for link in entry.findall('{http://www.w3.org/2005/Atom}link'):
            if link.get('type') == 'text/html':
                paper['url'] = link.get('href')
                break

        # 发布日期
        published = entry.find('{http://www.w3.org/2005/Atom}published')
        if published is not None:
            paper['published'] = published.text[:10]

        # 分类
        categories = []
        for cat in entry.findall('{http://arxiv.org/schemas/atom}category'):
            categories.append(cat.get('term'))
        paper['categories'] = categories

        # arXiv ID
        id_elem = entry.find('{http://www.w3.org/2005/Atom}id')
        if id_elem is not None:
            # 从URL提取arXiv ID
            match = re.search(r'(\d{4}\.\d{4,5})', id_elem.text)
            if match:
                paper['arxiv_id'] = match.group(1)

        return paper

    def crawl(self, categories: List[str] = None, max_results: int = 50) -> List[Dict]:
        """爬取arXiv论文"""
        print("正在爬取 arXiv...")

        if categories is None:
            categories = ['cs.AI', 'cs.LG', 'cs.CL', 'cs.CV']

        # 构建查询
        cat_query = ' OR '.join([f'cat:{cat}' for cat in categories])

        params = {
            'search_query': cat_query,
            'sortBy': 'submittedDate',
            'sortOrder': 'descending',
            'max_results': max_results
        }

        url = f"{self.base_url}?{urllib.parse.urlencode(params)}"
        xml_data = self.fetch_xml(url)

        if not xml_data:
            return []

        results = []
        try:
            root = ET.fromstring(xml_data)
            entries = root.findall('{http://www.w3.org/2005/Atom}entry')

            for entry in entries:
                paper = self.parse_entry(entry)
                if paper.get('title') and paper.get('url'):
                    paper['source'] = 'arxiv'
                    paper['crawl_time'] = datetime.now().isoformat()
                    results.append(paper)

        except Exception as e:
            print(f"解析arXiv XML失败: {e}")

        print(f"arXiv: 获取到 {len(results)} 篇论文")
        return results

    def filter_ai_related(self, papers: List[Dict]) -> List[Dict]:
        """过滤AI相关论文（arXiv的分类已经筛选过了，这里做额外过滤）"""
        ai_papers = []
        for paper in papers:
            text = f"{paper.get('title', '')} {paper.get('abstract', '')}".lower()

            # 检查关键词匹配度
            match_count = 0
            matched_keywords = []
            for keyword in AI_KEYWORDS:
                if keyword.lower() in text:
                    match_count += 1
                    matched_keywords.append(keyword)

            if match_count >= 1:
                paper['matched_keywords'] = matched_keywords
                paper['keyword_match_count'] = match_count
                ai_papers.append(paper)

        # 按关键词匹配数排序
        ai_papers.sort(key=lambda x: x.get('keyword_match_count', 0), reverse=True)

        return ai_papers


def crawl_arxiv(max_results: int = 50) -> List[Dict]:
    """爬取arXiv入口函数"""
    crawler = ArxivCrawler()
    papers = crawler.crawl(max_results=max_results)
    ai_papers = crawler.filter_ai_related(papers)
    return ai_papers


if __name__ == '__main__':
    # 测试
    papers = crawl_arxiv(30)
    print(f"\n找到 {len(papers)} 篇AI相关论文:")
    for i, paper in enumerate(papers[:10], 1):
        print(f"{i}. {paper['title'][:60]}...")
