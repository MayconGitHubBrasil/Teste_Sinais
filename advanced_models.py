# modules/advanced_models.py (VERSÃO CORRIGIDA E MELHORADA)
import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, BatchNormalization
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
import joblib
import os
import warnings
import time
warnings.filterwarnings('ignore')

class AdvancedLSTMModel:
    def __init__(self, sequence_length=30, num_features=14):
        self.sequence_length = sequence_length
        self.num_features = num_features
        self.model = None
        self.scaler = None
        self.is_trained = False
        print("🧠 LSTM AVANÇADO INICIALIZADO")
        
    def create_lstm_model(self):
        """Cria modelo LSTM avançado para séries temporais forex"""
        try:
            model = Sequential([
                # Primeira camada LSTM
                LSTM(64, return_sequences=True, 
                     input_shape=(self.sequence_length, self.num_features)),
                BatchNormalization(),
                Dropout(0.2),
                
                # Segunda camada LSTM
                LSTM(32, return_sequences=True),
                BatchNormalization(),
                Dropout(0.2),
                
                # Terceira camada LSTM
                LSTM(16, return_sequences=False),
                BatchNormalization(),
                Dropout(0.1),
                
                # Camadas densas
                Dense(8, activation='relu'),
                Dropout(0.1),
                Dense(3, activation='softmax')  # 0=BAIXA, 1=NEUTRO, 2=ALTA
            ])
            
            model.compile(
                optimizer=Adam(learning_rate=0.001),
                loss='categorical_crossentropy',
                metrics=['accuracy']
            )
            
            return model
        except Exception as e:
            print(f"❌ Erro criando modelo LSTM: {e}")
            return None
    
    def engineer_lstm_features(self, df):
        """Feature engineering otimizado para LSTM - CORRIGIDO"""
        if len(df) < 50:
            return pd.DataFrame()
            
        try:
            close = df['close'].values.astype(np.float64)
            high = df['high'].values.astype(np.float64)
            low = df['low'].values.astype(np.float64)
            
            features = []
            
            for i in range(len(df)):
                if i < 20:
                    continue
                    
                feature_row = {}
                
                # ✅ EXATAMENTE 14 FEATURES
                # 1-3: Preço e retornos
                feature_row['close'] = close[i]
                feature_row['returns_1'] = (close[i] - close[i-1]) / close[i-1] if i > 0 else 0
                feature_row['returns_5'] = (close[i] - close[i-5]) / close[i-5] if i >= 5 else 0
                
                # 4-9: Médias móveis (6 features)
                for window in [5, 10, 20]:
                    if i >= window:
                        sma = np.mean(close[i-window:i])
                        feature_row[f'sma_{window}'] = sma
                        feature_row[f'price_vs_sma_{window}'] = (close[i] - sma) / sma if sma != 0 else 0
                    else:
                        feature_row[f'sma_{window}'] = close[i]
                        feature_row[f'price_vs_sma_{window}'] = 0
                
                # 10: Volatilidade
                if i >= 10:
                    returns = np.diff(np.log(close[max(0, i-9):i+1]))
                    feature_row['volatility'] = np.std(returns) if len(returns) > 0 else 0.01
                else:
                    feature_row['volatility'] = 0.01
                
                # 11: High-Low range
                feature_row['hl_range'] = (high[i] - low[i]) / close[i] if close[i] != 0 else 0
                
                # 12: Momentum
                if i >= 5:
                    feature_row['momentum'] = close[i] - close[i-5]
                else:
                    feature_row['momentum'] = 0
                
                # 13: RSI simplificado
                if i >= 14:
                    period = close[i-14:i+1]
                    gains = np.maximum(0, np.diff(period))
                    losses = np.maximum(0, -np.diff(period))
                    avg_gain = np.mean(gains) if len(gains) > 0 else 1
                    avg_loss = np.mean(losses) if len(losses) > 0 else 1
                    rs = avg_gain / avg_loss if avg_loss != 0 else 1
                    feature_row['rsi'] = 100 - (100 / (1 + rs))
                else:
                    feature_row['rsi'] = 50
                
                # 14: Volume (se disponível)
                if 'volume' in df.columns:
                    feature_row['volume'] = df['volume'].iloc[i] if i < len(df) else 0
                else:
                    feature_row['volume'] = 0
                
                features.append(feature_row)
            
            features_df = pd.DataFrame(features)
            
            # ✅ GARANTIR que temos exatamente 14 features
            expected_cols = ['close', 'returns_1', 'returns_5', 'sma_5', 'price_vs_sma_5', 
                           'sma_10', 'price_vs_sma_10', 'sma_20', 'price_vs_sma_20',
                           'volatility', 'hl_range', 'momentum', 'rsi', 'volume']
            
            for col in expected_cols:
                if col not in features_df.columns:
                    features_df[col] = 0.0
            
            # Manter apenas as 14 features esperadas
            features_df = features_df[expected_cols]
            
            return features_df.fillna(0).replace([np.inf, -np.inf], 0)
            
        except Exception as e:
            print(f"❌ Erro feature engineering LSTM: {e}")
            return pd.DataFrame()
    
    def prepare_sequences(self, df):
        """Prepara sequências para treinamento LSTM - CORRIGIDO"""
        try:
            features = self.engineer_lstm_features(df)
            if features.empty or len(features) < self.sequence_length + 5:
                print("❌ Dados insuficientes para sequências")
                return None, None
                
            # ✅ VERIFICAR dimensionalidade
            actual_features = len(features.columns)
            if actual_features != self.num_features:
                print(f"⚠️  Ajustando dimensionalidade: {actual_features} -> {self.num_features}")
                # Garantir que temos exatamente num_features
                expected_cols = ['close', 'returns_1', 'returns_5', 'sma_5', 'price_vs_sma_5', 
                               'sma_10', 'price_vs_sma_10', 'sma_20', 'price_vs_sma_20',
                               'volatility', 'hl_range', 'momentum', 'rsi', 'volume']
                features = features[expected_cols]
                
            # Criar sequências e targets
            X, y = [], []
            
            for i in range(self.sequence_length, len(features) - 5):
                sequence = features.iloc[i-self.sequence_length:i].values
                
                # Target: direção nos próximos 5 períodos
                future_idx = min(i + 5, len(df) - 1)
                current_idx = min(i, len(df) - 1)
                
                future_price = df['close'].iloc[future_idx]
                current_price = df['close'].iloc[current_idx]
                price_change = (future_price - current_price) / current_price
                
                # Codificar target
                if price_change > 0.001:    # ALTA
                    target = [0, 0, 1]
                elif price_change < -0.001: # BAIXA
                    target = [1, 0, 0]
                else:                       # NEUTRO
                    target = [0, 1, 0]
                    
                X.append(sequence)
                y.append(target)
            
            if len(X) == 0:
                print("❌ Nenhuma sequência criada")
                return None, None
                
            print(f"✅ LSTM: {len(X)} sequências, {len(X[0])} timesteps, {len(X[0][0])} features")
            return np.array(X), np.array(y)
            
        except Exception as e:
            print(f"❌ Erro preparando sequências LSTM: {e}")
            import traceback
            traceback.print_exc()
            return None, None
    
    def train(self, df, epochs=50, validation_split=0.2):
        """Treina o modelo LSTM - CORRIGIDO E MELHORADO"""
        print("🧠 Treinando modelo LSTM avançado...")
        
        try:
            X, y = self.prepare_sequences(df)
            if X is None or len(X) < 100:
                print("❌ Dados insuficientes para treinar LSTM")
                return False
            
            print(f"📊 LSTM: {len(X)} sequências de treinamento")
            print(f"📊 Dimensionalidade: {X.shape}")
            
            # ✅ VERIFICAR DIMENSIONALIDADE CRÍTICA
            if X.shape[2] != self.num_features:
                print(f"🚨 CORREÇÃO: Ajustando dimensionalidade {X.shape[2]} -> {self.num_features}")
                # Ajustar dimensionalidade se necessário
                if X.shape[2] < self.num_features:
                    # Adicionar padding
                    padding = np.zeros((X.shape[0], X.shape[1], self.num_features - X.shape[2]))
                    X = np.concatenate([X, padding], axis=2)
                else:
                    # Cortar features extras
                    X = X[:, :, :self.num_features]
            
            # Criar modelo
            self.model = self.create_lstm_model()
            if self.model is None:
                return False
            
            # Criar diretório para modelos
            os.makedirs('models/lstm', exist_ok=True)
            
            # Callbacks melhorados
            callbacks = [
                EarlyStopping(patience=10, restore_best_weights=True, verbose=1),
                ReduceLROnPlateau(patience=5, factor=0.5, verbose=1),
                ModelCheckpoint(
                    f'models/lstm/temp_best_{int(time.time())}.h5', 
                    save_best_only=True,
                    monitor='val_accuracy',
                    mode='max',
                    verbose=1
                )
            ]
            
            # Treinar com mais épocas
            history = self.model.fit(
                X, y,
                epochs=epochs,
                batch_size=32,
                validation_split=validation_split,
                callbacks=callbacks,
                verbose=1
            )
            
            self.is_trained = True
            
            # Resultados detalhados
            final_accuracy = history.history['accuracy'][-1]
            final_val_accuracy = history.history.get('val_accuracy', [0])[-1]
            best_accuracy = max(history.history['accuracy'])
            
            print(f"✅ LSTM treinado com sucesso!")
            print(f"📊 Accuracy Final: {final_accuracy:.3f}")
            print(f"📊 Validation Accuracy: {final_val_accuracy:.3f}")
            print(f"📊 Best Accuracy: {best_accuracy:.3f}")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro treinando LSTM: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def predict(self, df):
        """Faz previsão com modelo LSTM - CORRIGIDO"""
        if not self.is_trained or self.model is None:
            print("⚠️ LSTM não treinado, retornando neutro")
            return 0.5, 0.3
        
        try:
            features = self.engineer_lstm_features(df)
            if features.empty or len(features) < self.sequence_length:
                print("⚠️ Features insuficientes para previsão")
                return 0.5, 0.3
                
            # ✅ VERIFICAR dimensionalidade
            if len(features.columns) != self.num_features:
                print(f"❌ Dimensionalidade previsão incorreta: {len(features.columns)} features")
                return 0.5, 0.3
                
            # Pegar última sequência
            sequence = features.iloc[-self.sequence_length:].values
            sequence = sequence.reshape(1, self.sequence_length, self.num_features)
            
            # Previsão
            prediction = self.model.predict(sequence, verbose=0)[0]
            direction = np.argmax(prediction)  # 0=BAIXA, 1=NEUTRO, 2=ALTA
            confidence = np.max(prediction)
            
            # Converter para mesmo formato do sistema atual (0-1)
            if direction == 0:    # BAIXA
                final_direction = 0.0
            elif direction == 2:  # ALTA
                final_direction = 1.0
            else:                 # NEUTRO
                final_direction = 0.5
                
            # Ajustar confiança para ser mais conservadora
            adjusted_confidence = confidence * 0.8
            
            print(f"🔮 LSTM Prediction: direction={final_direction:.3f}, confidence={adjusted_confidence:.3f}")
                
            return final_direction, adjusted_confidence
                
        except Exception as e:
            print(f"⚠️ Erro previsão LSTM: {e}")
            return 0.5, 0.3
    
    def save_model(self, par):
        """Salva modelo LSTM"""
        try:
            os.makedirs('models/lstm', exist_ok=True)
            model_path = f'models/lstm/{par.replace("=X", "")}_lstm.h5'
            self.model.save(model_path)
            print(f"💾 LSTM salvo: {model_path}")
            return True
        except Exception as e:
            print(f"⚠️ Erro salvando LSTM: {e}")
            return False
    
    def load_model(self, par):
        """Carrega modelo LSTM - CORRIGIDO"""
        try:
            model_path = f'models/lstm/{par.replace("=X", "")}_lstm.h5'
            if os.path.exists(model_path):
                self.model = tf.keras.models.load_model(model_path)
                self.is_trained = True
                print(f"📂 LSTM carregado: {model_path}")
                return True
            else:
                print(f"📂 LSTM não encontrado: {model_path}")
                return False
        except Exception as e:
            print(f"⚠️ Erro carregando LSTM: {e}")
            return False