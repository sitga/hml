# 网站内容爬虫工具

一个基于 Python + BeautifulSoup4 开发的网站内容爬虫工具，支持递归爬取、URL去重、多种导出格式。

## 功能特性

- **递归爬取**: 支持多深度递归爬取网站页面
- **URL去重**: 自动对已访问的URL进行去重处理
- **同域名限制**: 可选择仅爬取同域名下的页面
- **多种导出格式**: 支持 JSON 和 CSV 两种导出格式
- **请求头自定义**: 支持自定义HTTP请求头
- **超时控制**: 可设置请求超时时间
- **请求间隔**: 可设置请求间隔时间，避免对目标服务器造成过大压力
- **完善日志**: 支持控制台日志和文件日志输出
- **异常处理**: 完善的网络错误、解析失败、文件写入权限问题处理

## 爬取内容

- 页面标题
- 正文文本
- 所有内部链接
- 发布时间（若存在）

## 项目结构

```
hml/
├── cli.py              # 命令行接口模块
├── crawler.py          # 核心爬虫模块
├── exporter.py         # 数据导出模块
├── utils.py            # 工具函数模块
├── requirements.txt    # 依赖清单
└── README.md           # 使用说明
```

## 安装

### 1. 克隆或下载项目

```bash
cd hml
```

### 2. 创建虚拟环境（推荐）

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/macOS
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 基本用法

```bash
python cli.py <URL> [选项]
```

### 命令行参数

| 参数 | 简写 | 说明 | 默认值 |
|------|------|------|--------|
| `url` | - | 目标网站URL（必须以http://或https://开头） | 必填 |
| `--depth` | `-d` | 爬取深度 | 1 |
| `--delay` | - | 请求间隔时间（秒） | 1.0 |
| `--same-domain` | - | 仅爬取同域名下的页面 | 启用 |
| `--allow-external` | - | 允许爬取外部域名页面 | 禁用 |
| `--format` | `-f` | 导出格式（json/csv） | json |
| `--output` | `-o` | 输出文件名前缀 | crawl_results |
| `--output-dir` | - | 输出目录 | output |
| `--header` | `-H` | 自定义请求头，格式: "Key: Value" | - |
| `--timeout` | - | 请求超时时间（秒） | 30 |
| `--verbose` | `-v` | 显示详细调试信息 | 禁用 |
| `--log-file` | - | 日志输出文件路径 | - |
| `--version` | - | 显示版本信息 | - |

### 使用示例

#### 1. 基本爬取

```bash
python cli.py https://example.com
```

#### 2. 指定爬取深度和导出格式

```bash
python cli.py https://example.com -d 2 -f json
```

#### 3. 设置请求间隔和超时时间

```bash
python cli.py https://example.com -d 3 --delay 2.0 --timeout 60
```

#### 4. 允许爬取外部域名

```bash
python cli.py https://example.com -d 2 --allow-external
```

#### 5. 自定义请求头

```bash
python cli.py https://example.com -d 2 -H "Cookie: session=abc" -H "Authorization: Bearer token"
```

#### 6. 输出CSV格式并指定文件名

```bash
python cli.py https://example.com -d 1 -f csv -o my_results
```

#### 7. 开启详细日志

```bash
python cli.py https://example.com -d 2 --verbose
```

#### 8. 保存日志到文件

```bash
python cli.py https://example.com -d 2 --log-file crawler.log
```

### 查看帮助信息

```bash
python cli.py --help
```

## 输出说明

### JSON 格式输出

```json
[
  {
    "url": "https://example.com/page1",
    "title": "页面标题",
    "content": "页面正文内容...",
    "publish_time": "2024-01-15 10:30:00",
    "internal_links": [
      "https://example.com/page2",
      "https://example.com/page3"
    ],
    "crawl_time": "2024-01-20 14:25:30",
    "depth": 0
  }
]
```

### CSV 格式输出

| 字段 | 说明 |
|------|------|
| url | 页面URL |
| title | 页面标题 |
| content | 页面正文 |
| publish_time | 发布时间 |
| internal_links | 内部链接（换行分隔） |
| crawl_time | 爬取时间 |
| depth | 爬取深度 |

### 爬取摘要文件

程序会自动生成一个爬取摘要文件（`*_summary_*.json`），包含以下信息：

- 起始URL
- 最大深度
- 总页面数
- 成功/失败/跳过数量
- 开始/结束时间
- 输出文件路径

## 异常处理

程序对以下异常进行了完善的处理：

1. **网络错误**: 连接超时、DNS解析失败、连接被拒绝等
2. **HTTP错误**: 404、500等各种HTTP状态码错误
3. **解析失败**: HTML解析异常、编码问题等
4. **文件写入权限**: 输出目录创建失败、文件写入权限不足等

## 注意事项

1. 请遵守目标网站的 `robots.txt` 规则
2. 合理设置请求间隔，避免对目标服务器造成过大压力
3. 爬取深度不宜过大，建议控制在3以内
4. 部分网站可能有反爬机制，请合理使用

## 依赖说明

- **requests**: HTTP请求库，用于发送网络请求
- **beautifulsoup4**: HTML/XML解析库，用于解析页面内容

## 许可证

MIT License
