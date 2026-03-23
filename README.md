# Web Crawler - 网站内容爬虫工具

一个基于 Python + BeautifulSoup4 开发的网站内容爬虫工具，支持递归爬取、自动去重、多种格式导出等功能。

## 功能特性

- **命令行参数支持**：目标URL、爬取深度、请求间隔、同域名限制、导出格式
- **爬取内容**：页面标题、正文文本、所有内部链接、发布时间（若存在）
- **核心功能**：自动URL去重、递归爬取、请求头自定义、超时控制
- **异常处理**：网络错误、解析失败、文件写入权限问题
- **模块化设计**：清晰的代码结构，易于扩展和维护
- **日志输出**：详细的日志记录，支持文件和控制台输出

## 项目结构

```
webcrawler/
├── __init__.py      # 包初始化
├── __main__.py      # 模块入口（python -m webcrawler）
├── cli.py           # 命令行参数解析
├── spider.py        # 爬虫核心模块
├── exporter.py      # 数据导出模块
└── logger.py        # 日志配置模块

main.py              # 入口脚本
requirements.txt     # 依赖清单
README.md           # 使用说明
```

## 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 基础用法

```bash
# 爬取指定URL，深度为2（默认）
python -m webcrawler https://example.com

# 或使用入口脚本
python main.py https://example.com
```

### 完整参数示例

```bash
python -m webcrawler https://example.com \
  --depth 3 \
  --delay 2 \
  --same-domain \
  --format json \
  --output ./results \
  --timeout 30 \
  --log-level INFO
```

### 命令行参数说明

| 参数 | 简写 | 默认值 | 说明 |
|------|------|--------|------|
| `url` | - | 必需 | 目标网站URL |
| `--depth` | `-d` | 2 | 爬取深度（0表示只爬取起始页面） |
| `--delay` | - | 1.0 | 请求间隔时间（秒） |
| `--same-domain` | - | True | 仅爬取同域名页面 |
| `--no-same-domain` | - | False | 允许爬取不同域名页面 |
| `--format` | `-f` | json | 导出格式：json、csv、both |
| `--output` | `-o` | output | 输出目录路径 |
| `--timeout` | `-t` | 30 | 请求超时时间（秒） |
| `--retries` | - | 3 | 请求失败最大重试次数 |
| `--user-agent` | - | None | 自定义User-Agent |
| `--log-level` | - | INFO | 日志级别：DEBUG、INFO、WARNING、ERROR |
| `--log-file` | - | None | 日志文件路径 |
| `--version` | `-v` | - | 显示版本信息 |
| `--help` | `-h` | - | 显示帮助信息 |

### 使用示例

#### 1. 基础爬取
```bash
python -m webcrawler https://docs.python.org
```

#### 2. 深度爬取并导出为CSV
```bash
python -m webcrawler https://docs.python.org \
  --depth 3 \
  --format csv \
  --output ./python_docs
```

#### 3. 同时导出JSON和CSV
```bash
python -m webcrawler https://example.com \
  --format both \
  --output ./results
```

#### 4. 自定义请求头和日志
```bash
python -m webcrawler https://example.com \
  --user-agent "Mozilla/5.0 (Custom Bot)" \
  --log-level DEBUG \
  --log-file crawl.log
```

#### 5. 快速爬取（减少延迟）
```bash
python -m webcrawler https://example.com \
  --delay 0.5 \
  --timeout 10 \
  --retries 2
```

## 输出文件

### JSON格式
包含完整的爬取数据，包括：
- URL
- 页面标题
- 正文内容
- 内部链接列表
- 发布时间
- 爬取时间
- HTTP状态码

### CSV格式
表格格式，包含：
- URL
- 标题
- 内容（前5000字符）
- 链接数量
- 发布时间
- 爬取时间
- 状态码
- 错误信息

### 统计信息
每次爬取后会生成统计文件，包含：
- 总页面数
- 成功/失败数量
- 发现的链接总数
- 唯一URL数量

## 代码示例

### 作为库使用

```python
from webcrawler.spider import WebSpider
from webcrawler.exporter import DataExporter

# 创建爬虫实例
spider = WebSpider(
    start_url="https://example.com",
    max_depth=2,
    delay=1.0,
    same_domain=True
)

# 开始爬取
results = spider.crawl()

# 导出数据
exporter = DataExporter(output_dir="./output")
exporter.export_json(results)

# 获取统计
stats = spider.get_stats()
print(f"爬取完成: {stats['successful']}/{stats['total_pages']}")
```

## 日志级别

- **DEBUG**: 详细的调试信息
- **INFO**: 一般信息（默认）
- **WARNING**: 警告信息
- **ERROR**: 错误信息
- **CRITICAL**: 严重错误

## 异常处理

工具已内置处理以下异常：
- 网络连接错误（自动重试）
- 请求超时（自动重试）
- HTTP错误（记录并跳过）
- HTML解析错误（记录并跳过）
- 文件写入权限错误（提示用户）

## 注意事项

1. **尊重robots.txt**: 爬取前请检查目标网站的robots.txt文件
2. **合理设置延迟**: 避免对目标网站造成过大压力
3. **遵守法律法规**: 仅爬取公开可访问的内容
4. **数据隐私**: 妥善处理爬取的数据，遵守隐私保护法规

## 许可证

MIT License

## 更新日志

### v1.0.0
- 初始版本发布
- 支持递归爬取
- 支持JSON/CSV导出
- 完整的命令行接口
- 完善的日志系统
