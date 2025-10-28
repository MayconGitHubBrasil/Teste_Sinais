# modules/transformer_models.py
import numpy as np
import pandas as pd
import tensorflow as tf
from tensorflow.keras.layers import MultiHeadAttention, LayerNormalization, Dense, Dropout, Input
from tensorflow.keras.models import Model
from tensorflow.keras.optimizers import Adam
import warnings
warnings.filterwarnings('ignore')

class TimeSeriesTransformer:
    def __init__(self, seq_length=30, d_model=64, num_heads=4, ff_dim=128, num_layers=2):
        self.seq_length = seq_length
        self.d_model = d_model
        self.num_heads = num_heads
        self.ff_dim = ff_dim
        self.num_layers = num_layers
        self.model = None
        self.is_trained = False
        print("🧠 TRANSFORMER PARA SÉRIES TEMPORAIS INICIALIZADO")
    
    def transformer_encoder(self, inputs):
        """Cria encoder transformer"""
        # Attention e Normalization
        attention_output = MultiHeadAttention(
            num_heads=self.num_heads, key_dim=self.d_model
        )(inputs, inputs)
        
        attention_output = Dropout(0.1)(attention_output)
        attention_output = LayerNormalization(epsilon=1e-6)(inputs + attention_output)
        
        # Feed Forward
        ffn_output = Dense(self.ff_dim, activation="relu")(attention_output)
        ffn_output = Dense(self.d_model)(ffn_output)
        ffn_output = Dropout(0.1)(ffn_output)
        outputs = LayerNormalization(epsilon=1e-6)(attention_output + ffn_output)
        
        return outputs
    
    def create_model(self, num_features):
        """Cria modelo transformer completo"""
        inputs = Input(shape=(self.seq_length, num_features))
        
        # Projeção para d_model
        x = Dense(self.d_model)(inputs)
        
        # Múltiplas camadas encoder
        for _ in range(self.num_layers):
            x = self.transformer_encoder(x)
        
        # Pooling e saída
        x = tf.reduce_mean(x, axis=1)  # Global Average Pooling
        x = Dropout(0.2)(x)
        x = Dense(32, activation="relu")(x)
        outputs = Dense(3, activation="softmax")(x)  # 3 classes
        
        model = Model(inputs=inputs, outputs=outputs)
        model.compile(
            optimizer=Adam(learning_rate=0.001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def prepare_transformer_features(self, df):
        """Prepara features para transformer"""
        # Reutilizar feature engineering do LSTM
        from modules.advanced_models import AdvancedLSTMModel
        lstm_engineer = AdvancedLSTMModel()
        return lstm_engineer.engineer_lstm_features(df)
    
    def train(self, df, epochs=25, validation_split=0.2):
        """Treina o transformer"""
        print("🧠 Treinando Transformer...")
        
        try:
            features = self.prepare_transformer_features(df)
            if features.empty or len(features) < self.seq_length + 5:
                return False
            
            # Preparar sequências
            X, y = [], []
            num_features = len(features.columns)
            
            for i in range(self.seq_length, len(features) - 5):
                sequence = features.iloc[i-self.seq_length:i].values
                
                # Target (mesma lógica do LSTM)
                future_idx = min(i + 5, len(df) - 1)
                current_idx = min(i, len(df) - 1)
                
                future_price = df['close'].iloc[future_idx]
                current_price = df['close'].iloc[current_idx]
                price_change = (future_price - current_price) / current_price
                
                if price_change > 0.001:
                    target = [0, 0, 1]    # ALTA
                elif price_change < -0.001:
                    target = [1, 0, 0]    # BAIXA
                else:
                    target = [0, 1, 0]    # NEUTRO
                
                X.append(sequence)
                y.append(target)
            
            if len(X) < 50:
                return False
            
            X, y = np.array(X), np.array(y)
            
            # Criar e treinar modelo
            self.model = self.create_model(num_features)
            
            callbacks = [
                tf.keras.callbacks.EarlyStopping(patience=8, restore_best_weights=True),
                tf.keras.callbacks.ReduceLROnPlateau(patience=5, factor=0.5)
            ]
            
            history = self.model.fit(
                X, y,
                epochs=epochs,
                batch_size=16,
                validation_split=validation_split,
                callbacks=callbacks,
                verbose=1
            )
            
            self.is_trained = True
            final_acc = history.history['accuracy'][-1]
            print(f"✅ Transformer treinado - Accuracy: {final_acc:.3f}")
            return True
            
        except Exception as e:
            print(f"❌ Erro treinando Transformer: {e}")
            return False
    
    def predict(self, df):
        """Faz previsão com transformer"""
        if not self.is_trained or self.model is None:
            return 0.5, 0.3
        
        try:
            features = self.prepare_transformer_features(df)
            if features.empty or len(features) < self.seq_length:
                return 0.5, 0.3
            
            sequence = features.iloc[-self.seq_length:].values
            sequence = sequence.reshape(1, self.seq_length, len(features.columns))
            
            prediction = self.model.predict(sequence, verbose=0)[0]
            direction = np.argmax(prediction)
            confidence = np.max(prediction)
            
            # Converter para formato padrão
            if direction == 0:    # BAIXA
                final_dir = 0.0
            elif direction == 2:  # ALTA
                final_dir = 1.0
            else:                 # NEUTRO
                final_dir = 0.5
            
            return final_dir, confidence * 0.8
            
        except Exception as e:
            print(f"⚠️ Erro previsão Transformer: {e}")
            return 0.5, 0.3