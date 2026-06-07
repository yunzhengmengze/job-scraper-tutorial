"""
visualizer.py - 图表生成模块

依赖 matplotlib (pip install matplotlib)
如果装了 pyecharts，会用echarts生成更美观的HTML图表
"""

import os
from datetime import datetime


def setup_chinese_font():
    """配置中文字体，避免乱码"""
    import matplotlib
    matplotlib.use("Agg")  # 无GUI环境

    import matplotlib.pyplot as plt
    import matplotlib.font_manager as fm

    # 常见中文字体
    chinese_fonts = [
        "SimHei", "Microsoft YaHei", "PingFang SC",
        "Noto Sans CJK SC", "WenQuanYi Micro Hei",
        "STHeiti", "Arial Unicode MS",
    ]

    avail = [f.name for f in fm.fontManager.ttflist]
    for font in chinese_fonts:
        if font in avail:
            plt.rcParams["font.sans-serif"] = [font]
            plt.rcParams["axes.unicode_minus"] = False
            return plt

    print("[!] 没找到中文字体，图表可能乱码")
    print("    建议安装: sudo apt install fonts-noto-cjk")
    return plt


def salary_distribution_chart(salary_data, output_dir="./output"):
    """
    生成薪资分布柱状图

    Args:
        salary_data: analyzer.salary_stats() 的 distribution
    """
    try:
        plt = setup_chinese_font()
    except ImportError:
        print("[!] matplotlib未安装，跳过图表生成")
        return None

    labels = [d[0] for d in salary_data]
    counts = [d[1] for d in salary_data]

    fig, ax = plt.subplots(figsize=(10, 6))

    colors = ["#4C8BF5", "#5CB85C", "#F0AD4E", "#D9534F", "#6F42C1", "#20C997"]
    bars = ax.bar(labels, counts, color=colors[:len(labels)], edgecolor="white", linewidth=0.5)

    # 在柱子上方标注数量
    for bar, count in zip(bars, counts):
        if count > 0:
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.3,
                    str(count), ha="center", va="bottom", fontsize=11, fontweight="bold")

    ax.set_xlabel("薪资区间 (K/月)", fontsize=13)
    ax.set_ylabel("职位数", fontsize=13)
    ax.set_title("Python爬虫职位 - 薪资分布", fontsize=16, fontweight="bold", pad=15)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    os.makedirs(output_dir, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d")
    filepath = os.path.join(output_dir, f"charts/salary_dist_{ts}.png")
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    plt.savefig(filepath, dpi=150, bbox_inches="tight")
    plt.close()

    print(f"[OK] 薪资分布图已保存: {filepath}")
    return filepath


def experience_chart(exp_data, output_dir="./output"):
    """生成经验要求分布图"""
    try:
        plt = setup_chinese_font()
    except ImportError:
        return None

    labels = [d[0] for d in exp_data]
    counts = [d[1] for d in exp_data]

    fig, ax = plt.subplots(figsize=(8, 5))

    ax.barh(labels, counts, color="#4C8BF5", edgecolor="white")
    for i, (label, count) in enumerate(zip(labels, counts)):
        ax.text(count + 0.3, i, str(count), va="center", fontsize=11)

    ax.set_xlabel("职位数", fontsize=12)
    ax.set_title("经验要求分布", fontsize=15, fontweight="bold")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    ts = datetime.now().strftime("%Y%m%d")
    filepath = os.path.join(output_dir, f"charts/experience_{ts}.png")
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    plt.savefig(filepath, dpi=150, bbox_inches="tight")
    plt.close()

    print(f"[OK] 经验分布图已保存: {filepath}")
    return filepath


def company_chart(company_data, output_dir="./output"):
    """公司招聘热度图"""
    try:
        plt = setup_chinese_font()
    except ImportError:
        return None

    labels = [d[0] for d in company_data[:12]]
    counts = [d[1] for d in company_data[:12]]

    fig, ax = plt.subplots(figsize=(10, 6))

    ax.barh(labels[::-1], counts[::-1], color="#5CB85C", edgecolor="white")
    ax.set_xlabel("职位数", fontsize=12)
    ax.set_title("招聘热度最高的公司", fontsize=15, fontweight="bold")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    plt.tight_layout()
    ts = datetime.now().strftime("%Y%m%d")
    filepath = os.path.join(output_dir, f"charts/companies_{ts}.png")
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    plt.savefig(filepath, dpi=150, bbox_inches="tight")
    plt.close()

    print(f"[OK] 公司热度图已保存: {filepath}")
    return filepath


if __name__ == "__main__":
    from scraper import JobScraper
    from analyzer import JobAnalyzer

    scraper = JobScraper()
    scraper.scrape_from_demo("Python爬虫", "北京", 50)

    analyzer = JobAnalyzer(scraper.jobs)
    report = analyzer.full_report()

    charts_dir = "output"
    salary_dist = report["薪资统计"].get("distribution", [])
    if salary_dist:
        salary_distribution_chart(salary_dist, charts_dir)
    experience_chart(report["经验要求"], charts_dir)
    company_chart(report["热门公司"], charts_dir)
