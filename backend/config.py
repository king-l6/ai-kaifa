# -*- coding: utf-8 -*-
"""
AI前沿日报系统 - 配置文件
"""

# AI相关关键词（用于过滤）
AI_KEYWORDS = [
    # 大模型相关
    'llm', 'gpt', 'claude', 'gemini', 'llama', 'mistral', 'qwen',
    'agent', 'rag', 'prompt', 'embedding', 'vector', 'transformer',
    'diffusion', 'fine-tuning', 'finetuning', 'lora', 'qlora',

    # AI/ML通用
    'ai', 'artificial intelligence', 'machine learning', 'ml', 'deep learning',
    'neural network', 'nlp', 'computer vision', 'cv',

    # 框架和工具
    'pytorch', 'tensorflow', 'keras', 'huggingface', 'langchain',
    'openai', 'anthropic', 'ollama', 'vllm', 'tensorrt',

    # 应用方向
    'chatbot', 'text-to-image', 'speech', 'recommendation',
    'autonomous', 'robotics', 'knowledge graph',

    # 中文关键词
    '人工智能', '机器学习', '深度学习', '大模型', '神经网络',
    '自然语言处理', '计算机视觉', '知识图谱', '智能'
]

# 评分权重配置
SCORE_WEIGHTS = {
    'hot': 0.30,        # 热度权重
    'authority': 0.25,  # 权威性权重
    'utility': 0.25,    # 实用性权重
    'innovation': 0.20  # 创新性权重
}

# 精华阈值（综合评分超过此值视为精华）
ELITE_THRESHOLD = 60

# 数据源配置
SOURCES = {
    'github': {
        'enabled': True,
        'url': 'https://github.com/trending',
        'languages': ['python', 'typescript', 'javascript', 'go', 'rust']
    },
    'hackernews': {
        'enabled': False,  # 暂时禁用，太慢
        'base_url': 'https://hacker-news.firebaseio.com/v0',
        'top_stories_limit': 15
    },
    'arxiv': {
        'enabled': True,
        'base_url': 'http://export.arxiv.org/api/query',
        'categories': ['cs.AI', 'cs.LG', 'cs.CL', 'cs.CV'],
        'max_results': 50
    },
    'domestic': {
        'enabled': True,
        'sources': ['zhihu', 'juejin']
    }
}

# 权威来源列表
AUTHORITATIVE_SOURCES = [
    'openai.com', 'anthropic.com', 'deepmind.com', 'google.com',
    'meta.com', 'microsoft.com', 'nvidia.com', 'apple.com',
    'github.com', 'arxiv.org', 'huggingface.co',
    'pytorch.org', 'tensorflow.org'
]

# 实用性关键词（有代码、教程、可落地）
UTILITY_KEYWORDS = [
    'github', 'code', 'source', 'implementation', 'tutorial',
    'example', 'demo', 'api', 'sdk', 'library', 'framework',
    'open-source', 'opensource', 'tool', 'package'
]

# 创新性关键词
INNOVATION_KEYWORDS = [
    'novel', 'new', 'breakthrough', 'state-of-the-art', 'sota',
    'first', 'revolutionary', 'unprecedented', 'innovative',
    '最新', '突破', '创新', '首次'
]

# API配置
API_CONFIG = {
    'host': '0.0.0.0',
    'port': 8089,
    'debug': True
}

# 调度配置
SCHEDULER_CONFIG = {
    'update_time': '08:00',  # 每天早上8点更新
    'timezone': 'Asia/Shanghai'
}
