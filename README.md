# job-scraper-tutorial

> 招聘数据采集分析工具 · Python爬虫实战项目

## 功能

- 招聘网站数据采集（拉勾网等）
- 数据清洗与解析（薪资、经验、学历要求）
- 多维度统计分析（城市分布、薪资区间、热门公司、技能标签）
- 导出 CSV / JSON
- 生成可视化图表（薪资分布、经验要求、公司热度）

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# Demo模式（用模拟数据跑完整流程）
python main.py

# 自定义关键词和城市
python main.py --keyword 数据分析 --city 上海 --jobs 100

# 真实爬取拉勾网（需要网络）
python main.py --real --keyword Python --max-pages 3
```

## 项目结构

```
job-scraper-tutorial/
├── main.py          # 主入口
├── scraper.py       # 爬虫核心
├── analyzer.py      # 数据分析
├── exporter.py      # 数据导出
├── visualizer.py    # 图表生成
├── requirements.txt # 依赖
└── output/          # 输出目录
```

## Demo输出示例

```
💰 薪资统计 (单位: K/月)
   平均: 21.2K | 中位数: 20.0K | 最低: 10.0K | 最高: 40.0K

   薪资区间分布:
   10K-15K  ██████  15 (30.0%)
   15K-20K  █  4 (8.0%)
   20K-30K  █████████  24 (48.0%)
   30K-50K  ██  7 (14.0%)
```

## 技术栈

- Python 3.10+
- requests + BeautifulSoup4（网页解析）
- matplotlib（数据可视化）
- lxml（HTML解析器）

## 作者

[yunzhengmengze](https://github.com/yunzhengmengze)
