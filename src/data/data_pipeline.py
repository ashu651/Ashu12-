import pandas as pd
import numpy as np
import ccxt
import yfinance as yf
from datetime import datetime, timedelta
import asyncio
import aiohttp
from typing import Dict, List, Optional
import logging
from concurrent.futures import ThreadPoolExecutor
import yaml

logger = logging.getLogger(__name__)

class DataPipeline:
    def __init__(self, config_path: str):
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        self.exchanges = self._initialize_exchanges()
        self.symbols = self.config['trading']['symbols']
        self.timeframes = self.config['trading']['timeframes']
        
    def _initialize_exchanges(self) -> Dict:
        """Initialize exchange connections"""
        exchanges = {}
        
        # Binance
        if 'binance' in self.config['trading']['exchanges']:
            exchanges['binance'] = ccxt.binance({
                'apiKey': self.config.get('binance_api_key', ''),
                'secret': self.config.get('binance_secret_key', ''),
                'sandbox': False,
                'rateLimit': 1200,
                'enableRateLimit': True,
            })
        
        # KuCoin
        if 'kucoin' in self.config['trading']['exchanges']:
            exchanges['kucoin'] = ccxt.kucoin({
                'apiKey': self.config.get('kucoin_api_key', ''),
                'secret': self.config.get('kucoin_secret_key', ''),
                'password': self.config.get('kucoin_passphrase', ''),
                'sandbox': False,
                'rateLimit': 1200,
                'enableRateLimit': True,
            })
        
        return exchanges
    
    async def fetch_historical_data(self, symbol: str, timeframe: str, limit: int = 1000) -> pd.DataFrame:
        """Fetch historical OHLCV data from multiple exchanges"""
        all_data = []
        
        for exchange_name, exchange in self.exchanges.items():
            try:
                ohlcv = exchange.fetch_ohlcv(symbol, timeframe, limit=limit)
                df = pd.DataFrame(ohlcv, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume'])
                df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
                df['exchange'] = exchange_name
                df['symbol'] = symbol
                df['timeframe'] = timeframe
                all_data.append(df)
                
            except Exception as e:
                logger.error(f"Error fetching data from {exchange_name}: {e}")
                continue
        
        if not all_data:
            return pd.DataFrame()
        
        # Combine data from all exchanges
        combined_df = pd.concat(all_data, ignore_index=True)
        
        # Calculate weighted average prices
        result = combined_df.groupby(['timestamp', 'symbol', 'timeframe']).agg({
            'open': 'mean',
            'high': 'max',
            'low': 'min',
            'close': 'mean',
            'volume': 'sum'
        }).reset_index()
        
        return result.sort_values('timestamp')
    
    def fetch_macro_data(self) -> pd.DataFrame:
        """Fetch macroeconomic data"""
        macro_data = []
        
        try:
            # VIX (Fear & Greed Index)
            vix = yf.download("^VIX", period="1y", interval="1d")
            vix_data = vix['Close'].reset_index()
            vix_data.columns = ['date', 'vix']
            macro_data.append(vix_data)
            
            # DXY (Dollar Index)
            dxy = yf.download("DX-Y.NYB", period="1y", interval="1d")
            dxy_data = dxy['Close'].reset_index()
            dxy_data.columns = ['date', 'dxy']
            macro_data.append(dxy_data)
            
            # Gold
            gold = yf.download("GC=F", period="1y", interval="1d")
            gold_data = gold['Close'].reset_index()
            gold_data.columns = ['date', 'gold']
            macro_data.append(gold_data)
            
        except Exception as e:
            logger.error(f"Error fetching macro data: {e}")
            return pd.DataFrame()
        
        # Merge all macro data
        result = macro_data[0]
        for data in macro_data[1:]:
            result = pd.merge(result, data, on='date', how='outer')
        
        return result.sort_values('date')
    
    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and preprocess data"""
        # Remove duplicates
        df = df.drop_duplicates(subset=['timestamp', 'symbol', 'timeframe'])
        
        # Handle missing values
        df = df.fillna(method='ffill').fillna(method='bfill')
        
        # Remove outliers using IQR method
        for col in ['open', 'high', 'low', 'close', 'volume']:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            df = df[(df[col] >= Q1 - 1.5 * IQR) & (df[col] <= Q3 + 1.5 * IQR)]
        
        # Validate OHLC relationships
        df = df[(df['low'] <= df['high']) & 
                (df['low'] <= df['open']) & 
                (df['low'] <= df['close']) &
                (df['high'] >= df['open']) & 
                (df['high'] >= df['close'])]
        
        return df
    
    def merge_datasets(self, price_data: pd.DataFrame, macro_data: pd.DataFrame, 
                      sentiment_data: pd.DataFrame = None) -> pd.DataFrame:
        """Merge different data sources"""
        # Convert timestamp to date for merging
        price_data['date'] = price_data['timestamp'].dt.date
        macro_data['date'] = pd.to_datetime(macro_data['date']).dt.date
        
        # Merge price and macro data
        merged = pd.merge(price_data, macro_data, on='date', how='left')
        
        # Forward fill macro data
        merged = merged.fillna(method='ffill')
        
        # Add sentiment data if available
        if sentiment_data is not None:
            sentiment_data['date'] = pd.to_datetime(sentiment_data['date']).dt.date
            merged = pd.merge(merged, sentiment_data, on='date', how='left')
        
        return merged
    
    async def get_realtime_data(self, symbol: str) -> Dict:
        """Get real-time price data"""
        try:
            exchange = self.exchanges['binance']  # Use primary exchange
            ticker = exchange.fetch_ticker(symbol)
            
            return {
                'symbol': symbol,
                'price': ticker['last'],
                'volume': ticker['quoteVolume'],
                'change': ticker['change'],
                'change_percent': ticker['percentage'],
                'timestamp': datetime.now(),
                'bid': ticker['bid'],
                'ask': ticker['ask']
            }
        except Exception as e:
            logger.error(f"Error fetching real-time data: {e}")
            return {}
    
    def save_data(self, data: pd.DataFrame, filename: str):
        """Save data to CSV"""
        data.to_csv(f"data/{filename}", index=False)
        logger.info(f"Data saved to data/{filename}")
    
    async def run_data_pipeline(self):
        """Run the complete data pipeline"""
        logger.info("Starting data pipeline...")
        
        all_price_data = []
        
        # Fetch historical data for all symbols and timeframes
        for symbol in self.symbols:
            for timeframe in self.timeframes:
                df = await self.fetch_historical_data(symbol, timeframe)
                if not df.empty:
                    all_price_data.append(df)
        
        if all_price_data:
            # Combine all price data
            price_data = pd.concat(all_price_data, ignore_index=True)
            price_data = self.clean_data(price_data)
            
            # Fetch macro data
            macro_data = self.fetch_macro_data()
            
            # Merge datasets
            if not macro_data.empty:
                final_data = self.merge_datasets(price_data, macro_data)
            else:
                final_data = price_data
            
            # Save data
            self.save_data(final_data, "historical_data.csv")
            self.save_data(macro_data, "macro_data.csv")
            
            logger.info("Data pipeline completed successfully")
            return final_data
        
        else:
            logger.error("No data fetched from any exchange")
            return pd.DataFrame()

if __name__ == "__main__":
    pipeline = DataPipeline("config/settings.yaml")
    asyncio.run(pipeline.run_data_pipeline())