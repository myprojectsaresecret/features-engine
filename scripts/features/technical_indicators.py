import pandas as pd
import numpy as np
from ta import momentum, volatility, trend, volume
from scripts.utils.logger import logger
from scripts.config.constants import config

class TechnicalIndicators:
    @staticmethod
    def compute_rsi(prices, period=config.RSI_PERIOD):
        """Compute Relative Strength Index"""
        try:
            rsi_values = momentum.rsi(pd.Series(prices), window=period)
            return rsi_values.fillna(0).tolist()
        except Exception as e:
            logger.error(f'RSI computation failed: {str(e)}')
            return [0] * len(prices)
    
    @staticmethod
    def compute_moving_averages(prices, periods=config.SMA_PERIODS):
        """Compute Simple Moving Averages"""
        smas = {}
        try:
            for period in periods:
                sma = trend.sma_indicator(pd.Series(prices), window=period)
                smas[f'sma_{period}'] = sma.fillna(0).tolist()
        except Exception as e:
            logger.error(f'SMA computation failed: {str(e)}')
            smas = {f'sma_{p}': [0] * len(prices) for p in periods}
        
        return smas
    
    @staticmethod
    def compute_ema(prices, periods=config.EMA_PERIODS):
        """Compute Exponential Moving Averages"""
        emas = {}
        try:
            for period in periods:
                ema = trend.ema_indicator(pd.Series(prices), window=period)
                emas[f'ema_{period}'] = ema.fillna(0).tolist()
        except Exception as e:
            logger.error(f'EMA computation failed: {str(e)}')
            emas = {f'ema_{p}': [0] * len(prices) for p in periods}
        
        return emas
    
    @staticmethod
    def compute_bollinger_bands(prices, period=config.BOLLINGER_PERIOD, std=config.BOLLINGER_STD):
        """Compute Bollinger Bands"""
        try:
            bb = volatility.BollingerBands(
                pd.Series(prices),
                window=period,
                window_dev=std
            )
            
            return {
                'bb_high': bb.bollinger_hband().fillna(0).tolist(),
                'bb_mid': bb.bollinger_mavg().fillna(0).tolist(),
                'bb_low': bb.bollinger_lband().fillna(0).tolist(),
                'bb_width': bb.bollinger_wband().fillna(0).tolist(),
            }
        except Exception as e:
            logger.error(f'Bollinger Bands computation failed: {str(e)}')
            return {
                'bb_high': [0] * len(prices),
                'bb_mid': [0] * len(prices),
                'bb_low': [0] * len(prices),
                'bb_width': [0] * len(prices),
            }
    
    @staticmethod
    def compute_volume_indicators(volumes, prices, periods=config.VOLUME_MA_PERIODS):
        """Compute volume-based indicators"""
        vol_indicators = {}
        
        try:
            vol_series = pd.Series(volumes)
            price_series = pd.Series(prices)
            
            # Volume moving averages
            for period in periods:
                vol_ma = vol_series.rolling(window=period).mean()
                vol_indicators[f'volume_ma_{period}'] = vol_ma.fillna(0).tolist()
            
            # Volume change
            vol_change = vol_series.pct_change().fillna(0)
            vol_indicators['volume_change_pct'] = (vol_change * 100).tolist()
            
            # Volume spike detection
            latest_vol = volumes[-1] if volumes else 0
            avg_vol = np.mean(volumes[-20:]) if len(volumes) >= 20 else np.mean(volumes)
            volume_spike = latest_vol / avg_vol if avg_vol > 0 else 0
            vol_indicators['latest_volume_spike_ratio'] = volume_spike
            
        except Exception as e:
            logger.error(f'Volume indicators computation failed: {str(e)}')
        
        return vol_indicators

class IndicatorEngine:
    def __init__(self):
        self.ti = TechnicalIndicators()
    
    def compute_all_indicators(self, stock_data):
        """Compute all technical indicators for a stock"""
        try:
            prices = [s.get('close', 0) for s in stock_data]
            volumes = [s.get('volume', 0) for s in stock_data]
            
            indicators = {
                'rsi': self.ti.compute_rsi(prices),
                'sma': self.ti.compute_moving_averages(prices),
                'ema': self.ti.compute_ema(prices),
                'bollinger': self.ti.compute_bollinger_bands(prices),
                'volume': self.ti.compute_volume_indicators(volumes, prices),
            }
            
            return indicators
        except Exception as e:
            logger.error(f'Indicator computation failed: {str(e)}')
            return {}
