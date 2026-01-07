import requests
from bs4 import BeautifulSoup
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class ScraperService:
    def __init__(self):
        self.url = "https://help.aliyun.com/zh/model-studio/model-pricing"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }

    def fetch_and_parse_pricing(self) -> List[Dict]:
        try:
            response = requests.get(self.url, headers=self.headers, timeout=30)
            response.raise_for_status()
            response.encoding = 'utf-8'
            
            soup = BeautifulSoup(response.text, 'lxml')
            
            pricing_list = []
            
            tables = soup.find_all('table')
            for table in tables:
                rows = table.find_all('tr')
                
                for row in rows[1:]:
                    cols = row.find_all('td')
                    if len(cols) >= 4:
                        model_name = cols[0].get_text(strip=True)
                        category = cols[1].get_text(strip=True) if len(cols) > 1 else '未分类'
                        input_price = cols[2].get_text(strip=True) if len(cols) > 2 else ''
                        output_price = cols[3].get_text(strip=True) if len(cols) > 3 else ''
                        
                        pricing_data = {
                            'model_name': model_name,
                            'category': category,
                            'region': '中国大陆',
                            'input_price': input_price,
                            'output_price': output_price,
                            'brand': self._extract_brand(model_name),
                            'capability': self._extract_capability(category)
                        }
                        
                        pricing_list.append(pricing_data)
            
            logger.info(f"成功抓取 {len(pricing_list)} 条定价数据")
            return pricing_list
            
        except Exception as e:
            logger.error(f"抓取定价数据失败: {e}")
            raise

    def _extract_brand(self, model_name: str) -> str:
        if '通义千问' in model_name or 'qwen' in model_name.lower():
            return '通义千问'
        elif '通义万相' in model_name or 'wanx' in model_name.lower():
            return '通义万相'
        elif '通义百聆' in model_name:
            return '通义百聆'
        else:
            return '其他'

    def _extract_capability(self, category: str) -> str:
        if '文本' in category or '语言' in category:
            return '文本'
        elif '图像' in category or '视觉' in category or '图片' in category:
            return '视觉'
        elif '语音' in category or '音频' in category:
            return '语音'
        else:
            return '其他'