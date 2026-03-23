#!/usr/bin/env python3
import argparse
import logging
import sys
import os
from datetime import datetime

from crawler import WebCrawler
from exporter import DataExporter


def setup_logging(verbose: bool = False, log_file: str = None):
    level = logging.DEBUG if verbose else logging.INFO
    
    handlers = [logging.StreamHandler(sys.stdout)]
    
    if log_file:
        try:
            file_handler = logging.FileHandler(log_file, encoding='utf-8')
            handlers.append(file_handler)
        except PermissionError:
            print(f"警告: 无法创建日志文件 {log_file}, 权限不足")
        except Exception as e:
            print(f"警告: 无法创建日志文件 {log_file}: {e}")
    
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S',
        handlers=handlers
    )


def parse_headers(header_list):
    headers = {}
    if header_list:
        for h in header_list:
            if ':' in h:
                key, value = h.split(':', 1)
                headers[key.strip()] = value.strip()
    return headers


def main():
    parser = argparse.ArgumentParser(
        prog='web_crawler',
        description='网站内容爬虫工具 - 支持递归爬取、URL去重、多种导出格式',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
使用示例:
  %(prog)s https://example.com -d 2 -f json
      爬取example.com，深度为2，输出JSON格式

  %(prog)s https://example.com -d 3 --delay 2.0 --same-domain
      爬取example.com，深度为3，请求间隔2秒，仅爬同域名

  %(prog)s https://example.com -d 1 -f csv -o results
      爬取example.com，深度为1，输出CSV格式，文件名为results

  %(prog)s https://example.com -d 2 -H "Cookie: session=abc" -H "Authorization: Bearer token"
      自定义请求头进行爬取

  %(prog)s https://example.com -d 2 --timeout 60 --verbose
      设置超时时间为60秒，开启详细日志
'''
    )
    
    parser.add_argument(
        'url',
        metavar='URL',
        help='目标网站URL (必须以http://或https://开头)'
    )
    
    parser.add_argument(
        '-d', '--depth',
        type=int,
        default=1,
        metavar='N',
        help='爬取深度 (默认: 1，仅爬取起始页面)'
    )
    
    parser.add_argument(
        '--delay',
        type=float,
        default=1.0,
        metavar='SECONDS',
        help='请求间隔时间，单位秒 (默认: 1.0)'
    )
    
    parser.add_argument(
        '--same-domain',
        action='store_true',
        default=True,
        help='仅爬取同域名下的页面 (默认: 启用)'
    )
    
    parser.add_argument(
        '--allow-external',
        action='store_true',
        help='允许爬取外部域名页面 (禁用同域名限制)'
    )
    
    parser.add_argument(
        '-f', '--format',
        choices=['json', 'csv'],
        default='json',
        metavar='FORMAT',
        help='导出格式: json 或 csv (默认: json)'
    )
    
    parser.add_argument(
        '-o', '--output',
        default='crawl_results',
        metavar='FILENAME',
        help='输出文件名前缀 (默认: crawl_results)'
    )
    
    parser.add_argument(
        '--output-dir',
        default='output',
        metavar='DIR',
        help='输出目录 (默认: output)'
    )
    
    parser.add_argument(
        '-H', '--header',
        action='append',
        metavar='HEADER',
        help='自定义请求头，格式: "Key: Value" (可多次使用)'
    )
    
    parser.add_argument(
        '--timeout',
        type=int,
        default=30,
        metavar='SECONDS',
        help='请求超时时间，单位秒 (默认: 30)'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='显示详细调试信息'
    )
    
    parser.add_argument(
        '--log-file',
        metavar='FILE',
        help='日志输出文件路径'
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version='%(prog)s 1.0.0'
    )
    
    args = parser.parse_args()
    
    if not args.url.startswith(('http://', 'https://')):
        parser.error("URL必须以 http:// 或 https:// 开头")
    
    if args.depth < 0:
        parser.error("爬取深度不能为负数")
    
    if args.delay < 0:
        parser.error("请求间隔不能为负数")
    
    if args.timeout <= 0:
        parser.error("超时时间必须大于0")
    
    same_domain_only = not args.allow_external
    
    log_file = args.log_file
    if log_file and not os.path.isabs(log_file):
        log_file = os.path.join(args.output_dir, log_file)
    
    setup_logging(verbose=args.verbose, log_file=log_file)
    logger = logging.getLogger(__name__)
    
    logger.info("=" * 60)
    logger.info("网站内容爬虫工具 v1.0.0")
    logger.info("=" * 60)
    
    headers = parse_headers(args.header)
    if headers:
        logger.info(f"自定义请求头: {headers}")
    
    try:
        crawler = WebCrawler(
            start_url=args.url,
            max_depth=args.depth,
            delay=args.delay,
            same_domain_only=same_domain_only,
            timeout=args.timeout,
            headers=headers
        )
        
        results = crawler.crawl()
        
        if results:
            exporter = DataExporter(output_dir=args.output_dir)
            output_file = exporter.export(results, args.output, args.format)
            
            stats = crawler.get_stats()
            stats['output_file'] = output_file
            exporter.export_summary(stats, args.output)
            
            logger.info(f"爬取完成! 共获取 {len(results)} 个页面")
            logger.info(f"结果已保存至: {output_file}")
        else:
            logger.warning("未获取到任何页面内容")
        
        crawler.close()
        
    except KeyboardInterrupt:
        logger.warning("用户中断操作")
        sys.exit(130)
    except PermissionError as e:
        logger.error(f"文件权限错误: {e}")
        sys.exit(1)
    except Exception as e:
        logger.error(f"程序运行错误: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
