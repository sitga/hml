import json
import csv
import os
import logging
from typing import List, Dict, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class DataExporter:
    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        self._ensure_output_dir()
    
    def _ensure_output_dir(self):
        try:
            if not os.path.exists(self.output_dir):
                os.makedirs(self.output_dir)
                logger.info(f"创建输出目录: {self.output_dir}")
        except PermissionError as e:
            logger.error(f"无法创建输出目录 {self.output_dir}: 权限不足")
            raise
        except Exception as e:
            logger.error(f"创建输出目录失败: {e}")
            raise
    
    def export(self, data: List[Dict[str, Any]], filename: str, format_type: str = "json") -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        base_filename = f"{filename}_{timestamp}"
        
        if format_type.lower() == "json":
            return self._export_json(data, base_filename)
        elif format_type.lower() == "csv":
            return self._export_csv(data, base_filename)
        else:
            raise ValueError(f"不支持的导出格式: {format_type}")
    
    def _export_json(self, data: List[Dict[str, Any]], filename: str) -> str:
        filepath = os.path.join(self.output_dir, f"{filename}.json")
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"数据已导出至 JSON 文件: {filepath}")
            return filepath
        
        except PermissionError as e:
            logger.error(f"无法写入文件 {filepath}: 权限不足")
            raise
        except IOError as e:
            logger.error(f"写入文件失败: {e}")
            raise
        except Exception as e:
            logger.error(f"导出 JSON 时发生错误: {e}")
            raise
    
    def _export_csv(self, data: List[Dict[str, Any]], filename: str) -> str:
        filepath = os.path.join(self.output_dir, f"{filename}.csv")
        
        if not data:
            logger.warning("没有数据可导出")
            return filepath
        
        try:
            fieldnames = ['url', 'title', 'content', 'publish_time', 'internal_links', 'crawl_time', 'depth']
            
            with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                
                for item in data:
                    row = {
                        'url': item.get('url', ''),
                        'title': item.get('title', ''),
                        'content': item.get('content', ''),
                        'publish_time': item.get('publish_time', ''),
                        'internal_links': '\n'.join(item.get('internal_links', [])),
                        'crawl_time': item.get('crawl_time', ''),
                        'depth': item.get('depth', 0)
                    }
                    writer.writerow(row)
            
            logger.info(f"数据已导出至 CSV 文件: {filepath}")
            return filepath
        
        except PermissionError as e:
            logger.error(f"无法写入文件 {filepath}: 权限不足")
            raise
        except IOError as e:
            logger.error(f"写入文件失败: {e}")
            raise
        except Exception as e:
            logger.error(f"导出 CSV 时发生错误: {e}")
            raise
    
    def export_summary(self, stats: Dict[str, Any], filename: str) -> str:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = os.path.join(self.output_dir, f"{filename}_summary_{timestamp}.json")
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(stats, f, ensure_ascii=False, indent=2)
            
            logger.info(f"爬取摘要已导出至: {filepath}")
            return filepath
        
        except Exception as e:
            logger.error(f"导出摘要时发生错误: {e}")
            raise
