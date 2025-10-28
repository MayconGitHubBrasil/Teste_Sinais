# modules/advanced_feature_engineering.py
import pandas as pd
import numpy as np
import talib
from datetime import datetime, timedelta
import requests
import warnings
warnings.filterwarnings('ignore')

class AdvancedFeatureEngineer:
    def __init__(self):
        self.feature_count = 0
        print("🛠️ ENGINEER DE FEATURES AVANÇADO INICIALIZADO")
    
    def engineer_advanced_features(self, df):
        """Feature engineering avançado com 50+ features"""
        if len(df) < 100:
            return pd.DataFrame()
            
        try:
            close = df['close'].values.astype(np.float64)
            high = df['high'].values.astype(np.float64)
            low = df['low'].values.astype(np.float64)
            volume = df['volume'].values if 'volume' in df.columns else np.ones(len(close))
            
            features = {}
            
            # === PRICE-BASED FEATURES ===
            features['price'] = close[-1]
            features['log_price'] = np.log(close[-1])
            
            # Retornos multi-período
            for period in [1, 3, 5, 10, 20]:
                if len(close) > period:
                    features[f'return_{period}'] = (close[-1] - close[-period]) / close[-period]
                else:
                    features[f'return_{period}'] = 0
            
            # === MOVING AVERAGES COMPLEXAS ===
            for period in [5, 10, 20, 50, 100]:
                if len(close) >= period:
                    # SMA
                    sma = talib.SMA(close, period)[-1]
                    features[f'sma_{period}'] = sma
                    features[f'price_vs_sma_{period}'] = (close[-1] - sma) / sma
                    
                    # EMA
                    ema = talib.EMA(close, period)[-1]
                    features[f'ema_{period}'] = ema
                    features[f'price_vs_ema_{period}'] = (close[-1] - ema) / ema
                    
                    # WMA
                    wma = talib.WMA(close, period)[-1]
                    features[f'wma_{period}'] = wma
                    
                    # Crossovers
                    if period > 5:
                        features[f'sma_cross_{period}'] = 1 if sma > features.get(f'sma_{period//2}', sma) else -1
            
            # === VOLATILITY FEATURES ===
            for period in [10, 20, 50]:
                if len(close) >= period:
                    returns = np.diff(np.log(close[-period:]))
                    features[f'volatility_{period}'] = np.std(returns) if len(returns) > 0 else 0.01
                    features[f'volatility_ratio_{period}'] = features[f'volatility_{period}'] / features.get('volatility_20', 0.01)
            
            # ATR e variantes
            features['atr_14'] = talib.ATR(high, low, close, 14)[-1]
            features['natr_14'] = talib.NATR(high, low, close, 14)[-1]
            features['true_range'] = talib.TRANGE(high, low, close)[-1]
            
            # === MOMENTUM INDICATORS ===
            # RSI múltiplo
            for period in [7, 14, 21]:
                rsi = talib.RSI(close, period)
                features[f'rsi_{period}'] = rsi[-1] if not np.isnan(rsi[-1]) else 50
            
            # MACD avançado
            macd, macd_signal, macd_hist = talib.MACD(close)
            features['macd'] = macd[-1] if not np.isnan(macd[-1]) else 0
            features['macd_signal'] = macd_signal[-1] if not np.isnan(macd_signal[-1]) else 0
            features['macd_hist'] = macd_hist[-1] if not np.isnan(macd_hist[-1]) else 0
            features['macd_hist_change'] = macd_hist[-1] - macd_hist[-2] if len(macd_hist) > 1 else 0
            
            # Stochastic
            slowk, slowd = talib.STOCH(high, low, close)
            features['stoch_k'] = slowk[-1] if not np.isnan(slowk[-1]) else 50
            features['stoch_d'] = slowd[-1] if not np.isnan(slowd[-1]) else 50
            
            # Williams %R
            willr = talib.WILLR(high, low, close, 14)
            features['williams_r'] = willr[-1] if not np.isnan(willr[-1]) else -50
            
            # CCI
            cci = talib.CCI(high, low, close, 14)
            features['cci'] = cci[-1] if not np.isnan(cci[-1]) else 0
            
            # === VOLUME FEATURES ===
            if np.any(volume) and not np.all(volume == 0):
                features['volume'] = volume[-1]
                features['volume_sma_20'] = talib.SMA(volume, 20)[-1] if len(volume) >= 20 else volume[-1]
                features['volume_ratio'] = volume[-1] / features['volume_sma_20'] if features['volume_sma_20'] > 0 else 1
                
                # Volume indicators
                obv = talib.OBV(close, volume)
                features['obv'] = obv[-1] if len(obv) > 0 else 0
                features['obv_change'] = obv[-1] - obv[-5] if len(obv) > 5 else 0
                
                ad = talib.AD(high, low, close, volume)
                features['ad_line'] = ad[-1] if len(ad) > 0 else 0
            else:
                features['volume'] = 0
                features['volume_ratio'] = 1
                features['obv'] = 0
                features['obv_change'] = 0
                features['ad_line'] = 0
            
            # === TREND INDICATORS ===
            features['adx'] = talib.ADX(high, low, close, 14)[-1]
            features['adxr'] = talib.ADXR(high, low, close, 14)[-1]
            
            # Directional Movement
            plus_di = talib.PLUS_DI(high, low, close, 14)
            minus_di = talib.MINUS_DI(high, low, close, 14)
            features['plus_di'] = plus_di[-1] if not np.isnan(plus_di[-1]) else 0
            features['minus_di'] = minus_di[-1] if not np.isnan(minus_di[-1]) else 0
            features['di_cross'] = 1 if features['plus_di'] > features['minus_di'] else -1
            
            # === CYCLE INDICATORS ===
            features['ht_trendline'] = talib.HT_TRENDLINE(close)[-1]
            sine, leadsine = talib.HT_SINE(close)
            features['ht_sine'] = sine[-1] if not np.isnan(sine[-1]) else 0
            features['ht_leadsine'] = leadsine[-1] if not np.isnan(leadsine[-1]) else 0
            
            # === PATTERN RECOGNITION ===
            open_data = df['open'].values.astype(np.float64) if 'open' in df.columns else close
            
            # Bullish/Bearish patterns
            patterns = {
                'CDL2CROWS': talib.CDL2CROWS(open_data, high, low, close),
                'CDL3BLACKCROWS': talib.CDL3BLACKCROWS(open_data, high, low, close),
                'CDL3INSIDE': talib.CDL3INSIDE(open_data, high, low, close),
                'CDL3LINESTRIKE': talib.CDL3LINESTRIKE(open_data, high, low, close),
                'CDL3OUTSIDE': talib.CDL3OUTSIDE(open_data, high, low, close),
                'CDL3STARSINSOUTH': talib.CDL3STARSINSOUTH(open_data, high, low, close),
                'CDL3WHITESOLDIERS': talib.CDL3WHITESOLDIERS(open_data, high, low, close),
                'CDLHAMMER': talib.CDLHAMMER(open_data, high, low, close),
                'CDLDOJI': talib.CDLDOJI(open_data, high, low, close),
            }
            
            for pattern_name, pattern_values in patterns.items():
                features[f'pattern_{pattern_name.lower()}'] = pattern_values[-1] if len(pattern_values) > 0 else 0
            
            # === STATISTICAL FEATURES ===
            if len(close) >= 50:
                recent_close = close[-50:]
                features['price_skewness'] = pd.Series(recent_close).skew()
                features['price_kurtosis'] = pd.Series(recent_close).kurtosis()
                features['price_zscore'] = (close[-1] - np.mean(recent_close)) / np.std(recent_close) if np.std(recent_close) > 0 else 0
            
            # === CORRELATION FEATURES ===
            if len(close) >= 30:
                # Auto-correlation
                autocorr_5 = np.corrcoef(close[-25:-5], close[-20:])[0,1] if len(close) >= 25 else 0
                features['autocorr_5'] = autocorr_5 if not np.isnan(autocorr_5) else 0
            
            # === MARKET REGIME ===
            volatility_20 = features.get('volatility_20', 0.01)
            if volatility_20 > 0.02:
                features['market_regime'] = 2  # High volatility
            elif volatility_20 > 0.01:
                features['market_regime'] = 1  # Medium volatility
            else:
                features['market_regime'] = 0  # Low volatility
            
            # === TIME-BASED FEATURES ===
            if 'datetime' in df.columns:
                try:
                    last_time = pd.to_datetime(df['datetime'].iloc[-1])
                    features['hour'] = last_time.hour
                    features['day_of_week'] = last_time.dayofweek
                    features['is_weekend'] = 1 if last_time.dayofweek >= 5 else 0
                except:
                    features['hour'] = 12
                    features['day_of_week'] = 0
                    features['is_weekend'] = 0
            
            self.feature_count = len(features)
            print(f"✅ {self.feature_count} features avançadas geradas")
            
            return pd.DataFrame([features])
            
        except Exception as e:
            print(f"❌ Erro feature engineering avançado: {e}")
            return pd.DataFrame()
    
    def get_feature_importance_report(self, model, feature_names):
        """Relatório de importância de features"""
        if hasattr(model, 'feature_importances_'):
            importances = model.feature_importances_
            feature_imp = pd.DataFrame({
                'feature': feature_names,
                'importance': importances
            }).sort_values('importance', ascending=False)
            
            print("\n🔝 TOP 20 FEATURES MAIS IMPORTANTES:")
            print("=" * 50)
            for _, row in feature_imp.head(20).iterrows():
                print(f"  {row['feature']}: {row['importance']:.4f}")
            
            return feature_imp
        return None