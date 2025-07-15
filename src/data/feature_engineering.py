import pandas as pd
import numpy as np
import pywt
from scipy.fft import fft, ifft
import ta
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.decomposition import PCA
import logging
from typing import Dict, List, Tuple
import warnings
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)

class FeatureEngineer:
    def __init__(self):
        self.scaler = StandardScaler()
        self.pca = PCA(n_components=0.95)
        
    def add_technical_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add comprehensive technical indicators"""
        # Price-based indicators
        df['sma_10'] = ta.trend.sma_indicator(df['close'], window=10)
        df['sma_20'] = ta.trend.sma_indicator(df['close'], window=20)
        df['sma_50'] = ta.trend.sma_indicator(df['close'], window=50)
        df['ema_12'] = ta.trend.ema_indicator(df['close'], window=12)
        df['ema_26'] = ta.trend.ema_indicator(df['close'], window=26)
        
        # Bollinger Bands
        bb_indicator = ta.volatility.BollingerBands(df['close'], window=20, window_dev=2)
        df['bb_upper'] = bb_indicator.bollinger_hband()
        df['bb_lower'] = bb_indicator.bollinger_lband()
        df['bb_middle'] = bb_indicator.bollinger_mavg()
        df['bb_width'] = df['bb_upper'] - df['bb_lower']
        df['bb_position'] = (df['close'] - df['bb_lower']) / df['bb_width']
        
        # RSI
        df['rsi'] = ta.momentum.rsi(df['close'], window=14)
        df['rsi_sma'] = ta.trend.sma_indicator(df['rsi'], window=5)
        
        # MACD
        macd_indicator = ta.trend.MACD(df['close'])
        df['macd'] = macd_indicator.macd()
        df['macd_signal'] = macd_indicator.macd_signal()
        df['macd_histogram'] = macd_indicator.macd_diff()
        
        # Stochastic
        stoch_indicator = ta.momentum.StochasticOscillator(df['high'], df['low'], df['close'])
        df['stoch_k'] = stoch_indicator.stoch()
        df['stoch_d'] = stoch_indicator.stoch_signal()
        
        # Volume indicators
        df['volume_sma'] = ta.volume.volume_sma(df['close'], df['volume'], window=10)
        df['volume_weighted_price'] = ta.volume.volume_weighted_average_price(
            df['high'], df['low'], df['close'], df['volume']
        )
        
        # Volatility indicators
        df['atr'] = ta.volatility.average_true_range(df['high'], df['low'], df['close'])
        df['keltner_upper'] = ta.volatility.keltner_channel_hband(df['high'], df['low'], df['close'])
        df['keltner_lower'] = ta.volatility.keltner_channel_lband(df['high'], df['low'], df['close'])
        
        # Momentum indicators
        df['williams_r'] = ta.momentum.williams_r(df['high'], df['low'], df['close'])
        df['cci'] = ta.trend.cci(df['high'], df['low'], df['close'])
        
        # Trend indicators
        df['adx'] = ta.trend.adx(df['high'], df['low'], df['close'])
        df['aroon_up'] = ta.trend.aroon_up(df['close'])
        df['aroon_down'] = ta.trend.aroon_down(df['close'])
        
        return df
    
    def add_fourier_features(self, df: pd.DataFrame, n_components: int = 10) -> pd.DataFrame:
        """Add Fourier transform features"""
        if len(df) < 2 * n_components:
            return df
        
        # Apply FFT to price data
        price_fft = fft(df['close'].values)
        frequencies = np.fft.fftfreq(len(df))
        
        # Get the most significant frequency components
        magnitude = np.abs(price_fft)
        top_freq_idx = np.argsort(magnitude)[-n_components:]
        
        # Create features from frequency components
        for i, idx in enumerate(top_freq_idx):
            df[f'fft_real_{i}'] = np.real(price_fft[idx])
            df[f'fft_imag_{i}'] = np.imag(price_fft[idx])
            df[f'fft_magnitude_{i}'] = magnitude[idx]
            df[f'fft_phase_{i}'] = np.angle(price_fft[idx])
        
        # Reconstructed signal from top components
        reconstructed_fft = np.zeros_like(price_fft)
        reconstructed_fft[top_freq_idx] = price_fft[top_freq_idx]
        df['fft_reconstructed'] = np.real(ifft(reconstructed_fft))
        
        return df
    
    def add_wavelet_features(self, df: pd.DataFrame, wavelet: str = 'db4', levels: int = 4) -> pd.DataFrame:
        """Add wavelet transform features"""
        if len(df) < 2**levels:
            return df
        
        # Apply wavelet decomposition
        coeffs = pywt.wavedec(df['close'].values, wavelet, level=levels)
        
        # Add approximation coefficients
        for i, coeff in enumerate(coeffs):
            # Pad or truncate to match original length
            if len(coeff) < len(df):
                coeff_padded = np.pad(coeff, (0, len(df) - len(coeff)), 'constant')
            else:
                coeff_padded = coeff[:len(df)]
            
            df[f'wavelet_coeff_{i}'] = coeff_padded
        
        # Wavelet energy features
        for i, coeff in enumerate(coeffs):
            df[f'wavelet_energy_{i}'] = np.sum(coeff**2)
        
        # Wavelet entropy
        total_energy = sum(np.sum(coeff**2) for coeff in coeffs)
        for i, coeff in enumerate(coeffs):
            energy_ratio = np.sum(coeff**2) / total_energy
            if energy_ratio > 0:
                df[f'wavelet_entropy_{i}'] = -energy_ratio * np.log(energy_ratio)
            else:
                df[f'wavelet_entropy_{i}'] = 0
        
        return df
    
    def add_fractal_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add fractal and chaos theory features"""
        # Hurst exponent
        def hurst_exponent(ts, max_lag=20):
            lags = range(2, max_lag)
            tau = [np.std(np.subtract(ts[lag:], ts[:-lag])) for lag in lags]
            poly = np.polyfit(np.log(lags), np.log(tau), 1)
            return poly[0]
        
        # Calculate Hurst exponent over rolling window
        window = 50
        hurst_values = []
        for i in range(len(df)):
            start = max(0, i - window)
            end = i + 1
            if end - start >= window:
                hurst = hurst_exponent(df['close'].iloc[start:end].values)
                hurst_values.append(hurst)
            else:
                hurst_values.append(np.nan)
        
        df['hurst_exponent'] = hurst_values
        
        # Fractal dimension
        def fractal_dimension(ts, max_lag=20):
            n = len(ts)
            lags = range(1, max_lag)
            rs = []
            for lag in lags:
                diffs = np.abs(np.diff(ts, lag))
                rs.append(np.mean(diffs))
            poly = np.polyfit(np.log(lags), np.log(rs), 1)
            return 2 - poly[0]
        
        fractal_values = []
        for i in range(len(df)):
            start = max(0, i - window)
            end = i + 1
            if end - start >= window:
                fractal = fractal_dimension(df['close'].iloc[start:end].values)
                fractal_values.append(fractal)
            else:
                fractal_values.append(np.nan)
        
        df['fractal_dimension'] = fractal_values
        
        return df
    
    def add_market_microstructure(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add market microstructure features"""
        # Price impact features
        df['price_impact'] = df['close'].pct_change() / (df['volume'] + 1e-10)
        
        # Order flow imbalance
        df['high_low_ratio'] = df['high'] / df['low']
        df['close_open_ratio'] = df['close'] / df['open']
        
        # Tick-level features
        df['tick_direction'] = np.sign(df['close'].diff())
        df['tick_size'] = np.abs(df['close'].diff())
        
        # Volume-price trend
        df['vpt'] = (df['volume'] * df['close'].pct_change()).cumsum()
        
        # Money flow
        df['money_flow'] = df['volume'] * df['close']
        df['money_flow_ratio'] = df['money_flow'] / df['money_flow'].rolling(10).mean()
        
        return df
    
    def add_regime_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Add market regime features"""
        # Volatility regime
        df['volatility'] = df['close'].pct_change().rolling(20).std()
        df['vol_regime'] = pd.cut(df['volatility'], bins=3, labels=['low', 'medium', 'high'])
        
        # Trend regime
        df['trend_strength'] = df['close'].rolling(20).apply(
            lambda x: np.corrcoef(x.values, range(len(x)))[0,1]
        )
        df['trend_regime'] = pd.cut(df['trend_strength'], bins=3, labels=['down', 'sideways', 'up'])
        
        # Volume regime
        df['volume_regime'] = pd.cut(df['volume'], bins=3, labels=['low', 'medium', 'high'])
        
        return df
    
    def add_statistical_features(self, df: pd.DataFrame, windows: List[int] = [5, 10, 20, 50]) -> pd.DataFrame:
        """Add statistical features"""
        for window in windows:
            if len(df) >= window:
                # Rolling statistics
                df[f'mean_{window}'] = df['close'].rolling(window).mean()
                df[f'std_{window}'] = df['close'].rolling(window).std()
                df[f'skew_{window}'] = df['close'].rolling(window).skew()
                df[f'kurt_{window}'] = df['close'].rolling(window).kurt()
                
                # Percentiles
                df[f'q25_{window}'] = df['close'].rolling(window).quantile(0.25)
                df[f'q75_{window}'] = df['close'].rolling(window).quantile(0.75)
                
                # Z-score
                df[f'zscore_{window}'] = (df['close'] - df[f'mean_{window}']) / df[f'std_{window}']
                
                # Rolling correlation with volume
                df[f'price_volume_corr_{window}'] = df['close'].rolling(window).corr(df['volume'])
        
        return df
    
    def add_cross_asset_features(self, df: pd.DataFrame, btc_data: pd.DataFrame = None) -> pd.DataFrame:
        """Add cross-asset correlation features"""
        if btc_data is not None:
            # Merge with BTC data
            btc_data = btc_data.rename(columns={'close': 'btc_close'})
            df = pd.merge(df, btc_data[['timestamp', 'btc_close']], on='timestamp', how='left')
            
            # BTC correlation
            df['btc_correlation'] = df['close'].rolling(20).corr(df['btc_close'])
            
            # Relative performance
            df['relative_to_btc'] = df['close'] / df['btc_close']
            df['relative_to_btc_change'] = df['relative_to_btc'].pct_change()
        
        return df
    
    def create_lag_features(self, df: pd.DataFrame, lags: List[int] = [1, 2, 3, 5, 10]) -> pd.DataFrame:
        """Create lagged features"""
        for lag in lags:
            if len(df) > lag:
                df[f'close_lag_{lag}'] = df['close'].shift(lag)
                df[f'volume_lag_{lag}'] = df['volume'].shift(lag)
                df[f'return_lag_{lag}'] = df['close'].pct_change().shift(lag)
        
        return df
    
    def create_target_variables(self, df: pd.DataFrame, horizons: List[int] = [1, 5, 10, 20]) -> pd.DataFrame:
        """Create target variables for prediction"""
        for horizon in horizons:
            if len(df) > horizon:
                # Future returns
                df[f'return_{horizon}h'] = df['close'].shift(-horizon) / df['close'] - 1
                
                # Future volatility
                df[f'volatility_{horizon}h'] = df['close'].pct_change().shift(-horizon).rolling(horizon).std()
                
                # Future high/low
                df[f'future_high_{horizon}h'] = df['high'].shift(-horizon)
                df[f'future_low_{horizon}h'] = df['low'].shift(-horizon)
                
                # Classification targets
                df[f'direction_{horizon}h'] = np.where(df[f'return_{horizon}h'] > 0, 1, 0)
                
                # Volatility breakout
                current_vol = df['close'].pct_change().rolling(20).std()
                future_vol = df[f'volatility_{horizon}h']
                df[f'vol_breakout_{horizon}h'] = np.where(future_vol > current_vol * 1.5, 1, 0)
        
        return df
    
    def engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Main feature engineering pipeline"""
        logger.info("Starting feature engineering...")
        
        # Sort by timestamp
        df = df.sort_values('timestamp').reset_index(drop=True)
        
        # Add all feature categories
        df = self.add_technical_indicators(df)
        df = self.add_fourier_features(df)
        df = self.add_wavelet_features(df)
        df = self.add_fractal_features(df)
        df = self.add_market_microstructure(df)
        df = self.add_regime_features(df)
        df = self.add_statistical_features(df)
        df = self.create_lag_features(df)
        df = self.create_target_variables(df)
        
        # Handle missing values
        df = df.fillna(method='ffill').fillna(method='bfill')
        
        # Remove infinite values
        df = df.replace([np.inf, -np.inf], np.nan)
        df = df.fillna(method='ffill').fillna(method='bfill')
        
        logger.info(f"Feature engineering completed. Shape: {df.shape}")
        return df
    
    def select_features(self, df: pd.DataFrame, target_col: str, method: str = 'correlation') -> List[str]:
        """Feature selection"""
        # Get numeric columns only
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        
        # Remove target and timestamp columns
        feature_cols = [col for col in numeric_cols if col not in [target_col, 'timestamp'] and not col.startswith('future_')]
        
        if method == 'correlation':
            # Correlation-based selection
            correlations = df[feature_cols].corrwith(df[target_col]).abs()
            selected_features = correlations.nlargest(50).index.tolist()
            
        elif method == 'pca':
            # PCA-based selection
            X = df[feature_cols].fillna(0)
            X_scaled = self.scaler.fit_transform(X)
            self.pca.fit(X_scaled)
            selected_features = feature_cols  # Use all features for PCA
            
        else:
            selected_features = feature_cols
        
        return selected_features

if __name__ == "__main__":
    # Example usage
    df = pd.read_csv("data/historical_data.csv")
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    engineer = FeatureEngineer()
    featured_df = engineer.engineer_features(df)
    
    # Save engineered features
    featured_df.to_csv("data/featured_data.csv", index=False)
    print(f"Engineered features saved. Shape: {featured_df.shape}")