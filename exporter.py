"""
exporter.py - 数据导出模块

支持:
  - 导出为 CSV
  - 导出为 JSON
  - 导出简短的分析摘要 TXT
"""

import csv
import json
import os
from datetime import datetime


class DataExporter:
    """数据导出器"""

    def __init__(self, output_dir="./output"):
        self.output_dir = output_dir

    def _filepath(self, filename):
        os.makedirs(self.output_dir, exist_ok=True)
        return os.path.join(self.output_dir, filename)

    def to_csv(self, jobs, filename=None, cleaned=False):
        """
        导出为CSV

        Args:
            jobs: 职位列表
            filename: 文件名，默认按时间命名
            cleaned: 是否为清洗后的数据(含salary_min等字段)
        """
        if not filename:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"jobs_{ts}.csv"

        filepath = self._filepath(f"csv/{filename}")

        if not jobs:
            print("[!] 没有数据可导出")
            return None

        if cleaned:
            fieldnames = [
                "title", "company", "salary", "salary_min", "salary_max",
                "salary_avg", "experience", "exp_min", "exp_max",
                "education", "city", "district", "location", "tags",
                "crawl_time",
            ]
        else:
            fieldnames = list(jobs[0].keys())

        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            writer.writerows(jobs)

        print(f"[OK] CSV已保存: {filepath} ({len(jobs)} 条)")
        return filepath

    def to_json(self, jobs, filename=None):
        """导出为JSON"""
        if not filename:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"jobs_{ts}.json"

        filepath = self._filepath(filename)

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(jobs, f, ensure_ascii=False, indent=2)

        print(f"[OK] JSON已保存: {filepath} ({len(jobs)} 条)")
        return filepath

    def summary_to_txt(self, report, filename=None):
        """导出分析报告摘要为TXT"""
        if not filename:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"report_{ts}.txt"

        filepath = self._filepath(filename)

        from analyzer import print_report
        import io
        import sys

        # 捕获print_report的输出
        old_stdout = sys.stdout
        sys.stdout = buffer = io.StringIO()
        print_report(report)
        sys.stdout = old_stdout

        text = buffer.getvalue()

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(text)

        print(f"[OK] 报告摘要已保存: {filepath}")
        return filepath


if __name__ == "__main__":
    from scraper import JobScraper
    from analyzer import JobAnalyzer

    scraper = JobScraper()
    scraper.scrape_from_demo("Python爬虫", "北京", 30)

    analyzer = JobAnalyzer(scraper.jobs)
    report = analyzer.full_report()

    exporter = DataExporter("output")
    exporter.to_csv(scraper.jobs)
    exporter.to_json(scraper.jobs)
    exporter.summary_to_txt(report)
