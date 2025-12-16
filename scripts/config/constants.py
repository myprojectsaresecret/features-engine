import os
from datetime import datetime

class Config:
    # GitHub
    GH_TOKEN = os.getenv('GH_PAT')
    DATA_LAKE_OWNER = os.getenv('DATA_LAKE_OWNER')
    DATA_LAKE_REPO = os.getenv('DATA_LAKE_REPO', 'nepse-data-lake')
    DATA_LAKE_BRANCH = os.getenv('DATA_LAKE_BRANCH', 'main')
    
    # Paths
    TODAY = datetime.now().strftime('%Y-%m-%d')
    RAW_DATA_PATH = f'data/raw/{TODAY}'
    FEATURES_OUTPUT_PATH = f'data/features/{TODAY}'
    
    # Technical Indicators
    RSI_PERIOD = 14
    SMA_PERIODS = [20, 50]
    EMA_PERIODS = [10, 20]
    BOLLINGER_PERIOD = 20
    BOLLINGER_STD = 2.0
    
    # Volume Analysis
    VOLUME_MA_PERIODS = [5, 20]
    VOLUME_SPIKE_THRESHOLD = 1.5  # 50% above average
    
    # Demand/Supply
    DEMAND_SURGE_THRESHOLD = 0.30  # 30% increase
    SUPPLY_CRUSH_THRESHOLD = -0.20  # 20% decrease
    
    # Sector
    SECTOR_TURNOVER_CHANGE_THRESHOLD = 0.25  # 25% increase
    SECTOR_BREADTH_THRESHOLD = 0.50  # 50% of stocks up
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'info')
    LOG_TO_FILE = os.getenv('LOG_TO_FILE', 'true').lower() == 'true'

config = Config()
