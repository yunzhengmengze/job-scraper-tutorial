#!/usr/bin/env python3
"""
main.py - 招聘数据采集分析工具 · 主入口

用法:
  python3 main.py                    # Demo模式，用模拟数据跑完整流程
  python3 main.py --real             # 真实模式，爬取拉勾网(需要网络+调好反爬)
  python3 main.py --keyword 数据分析  # 自定义搜索关键词

作者: JobScraper Tutorial
日期: 2026-06-07
"""

import sys
import argparse
from datetime import datetime


def run_demo(keyword="Python爬虫", city="北京", num_jobs=50):
    """演示模式: 用模拟数据跑完整流程"""

    print("=" * 60)
    print("  🔍 招聘数据采集分析工具 - Demo模式")
    print(f"  时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    # Step 1: 数据采集
    print("\n[Step 1/4] 数据采集...")
    from scraper import JobScraper
    scraper = JobScraper()
    jobs = scraper.scrape_from_demo(keyword=keyword, city=city, num_jobs=num_jobs)

    # 预览数据
    print(f"\n  📋 前5条数据预览:")
    print(f"  {'职位名称':<18s} {'公司':<10s} {'薪资':<10s} {'地点':<12s}")
    print(f"  {'-'*50}")
    for j in jobs[:5]:
        print(f"  {j['title']:<18s} {j['company']:<10s} {j['salary']:<10s} {j['location']:<12s}")

    # Step 2: 数据分析
    print(f"\n[Step 2/4] 数据分析...")
    from analyzer import JobAnalyzer, print_report
    analyzer = JobAnalyzer(jobs)
    report = analyzer.full_report()

    # Step 3: 打印报告
    print(f"\n[Step 3/4] 分析报告:")
    print_report(report)

    # Step 4: 导出数据
    print(f"[Step 4/4] 导出数据...")
    from exporter import DataExporter
    exporter = DataExporter("output")

    # 导出原始数据
    exporter.to_csv(jobs, filename="demo_jobs.csv")

    # 导出清洗后数据
    cleaned_data = analyzer.df_ready
    exporter.to_csv(cleaned_data, filename="demo_jobs_cleaned.csv", cleaned=True)

    # 导出JSON
    exporter.to_json(jobs, filename="demo_jobs.json")

    # 导出摘要
    exporter.summary_to_txt(report, filename="demo_report.txt")

    # Step 5: 生成图表
    print(f"\n[额外] 生成可视化图表...")
    try:
        from visualizer import (
            salary_distribution_chart,
            experience_chart,
            company_chart,
        )
        sal_dist = report["薪资统计"].get("distribution", [])
        if sal_dist:
            salary_distribution_chart(sal_dist)
        experience_chart(report["经验要求"])
        company_chart(report["热门公司"])
    except ImportError as e:
        print(f"  [*] 图表生成跳过: {e}")

    print(f"\n{'='*60}")
    print(f"  ✅ 全部完成！请查看 output/ 目录下的文件")
    print(f"{'='*60}")

    return jobs, report


def main():
    parser = argparse.ArgumentParser(
        description="招聘数据采集分析工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python3 main.py                          # Demo模式
  python3 main.py --keyword 数据分析        # 自定义关键词
  python3 main.py --city 上海 --jobs 100    # 指定城市和数据量
  python3 main.py --real --keyword Python   # 爬取真实网站(需配置)
        """,
    )
    parser.add_argument("--keyword", default="Python爬虫", help="搜索关键词")
    parser.add_argument("--city", default="北京", help="城市")
    parser.add_argument("--jobs", type=int, default=50, help="Demo模式数据量")
    parser.add_argument("--real", action="store_true", help="真实爬取模式")
    parser.add_argument("--max-pages", type=int, default=3, help="最大翻页数(真实模式)")

    args = parser.parse_args()

    if args.real:
        print("[!] 真实爬取模式")
        from scraper import JobScraper
        scraper = JobScraper(delay_range=(2.0, 4.0))
        jobs = scraper.scrape_lagou(
            keyword=args.keyword,
            city=args.city,
            max_pages=args.max_pages,
        )
        if jobs:
            from analyzer import JobAnalyzer, print_report
            from exporter import DataExporter

            analyzer = JobAnalyzer(jobs)
            report = analyzer.full_report()
            print_report(report)

            exporter = DataExporter("output")
            exporter.to_csv(jobs)
            exporter.to_json(jobs)
    else:
        run_demo(keyword=args.keyword, city=args.city, num_jobs=args.jobs)


if __name__ == "__main__":
    main()
