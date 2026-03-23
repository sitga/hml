"""
命令行参数解析模块
"""
import argparse
import sys
from typing import Optional


def create_parser() -> argparse.ArgumentParser:
    """
    创建命令行参数解析器
    
    Returns:
        ArgumentParser对象
    """
    parser = argparse.ArgumentParser(
        prog='webcrawler',
        description='''
╔══════════════════════════════════════════════════════════════╗
║                    Web Crawler 网站爬虫工具                   ║
╚══════════════════════════════════════════════════════════════╝

功能特性:
  • 递归爬取网站页面内容
  • 自动URL去重，避免重复爬取
  • 支持自定义请求头和请求间隔
  • 可限制仅爬取同域名页面
  • 支持JSON和CSV格式导出
  • 完善的日志记录和异常处理

示例用法:
  # 基础用法 - 爬取指定URL，深度为2
  python -m webcrawler https://example.com

  # 完整参数示例
  python -m webcrawler https://example.com \\
    --depth 3 \\
    --delay 2 \\
    --same-domain \\
    --format json \\
    --output ./results \\
    --timeout 30 \\
    --log-level INFO
        ''',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
更多信息:
  项目地址: https://github.com/yourusername/webcrawler
  问题反馈: https://github.com/yourusername/webcrawler/issues
        '''
    )
    
    # 必需参数
    parser.add_argument(
        'url',
        type=str,
        help='目标网站URL (必需，例如: https://example.com)'
    )
    
    # 爬取深度
    parser.add_argument(
        '-d', '--depth',
        type=int,
        default=2,
        metavar='N',
        help='爬取深度 (默认: 2)。0表示只爬取起始页面，1表示爬取起始页面及其直接链接的页面，以此类推。'
    )
    
    # 请求间隔
    parser.add_argument(
        '--delay',
        type=float,
        default=1.0,
        metavar='SECONDS',
        help='请求间隔时间，单位秒 (默认: 1.0)。建议设置合理间隔以避免对目标网站造成压力。'
    )
    
    # 同域名限制
    parser.add_argument(
        '--same-domain',
        action='store_true',
        default=True,
        help='仅爬取与起始URL同域名的页面 (默认: 启用)。使用 --no-same-domain 可禁用此限制。'
    )
    
    parser.add_argument(
        '--no-same-domain',
        dest='same_domain',
        action='store_false',
        help='允许爬取不同域名的页面'
    )
    
    # 导出格式
    parser.add_argument(
        '-f', '--format',
        type=str,
        choices=['json', 'csv', 'both'],
        default='json',
        help='导出文件格式: json, csv, 或 both (默认: json)'
    )
    
    # 输出目录
    parser.add_argument(
        '-o', '--output',
        type=str,
        default='output',
        metavar='DIR',
        help='输出目录路径 (默认: ./output)'
    )
    
    # 超时设置
    parser.add_argument(
        '-t', '--timeout',
        type=int,
        default=30,
        metavar='SECONDS',
        help='请求超时时间，单位秒 (默认: 30)'
    )
    
    # 重试次数
    parser.add_argument(
        '--retries',
        type=int,
        default=3,
        metavar='N',
        help='请求失败时的最大重试次数 (默认: 3)'
    )
    
    # 用户代理
    parser.add_argument(
        '--user-agent',
        type=str,
        default=None,
        metavar='STRING',
        help='自定义User-Agent请求头'
    )
    
    # 日志级别
    parser.add_argument(
        '--log-level',
        type=str,
        choices=['DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'],
        default='INFO',
        help='日志级别: DEBUG, INFO, WARNING, ERROR, CRITICAL (默认: INFO)'
    )
    
    # 日志文件
    parser.add_argument(
        '--log-file',
        type=str,
        default=None,
        metavar='FILE',
        help='日志文件路径，如果不指定则只输出到控制台'
    )
    
    # 版本信息
    parser.add_argument(
        '-v', '--version',
        action='version',
        version='%(prog)s 1.0.0',
        help='显示版本信息并退出'
    )
    
    return parser


def validate_args(args: argparse.Namespace) -> bool:
    """
    验证命令行参数
    
    Args:
        args: 解析后的参数
    
    Returns:
        验证是否通过
    """
    errors = []
    
    # 验证URL
    if not args.url.startswith(('http://', 'https://')):
        errors.append("URL必须以 http:// 或 https:// 开头")
    
    # 验证深度
    if args.depth < 0:
        errors.append("爬取深度不能为负数")
    
    # 验证延迟
    if args.delay < 0:
        errors.append("请求间隔不能为负数")
    
    # 验证超时
    if args.timeout <= 0:
        errors.append("超时时间必须大于0")
    
    # 验证重试次数
    if args.retries < 0:
        errors.append("重试次数不能为负数")
    
    if errors:
        print("参数验证失败:", file=sys.stderr)
        for error in errors:
            print(f"  ✗ {error}", file=sys.stderr)
        return False
    
    return True


def parse_args(args: Optional[list] = None) -> argparse.Namespace:
    """
    解析命令行参数
    
    Args:
        args: 命令行参数列表，如果为None则使用sys.argv
    
    Returns:
        解析后的参数对象
    """
    parser = create_parser()
    return parser.parse_args(args)


def print_config(args: argparse.Namespace):
    """
    打印配置信息
    
    Args:
        args: 解析后的参数
    """
    print("\n" + "=" * 60)
    print("爬虫配置")
    print("=" * 60)
    print(f"目标URL:     {args.url}")
    print(f"爬取深度:    {args.depth}")
    print(f"请求间隔:    {args.delay}秒")
    print(f"同域名限制:  {'启用' if args.same_domain else '禁用'}")
    print(f"导出格式:    {args.format}")
    print(f"输出目录:    {args.output}")
    print(f"超时时间:    {args.timeout}秒")
    print(f"重试次数:    {args.retries}")
    print(f"日志级别:    {args.log_level}")
    if args.user_agent:
        print(f"User-Agent:  {args.user_agent[:50]}...")
    if args.log_file:
        print(f"日志文件:    {args.log_file}")
    print("=" * 60 + "\n")
