"""
爬虫核心模块
"""
import time
import re
from urllib.parse import urljoin, urlparse
from typing import Set, List, Dict, Optional
from dataclasses import dataclass, field

import requests
from bs4 import BeautifulSoup

from .logger import get_logger

logger = get_logger()


@dataclass
class CrawlResult:
    """爬取结果数据类"""
    url: str
    title: str = ""
    content: str = ""
    links: List[str] = field(default_factory=list)
    publish_time: str = ""
    crawl_time: str = field(default_factory=lambda: time.strftime("%Y-%m-%d %H:%M:%S"))
    status_code: int = 0
    error_message: str = ""


class WebSpider:
    """
    网站内容爬虫类
    
    功能特性：
    - 递归爬取指定深度的页面
    - 自动URL去重
    - 支持请求头自定义
    - 超时控制
    - 请求间隔控制
    - 同域名限制
    """
    
    def __init__(
        self,
        start_url: str,
        max_depth: int = 2,
        delay: float = 1.0,
        same_domain: bool = True,
        headers: Optional[Dict[str, str]] = None,
        timeout: int = 30,
        max_retries: int = 3
    ):
        """
        初始化爬虫
        
        Args:
            start_url: 起始URL
            max_depth: 最大爬取深度
            delay: 请求间隔（秒）
            same_domain: 是否仅爬取同域名页面
            headers: 自定义请求头
            timeout: 请求超时时间（秒）
            max_retries: 最大重试次数
        """
        self.start_url = start_url
        self.max_depth = max_depth
        self.delay = delay
        self.same_domain = same_domain
        self.timeout = timeout
        self.max_retries = max_retries
        
        # 解析起始URL的域名
        parsed = urlparse(start_url)
        self.base_domain = parsed.netloc
        self.base_url = f"{parsed.scheme}://{parsed.netloc}"
        
        # URL去重集合
        self.visited_urls: Set[str] = set()
        
        # 默认请求头
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
                         '(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
        }
        
        # 更新自定义请求头
        if headers:
            self.headers.update(headers)
        
        # 爬取结果列表
        self.results: List[CrawlResult] = []
        
        logger.info(f"爬虫初始化完成: {start_url}")
        logger.info(f"配置: 深度={max_depth}, 延迟={delay}s, 同域名={same_domain}, 超时={timeout}s")
    
    def _is_same_domain(self, url: str) -> bool:
        """检查URL是否与起始URL同域名"""
        try:
            parsed = urlparse(url)
            return parsed.netloc == self.base_domain
        except Exception:
            return False
    
    def _normalize_url(self, url: str) -> str:
        """规范化URL"""
        # 移除URL中的锚点
        url = url.split('#')[0]
        # 移除末尾的斜杠
        url = url.rstrip('/')
        return url
    
    def _extract_links(self, soup: BeautifulSoup, base_url: str) -> List[str]:
        """
        从页面中提取所有内部链接
        
        Args:
            soup: BeautifulSoup对象
            base_url: 基础URL
        
        Returns:
            链接列表
        """
        links = []
        
        for tag in soup.find_all('a', href=True):
            href = tag['href'].strip()
            
            # 跳过空链接、javascript链接、mailto链接
            if not href or href.startswith(('javascript:', 'mailto:', 'tel:', 'data:')):
                continue
            
            # 转换为绝对URL
            absolute_url = urljoin(base_url, href)
            
            # 规范化URL
            absolute_url = self._normalize_url(absolute_url)
            
            # 仅保留HTTP/HTTPS链接
            if absolute_url.startswith(('http://', 'https://')):
                # 如果设置了同域名限制，检查域名
                if self.same_domain and not self._is_same_domain(absolute_url):
                    continue
                links.append(absolute_url)
        
        return list(set(links))  # 去重
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """提取页面标题"""
        # 尝试多种方式获取标题
        title = ""
        
        # 1. 标准title标签
        if soup.title and soup.title.string:
            title = soup.title.string.strip()
        
        # 2. Open Graph标题
        if not title:
            og_title = soup.find('meta', property='og:title')
            if og_title and og_title.get('content'):
                title = og_title['content'].strip()
        
        # 3. h1标签
        if not title:
            h1 = soup.find('h1')
            if h1:
                title = h1.get_text(strip=True)
        
        return title
    
    def _extract_content(self, soup: BeautifulSoup) -> str:
        """
        提取页面正文内容
        
        使用多种策略提取正文：
        1. 查找article或main标签
        2. 查找包含最多文本的div
        3. 移除脚本和样式标签后获取body文本
        """
        # 移除不需要的标签
        for tag in soup(['script', 'style', 'nav', 'header', 'footer', 'aside', 'noscript']):
            tag.decompose()
        
        content = ""
        
        # 策略1: 查找article标签
        article = soup.find('article')
        if article:
            content = article.get_text(separator='\n', strip=True)
        
        # 策略2: 查找main标签
        if not content:
            main = soup.find('main')
            if main:
                content = main.get_text(separator='\n', strip=True)
        
        # 策略3: 查找class或id包含content/main/article的div
        if not content:
            content_div = soup.find(['div', 'section'], class_=re.compile('content|main|article|post', re.I))
            if content_div:
                content = content_div.get_text(separator='\n', strip=True)
        
        # 策略4: 获取body文本
        if not content:
            body = soup.find('body')
            if body:
                content = body.get_text(separator='\n', strip=True)
        
        # 清理文本
        content = self._clean_text(content)
        
        return content
    
    def _clean_text(self, text: str) -> str:
        """清理文本内容"""
        # 移除多余空白
        text = re.sub(r'\n\s*\n', '\n\n', text)
        text = re.sub(r'[ \t]+', ' ', text)
        # 移除特殊字符
        text = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f]', '', text)
        return text.strip()
    
    def _extract_publish_time(self, soup: BeautifulSoup) -> str:
        """
        提取发布时间
        
        尝试从多种常见格式中提取
        """
        publish_time = ""
        
        # 常见的发布时间meta标签
        time_meta_tags = [
            'article:published_time',
            'publishdate',
            'pubdate',
            'datePublished',
            'datepublished',
            'DC.date.issued',
            'date'
        ]
        
        for meta_name in time_meta_tags:
            # 尝试property属性
            meta = soup.find('meta', property=meta_name)
            if meta and meta.get('content'):
                publish_time = meta['content'].strip()
                break
            
            # 尝试name属性
            meta = soup.find('meta', attrs={'name': meta_name})
            if meta and meta.get('content'):
                publish_time = meta['content'].strip()
                break
        
        # 尝试time标签
        if not publish_time:
            time_tag = soup.find('time')
            if time_tag:
                publish_time = time_tag.get('datetime', time_tag.get_text(strip=True))
        
        # 尝试常见的class/id模式
        if not publish_time:
            time_selectors = [
                {'class': re.compile('publish|date|time', re.I)},
                {'id': re.compile('publish|date|time', re.I)}
            ]
            for selector in time_selectors:
                elem = soup.find(['span', 'div', 'p'], selector)
                if elem:
                    text = elem.get_text(strip=True)
                    # 简单的日期格式验证
                    if re.search(r'\d{4}[-/年]\d{1,2}[-/月]', text):
                        publish_time = text
                        break
        
        return publish_time
    
    def _fetch_page(self, url: str) -> Optional[requests.Response]:
        """
        获取页面内容，带重试机制
        
        Args:
            url: 目标URL
        
        Returns:
            Response对象或None
        """
        for attempt in range(self.max_retries):
            try:
                logger.debug(f"请求URL: {url} (尝试 {attempt + 1}/{self.max_retries})")
                
                response = requests.get(
                    url,
                    headers=self.headers,
                    timeout=self.timeout,
                    allow_redirects=True
                )
                
                response.raise_for_status()
                response.encoding = response.apparent_encoding
                
                return response
                
            except requests.exceptions.Timeout:
                logger.warning(f"请求超时: {url}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.delay * (attempt + 1))
                    
            except requests.exceptions.ConnectionError as e:
                logger.warning(f"连接错误: {url} - {str(e)}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.delay * (attempt + 1))
                    
            except requests.exceptions.HTTPError as e:
                logger.error(f"HTTP错误: {url} - {e.response.status_code}")
                return None
                
            except requests.exceptions.RequestException as e:
                logger.error(f"请求异常: {url} - {str(e)}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.delay * (attempt + 1))
        
        return None
    
    def _crawl_page(self, url: str, depth: int) -> CrawlResult:
        """
        爬取单个页面
        
        Args:
            url: 目标URL
            depth: 当前深度
        
        Returns:
            CrawlResult对象
        """
        result = CrawlResult(url=url)
        
        # 检查是否已访问
        normalized_url = self._normalize_url(url)
        if normalized_url in self.visited_urls:
            logger.debug(f"跳过已访问URL: {url}")
            return result
        
        self.visited_urls.add(normalized_url)
        
        # 请求间隔
        if self.delay > 0:
            time.sleep(self.delay)
        
        # 获取页面
        response = self._fetch_page(url)
        
        if response is None:
            result.error_message = "无法获取页面"
            logger.error(f"爬取失败: {url}")
            return result
        
        result.status_code = response.status_code
        
        try:
            # 解析HTML
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # 提取数据
            result.title = self._extract_title(soup)
            result.content = self._extract_content(soup)
            result.links = self._extract_links(soup, url)
            result.publish_time = self._extract_publish_time(soup)
            
            logger.info(f"成功爬取: {url} - {result.title[:50] if result.title else '无标题'}...")
            
        except Exception as e:
            result.error_message = f"解析错误: {str(e)}"
            logger.error(f"解析页面失败: {url} - {str(e)}")
        
        return result
    
    def crawl(self) -> List[CrawlResult]:
        """
        开始爬取
        
        Returns:
            爬取结果列表
        """
        logger.info("开始爬取...")
        
        # 使用队列进行BFS遍历
        url_queue = [(self.start_url, 0)]  # (url, depth)
        
        while url_queue:
            url, depth = url_queue.pop(0)
            
            # 检查深度限制
            if depth > self.max_depth:
                logger.debug(f"达到最大深度，跳过: {url}")
                continue
            
            # 爬取页面
            result = self._crawl_page(url, depth)
            self.results.append(result)
            
            # 如果不是最后一层，将新链接加入队列
            if depth < self.max_depth:
                for link in result.links:
                    normalized_link = self._normalize_url(link)
                    if normalized_link not in self.visited_urls:
                        url_queue.append((link, depth + 1))
        
        logger.info(f"爬取完成！共爬取 {len(self.results)} 个页面")
        return self.results
    
    def get_stats(self) -> Dict:
        """
        获取爬取统计信息
        
        Returns:
            统计信息字典
        """
        successful = sum(1 for r in self.results if r.status_code == 200)
        failed = len(self.results) - successful
        
        total_links = sum(len(r.links) for r in self.results)
        
        return {
            'total_pages': len(self.results),
            'successful': successful,
            'failed': failed,
            'total_links_found': total_links,
            'unique_urls_crawled': len(self.visited_urls)
        }
