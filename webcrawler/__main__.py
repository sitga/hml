"""
Web Crawler - 主入口模块

支持通过命令行运行: python -m webcrawler <URL> [选项]
"""
import sys
import logging

from .cli import parse_args, validate_args, print_config
from .logger import setup_logger
from .spider import WebSpider
from .exporter import DataExporter


def main():
    """主函数"""
    # 解析命令行参数
    args = parse_args()
    
    # 验证参数
    if not validate_args(args):
        sys.exit(1)
    
    # 打印配置
    print_config(args)
    
    # 设置日志
    log_level = getattr(logging, args.log_level.upper())
    setup_logger(level=log_level, log_file=args.log_file)
    
    try:
        # 准备自定义请求头
        headers = {}
        if args.user_agent:
            headers['User-Agent'] = args.user_agent
        
        # 创建爬虫实例
        spider = WebSpider(
            start_url=args.url,
            max_depth=args.depth,
            delay=args.delay,
            same_domain=args.same_domain,
            headers=headers if headers else None,
            timeout=args.timeout,
            max_retries=args.retries
        )
        
        # 开始爬取
        results = spider.crawl()
        
        # 获取统计信息
        stats = spider.get_stats()
        
        # 打印统计信息
        print("\n" + "=" * 60)
        print("爬取统计")
        print("=" * 60)
        print(f"总页面数:    {stats['total_pages']}")
        print(f"成功:        {stats['successful']}")
        print(f"失败:        {stats['failed']}")
        print(f"发现链接数:  {stats['total_links_found']}")
        print(f"唯一URL数:   {stats['unique_urls_crawled']}")
        print("=" * 60 + "\n")
        
        # 导出数据
        if results:
            exporter = DataExporter(output_dir=args.output)
            
            # 根据格式导出
            if args.format in ('json', 'both'):
                json_file = exporter.export_json(results)
                print(f"✓ JSON导出: {json_file}")
            
            if args.format in ('csv', 'both'):
                csv_file = exporter.export_csv(results)
                print(f"✓ CSV导出:  {csv_file}")
            
            # 导出统计信息
            stats_file = exporter.export_stats(stats)
            print(f"✓ 统计导出: {stats_file}")
            
            print(f"\n所有文件已保存到: {args.output}/")
        else:
            print("警告: 没有爬取到任何数据")
        
        print("\n爬取完成！")
        
    except KeyboardInterrupt:
        print("\n\n用户中断，正在退出...")
        sys.exit(0)
    except Exception as e:
        print(f"\n错误: {str(e)}", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
