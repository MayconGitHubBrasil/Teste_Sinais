# modules/ai_decision.py (VERSÃO COMPLETA COM SISTEMA HÍBRIDO)
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import TimeSeriesSplit
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import precision_score
import joblib
import talib
import sys
import os
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modules.database_manager import DatabaseManager
from modules.technical_analyzer import AdvancedTechnicalAnalyzer

class ForexAIAgentOptimized:
    def __init__(self):
        self.db = DatabaseManager()
        self.analyzer = AdvancedTechnicalAnalyzer()
        self.model = None
        self.scaler = StandardScaler()
        self.model_trained = False
        self.expected_features = None
        self.performance_metrics = {}
        
        # ✅ SISTEMA HÍBRIDO 
        try:
            from modules.advanced_models import AdvancedLSTMModel
            from modules.hybrid_predictor import HybridAIPredictor
            
            self.lstm_model = AdvancedLSTMModel()
            self.hybrid_predictor = HybridAIPredictor()
            self.use_hybrid = True
            print("🤖 IA HÍBRIDA INICIALIZADA (RF + LSTM)")
        except ImportError as e:
            print(f"⚠️ Sistema híbrido não disponível: {e}")
            self.use_hybrid = False
        except Exception as e:
            print(f"⚠️ Erro inicializando sistema híbrido: {e}")
            self.use_hybrid = False

    def ensure_float64(self, data):
        """Garantir que os dados são float64 para TA-Lib"""
        return np.array(data, dtype=np.float64)

    def get_base_features(self):
        """Retornar conjunto BASE de features que SEMPRE serão usadas"""
        return [
            'close', 'returns_5', 'SMA_20', 'SMA_50', 'RSI', 
            'MACD', 'MACD_signal', 'price_vs_sma20', 'sma20_vs_sma50', 
            'volatility'
        ]

    def engineer_features_consistent(self, df):
        """Feature Engineering CONSISTENTE - sempre as mesmas features"""
        if len(df) < 30:
            return pd.DataFrame()
            
        try:
            # Garantir tipos float64 para TA-Lib
            close = self.ensure_float64(df['close'].values)
            high = self.ensure_float64(df['high'].values)
            low = self.ensure_float64(df['low'].values)
            
            features = {}
            
            # FEATURES BASE (SEMPRE as mesmas)
            features['close'] = float(close[-1])
            features['returns_5'] = float((close[-1] - close[-5]) / close[-5]) if len(close) > 5 else 0.0
            
            # Médias móveis
            if len(close) >= 20:
                sma_20 = talib.SMA(close, 20)
                features['SMA_20'] = float(sma_20[-1]) if not np.isnan(sma_20[-1]) else float(close[-1])
            else:
                features['SMA_20'] = float(close[-1])
                
            if len(close) >= 50:
                sma_50 = talib.SMA(close, 50)
                features['SMA_50'] = float(sma_50[-1]) if not np.isnan(sma_50[-1]) else float(close[-1])
            else:
                features['SMA_50'] = float(close[-1])
            
            # RSI
            if len(close) >= 14:
                rsi = talib.RSI(close, 14)
                features['RSI'] = float(rsi[-1]) if not np.isnan(rsi[-1]) else 50.0
            else:
                features['RSI'] = 50.0
            
            # MACD
            if len(close) >= 26:
                macd, macd_signal, _ = talib.MACD(close)
                features['MACD'] = float(macd[-1]) if not np.isnan(macd[-1]) else 0.0
                features['MACD_signal'] = float(macd_signal[-1]) if not np.isnan(macd_signal[-1]) else 0.0
            else:
                features['MACD'] = 0.0
                features['MACD_signal'] = 0.0
            
            # Posição relativa
            features['price_vs_sma20'] = float((close[-1] - features['SMA_20']) / features['SMA_20']) if features['SMA_20'] != 0 else 0.0
            features['sma20_vs_sma50'] = float((features['SMA_20'] - features['SMA_50']) / features['SMA_50']) if features['SMA_50'] != 0 else 0.0
            
            # Volatilidade
            if len(close) >= 20:
                returns = np.diff(np.log(close))
                features['volatility'] = float(np.std(returns[-19:])) if len(returns) >= 19 else 0.01
            else:
                features['volatility'] = 0.01
            
            # GARANTIR que temos TODAS as features base
            base_features = self.get_base_features()
            for feature in base_features:
                if feature not in features:
                    features[feature] = 0.0  # Valor padrão se faltar
                    
            # Criar DataFrame apenas com as features base
            features_df = pd.DataFrame([{k: features[k] for k in base_features}])
            
            return features_df
            
        except Exception as e:
            print(f"⚠️ Erro feature engineering: {e}")
            # Fallback com todas as features base
            fallback_features = {feature: 0.0 for feature in self.get_base_features()}
            fallback_features['close'] = float(df['close'].iloc[-1]) if len(df) > 0 else 1.0
            fallback_features['SMA_20'] = fallback_features['close']
            fallback_features['RSI'] = 50.0
            return pd.DataFrame([fallback_features])

    def align_features(self, features_df):
        """Alinhar features com as esperadas pelo modelo"""
        if self.expected_features is None:
            return features_df
            
        # Garantir que temos todas as features esperadas
        for feature in self.expected_features:
            if feature not in features_df.columns:
                features_df[feature] = 0.0
                
        # Manter apenas as features esperadas, na ordem correta
        features_df = features_df[self.expected_features]
        
        return features_df

    def prepare_training_data_consistent(self, par):
        """Preparar dados com features consistentes"""
        conn = self.db.get_connection()
        
        try:
            query = f"""
                SELECT datetime, open, high, low, close, volume
                FROM precios_forex 
                WHERE par = ? 
                ORDER BY datetime
            """
            df = pd.read_sql_query(query, conn, params=(par,))
            
            print(f"📈 Dados disponíveis para {par}: {len(df)} registros")
            
            if len(df) < 100:
                return None, None
            
            # Criar features e targets
            feature_dfs = []
            targets = []
            
            for i in range(30, len(df) - 10):
                window_data = df.iloc[i-30:i]
                features = self.engineer_features_consistent(window_data)
                
                if not features.empty:
                    # Target
                    future_idx = min(i + 10, len(df) - 1)
                    future_price = df.iloc[future_idx]['close']
                    current_price = df.iloc[i]['close']
                    price_change = (future_price - current_price) / current_price
                    
                    if price_change > 0.0002:
                        target = 1
                    elif price_change < -0.0002:
                        target = 0
                    else:
                        continue
                    
                    feature_dfs.append(features)
                    targets.append(target)
            
            if len(feature_dfs) < 50:
                return None, None
                
            X = pd.concat(feature_dfs, ignore_index=True)
            y = np.array(targets)
            
            # Definir features esperadas
            self.expected_features = X.columns.tolist()
            print(f"✅ Features esperadas definidas: {len(self.expected_features)} features")
            
            # Balanceamento simples
            from sklearn.utils import resample
            df_combined = pd.concat([X, pd.Series(y, name='target')], axis=1)
            class_0 = df_combined[df_combined['target'] == 0]
            class_1 = df_combined[df_combined['target'] == 1]
            
            n_samples = min(len(class_0), len(class_1))
            if n_samples > 0:
                class_0_balanced = resample(class_0, n_samples=n_samples, random_state=42)
                class_1_balanced = resample(class_1, n_samples=n_samples, random_state=42)
                df_balanced = pd.concat([class_0_balanced, class_1_balanced])
                X = df_balanced.drop('target', axis=1)
                y = df_balanced['target'].values
            
            # Limpeza
            X = X.fillna(0)
            X = X.replace([np.inf, -np.inf], 0)
            
            print(f"✅ Dados consistentes: {len(X)} amostras")
            return X, y
            
        except Exception as e:
            print(f"❌ Erro preparando dados {par}: {e}")
            return None, None
        finally:
            conn.close()

    def create_simple_model(self):
        """Modelo simples e estável"""
        return RandomForestClassifier(
            n_estimators=50,
            max_depth=8,
            min_samples_split=15,
            min_samples_leaf=8,
            random_state=42,
            n_jobs=-1
        )

    def train_model_final(self, par):
        """Treinar modelo final com features consistentes"""
        print(f"🧠 Treinando modelo FINAL para {par}...")
        
        X, y = self.prepare_training_data_consistent(par)
        
        if X is None:
            return False
        
        try:
            # Scaling
            X_scaled = self.scaler.fit_transform(X)
            
            # Modelo
            self.model = self.create_simple_model()
            
            # Treinar
            self.model.fit(X_scaled, y)
            
            # Definir features esperadas
            self.expected_features = X.columns.tolist()
            
            self.model_trained = True
            self.save_model(par)
            
            print(f"✅ Modelo {par} treinado com {len(self.expected_features)} features")
            return True
            
        except Exception as e:
            print(f"❌ Erro treinando {par}: {e}")
            return False

    def predict_direction_final(self, df):
        """Previsão FINAL com compatibilidade de features"""
        if not self.model_trained or self.model is None:
            return self.fallback_technical_analysis(df)
        
        try:
            # Gerar features
            features = self.engineer_features_consistent(df)
            if features.empty:
                return self.fallback_technical_analysis(df)
            
            # ALINHAR features com as esperadas
            features = self.align_features(features)
            
            # Limpeza
            features = features.fillna(0)
            features = features.replace([np.inf, -np.inf], 0)
            
            # Scaling e previsão
            features_scaled = self.scaler.transform(features)
            prediction_proba = self.model.predict_proba(features_scaled)[0]
            
            confidence = np.max(prediction_proba)
            direction = np.argmax(prediction_proba)
            
            # Confiança realista
            confidence = 0.3 + (confidence - 0.5) * 0.7
            
            return direction, confidence
            
        except Exception as e:
            print(f"⚠️ Erro previsão: {e}")
            return self.fallback_technical_analysis(df)

    def fallback_technical_analysis(self, df):
        """Fallback técnico"""
        if len(df) < 20:
            return 0.5, 0.5
            
        close = df['close'].values
        current_price = close[-1]
        sma_20 = np.mean(close[-20:])
        
        if current_price > sma_20 * 1.005:
            return 1, 0.6
        elif current_price < sma_20 * 0.995:
            return 0, 0.6
        else:
            return 0.5, 0.5

    def save_model(self, par):
        """Salvar modelo COM features esperadas"""
        try:
            os.makedirs('models', exist_ok=True)
            model_path = f'models/{par.replace("=X", "")}_model.pkl'
            joblib.dump({
                'model': self.model,
                'scaler': self.scaler,
                'expected_features': self.expected_features,
                'performance_metrics': self.performance_metrics
            }, model_path)
            print(f"💾 Modelo {par} salvo com {len(self.expected_features) if self.expected_features else 0} features")
        except Exception as e:
            print(f"⚠️ Erro salvando modelo: {e}")

    def load_model(self, par):
        """Carregar modelo COM features esperadas"""
        try:
            model_path = f'models/{par.replace("=X", "")}_model.pkl'
            if os.path.exists(model_path):
                loaded = joblib.load(model_path)
                self.model = loaded['model']
                self.scaler = loaded['scaler']
                self.expected_features = loaded.get('expected_features')
                self.performance_metrics = loaded['performance_metrics']
                self.model_trained = True
                print(f"📂 Modelo {par} carregado - {len(self.expected_features) if self.expected_features else 'Unknown'} features")
                return True
        except Exception as e:
            print(f"⚠️ Erro carregando modelo {par}: {e}")
        return False

    def get_lstm_prediction(self, par, df):
        """Obtém previsão do LSTM com fallback"""
        try:
            if not self.lstm_model.is_trained:
                if not self.lstm_model.load_model(par):
                    print(f"🔧 Treinando LSTM para {par}...")
                    success = self.lstm_model.train(df)
                    if success:
                        self.lstm_model.save_model(par)
                        print(f"✅ LSTM treinado e salvo para {par}")
                    else:
                        print(f"⚠️ LSTM não treinado para {par}, usando fallback")
                        return 0.5, 0.3
            
            lstm_dir, lstm_conf = self.lstm_model.predict(df)
            print(f"   LSTM: {lstm_dir:.3f} (conf: {lstm_conf:.3f})")
            return lstm_dir, lstm_conf
            
        except Exception as e:
            print(f"⚠️ Erro previsão LSTM {par}: {e}")
            return 0.5, 0.3  # Fallback neutro

    def analisar_com_ia(self, par):
        """Método principal - AGORA USA SISTEMA HÍBRIDO"""
        conn = self.db.get_connection()
        
        try:
            # Buscar dados
            query = """
                SELECT datetime, open, high, low, close, volume
                FROM precios_forex 
                WHERE par = ? 
                ORDER BY datetime DESC 
                LIMIT 200
            """
            df = pd.read_sql_query(query, conn, params=(par,))
            
            if len(df) < 100:
                return None
            
            df = df.sort_values('datetime')
            
            # Análise técnica
            analise_tecnica = self.analyzer.analisar_par_avancado(par)
            if not analise_tecnica:
                return None
            
            # 🔥 SISTEMA HÍBRIDO ATIVADO
            if hasattr(self, 'use_hybrid') and self.use_hybrid:
                print(f"🎯 HÍBRIDO ATIVO para {par}...")
                
                # Previsão do modelo atual (Random Forest)
                rf_direction, rf_confidence = self.predict_direction_final(df)
                print(f"   RF: {rf_direction:.3f} (conf: {rf_confidence:.3f})")
                
                # Previsão do LSTM
                lstm_direction, lstm_confidence = self.get_lstm_prediction(par, df)
                
                # Combinação híbrida inteligente
                final_direction, final_confidence = self.hybrid_predictor.get_final_signal(
                    (rf_direction, rf_confidence),
                    (lstm_direction, lstm_confidence)
                )
                
                print(f"   COMBINADO: {final_direction:.3f} (conf: {final_confidence:.3f})")
                
                # Relatório de performance
                perf_report = self.hybrid_predictor.get_performance_report()
                print(f"   PERFORMANCE - RF: {perf_report['rf_accuracy']:.3f}, LSTM: {perf_report['lstm_accuracy']:.3f}")
                
            else:
                # Fallback para modelo original
                final_direction, final_confidence = self.predict_direction_final(df)
                print(f"🔧 {par} - SISTEMA TRADICIONAL: {final_direction:.3f} (conf: {final_confidence:.3f})")
            
            # Determinar direção textual
            if final_direction > 0.6:
                direcao_ia = 'ALTA'
            elif final_direction < 0.4:
                direcao_ia = 'BAIXA'
            else:
                direcao_ia = 'NEUTRO'
            
            # Combinar com análise técnica
            pontuacao_final = self.combine_analysis_final(analise_tecnica, final_direction, final_confidence)
            
            resultado = analise_tecnica.copy()
            resultado['direcao_ia'] = direcao_ia
            resultado['confianca_ia'] = final_confidence
            resultado['pontuacao_combinada'] = pontuacao_final
            resultado['sistema_hibrido'] = self.use_hybrid if hasattr(self, 'use_hybrid') else False
            
            return resultado
            
        except Exception as e:
            print(f"❌ Erro análise IA {par}: {e}")
            return None
        finally:
            conn.close()

    def combine_analysis_final(self, analise_tecnica, direcao_ia, confianca_ia):
        """Combinação FINAL"""
        pontuacao_tecnica = analise_tecnica['pontuacao']
        
        # Apenas ajustar se IA tem boa confiança
        if confianca_ia > 0.6:
            if direcao_ia == 1:  # ALTA
                ajuste = min((100 - pontuacao_tecnica) * 0.2, 10)
            elif direcao_ia == 0:  # BAIXA
                ajuste = max((0 - pontuacao_tecnica) * 0.2, -10)
            else:
                ajuste = 0
        else:
            ajuste = 0
            
        return max(0, min(100, pontuacao_tecnica + ajuste))

# Compatibilidade
class ForexAIAgent(ForexAIAgentOptimized):
    def treinar_modelo(self):
        return self.train_model_final('EURUSD=X')
    
    def carregar_modelo(self):
        return self.load_model('EURUSD=X')

# Limpar modelos antigos para forçar retreinamento
def limpar_modelos_antigos():
    """Limpar modelos antigos para forçar novo treinamento com features consistentes"""
    import glob
    model_files = glob.glob('models/*.pkl')
    for file in model_files:
        try:
            os.remove(file)
            print(f"🗑️  Modelo antigo removido: {file}")
        except:
            pass

# Executar limpeza ao importar
limpar_modelos_antigos()