# AI前沿日报系统

自动抓取、智能评分、每日推送 AI 应用开发/工程领域最前沿内容。

## 功能特点

- **四大数据源**: GitHub Trending、Hacker News、arXiv论文、国内平台(掘金/知乎)
- **智能评分**: 热度(30%) + 权威性(25%) + 实用性(25%) + 创新性(20%)
- **精华筛选**: 自动筛选高分内容，只看精华
- **Web界面**: 美观的日报页面，支持分类筛选和排序
- **每日更新**: 自动定时更新，支持手动刷新

## 快速开始

```bash
# 1. 安装依赖
pip install flask flask-cors apscheduler

# 2. 启动服务
python backend/api.py

# 或使用启动脚本
chmod +x run.sh
./run.sh
```

访问 http://localhost:5000 查看日报

## 项目结构

```
ai-daily/
├── backend/
│   ├── crawlers/      # 爬虫模块
│   ├── scorer/        # 评分引擎
│   ├── api.py         # API服务
│   ├── scheduler.py   # 调度系统
│   └── config.py      # 配置文件
├── frontend/          # 前端页面
├── data/              # 数据存储
└── run.sh             # 启动脚本
```

## API接口

| 接口 | 说明 |
|------|------|
| GET /api/daily | 获取今日日报 |
| GET /api/refresh | 手动刷新数据 |
| GET /api/history | 获取历史列表 |
| GET /api/history/:date | 获取指定日期日报 |

## 配置说明

编辑 `backend/config.py` 可配置:

- AI关键词过滤列表
- 评分权重
- 精华阈值
- 数据源开关
- 更新时间

## 评分维度

| 维度 | 权重 | 说明 |
|------|------|------|
| 热度 | 30% | stars/points/likes等指标 |
| 权威性 | 25% | 来源可靠性、作者影响力 |
| 实用性 | 25% | 是否有代码、教程、可落地 |
| 创新性 | 20% | 技术深度、新颖程度 |

## License

MIT
# ai-kaifa
