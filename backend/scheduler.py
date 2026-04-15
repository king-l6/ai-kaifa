# -*- coding: utf-8 -*-
"""
调度系统 - 每日自动更新
"""
import os
import sys
import time
from datetime import datetime, timedelta
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import SCHEDULER_CONFIG
from api import generate_daily_report


def daily_update_job():
    """每日更新任务"""
    print(f"\n{'='*50}")
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 开始每日更新...")
    print('='*50)

    try:
        report = generate_daily_report()
        print(f"更新完成! 精华条目: {report['stats']['elite_items']}")
    except Exception as e:
        print(f"更新失败: {e}")


def run_scheduler():
    """运行调度器"""
    print(f"\n{'='*50}")
    print("AI前沿日报 - 调度系统启动")
    print(f"每日更新时间: {SCHEDULER_CONFIG['update_time']}")
    print(f"时区: {SCHEDULER_CONFIG['timezone']}")
    print('='*50 + '\n')

    # 解析更新时间
    hour, minute = map(int, SCHEDULER_CONFIG['update_time'].split(':'))

    scheduler = BlockingScheduler(timezone=SCHEDULER_CONFIG['timezone'])

    # 添加每日更新任务
    scheduler.add_job(
        daily_update_job,
        trigger=CronTrigger(hour=hour, minute=minute),
        id='daily_update',
        name='每日更新'
    )

    # 启动时先执行一次
    print("首次运行，立即执行一次更新...")
    daily_update_job()

    print(f"\n调度器已启动，等待下次执行 ({SCHEDULER_CONFIG['update_time']})...")
    scheduler.start()


if __name__ == '__main__':
    run_scheduler()
