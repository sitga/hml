import re
from urllib.parse import urljoin, urlparse
from datetime import datetime
from typing import Optional, Set


def normalize_url(url: str, base_url: str) -> Optional[str]:
    if not url or not base_url:
        return None
    
    url = url.strip()
    if url.startswith(('javascript:', 'mailto:', 'tel:', 'data:', '#')):
        return None
    
    try:
        full_url = urljoin(base_url, url)
        parsed = urlparse(full_url)
        
        if not parsed.scheme or not parsed.netloc:
            return None
        
        if parsed.scheme not in ('http', 'https'):
            return None
        
        normalized = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"
        if parsed.query:
            normalized += f"?{parsed.query}"
        
        return normalized
    except Exception:
        return None


def is_same_domain(url1: str, url2: str) -> bool:
    try:
        domain1 = urlparse(url1).netloc.lower()
        domain2 = urlparse(url2).netloc.lower()
        
        if domain1.startswith('www.'):
            domain1 = domain1[4:]
        if domain2.startswith('www.'):
            domain2 = domain2[4:]
        
        return domain1 == domain2
    except Exception:
        return False


def extract_publish_time(soup) -> Optional[str]:
    time_selectors = [
        {'tag': 'time', 'attr': 'datetime'},
        {'tag': 'time', 'attr': None},
        {'tag': 'meta', 'attr': 'property', 'value': 'article:published_time'},
        {'tag': 'meta', 'attr': 'property', 'value': 'article:modified_time'},
        {'tag': 'meta', 'attr': 'itemprop', 'value': 'datePublished'},
        {'tag': 'meta', 'attr': 'itemprop', 'value': 'dateModified'},
        {'tag': 'meta', 'attr': 'name', 'value': 'publishdate'},
        {'tag': 'meta', 'attr': 'name', 'value': 'pubdate'},
        {'tag': 'meta', 'attr': 'name', 'value': 'date'},
    ]
    
    for selector in time_selectors:
        if selector.get('value'):
            elements = soup.find_all(selector['tag'], attrs={selector['attr']: selector['value']})
        else:
            elements = soup.find_all(selector['tag'])
        
        for element in elements:
            if selector.get('attr') and selector['attr'] not in ('property', 'itemprop', 'name'):
                time_str = element.get(selector['attr'])
            elif selector['tag'] == 'meta':
                time_str = element.get('content')
            else:
                time_str = element.get_text(strip=True)
            
            if time_str:
                parsed_time = parse_datetime(time_str)
                if parsed_time:
                    return parsed_time
    
    class_patterns = ['publish-time', 'post-time', 'article-time', 'date', 'time']
    for pattern in class_patterns:
        elements = soup.find_all(class_=re.compile(pattern, re.I))
        for element in elements:
            time_str = element.get_text(strip=True)
            if time_str:
                parsed_time = parse_datetime(time_str)
                if parsed_time:
                    return parsed_time
    
    return None


def parse_datetime(time_str: str) -> Optional[str]:
    datetime_patterns = [
        (r'(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})', '%Y-%m-%dT%H:%M:%S'),
        (r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})', '%Y-%m-%d %H:%M:%S'),
        (r'(\d{4}-\d{2}-\d{2})', '%Y-%m-%d'),
        (r'(\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2})', '%Y/%m/%d %H:%M:%S'),
        (r'(\d{4}/\d{2}/\d{2})', '%Y/%m/%d'),
        (r'(\d{2}-\d{2}-\d{4})', '%m-%d-%Y'),
        (r'(\d{2}/\d{2}/\d{4})', '%m/%d/%Y'),
    ]
    
    for pattern, fmt in datetime_patterns:
        match = re.search(pattern, time_str)
        if match:
            try:
                dt = datetime.strptime(match.group(1), fmt)
                return dt.strftime('%Y-%m-%d %H:%M:%S')
            except ValueError:
                continue
    
    return None


def clean_text(text: str) -> str:
    if not text:
        return ""
    
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    
    return text


def extract_internal_links(soup, base_url: str, same_domain_only: bool = True) -> Set[str]:
    links = set()
    
    for a_tag in soup.find_all('a', href=True):
        href = a_tag['href']
        normalized_url = normalize_url(href, base_url)
        
        if normalized_url:
            if same_domain_only:
                if is_same_domain(normalized_url, base_url):
                    links.add(normalized_url)
            else:
                links.add(normalized_url)
    
    return links


def get_domain(url: str) -> str:
    try:
        parsed = urlparse(url)
        return parsed.netloc
    except Exception:
        return ""
