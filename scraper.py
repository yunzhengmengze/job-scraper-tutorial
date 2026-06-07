"""
scraper.py - 招聘数据采集爬虫

支持来源：
  - 拉勾网风格的页面 (模板已写好，取消注释即用)
  - 本地模拟数据 (demo用)

用法:
  from scraper import JobScraper
  scraper = JobScraper()
  jobs = scraper.scrape_from_demo(keyword="Python爬虫", city="北京")
"""

import time
import random
import json
import csv
from datetime import datetime
from urllib.parse import urlencode, quote

try:
    import requests
    from bs4 import BeautifulSoup
    HAS_DEPS = True
except ImportError:
    HAS_DEPS = False


# ============================================================
# 核心爬虫类
# ============================================================

class JobScraper:
    """通用招聘数据采集器"""

    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
    ]

    def __init__(self, delay_range=(1.5, 3.0)):
        """
        Args:
            delay_range: (min, max) 每次请求之间的随机延迟（秒）
                         不要太快，礼貌爬取！
        """
        self.delay_range = delay_range
        self.session = requests.Session() if HAS_DEPS else None
        self.jobs = []

    def _random_headers(self):
        """生成随机请求头，模拟真实浏览器"""
        return {
            "User-Agent": random.choice(self.USER_AGENTS),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Accept-Encoding": "gzip, deflate",
            "Connection": "keep-alive",
            "Referer": "https://www.lagou.com/",
        }

    def _sleep(self):
        """礼貌延迟"""
        delay = random.uniform(*self.delay_range)
        time.sleep(delay)

    def _get_page(self, url, params=None):
        """
        通用GET请求，带重试机制

        Args:
            url: 请求地址
            params: URL参数

        Returns:
            Response对象 或 None
        """
        if not HAS_DEPS:
            print("[!] 缺少依赖: pip install requests beautifulsoup4")
            return None

        max_retries = 3
        for attempt in range(max_retries):
            try:
                self._sleep()
                resp = self.session.get(
                    url,
                    params=params,
                    headers=self._random_headers(),
                    timeout=15,
                )
                resp.raise_for_status()
                return resp
            except requests.exceptions.HTTPError as e:
                if resp.status_code == 403:
                    print(f"[!] 被反爬拦截了 (403)，请检查是否被封IP")
                    print(f"    尝试更换IP或等待一段时间后重试")
                    return None
                elif resp.status_code == 429:
                    wait = 30 * (attempt + 1)
                    print(f"[*] 请求太频繁 (429)，等待 {wait}s...")
                    time.sleep(wait)
                else:
                    print(f"[!] HTTP错误 {resp.status_code}: {e}")
            except requests.exceptions.RequestException as e:
                print(f"[!] 请求失败 (第{attempt+1}次): {e}")
                if attempt < max_retries - 1:
                    time.sleep(5)

        return None

    # --------------------------------------------------
    # 方案A: 拉勾网爬虫 (需要针对当前页面结构微调)
    # --------------------------------------------------
    def scrape_lagou(self, keyword, city="全国", max_pages=3):
        """
        拉勾网招聘数据采集

        注意：拉勾有反爬机制，如果被封：
          1. 增大 delay_range
          2. 用代理IP池
          3. 检查 cookies 是否需要更新

        Args:
            keyword: 搜索关键词，如 "Python爬虫"
            city: 城市名
            max_pages: 最大翻页页数

        Returns:
            职位列表 [{title, company, salary, experience, education, location, tags}, ...]
        """
        base_url = "https://www.lagou.com/wn/jobs"

        for page in range(1, max_pages + 1):
            print(f"[*] 正在爬取第 {page}/{max_pages} 页...")

            params = {
                "kd": keyword,
                "city": city,
                "pn": page,
            }

            resp = self._get_page(base_url, params=params)
            if resp is None:
                continue

            soup = BeautifulSoup(resp.text, "lxml")

            # 拉勾网的职位卡片选择器（可能会随网站更新而变化）
            job_cards = soup.select(".job-list-box .job-card-wrapper")

            if not job_cards:
                print(f"[!] 第{page}页没有找到职位，可能页面结构变了")
                # 打印页面片段帮助调试
                print(resp.text[:500])
                continue

            for card in job_cards:
                try:
                    job = {
                        "title": self._safe_text(card, ".job-name"),
                        "company": self._safe_text(card, ".company-name"),
                        "salary": self._safe_text(card, ".salary"),
                        "experience": self._safe_text(card, ".job-info .p-b>span"),
                        "education": "",
                        "location": self._safe_text(card, ".job-area"),
                        "tags": " | ".join(
                            t.text.strip()
                            for t in card.select(".tag-item")
                        ),
                        "crawl_time": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    }
                    self.jobs.append(job)
                except Exception as e:
                    print(f"[*] 解析单条职位出错: {e}")
                    continue

        print(f"[OK] 共爬取 {len(self.jobs)} 条职位")
        return self.jobs

    def _safe_text(self, element, selector):
        """安全提取CSS选择器的文本"""
        found = element.select_one(selector)
        return found.text.strip() if found else "未知"

    # --------------------------------------------------
    # 方案B: 本地Mock数据 (Demo演示用，不触及任何网站)
    # --------------------------------------------------
    def scrape_from_demo(self, keyword="Python爬虫", city="北京", num_jobs=30):
        """
        用模拟数据演示完整流程。
        这个函数不需要网络，直接生成数据，方便你理解整个pipeline。
        """
        print(f"[*] [Demo模式] 生成 {num_jobs} 条模拟职位数据")
        print(f"    关键词: {keyword} | 城市: {city}")

        titles = [
            f"{keyword}工程师", f"高级{keyword}开发",
            f"{keyword}架构师", "数据采集工程师",
            "Python后端开发", "爬虫开发工程师",
            "数据分析师", "自动化测试工程师",
        ]
        companies = [
            "字节跳动", "腾讯", "阿里巴巴", "美团", "滴滴",
            "京东", "网易", "小米", "华为", "百度",
            "快手", "拼多多", "小红书", "B站", "360",
        ]
        salary_ranges = [
            "8K-12K", "10K-15K", "12K-18K", "15K-25K",
            "18K-30K", "20K-35K", "25K-40K", "30K-50K",
        ]
        experiences = ["1-3年", "3-5年", "5-10年", "不限", "1年以内"]
        educations = ["本科", "硕士", "大专", "博士", "不限"]
        districts = ["海淀区", "朝阳区", "西城区", "东城区", "丰台区"]

        random.seed(42)
        self.jobs = []
        for i in range(num_jobs):
            job = {
                "title": random.choice(titles),
                "company": random.choice(companies),
                "salary": random.choice(salary_ranges),
                "experience": random.choice(experiences),
                "education": random.choice(educations),
                "location": f"{city}-{random.choice(districts)}",
                "tags": " | ".join(random.sample(
                    ["五险一金", "年终奖", "弹性工作", "股票期权",
                     "餐补", "下午茶", "技术大牛", "扁平管理"],
                    k=random.randint(2, 5)
                )),
                "crawl_time": datetime.now().strftime("%Y-%m-%d %H:%M"),
            }
            self.jobs.append(job)

        print(f"[OK] 生成 {len(self.jobs)} 条模拟职位数据")
        return self.jobs


# ============================================================
# 独立测试
# ============================================================
if __name__ == "__main__":
    scraper = JobScraper()
    jobs = scraper.scrape_from_demo(keyword="Python爬虫", city="北京", num_jobs=30)
    print(f"\n前3条数据预览:")
    for j in jobs[:3]:
        print(f"  {j['title']} | {j['company']} | {j['salary']} | {j['location']}")
