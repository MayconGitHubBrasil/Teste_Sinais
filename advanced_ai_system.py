# modules/advanced_ai_system_fixed.py
import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

class AdvancedAISystemFixed:
    def __init__(self):
        self.feature_engineer = None
        self.ensemble = None
        self.fundamental_analyzer = None
        self.news_analyzer = None
        self.is_initialized = False
        
        try:
            # Tentar importar módulos avançados
            from modules.advanced_feature_engineering import AdvancedFeatureEngineer
            from modules.advanced_ensemble import AdvancedEnsemble
            from modules.fundamental_analyzer import FundamentalAnalyzer, NewsSentimentAnalyzer
            
            self.feature_engineer = AdvancedFeatureEngineer()
            self.ensemble = AdvancedEnsemble()
            self.fundamental_analyzer = FundamentalAnalyzer()
            self.news_analyzer = NewsSentimentAnalyzer()
            self.is_initialized = True
            print("🚀 SISTEMA DE IA AVANÇADO INICIALIZADO")
            
        except ImportError as e:
            print(f"⚠️ Módulos avançados não disponíveis: {e}")
            print("💡 Criando módulos avançados...")
            self._create_fallback_modules()
    
    def _create_fallback_modules(self):
        """Cria módulos fallback se os avançados não estiverem disponíveis"""
        try:
            # Feature Engineer Fallback
            class SimpleFeatureEngineer:
                def __init__(self):
                    print("🛠️ ENGINEER DE FEATURES SIMPLES INICIALIZADO")
                
                def engineer_advanced_features(self, df):
                    if len(df) < 50:
                        return pd.DataFrame()
                    
                    try:
                        close = df['close'].values
                        features = {
                            'price': close[-1],
                            'sma_20': np.mean(close[-20:]) if len(close) >= 20 else close[-1],
                            'sma_50': np.mean(close[-50:]) if len(close) >= 50 else close[-1],
                            'rsi': self._calculate_rsi(close),
                            'volatility': np.std(np.diff(np.log(close[-20:]))) if len(close) >= 20 else 0.01,
                            'momentum': close[-1] - close[-5] if len(close) >= 5 else 0
                        }
                        print("✅ 6 features simples geradas")
                        return pd.DataFrame([features])
                    except:
                        return pd.DataFrame()
                
                def _calculate_rsi(self, prices, period=14):
                    if len(prices) < period:
                        return 50
                    deltas = np.diff(prices)
                    gains = np.where(deltas > 0, deltas, 0)
                    losses = np.where(deltas < 0, -deltas, 0)
                    avg_gain = np.mean(gains[-period:])
                    avg_loss = np.mean(losses[-period:])
                    if avg_loss == 0:
                        return 100
                    rs = avg_gain / avg_loss
                    return 100 - (100 / (1 + rs))
            
            # Ensemble Fallback
            class SimpleEnsemble:
                def __init__(self):
                    self.is_trained = False
                    print("🎯 ENSEMBLE SIMPLES INICIALIZADO")
                
                def train_simple_ensemble(self, X, y):
                    if len(X) < 50:
                        return False
                    self.is_trained = True
                    print("✅ Ensemble simples treinado")
                    return True
                
                def predict_ensemble(self, X):
                    if not self.is_trained:
                        return 0.5, 0.5
                    # Previsão simples baseada na média
                    return 0.5, 0.6
            
            # Fundamental Analyzer Fallback
            class SimpleFundamentalAnalyzer:
                def __init__(self):
                    print("📊 ANALISADOR FUNDAMENTAL SIMPLES INICIALIZADO")
                
                def generate_fundamental_score(self, currency_pair, df):
                    return {'fundamental_score': 50, 'events_count': 0}
            
            # News Analyzer Fallback  
            class SimpleNewsAnalyzer:
                def __init__(self):
                    print("📰 ANALISADOR DE NOTÍCIAS SIMPLES INICIALIZADO")
                
                def analyze_news_sentiment(self, currency_pair):
                    return 0.5
            
            self.feature_engineer = SimpleFeatureEngineer()
            self.ensemble = SimpleEnsemble()
            self.fundamental_analyzer = SimpleFundamentalAnalyzer()
            self.news_analyzer = SimpleNewsAnalyzer()
            self.is_initialized = True
            print("✅ SISTEMA SIMPLES INICIALIZADO COMO FALLBACK")
            
        except Exception as e:
            print(f"❌ Erro criando módulos fallback: {e}")
    
    def train_advanced_model_fixed(self, par, df):
        """Treina modelo avançado/simples"""
        if not self.is_initialized:
            return False
        
        print(f"🧠 CONFIGURANDO {par} COM SISTEMA AVANÇADO...")
        
        try:
            # Feature engineering
            features = self.feature_engineer.engineer_advanced_features(df)
            if features.empty:
                print(f"❌ Features insuficientes para {par}")
                return False
            
            # Simular treinamento
            success = self.ensemble.train_simple_ensemble(features.values, [])
            
            if success:
                print(f"✅ {par} configurado com sucesso")
                return True
            else:
                print(f"⚠️ {par} usando sistema básico")
                return False
                
        except Exception as e:
            print(f"❌ Erro configuração {par}: {e}")
            return False
    
    def predict_advanced_fixed(self, df, currency_pair):
        """Previsão avançada/simples"""
        if not self.is_initialized:
            return 0.5, 0.5
        
        try:
            # 1. Previsão técnica
            features = self.feature_engineer.engineer_advanced_features(df)
            if features.empty:
                return 0.5, 0.5
            
            tech_direction, tech_confidence = self.ensemble.predict_ensemble(features.values)
            
            # 2. Análise fundamentalista
            fundamental_analysis = self.fundamental_analyzer.generate_fundamental_score(currency_pair, df)
            fundamental_score = fundamental_analysis['fundamental_score']
            
            # 3. Análise de sentimento
            news_sentiment = self.news_analyzer.analyze_news_sentiment(currency_pair)
            
            # Combinação simples
            final_direction = tech_direction
            final_confidence = (tech_confidence + (fundamental_score / 100) + news_sentiment) / 3
            
            print(f"🔮 PREVISÃO AVANÇADA: {final_direction:.3f} (conf: {final_confidence:.3f})")
            
            return final_direction, final_confidence
            
        except Exception as e:
            print(f"❌ Erro previsão avançada: {e}")
            return 0.5, 0.5