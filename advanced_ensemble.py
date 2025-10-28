# modules/advanced_ensemble.py (VERSÃO CORRIGIDA)
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import accuracy_score, f1_score
import xgboost as xgb
import lightgbm as lgb
import joblib
import warnings
warnings.filterwarnings('ignore')

class AdvancedEnsemble:
    def __init__(self):
        self.models = {}
        self.ensemble = None
        self.meta_learner = None
        self.is_trained = False
        print("🎯 ENSEMBLE AVANÇADO INICIALIZADO")
    
    def create_diverse_models(self, n_features):
        """Cria conjunto diversificado de modelos - CORRIGIDO"""
        
        # 1. Random Forest Otimizado
        rf_model = RandomForestClassifier(
            n_estimators=100,  # Reduzido para treinamento mais rápido
            max_depth=10,
            min_samples_split=15,
            min_samples_leaf=8,
            random_state=42,
            n_jobs=-1
        )
        
        # 2. XGBoost
        xgb_model = xgb.XGBClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=42,
            n_jobs=-1
        )
        
        # 3. LightGBM
        lgb_model = lgb.LGBMClassifier(
            n_estimators=100,
            max_depth=6,
            learning_rate=0.1,
            random_state=42,
            n_jobs=-1
        )
        
        self.models = {
            'random_forest': rf_model,
            'xgboost': xgb_model,
            'lightgbm': lgb_model
        }
        
        print(f"✅ {len(self.models)} modelos diversificados criados")
        return self.models
    
    def train_simple_ensemble(self, X, y):
        """Treina ensemble simples sem validação cruzada - CORRIGIDO"""
        print("🎯 TREINANDO ENSEMBLE SIMPLES...")
        
        if len(X) < 50:  # Mínimo de amostras
            print(f"❌ Dados insuficientes: {len(X)} amostras")
            return False
        
        try:
            # Criar modelos base
            base_models = self.create_diverse_models(X.shape[1])
            
            # Treinar cada modelo com todos os dados
            for name, model in base_models.items():
                try:
                    model.fit(X, y)
                    print(f"✅ {name} treinado com {len(X)} amostras")
                except Exception as e:
                    print(f"❌ Erro treinando {name}: {e}")
            
            self.is_trained = True
            print("✅ Ensemble treinado com sucesso!")
            return True
            
        except Exception as e:
            print(f"❌ Erro treinamento ensemble: {e}")
            return False
    
    def predict_ensemble(self, X):
        """Faz previsão com ensemble - CORRIGIDO"""
        if not self.is_trained:
            return 0.5, 0.5
        
        try:
            predictions = []
            confidences = []
            
            for name, model in self.models.items():
                try:
                    y_pred_proba = model.predict_proba(X)
                    prediction = np.argmax(y_pred_proba[0])
                    confidence = np.max(y_pred_proba[0])
                    
                    predictions.append(prediction)
                    confidences.append(confidence)
                    
                except Exception as e:
                    print(f"❌ Erro previsão {name}: {e}")
                    predictions.append(0.5)
                    confidences.append(0.5)
            
            if predictions:
                # Média das previsões
                final_prediction = np.mean(predictions)
                final_confidence = np.mean(confidences)
                
                print(f"🔮 Ensemble: {final_prediction:.3f} (conf: {final_confidence:.3f})")
                return final_prediction, final_confidence
            else:
                return 0.5, 0.5
                
        except Exception as e:
            print(f"❌ Erro previsão ensemble: {e}")
            return 0.5, 0.5

# CORREÇÃO NO advanced_ai_system.py