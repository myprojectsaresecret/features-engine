import json
from datetime import datetime
from scripts.utils.github_client import GitHubDataLake
from scripts.utils.logger import logger
from scripts.config.constants import config

class DataLoader:
    def __init__(self):
        self.lake = GitHubDataLake()
        self.today = config.TODAY
    
    def load_raw_data(self):
        """Load all raw data from Account 4"""
        logger.info('🔍 Loading raw data from Account 4...')
        
        raw_data = {
            'demand_supply': None,
            'sector': None,
            'prices': None,
            'events': None,
        }
        
        # Load demand/supply
        ds_path = f'{config.RAW_DATA_PATH}/demand_supply.json'
        raw_data['demand_supply'] = self.lake.read_file(ds_path)
        
        # Load sector
        sector_path = f'{config.RAW_DATA_PATH}/sector.json'
        raw_data['sector'] = self.lake.read_file(sector_path)
        
        # Load prices
        prices_path = f'{config.RAW_DATA_PATH}/prices.json'
        raw_data['prices'] = self.lake.read_file(prices_path)
        
        # Load events
        events_path = f'{config.RAW_DATA_PATH}/events.json'
        raw_data['events'] = self.lake.read_file(events_path)
        
        logger.info('Raw data loaded successfully')
        return raw_data
    
    def push_features(self, features_data):
        """Push computed features to Account 4"""
        output_path = f'{config.FEATURES_OUTPUT_PATH}/features.json'
        commit_msg = f'[Account 2] Feature engineering: {datetime.now().isoformat()}'
        
        return self.lake.write_file(output_path, features_data, commit_msg)
