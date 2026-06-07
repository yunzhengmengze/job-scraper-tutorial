"""
analyzer.py - 招聘数据分析器

从爬虫采集的数据中提取有价值的信息：
  - 薪资范围统计
  - 城市分布
  - 经验要求分布
  - 公司规模/热度分析
  - 热门技能标签
  - 高薪职位Top N
"""

from collections import Counter


class JobAnalyzer:
    """职位数据分析"""

    def __init__(self, jobs=None):
        """
        Args:
            jobs: list of dict, scraper返回的原始数据
        """
        self.raw_jobs = jobs or []
        self.df_ready = []  # 清洗后的数据

    def load_jobs(self, jobs):
        """加载新的数据"""
        self.raw_jobs = jobs

    @property
    def total(self):
        return len(self.raw_jobs)

    # --------------------------------------------------
    # 数据清洗
    # --------------------------------------------------
    def clean(self):
        """数据清洗 + 解析薪资为数值"""
        self.df_ready = []
        for j in self.raw_jobs:
            cleaned = dict(j)  # 浅拷贝
            cleaned["salary_min"], cleaned["salary_max"], cleaned["salary_avg"] = \
                self._parse_salary(j.get("salary", ""))
            cleaned["exp_min"], cleaned["exp_max"], cleaned["exp_avg"] = \
                self._parse_experience(j.get("experience", ""))
            cleaned["city"] = j.get("location", "未知").split("-")[0]
            cleaned["district"] = j.get("location", "未知").split("-")[-1]
            self.df_ready.append(cleaned)
        print(f"[OK] 清洗完成: {len(self.df_ready)} 条有效数据")
        return self.df_ready

    def _parse_salary(self, salary_str):
        """
        解析薪资字符串 -> (min, max, avg) 单位: K/月

        支持格式:
          "15K-25K", "15-25K", "15k-25k", "面议", "8K-12K·14薪"
        """
        import re
        s = str(salary_str).strip().lower().replace("k", "").replace("·", "-")
        numbers = re.findall(r"(\d+)", s)

        if len(numbers) >= 2:
            lo, hi = int(numbers[0]), int(numbers[1])
            return lo, hi, round((lo + hi) / 2, 1)
        elif len(numbers) == 1:
            v = int(numbers[0])
            return v, v, v
        else:
            return 0, 0, 0

    def _parse_experience(self, exp_str):
        """解析经验要求 -> (min, max, avg) 单位: 年"""
        import re
        s = str(exp_str).strip()
        if s in ("不限", "1年以内", "未知"):
            return 0, 1, 0.5

        numbers = re.findall(r"(\d+)", s)
        if len(numbers) >= 2:
            lo, hi = int(numbers[0]), int(numbers[1])
            return lo, hi, round((lo + hi) / 2, 1)
        elif len(numbers) == 1:
            v = int(numbers[0])
            return v, v, v
        return 0, 0, 0

    # --------------------------------------------------
    # 分析函数
    # --------------------------------------------------
    def salary_stats(self):
        """薪资统计"""
        valid = [j for j in self.df_ready if j["salary_avg"] > 0]
        if not valid:
            return {"error": "没有有效薪资数据"}

        avg_salaries = [j["salary_avg"] for j in valid]
        avg_salaries.sort()

        import statistics
        result = {
            "count": len(valid),
            "mean": round(statistics.mean(avg_salaries), 1),
            "median": round(statistics.median(avg_salaries), 1),
            "min": avg_salaries[0],
            "max": avg_salaries[-1],
        }
        if len(avg_salaries) > 1:
            result["stdev"] = round(statistics.stdev(avg_salaries), 1)

        # 薪资区间分布
        ranges = [
            ("<10K",     0, 10),
            ("10K-15K", 10, 15),
            ("15K-20K", 15, 20),
            ("20K-30K", 20, 30),
            ("30K-50K", 30, 50),
            (">50K",    50, 9999),
        ]
        range_counts = []
        for label, lo, hi in ranges:
            count = sum(1 for s in avg_salaries if lo <= s < hi)
            range_counts.append((label, count))
        result["distribution"] = range_counts

        return result

    def city_stats(self):
        """城市分布统计"""
        cities = [j["city"] for j in self.df_ready if j["city"] != "未知"]
        counter = Counter(cities)
        return counter.most_common()

    def experience_stats(self):
        """经验要求分布"""
        exps = [j.get("experience", "未知") for j in self.df_ready]
        counter = Counter(exps)
        return counter.most_common()

    def education_stats(self):
        """学历要求分布"""
        eds = [j.get("education", "未知") for j in self.df_ready]
        counter = Counter(eds)
        return counter.most_common()

    def top_salary_jobs(self, n=10):
        """薪资最高的N个职位"""
        valid = [j for j in self.df_ready if j["salary_avg"] > 0]
        sorted_jobs = sorted(valid, key=lambda x: x["salary_avg"], reverse=True)
        return sorted_jobs[:n]

    def company_frequency(self, top=15):
        """最活跃的招聘公司"""
        companies = [j.get("company", "未知") for j in self.df_ready]
        return Counter(companies).most_common(top)

    def tag_stats(self, top=20):
        """热门技能标签"""
        all_tags = []
        for j in self.df_ready:
            tags_str = j.get("tags", "")
            if tags_str:
                for tag in tags_str.split("|"):
                    tag = tag.strip()
                    if tag:
                        all_tags.append(tag)
        return Counter(all_tags).most_common(top)

    def full_report(self):
        """生成完整分析报告"""
        self.clean()

        report = {
            "总职位数": self.total,
            "薪资统计": self.salary_stats(),
            "城市分布": self.city_stats(),
            "经验要求": self.experience_stats(),
            "学历要求": self.education_stats(),
            "热门公司": self.company_frequency(),
            "热门标签": self.tag_stats(),
        }

        return report


def print_report(report):
    """在终端美观地打印报告"""
    print("\n" + "=" * 60)
    print("          📊 招聘数据分析报告")
    print("=" * 60)

    print(f"\n📌 总职位数: {report['总职位数']}")

    # 薪资统计
    sal = report["薪资统计"]
    if "error" not in sal:
        print(f"\n💰 薪资统计 (单位: K/月)")
        print(f"   样本数: {sal['count']} | 平均: {sal['mean']}K | "
              f"中位数: {sal['median']}K | 最低: {sal['min']}K | 最高: {sal['max']}K")
        if "stdev" in sal:
            print(f"   标准差: {sal['stdev']}K")
        print(f"\n   薪资区间分布:")
        total = sal["count"]
        for label, count in sal["distribution"]:
            bar = "█" * (count * 20 // max(total, 1))
            pct = count / max(total, 1) * 100
            print(f"   {label:>8s}  {bar}  {count} ({pct:.1f}%)")

    # 经验要求
    print(f"\n📝 经验要求分布:")
    total = report["总职位数"]
    for label, count in report["经验要求"]:
        bar = "█" * (count * 20 // max(total, 1))
        print(f"   {label:>8s}  {bar}  {count}")

    # 学历要求
    print(f"\n🎓 学历要求分布:")
    for label, count in report["学历要求"]:
        bar = "█" * (count * 20 // max(total, 1))
        print(f"   {label:>8s}  {bar}  {count}")

    # 热门公司
    print(f"\n🏢 招聘最积极的Top公司:")
    for company, count in report["热门公司"][:10]:
        print(f"   {company:　<10s}  {count} 个职位")

    # 热门标签
    print(f"\n🏷  热门福利/标签:")
    for tag, count in report["热门标签"][:15]:
        print(f"   {tag:<12s}  {count} 次")

    # 高薪top
    print(f"\n💎 高薪职位Top5 would be shown in exporter with full info")
    print()


if __name__ == "__main__":
    # Demo: 先用模拟数据测试
    from scraper import JobScraper

    scraper = JobScraper()
    scraper.scrape_from_demo(keyword="Python爬虫", city="北京", num_jobs=50)

    analyzer = JobAnalyzer(scraper.jobs)
    report = analyzer.full_report()
    print_report(report)
