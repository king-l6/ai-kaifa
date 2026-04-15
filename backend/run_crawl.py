#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
每日数据抓取脚本 - 并行版 + 自动发送企微
"""
import os
import sys

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PROJECT_DIR, 'backend'))

from parallel_crawler import generate_report_fast

if __name__ == '__main__':
    print(f"\n🚀 AI前沿日报 - 数据抓取")
    print(f"{'='*50}\n")

    try:
        report = generate_report_fast()

        # 发送到企微
        print("\n正在发送到企微...")
        from send_daily import send_to_wecom
        send_to_wecom()

        print(f"\n{'='*50}")
        print("✅ 抓取并推送完成!")
        print(f"{'='*50}")
    except Exception as e:
        print(f"\n❌ 失败: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
