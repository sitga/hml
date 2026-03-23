import time
import logging
import re
from typing import Set, Dict, List, Any, Optional
from urllib.parse import urlparse
from datetime import datetime

import requests
from bs4 import BeautifulSoup

from utils import (
    normalize_url, 
    is_same_domain, 
    extract_publish_time, 
    clean_text, 
    extract_internal_links,
    get_domain
)

logger = logging.getLogger(__name__)


class WebCrawler:
    def __init__(
        self,
        start_url: str,
        max_depth: int = 1,
        delay: float = 1.0,
        same_domain_only: bool = True,
        timeout: int = 30,
        headers: Optional[Dict[str, str]] = None
    ):
        self.start_url = start_url
        self.max_depth = max_depth
        self.delay = delay
        self.same_domain_only = same_domain_only
        self.timeout = timeout
        
        self.default_headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
        }
        
        if headers:
            self.default_headers.update(headers)
        
        self.visited_urls: Set[str] = set()
        self.results: List[Dict[str, Any]] = []
        self.stats = {
            'total_pages': 0,
            'successful': 0,
            'failed': 0,
            'skipped': 0,
            'start_time': None,
            'end_time': None,
            'start_url': start_url,
            'max_depth': max_depth
        }
        
        self.session = requests.Session()
        self.session.headers.update(self.default_headers)
    
    def crawl(self) -> List[Dict[str, Any]]:
        logger.info(f"开始爬取: {self.start_url}")
        logger.info(f"最大深度: {self.max_depth}, 请求间隔: {self.delay}秒, 仅同域名: {self.same_domain_only}")
        
        self.stats['start_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        try:
            self._crawl_page(self.start_url, depth=0)
        except KeyboardInterrupt:
            logger.warning("用户中断爬取")
        except Exception as e:
            logger.error(f"爬取过程中发生错误: {e}")
        finally:
            self.stats['end_time'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            self.stats['total_pages'] = len(self.visited_urls)
            self._log_summary()
        
        return self.results
    
    def _crawl_page(self, url: str, depth: int):
        normalized_url = normalize_url(url, self.start_url)
        if not normalized_url:
            return
        
        if normalized_url in self.visited_urls:
            logger.debug(f"跳过已访问URL: {normalized_url}")
            self.stats['skipped'] += 1
            return
        
        if depth > self.max_depth:
            logger.debug(f"达到最大深度 {self.max_depth}, 跳过: {normalized_url}")
            return
        
        if self.same_domain_only and not is_same_domain(normalized_url, self.start_url):
            logger.debug(f"跳过非同域名URL: {normalized_url}")
            return
        
        self.visited_urls.add(normalized_url)
        
        logger.info(f"[深度 {depth}/{self.max_depth}] 正在爬取: {normalized_url}")
        
        try:
            page_data = self._fetch_page(normalized_url)
            
            if page_data:
                page_data['depth'] = depth
                self.results.append(page_data)
                self.stats['successful'] += 1
                
                if depth < self.max_depth:
                    for link in page_data.get('internal_links', []):
                        if link not in self.visited_urls:
                            time.sleep(self.delay)
                            self._crawl_page(link, depth + 1)
            else:
                self.stats['failed'] += 1
                
        except Exception as e:
            logger.error(f"爬取页面失败 {normalized_url}: {e}")
            self.stats['failed'] += 1
    
    def _fetch_page(self, url: str) -> Optional[Dict[str, Any]]:
        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            content_type = response.headers.get('Content-Type', '')
            if 'text/html' not in content_type:
                logger.debug(f"跳过非HTML页面: {url} (Content-Type: {content_type})")
                return None
            
            response.encoding = response.apparent_encoding or 'utf-8'
            
        except requests.exceptions.Timeout:
            logger.error(f"请求超时: {url}")
            return None
        except requests.exceptions.ConnectionError as e:
            logger.error(f"连接错误: {url} - {e}")
            return None
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP错误: {url} - {e}")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"请求异常: {url} - {e}")
            return None
        
        try:
            soup = BeautifulSoup(response.text, 'html.parser')
            return self._parse_page(url, soup)
        except Exception as e:
            logger.error(f"解析页面失败: {url} - {e}")
            return None
    
    def _parse_page(self, url: str, soup: BeautifulSoup) -> Dict[str, Any]:
        title = self._extract_title(soup)
        content = self._extract_content(soup)
        publish_time = extract_publish_time(soup)
        internal_links = extract_internal_links(soup, url, self.same_domain_only)
        
        page_data = {
            'url': url,
            'title': title,
            'content': content,
            'publish_time': publish_time,
            'internal_links': list(internal_links),
            'crawl_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'depth': 0
        }
        
        return page_data
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        title = None
        
        if soup.title and soup.title.string:
            title = soup.title.string.strip()
        
        if not title:
            h1 = soup.find('h1')
            if h1:
                title = h1.get_text(strip=True)
        
        if not title:
            meta_title = soup.find('meta', property='og:title')
            if meta_title and meta_title.get('content'):
                title = meta_title['content'].strip()
        
        return clean_text(title) if title else ""
    
    def _extract_content(self, soup: BeautifulSoup) -> str:
        for tag in soup(['script', 'style', 'nav', 'header', 'footer', 'aside', 'iframe', 'noscript']):
            tag.decompose()
        
        content_selectors = [
            'article',
            '[class*="content"]',
            '[class*="article"]',
            '[class*="post"]',
            '[class*="main-content"]',
            '[class*="entry-content"]',
            'main',
            '.main',
            '#content',
            '#main',
        ]
        
        content_parts = []
        
        for selector in content_selectors:
            elements = soup.select(selector)
            for element in elements:
                text = element.get_text(separator=' ', strip=True)
                if len(text) > 100:
                    content_parts.append(text)
        
        if content_parts:
            longest = max(content_parts, key=len)
            return clean_text(longest)
        
        body = soup.find('body')
        if body:
            text = body.get_text(separator=' ', strip=True)
            return clean_text(text)
        
        return ""
    
    def _log_summary(self):
        logger.info("=" * 60)
        logger.info("爬取摘要:")
        logger.info(f"  起始URL: {self.stats['start_url']}")
        logger.info(f"  最大深度: {self.stats['max_depth']}")
        logger.info(f"  总页面数: {self.stats['total_pages']}")
        logger.info(f"  成功: {self.stats['successful']}")
        logger.info(f"  失败: {self.stats['failed']}")
        logger.info(f"  跳过: {self.stats['skipped']}")
        logger.info(f"  开始时间: {self.stats['start_time']}")
        logger.info(f"  结束时间: {self.stats['end_time']}")
        logger.info("=" * 60)
    
    def get_stats(self) -> Dict[str, Any]:
        return self.stats
    
    def close(self):
        self.session.close()
        logger.info("爬虫会话已关闭")
