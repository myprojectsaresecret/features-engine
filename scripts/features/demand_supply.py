import numpy as np
from scripts.utils.logger import logger
from scripts.config.constants import config

class DemandSupplyMetrics:
    @staticmethod
    def compute_imbalance(demand_supply_data):
        """Compute demand/supply imbalance metrics"""
        metrics = {}
        
        try:
            for stock_data in demand_supply_data:
                stock = stock_data.get('stock', 'UNKNOWN')
                
                buy_qty = stock_data.get('TopBuyQty', 0)
                sell_qty = stock_data.get('TopSellQty', 0)
                buy_orders = stock_data.get('BuyOrders', 0)
                sell_orders = stock_data.get('SellOrders', 0)
                
                # Buy/Sell ratio
                bs_ratio = buy_qty / sell_qty if sell_qty > 0 else 0
                
                # Order imbalance
                order_imbalance = (buy_orders - sell_orders) / (buy_orders + sell_orders + 1)
                
                # Quantity imbalance
                qty_imbalance = (buy_qty - sell_qty) / (buy_qty + sell_qty + 1)
                
                metrics[stock] = {
                    'buy_sell_qty_ratio': bs_ratio,
                    'order_imbalance': order_imbalance,
                    'quantity_imbalance': qty_imbalance,
                    'demand_strength': buy_qty,
                    'supply_strength': sell_qty,
                }
        except Exception as e:
            logger.error(f'Demand/supply metrics computation failed: {str(e)}')
        
        return metrics
    
    @staticmethod
    def detect_demand_surge(current_metrics, historical_metrics=None):
        """Detect demand surge conditions"""
        surges = {}
        
        try:
            threshold = config.DEMAND_SURGE_THRESHOLD
            
            for stock, metrics in current_metrics.items():
                bs_ratio = metrics.get('buy_sell_qty_ratio', 0)
                qty_imbalance = metrics.get('quantity_imbalance', 0)
                
                # Demand surge: BS ratio > 1.5 and positive imbalance
                is_surge = bs_ratio > 1.5 and qty_imbalance > threshold
                
                surges[stock] = {
                    'is_demand_surge': is_surge,
                    'surge_strength': max(0, qty_imbalance),
                }
        except Exception as e:
            logger.error(f'Demand surge detection failed: {str(e)}')
        
        return surges
