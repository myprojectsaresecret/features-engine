import numpy as np
from scripts.utils.logger import logger

class SectorMetrics:
    @staticmethod
    def compute_sector_strength(sector_data):
        """Compute sector-level strength metrics"""
        metrics = {}
        
        try:
            for sector in sector_data:
                name = sector.get('name', 'UNKNOWN')
                turnover = sector.get('turnover', 0)
                volume = sector.get('volume', 0)
                trade_count = sector.get('tradeCount', 0)
                change_pct = sector.get('changePercent', 0)
                
                metrics[name] = {
                    'turnover': turnover,
                    'volume': volume,
                    'trade_count': trade_count,
                    'change_pct': change_pct,
                    'activity_level': (volume + trade_count) / 2 if (volume + trade_count) > 0 else 0,
                }
        except Exception as e:
            logger.error(f'Sector metrics computation failed: {str(e)}')
        
        return metrics
    
    @staticmethod
    def compute_sector_breadth(price_data):
        """Compute sector breadth (% of stocks up)"""
        breadth = {}
        
        try:
            # Group by sector (if available in price data)
            for stock in price_data:
                change = stock.get('change', 0)
                change_pct = stock.get('changePercent', 0)
                
                is_positive = change_pct > 0
                breadth[stock.get('stock', 'UNKNOWN')] = {
                    'is_up': is_positive,
                    'change_pct': change_pct,
                }
        except Exception as e:
            logger.error(f'Sector breadth computation failed: {str(e)}')
        
        return breadth
