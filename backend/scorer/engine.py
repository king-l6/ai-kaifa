# -*- coding: utf-8 -*-
"""
评分引擎 - 四维评分系统
"""
import re
from typing import Dict, List
from datetime import datetime

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import (
    SCORE_WEIGHTS, ELITE_THRESHOLD, AUTHORITATIVE_SOURCES,
    UTILITY_KEYWORDS, INNOVATION_KEYWORDS
)


class Scorer:
    """多维度评分引擎"""

    def __init__(self):
        self.weights = SCORE_WEIGHTS
        self.elite_threshold = ELITE_THRESHOLD

    def calc_hot_score(self, item: Dict) -> float:
        """
        计算热度评分 (0-100)
        基于: stars/points/likes等指标
        """
        source = item.get('source', '')

        if source == 'github':
            # GitHub: 今日星标 + 总星标
            stars_today = item.get('stars_today', 0)
            stars_total = item.get('stars', 0)

            # 今日星标权重更高
            score = min(100, (stars_today / 10) * 20 + (stars_total / 1000) * 5)
            return min(100, score)

        elif source == 'hackernews':
            # HN: points + comments
            points = item.get('points', 0)
            comments = item.get('comments', 0)

            score = min(100, (points / 10) + (comments / 5))
            return min(100, score)

        elif source == 'arxiv':
            # arXiv: 新论文默认给中等热度
            published = item.get('published', '')
            if published:
                days_old = (datetime.now() - datetime.strptime(published, '%Y-%m-%d')).days
                score = max(20, 80 - days_old)  # 越新分数越高
            else:
                score = 50
            return score

        elif source in ['juejin', 'zhihu']:
            # 国内平台: likes + views + comments
            likes = item.get('likes', 0)
            views = item.get('views', 0)
            comments = item.get('comments', 0)

            score = min(100, (likes / 50) + (views / 1000) + (comments / 10))
            return min(100, score)

        return 50  # 默认中等分数

    def calc_authority_score(self, item: Dict) -> float:
        """
        计算权威性评分 (0-100)
        基于: 来源可靠性、作者影响力
        """
        score = 50  # 基础分

        # 检查URL是否来自权威来源
        url = item.get('url', '').lower()
        for auth_source in AUTHORITATIVE_SOURCES:
            if auth_source in url:
                score += 20
                break

        # arXiv论文权威性较高
        if item.get('source') == 'arxiv':
            score += 15
            # 检查是否有知名作者/机构
            authors = item.get('authors', [])
            if len(authors) > 0:
                score += 5

        # GitHub项目
        if item.get('source') == 'github':
            stars = item.get('stars', 0)
            if stars > 10000:
                score += 20
            elif stars > 5000:
                score += 15
            elif stars > 1000:
                score += 10

        # Hacker News高票文章
        if item.get('source') == 'hackernews':
            points = item.get('points', 0)
            if points > 500:
                score += 15
            elif points > 200:
                score += 10

        return min(100, score)

    def calc_utility_score(self, item: Dict) -> float:
        """
        计算实用性评分 (0-100)
        基于: 是否有代码、教程、可落地
        """
        score = 30  # 基础分

        # 获取文本内容
        text = ''
        if item.get('source') == 'github':
            text = f"{item.get('name', '')} {item.get('description', '')}".lower()
            # GitHub项目默认有代码
            score += 25
        elif item.get('source') == 'arxiv':
            text = f"{item.get('title', '')} {item.get('abstract', '')}".lower()
        else:
            text = item.get('title', '').lower()

        # 检查实用性关键词
        for keyword in UTILITY_KEYWORDS:
            if keyword in text:
                score += 8

        # 有明确代码链接
        if 'github.com' in text or item.get('source') == 'github':
            score += 15

        # 有教程或示例
        tutorial_words = ['tutorial', 'guide', 'how to', 'example', 'demo', '教程', '指南', '示例']
        for word in tutorial_words:
            if word in text:
                score += 10
                break

        return min(100, score)

    def calc_innovation_score(self, item: Dict) -> float:
        """
        计算创新性评分 (0-100)
        基于: 关键词分析、新颖程度
        """
        score = 50  # 基础分

        # 获取文本内容
        text = ''
        if item.get('source') == 'arxiv':
            text = f"{item.get('title', '')} {item.get('abstract', '')}".lower()
        elif item.get('source') == 'github':
            text = f"{item.get('name', '')} {item.get('description', '')}".lower()
        else:
            text = item.get('title', '').lower()

        # 检查创新性关键词
        for keyword in INNOVATION_KEYWORDS:
            if keyword in text:
                score += 10

        # 前沿技术加分
        frontier_keywords = [
            'gpt-4', 'claude-3', 'gemini', 'llama-3', 'mistral',
            'agent', 'multi-modal', 'multimodal', 'rag', 'fine-tuning',
            'rlhf', 'constitutional', 'moe', 'mixture of experts',
            'diffusion', 'stable diffusion', 'sora', 'video generation'
        ]
        for keyword in frontier_keywords:
            if keyword in text:
                score += 12

        # 最新论文加分
        if item.get('source') == 'arxiv':
            published = item.get('published', '')
            if published:
                days_old = (datetime.now() - datetime.strptime(published, '%Y-%m-%d')).days
                if days_old < 7:
                    score += 20
                elif days_old < 30:
                    score += 10

        # GitHub今日新星
        if item.get('source') == 'github':
            stars_today = item.get('stars_today', 0)
            if stars_today > 100:
                score += 15
            elif stars_today > 50:
                score += 10

        return min(100, score)

    def calc_final_score(self, item: Dict) -> Dict:
        """
        计算综合评分
        返回各维度分数和加权总分
        """
        hot = self.calc_hot_score(item)
        authority = self.calc_authority_score(item)
        utility = self.calc_utility_score(item)
        innovation = self.calc_innovation_score(item)

        # 加权总分
        final = (
            hot * self.weights['hot'] +
            authority * self.weights['authority'] +
            utility * self.weights['utility'] +
            innovation * self.weights['innovation']
        )

        return {
            'hot_score': round(hot, 1),
            'authority_score': round(authority, 1),
            'utility_score': round(utility, 1),
            'innovation_score': round(innovation, 1),
            'final_score': round(final, 1),
            'is_elite': final >= self.elite_threshold
        }

    def score_items(self, items: List[Dict]) -> List[Dict]:
        """
        批量评分
        """
        scored_items = []

        for item in items:
            scores = self.calc_final_score(item)
            scored_item = {**item, **scores}
            scored_items.append(scored_item)

        # 按综合评分排序
        scored_items.sort(key=lambda x: x['final_score'], reverse=True)

        return scored_items

    def get_elite_items(self, items: List[Dict]) -> List[Dict]:
        """
        获取精华内容
        """
        scored = self.score_items(items)
        return [item for item in scored if item['is_elite']]


def score_all_items(items: List[Dict]) -> List[Dict]:
    """评分入口函数"""
    scorer = Scorer()
    return scorer.score_items(items)


def get_elite_items(items: List[Dict]) -> List[Dict]:
    """获取精华内容入口函数"""
    scorer = Scorer()
    return scorer.get_elite_items(items)


if __name__ == '__main__':
    # 测试
    test_items = [
        {
            'source': 'github',
            'name': 'awesome-llm-agents',
            'description': 'A collection of awesome LLM agent frameworks',
            'stars': 5000,
            'stars_today': 150,
            'url': 'https://github.com/xxx/awesome-llm-agents'
        },
        {
            'source': 'hackernews',
            'title': 'GPT-4 Turbo with Vision is now available',
            'points': 350,
            'comments': 120,
            'url': 'https://openai.com/gpt-4'
        },
        {
            'source': 'arxiv',
            'title': 'Novel Approach to RAG with Multi-Agent Systems',
            'abstract': 'We propose a new framework for RAG...',
            'published': '2024-01-15',
            'authors': ['Author 1', 'Author 2'],
            'url': 'https://arxiv.org/abs/xxx'
        }
    ]

    scorer = Scorer()
    scored = scorer.score_items(test_items)

    print("\n评分结果:")
    for item in scored:
        print(f"\n{item.get('name') or item.get('title', '')[:40]}")
        print(f"  热度: {item['hot_score']} | 权威: {item['authority_score']} | 实用: {item['utility_score']} | 创新: {item['innovation_score']}")
        print(f"  综合评分: {item['final_score']} | 精华: {'✓' if item['is_elite'] else '✗'}")
