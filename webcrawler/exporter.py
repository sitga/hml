"""
数据导出模块
支持JSON和CSV格式导出
"""
import json
import csv
import os
from typing import List, Dict
from datetime import datetime

from .logger import get_logger

logger = get_logger()


class DataExporter:
    """
    数据导出器
    
    支持导出格式：
    - JSON: 结构化数据，适合程序处理
    - CSV: 表格格式，适合Excel查看
    """
    
    SUPPORTED_FORMATS = ['json', 'csv']
    
    def __init__(self, output_dir: str = 'output'):
        """
        初始化导出器
        
        Args:
            output_dir: 输出目录路径
        """
        self.output_dir = output_dir
        self._ensure_output_dir()
    
    def _ensure_output_dir(self):
        """确保输出目录存在"""
        try:
            os.makedirs(self.output_dir, exist_ok=True)
            logger.debug(f"输出目录已准备: {self.output_dir}")
        except PermissionError as e:
            logger.error(f"无法创建输出目录: {self.output_dir} - {str(e)}")
            raise
        except Exception as e:
            logger.error(f"创建输出目录失败: {str(e)}")
            raise
    
    def _generate_filename(self, format_type: str) -> str:
        """
        生成导出文件名
        
        Args:
            format_type: 文件格式
        
        Returns:
            完整文件路径
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"crawl_result_{timestamp}.{format_type}"
        return os.path.join(self.output_dir, filename)
    
    def _result_to_dict(self, result) -> Dict:
        """
        将CrawlResult对象转换为字典
        
        Args:
            result: CrawlResult对象
        
        Returns:
            字典格式数据
        """
        return {
            'url': result.url,
            'title': result.title,
            'content': result.content,
            'links': result.links,
            'publish_time': result.publish_time,
            'crawl_time': result.crawl_time,
            'status_code': result.status_code,
            'error_message': result.error_message
        }
    
    def export_json(self, results: List, filename: str = None) -> str:
        """
        导出为JSON格式
        
        Args:
            results: 爬取结果列表
            filename: 指定文件名，如果为None则自动生成
        
        Returns:
            导出文件路径
        """
        if not filename:
            filename = self._generate_filename('json')
        
        try:
            data = {
                'export_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'total_count': len(results),
                'results': [self._result_to_dict(r) for r in results]
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"JSON导出成功: {filename}")
            return filename
            
        except PermissionError as e:
            logger.error(f"没有写入权限: {filename} - {str(e)}")
            raise
        except Exception as e:
            logger.error(f"JSON导出失败: {str(e)}")
            raise
    
    def export_csv(self, results: List, filename: str = None) -> str:
        """
        导出为CSV格式
        
        Args:
            results: 爬取结果列表
            filename: 指定文件名，如果为None则自动生成
        
        Returns:
            导出文件路径
        """
        if not filename:
            filename = self._generate_filename('csv')
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8-sig') as f:
                if not results:
                    logger.warning("没有数据可导出")
                    return filename
                
                # 定义CSV列
                fieldnames = [
                    'url', 'title', 'content', 'links_count',
                    'publish_time', 'crawl_time', 'status_code', 'error_message'
                ]
                
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for result in results:
                    row = {
                        'url': result.url,
                        'title': result.title,
                        'content': result.content[:5000] if result.content else '',  # 限制内容长度
                        'links_count': len(result.links),
                        'publish_time': result.publish_time,
                        'crawl_time': result.crawl_time,
                        'status_code': result.status_code,
                        'error_message': result.error_message
                    }
                    writer.writerow(row)
            
            logger.info(f"CSV导出成功: {filename}")
            return filename
            
        except PermissionError as e:
            logger.error(f"没有写入权限: {filename} - {str(e)}")
            raise
        except Exception as e:
            logger.error(f"CSV导出失败: {str(e)}")
            raise
    
    def export(self, results: List, format_type: str, filename: str = None) -> str:
        """
        导出数据
        
        Args:
            results: 爬取结果列表
            format_type: 导出格式 ('json' 或 'csv')
            filename: 指定文件名
        
        Returns:
            导出文件路径
        
        Raises:
            ValueError: 不支持的格式
        """
        format_type = format_type.lower()
        
        if format_type not in self.SUPPORTED_FORMATS:
            raise ValueError(f"不支持的格式: {format_type}。支持的格式: {', '.join(self.SUPPORTED_FORMATS)}")
        
        if format_type == 'json':
            return self.export_json(results, filename)
        elif format_type == 'csv':
            return self.export_csv(results, filename)
    
    def export_stats(self, stats: Dict, filename: str = None) -> str:
        """
        导出统计信息
        
        Args:
            stats: 统计信息字典
            filename: 指定文件名
        
        Returns:
            导出文件路径
        """
        if not filename:
            filename = os.path.join(self.output_dir, f"crawl_stats_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        
        try:
            data = {
                'export_time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'statistics': stats
            }
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"统计信息导出成功: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"统计信息导出失败: {str(e)}")
            raise
