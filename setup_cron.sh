#!/bin/bash
# 设置每天晚上7点自动更新

PROJECT_DIR="/Users/bilibili/Desktop/test/目前最火的最牛逼的"
VENV_DIR="$PROJECT_DIR/venv"
SCRIPT="$PROJECT_DIR/backend/run_crawl.py"

# 创建执行脚本
cat > "$SCRIPT" << 'PYEOF'
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import sys
sys.path.insert(0, '/Users/bilibili/Desktop/test/目前最火的最牛逼的/backend')

from api import generate_daily_report

if __name__ == '__main__':
    print("开始执行每日数据抓取...")
    report = generate_daily_report()
    print(f"完成! 精华条目: {report['stats']['elite_items']}")
PYEOF

# 添加cron任务 (每天晚上7点执行)
CRON_JOB="0 19 * * * source $VENV_DIR/bin/activate && python $SCRIPT >> $PROJECT_DIR/data/cron.log 2>&1"

# 检查是否已存在
(crontab -l 2>/dev/null | grep -v "run_crawl.py") | crontab -

# 添加新任务
(crontab -l 2>/dev/null; echo "$CRON_JOB") | crontab -

echo "✅ 定时任务已设置！"
echo "   每天晚上 7:00 自动执行"
echo "   日志文件: $PROJECT_DIR/data/cron.log"
echo ""
echo "查看定时任务: crontab -l"
echo "删除定时任务: crontab -r"
