import os
import sys
from datetime import datetime

# --- Setup path for imports ---
# Add the project root to sys.path so imports work
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from dotenv import load_dotenv
load_dotenv()

# Fixed imports to match project root
from scripts.utils.logger import logger
from scripts.utils.data_loader import DataLoader
from scripts.features.technical_indicators import IndicatorEngine
from scripts.features.demand_supply import DemandSupplyMetrics
from scripts.features.sector_metrics import SectorMetrics
from scripts.features.event_flags import EventFlags
from scripts.config.constants import config


class FeatureEngineer:
    def __init__(self):
        self.loader = DataLoader()
        self.indicator_engine = IndicatorEngine()
        self.ds_metrics = DemandSupplyMetrics()
        self.sector_metrics = SectorMetrics()
        self.event_flags = EventFlags()
    
    def run(self):
        """Main feature engineering pipeline"""
        logger.info('================================')
        logger.info('Starting Feature Engineering')
        logger.info('================================')
        
        try:
            # 1. Load raw data
            logger.info('Step 1: Loading raw data from Account 4...')
            raw_data = self.loader.load_raw_data()
            
            if not raw_data.get('prices'):
                logger.error('No price data found')
                return False
            
            # 2. Build price history per stock
            logger.info('Step 2: Building stock time series...')
            price_history = self._build_price_history(raw_data['prices'])
            
            # 3. Compute technical indicators
            logger.info('Step 3: Computing technical indicators...')
            indicators = {}
            for stock, prices in price_history.items():
                indicators[stock] = self.indicator_engine.compute_all_indicators(prices)
            
            # 4. Compute demand/supply metrics
            logger.info('Step 4: Computing demand/supply metrics...')
            if raw_data.get('demand_supply'):
                ds_imbalance = self.ds_metrics.compute_imbalance(
                    raw_data['demand_supply'].get('demand_supply', {})
                )
                demand_surges = self.ds_metrics.detect_demand_surge(ds_imbalance)
            else:
                ds_imbalance = {}
                demand_surges = {}
            
            # 5. Compute sector metrics
            logger.info('Step 5: Computing sector metrics...')
            if raw_data.get('sector'):
                sector_strength = self.sector_metrics.compute_sector_strength(
                    raw_data['sector'].get('sectors', {})
                )
            else:
                sector_strength = {}
            
            # 6. Extract event flags
            logger.info('Step 6: Extracting event flags...')
            if raw_data.get('events'):
                events = self.event_flags.extract_event_flags(
                    raw_data['events'].get('events', {})
                )
            else:
                events = {}
            
            # 7. Build feature matrix
            logger.info('Step 7: Building feature matrix...')
            features = self._build_feature_matrix(
                indicators, ds_imbalance, demand_surges, sector_strength, events
            )
            
            # 8. Push to Account 4
            logger.info('Step 8: Pushing features to Account 4...')
            output_data = {
                'timestamp': datetime.now().isoformat(),
                'date': config.TODAY,
                'features': features,
                'metadata': {
                    'total_stocks': len(features),
                    'indicators_computed': ['RSI', 'SMA', 'EMA', 'Bollinger', 'Volume'],
                    'metrics_computed': ['Demand/Supply', 'Sector Strength', 'Event Flags'],
                },
            }
            
            success = self.loader.push_features(output_data)
            
            if success:
                logger.info('================================')
                logger.info('Feature Engineering Complete')
                logger.info('================================')
                return True
            else:
                logger.error('Failed to push features to Account 4')
                return False
            
        except Exception as e:
            logger.error(f'Feature Engineering Failed: {str(e)}')
            return False
    
    def _build_price_history(self, price_data):
        """Build price time series per stock"""
        history = {}
        
        for price in price_data:
            stock = price.get('stock', 'UNKNOWN')
            if stock not in history:
                history[stock] = []
            
            history[stock].append({
                'open': price.get('open', 0),
                'high': price.get('high', 0),
                'low': price.get('low', 0),
                'close': price.get('close', 0),
                'volume': price.get('volume', 0),
            })
        
        return history
    
    def _build_feature_matrix(self, indicators, ds_imbalance, demand_surges, sector_strength, events):
        """Build complete feature matrix for all stocks"""
        features_list = []
        
        for stock in indicators.keys():
            stock_features = {
                'stock': stock,
                'timestamp': datetime.now().isoformat(),
                'technical': indicators.get(stock, {}),
                'demand_supply': ds_imbalance.get(stock, {}),
                'demand_surge': demand_surges.get(stock, {}),
                'sector': sector_strength,  # Global sector metrics
                'events': events.get(stock, {}),
            }
            
            features_list.append(stock_features)
        
        return features_list


def main():
    engineer = FeatureEngineer()
    success = engineer.run()
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
