#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
网站内容爬虫工具
支持命令行参数配置，可爬取页面标题、正文、内部链接和发布时间
"""

import argparse
import logging
import time
import re
import json
import csv
from urllib.parse import urlparse, urljoin
from datetime import datetime
from typing import Dict, List, Set, Optional, Any

import requests
from bs4 import BeautifulSoup
from dateutil.parser import parse as parse_date
import colorlog


class CrawlerConfig:
    """爬虫配置类"""
    def __init__(self,
                 target_url: str,
                 max_depth: int = 2,
                 request_interval: float = 1.0,
                 same_domain_only: bool = True,
                 export_format: str = 'json',
                 timeout: int = 10,
                 user_agent: str = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'):
        self.target_url = target_url
        self.max_depth = max_depth
        self.request_interval = request_interval
        self.same_domain_only = same_domain_only
        self.export_format = export_format.lower()
        self.timeout = timeout
        self.user_agent = user_agent
        self.target_domain = urlparse(target_url).netloc


class CrawlerLogger:
    """日志配置类"""
    @staticmethod
    def setup_logger(level: int = logging.INFO) -> logging.Logger:
        """配置彩色日志输出"""
        logger = logging.getLogger('web_crawler')
        logger.setLevel(level)
        logger.propagate = False

        if logger.handlers:
            return logger

        handler = colorlog.StreamHandler()
        handler.setFormatter(colorlog.ColoredFormatter(
            '%(log_color)s[%(asctime)s] %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S',
            log_colors={
                'DEBUG': 'cyan',
                'INFO': 'green',
                'WARNING': 'yellow',
                'ERROR': 'red',
                'CRITICAL': 'red,bg_white',
            }
        ))
        logger.addHandler(handler)
        return logger


class URLManager:
    """URL管理器，负责URL去重和管理"""
    def __init__(self):
        self.visited_urls: Set[str] = set()
        self.url_queue: List[tuple[str, int]] = []  # (url, depth)

    def add_url(self, url: str, depth: int) -> bool:
        """添加URL到队列，返回是否成功"""
        normalized_url = self._normalize_url(url)
        if normalized_url not in self.visited_urls:
            self.url_queue.append((normalized_url, depth))
            return True
        return False

    def get_next_url(self) -> Optional[tuple[str, int]]:
        """获取下一个要爬取的URL"""
        if self.url_queue:
            url, depth = self.url_queue.pop(0)
            self.visited_urls.add(url)
            return url, depth
        return None

    def has_more_urls(self) -> bool:
        """检查是否还有未爬取的URL"""
        return len(self.url_queue) > 0

    def _normalize_url(self, url: str) -> str:
        """标准化URL，去除片段标识符"""
        parsed = urlparse(url)
        return parsed._replace(fragment='').geturl()

    def is_visited(self, url: str) -> bool:
        """检查URL是否已访问"""
        return self._normalize_url(url) in self.visited_urls


class PageParser:
    """页面解析器，负责解析HTML内容"""
    def __init__(self, config: CrawlerConfig):
        self.config = config
        self.logger = logging.getLogger('web_crawler')

    def parse(self, html: str, url: str) -> Dict[str, Any]:
        """解析页面内容"""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            return {
                'url': url,
                'title': self._extract_title(soup),
                'content': self._extract_content(soup),
                'internal_links': self._extract_internal_links(soup, url),
                'publish_time': self._extract_publish_time(soup, html),
                'crawl_time': datetime.now().isoformat()
            }
        except Exception as e:
            self.logger.error(f"解析页面失败 {url}: {str(e)}")
            raise

    def _extract_title(self, soup: BeautifulSoup) -> str:
        """提取页面标题"""
        title_tag = soup.title
        if title_tag and title_tag.string:
            return title_tag.string.strip()
        return ''

    def _extract_content(self, soup: BeautifulSoup) -> str:
        """提取页面正文文本"""
        for unwanted in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
            unwanted.decompose()

        content_tags = soup.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'article', 'main'])
        content = []
        for tag in content_tags:
            text = tag.get_text(strip=True)
            if text and len(text) > 10:
                content.append(text)
        return '\n'.join(content)[:5000]

    def _extract_internal_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """提取页面中的内部链接"""
        links = set()
        for a_tag in soup.find_all('a', href=True):
            href = a_tag['href']
            absolute_url = urljoin(base_url, href)
            parsed_url = urlparse(absolute_url)

            if not parsed_url.scheme or not parsed_url.netloc:
                continue

            if parsed_url.scheme not in ['http', 'https']:
                continue

            if self.config.same_domain_only and parsed_url.netloc != self.config.target_domain:
                continue

            normalized_url = URLManager._normalize_url(None, absolute_url)
            links.add(normalized_url)
        return list(links)

    def _extract_publish_time(self, soup: BeautifulSoup, html: str) -> Optional[str]:
        """尝试提取页面发布时间"""
        meta_patterns = [
            {'name': 'publish_date'},
            {'property': 'article:published_time'},
            {'name': 'pubdate'},
            {'name': 'date'},
        ]

        for pattern in meta_patterns:
            meta_tag = soup.find('meta', pattern)
            if meta_tag and meta_tag.get('content'):
                try:
                    return parse_date(meta_tag['content']).isoformat()
                except:
                    pass

        time_tags = soup.find_all('time')
        for time_tag in time_tags:
            if time_tag.get('datetime'):
                try:
                    return parse_date(time_tag['datetime']).isoformat()
                except:
                    pass
            if time_tag.string:
                try:
                    return parse_date(time_tag.string).isoformat()
                except:
                    pass

        date_regex = r'\b(?:19|20)\d{2}[-/](?:0[1-9]|1[0-2])[-/](?:0[1-9]|[12]\d|3[01])\b'
        matches = re.search(date_regex, html)
        if matches:
            try:
                return parse_date(matches.group()).isoformat()
            except:
                pass
        return None


class DataExporter:
    """数据导出器，支持JSON和CSV格式"""
    def __init__(self, export_format: str):
        self.export_format = export_format
        self.logger = logging.getLogger('web_crawler')

    def export(self, data: List[Dict[str, Any]], output_path: str) -> None:
        """导出数据到文件"""
        try:
            if self.export_format == 'json':
                self._export_json(data, output_path)
            elif self.export_format == 'csv':
                self._export_csv(data, output_path)
            else:
                raise ValueError(f"不支持的导出格式: {self.export_format}")
            self.logger.info(f"数据已成功导出到: {output_path}")
        except PermissionError:
            self.logger.error(f"无法写入文件 {output_path}: 权限被拒绝")
            raise
        except Exception as e:
            self.logger.error(f"导出数据失败: {str(e)}")
            raise

    def _export_json(self, data: List[Dict[str, Any]], output_path: str) -> None:
        """导出为JSON格式"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump({
                'crawl_info': {
                    'total_pages': len(data),
                    'export_time': datetime.now().isoformat()
                },
                'pages': data
            }, f, ensure_ascii=False, indent=2)

    def _export_csv(self, data: List[Dict[str, Any]], output_path: str) -> None:
        """导出为CSV格式"""
        if not data:
            self.logger.warning("没有数据可导出")
            return

        fieldnames = ['url', 'title', 'content', 'internal_links', 'publish_time', 'crawl_time']
        with open(output_path, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            for item in data:
                row = item.copy()
                row['internal_links'] = '|'.join(row['internal_links'])
                writer.writerow(row)


class WebCrawler:
    """主爬虫类"""
    def __init__(self, config: CrawlerConfig):
        self.config = config
        self.logger = CrawlerLogger.setup_logger()
        self.url_manager = URLManager()
        self.page_parser = PageParser(config)
        self.exporter = DataExporter(config.export_format)
        self.results: List[Dict[str, Any]] = []
        self.session = self._init_session()

    def _init_session(self) -> requests.Session:
        """初始化请求会话"""
        session = requests.Session()
        session.headers.update({
            'User-Agent': self.config.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
        })
        return session

    def crawl(self) -> None:
        """开始爬取"""
        self.logger.info(f"开始爬取: {self.config.target_url}")
        self.logger.info(f"最大深度: {self.config.max_depth}, 同域名限制: {self.config.same_domain_only}")
        self.url_manager.add_url(self.config.target_url, 0)
        while self.url_manager.has_more_urls():
            url_depth = self.url_manager.get_next_url()
            if not url_depth:
                break
            url, current_depth = url_depth
            if current_depth > self.config.max_depth:
                self.logger.debug(f"跳过 {url} - 超出最大深度限制")
                continue
            try:
                html = self._fetch_page(url)
                if not html:
                    continue
                page_data = self.page_parser.parse(html, url)
                self.results.append(page_data)
                self.logger.info(f"成功爬取 [{current_depth}/{self.config.max_depth}]: {url}")
                if current_depth < self.config.max_depth:
                    for link in page_data['internal_links']:
                        if not self.url_manager.is_visited(link):
                            self.url_manager.add_url(link, current_depth + 1)
                time.sleep(self.config.request_interval)
            except Exception as e:
                self.logger.error(f"爬取失败 {url}: {str(e)}")
                continue
        self.logger.info(f"爬取完成! 共爬取 {len(self.results)} 个页面")

    def _fetch_page(self, url: str) -> Optional[str]:
        """获取页面内容"""
        try:
            response = self.session.get(url, timeout=self.config.timeout, allow_redirects=True)
            response.raise_for_status()
            if 'text/html' not in response.headers.get('content-type', ''):
                self.logger.debug(f"跳过非HTML内容: {url}")
                return None
            response.encoding = response.apparent_encoding or 'utf-8'
            return response.text
        except requests.exceptions.Timeout:
            self.logger.error(f"请求超时: {url}")
        except requests.exceptions.ConnectionError:
            self.logger.error(f"连接错误: {url}")
        except requests.exceptions.HTTPError as e:
            self.logger.error(f"HTTP错误 {response.status_code if 'response' in locals() else '?'}: {url}")
        except Exception as e:
            self.logger.error(f"获取页面失败 {url}: {str(e)}")
        return None

    def save_results(self, output_file: Optional[str] = None) -> str:
        """保存爬取结果"""
        if not output_file:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_file = f'crawl_result_{timestamp}.{self.config.export_format}'
        self.exporter.export(self.results, output_file)
        return output_file


def main():
    """主函数，处理命令行参数"""
    parser = argparse.ArgumentParser(
        description='网站内容爬虫工具 - 支持爬取页面标题、正文、内部链接和发布时间',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  python web_crawler.py https://example.com -d 2 -i 1 -s -f json
  python web_crawler.py https://news.example.com --depth 3 --interval 2 --no-same-domain --format csv
        """
    )
    parser.add_argument('target_url', help='目标网站URL (必须以http://或https://开头)')
    parser.add_argument('-d', '--depth', type=int, default=2, help='最大爬取深度 (默认: 2)')
    parser.add_argument('-i', '--interval', type=float, default=1.0, help='请求间隔(秒) (默认: 1.0)')
    parser.add_argument('-s', '--same-domain', action='store_true', default=True, help='仅爬取同域名 (默认: True)')
    parser.add_argument('--no-same-domain', action='store_false', dest='same_domain', help='允许爬取外部域名')
    parser.add_argument('-f', '--format', choices=['json', 'csv'], default='json', help='导出格式 (默认: json)')
    parser.add_argument('-t', '--timeout', type=int, default=10, help='请求超时(秒) (默认: 10)')
    parser.add_argument('-o', '--output', help='输出文件路径 (可选)')
    parser.add_argument('-u', '--user-agent', help='自定义User-Agent')
    parser.add_argument('-v', '--verbose', action='store_true', help='启用详细日志输出')
    args = parser.parse_args()

    if not (args.target_url.startswith('http://') or args.target_url.startswith('https://')):
        parser.error('目标URL必须以http://或https://开头')

    if args.verbose:
        logging.getLogger('web_crawler').setLevel(logging.DEBUG)

    try:
        config = CrawlerConfig(
            target_url=args.target_url,
            max_depth=args.depth,
            request_interval=args.interval,
            same_domain_only=args.same_domain,
            export_format=args.format,
            timeout=args.timeout,
            user_agent=args.user_agent or 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )
        crawler = WebCrawler(config)
        crawler.crawl()
        crawler.save_results(args.output)
    except Exception as e:
        logging.getLogger('web_crawler').critical(f"程序执行失败: {str(e)}", exc_info=True)
        exit(1)


if __name__ == '__main__':
    main()
