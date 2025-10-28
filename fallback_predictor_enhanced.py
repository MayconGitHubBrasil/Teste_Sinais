# modules/fallback_predictor_enhanced.py
import pandas as pd
import numpy as np
import talib

class FallbackPredictorEnhanced:
    def __init__(self):
        self.fallback_methods = ['technical_momentum', 'price_action', 'volatility_breakout']
    
    def technical_momentum_fallback(self, df):
        """Fallback baseado em momentum técnico - APRIMORADO"""
        if len(df) < 20:
            return 0.5, 0.5
        
        close = df['close'].values.astype(np.float64)
        high = df['high'].values.astype(np.float64)
        low = df['low'].values.astype(np.float64)
        
        # Múltiplos indicadores para decisão mais robusta
        indicators = {}
        
        # RSI (14 e 21)
        rsi_14 = talib.RSI(close, 14)
        rsi_21 = talib.RSI(close, 21)
        indicators['rsi_14'] = rsi_14[-1] if not np.isnan(rsi_14[-1]) else 50
        indicators['rsi_21'] = rsi_21[-1] if not np.isnan(rsi_21[-1]) else 50
        
        # MACD
        macd, macd_signal, macd_hist = talib.MACD(close)
        indicators['macd'] = macd[-1] if not np.isnan(macd[-1]) else 0
        indicators['macd_hist'] = macd_hist[-1] if not np.isnan(macd_hist[-1]) else 0
        
        # Médias móveis
        sma_20 = talib.SMA(close, 20)
        sma_50 = talib.SMA(close, 50)
        ema_12 = talib.EMA(close, 12)
        ema_26 = talib.EMA(close, 26)
        
        indicators['sma_20'] = sma_20[-1] if not np.isnan(sma_20[-1]) else close[-1]
        indicators['sma_50'] = sma_50[-1] if not np.isnan(sma_50[-1]) else close[-1]
        indicators['ema_12'] = ema_12[-1] if not np.isnan(ema_12[-1]) else close[-1]
        indicators['ema_26'] = ema_26[-1] if not np.isnan(ema_26[-1]) else close[-1]
        
        # Estocástico
        stoch_k, stoch_d = talib.STOCH(high, low, close)
        indicators['stoch_k'] = stoch_k[-1] if not np.isnan(stoch_k[-1]) else 50
        indicators['stoch_d'] = stoch_d[-1] if not np.isnan(stoch_d[-1]) else 50
        
        # Cálculo de pontuação mais sofisticado
        score = 0
        confidence_factors = []
        
        # RSI - sobrecomprado/sobrevendido
        if indicators['rsi_14'] < 30 and indicators['rsi_21'] < 35:
            score += 2
            confidence_factors.append(0.8)
        elif indicators['rsi_14'] > 70 and indicators['rsi_21'] > 65:
            score -= 2
            confidence_factors.append(0.8)
        elif 40 < indicators['rsi_14'] < 60:
            confidence_factors.append(0.6)
        
        # MACD - momentum
        if indicators['macd_hist'] > 0:
            score += 1
            confidence_factors.append(0.7)
        else:
            score -= 1
            confidence_factors.append(0.7)
        
        # Médias móveis - tendência
        if indicators['ema_12'] > indicators['ema_26'] and indicators['sma_20'] > indicators['sma_50']:
            score += 2
            confidence_factors.append(0.9)
        elif indicators['ema_12'] < indicators['ema_26'] and indicators['sma_20'] < indicators['sma_50']:
            score -= 2
            confidence_factors.append(0.9)
        
        # Estocástico
        if indicators['stoch_k'] < 20 and indicators['stoch_d'] < 20:
            score += 1
            confidence_factors.append(0.6)
        elif indicators['stoch_k'] > 80 and indicators['stoch_d'] > 80:
            score -= 1
            confidence_factors.append(0.6)
        
        # Preço vs médias
        current_price = close[-1]
        if current_price > indicators['sma_20']:
            score += 1
        else:
            score -= 1
        
        # Converter para direção 0-1
        max_score = 7  # Pontuação máxima possível
        normalized_score = score / max_score
        direction = 0.5 + (normalized_score * 0.5)
        direction = max(0.1, min(0.9, direction))
        
        # Confiança baseada na consistência dos sinais
        if confidence_factors:
            avg_confidence = np.mean(confidence_factors)
            consistency = len([cf for cf in confidence_factors if cf > 0.7]) / len(confidence_factors)
            confidence = 0.5 + (avg_confidence * 0.3) + (consistency * 0.2)
        else:
            confidence = 0.5
        
        confidence = min(0.9, max(0.3, confidence))
        
        return direction, confidence
    
    def get_fallback_prediction(self, df, method='technical_momentum'):
        """Obtém previsão de fallback aprimorada"""
        if method == 'technical_momentum':
            return self.technical_momentum_fallback(df)
        else:
            return 0.5, 0.5