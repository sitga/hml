# 网站内容爬虫工具

一个功能强大的网站内容爬虫工具，使用Python+BeautifulSoup4开发，支持自定义爬取深度、请求间隔、域名限制等功能。

## 功能特性

- ✅ **命令行参数配置**：目标URL、爬取深度、请求间隔、域名限制、导出格式
- ✅ **爬取内容**：页面标题、正文文本、内部链接、发布时间（自动识别）
- ✅ **自动URL去重**：避免重复爬取相同页面
- ✅ **递归爬取**：支持多层深度爬取
- ✅ **自定义请求头**：可设置User-Agent等请求头
- ✅ **超时控制**：防止请求长时间挂起
- ✅ **异常处理**：网络错误、解析失败、文件写入权限问题等
- ✅ **多种导出格式**：支持JSON和CSV格式
- ✅ **彩色日志输出**：清晰的运行状态显示
- ✅ **模块化设计**：易于扩展和维护

## 依赖安装

```bash
pip install -r requirements.txt
```

## 使用方法

### 基本使用

```bash
python web_crawler.py https://example.com
```

### 自定义参数

```bash
# 爬取深度3层，请求间隔2秒，仅同域名，导出为JSON
python web_crawler.py https://example.com -d 3 -i 2 -s -f json

# 爬取深度2层，允许跨域名，导出为CSV
python web_crawler.py https://example.com --depth 2 --no-same-domain --format csv

# 自定义输出文件路径
python web_crawler.py https://example.com -o output.json

# 启用详细日志
python web_crawler.py https://example.com -v

# 自定义User-Agent
python web_crawler.py https://example.com -u "Mozilla/5.0 (Windows NT 10.0; Win64; x64)..."
```

### 参数说明

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `target_url` | - | 目标网站URL（必须以http://或https://开头） | 必填 |
| `--depth` | `-d` | 最大爬取深度 | 2 |
| `--interval` | `-i` | 请求间隔（秒） | 1.0 |
| `--same-domain` | `-s` | 仅爬取同域名 | True |
| `--no-same-domain` | - | 允许爬取外部域名 | - |
| `--format` | `-f` | 导出格式（json/csv） | json |
| `--timeout` | `-t` | 请求超时（秒） | 10 |
| `--output` | `-o` | 输出文件路径 | 自动生成 |
| `--user-agent` | `-u` | 自定义User-Agent | Chrome 120 |
| `--verbose` | `-v` | 启用详细日志输出 | False |

## 输出格式说明

### JSON格式

```json
{
  "crawl_info": {
    "total_pages": 10,
    "export_time": "2024-01-01T12:00:00"
  },
  "pages": [
    {
      "url": "https://example.com",
      "title": "页面标题",
      "content": "页面正文内容...",
      "internal_links": ["https://example.com/page1", "..."],
      "publish_time": "2024-01-01T10:00:00",
      "crawl_time": "2024-01-01T12:00:00"
    }
  ]
}
```

### CSV格式

CSV文件包含以下列：
- url: 页面URL
- title: 页面标题
- content: 页面正文
- internal_links: 内部链接（用|分隔）
- publish_time: 发布时间
- crawl_time: 爬取时间

## 项目结构

```
web_crawler/
├── web_crawler.py    # 主程序
├── requirements.txt  # 依赖清单
└── README.md         # 使用说明
```

## 模块说明

- **CrawlerConfig**: 爬虫配置类，存储所有配置参数
- **CrawlerLogger**: 日志配置类，提供彩色日志输出
- **URLManager**: URL管理器，负责URL去重和队列管理
- **PageParser**: 页面解析器，提取标题、内容、链接和发布时间
- **DataExporter**: 数据导出器，支持JSON和CSV格式
- **WebCrawler**: 主爬虫类，协调各个模块完成爬取任务

## 注意事项

1. 请遵守目标网站的`robots.txt`规则和使用条款
2. 建议设置合理的请求间隔，避免对目标网站造成过大压力
3. 爬取大量数据时建议使用代理IP
4. 某些网站可能有反爬虫机制，可能需要额外处理

## 许可证

MIT
