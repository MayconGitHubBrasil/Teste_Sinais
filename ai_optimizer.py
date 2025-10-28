# modules/ai_optimizer.py (CÓDIGO CORRIGIDO - COPIE ESTA VERSÃO)
import pandas as pd
import numpy as np
import sys
import os
from sklearn.ensemble import RandomForestClassifier, VotingClassifier
from sklearn.svm import SVC
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import precision_score, recall_score, f1_score
from sklearn.preprocessing import StandardScaler, RobustScaler
from sklearn.feature_selection import SelectKBest, f_classif
import xgboost as xgb
import lightgbm as lgb
import joblib
import optuna
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Adicionar path para importar outros módulos
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from modules.database_manager import DatabaseManager

class AdvancedAIOptimizer:
    def __init__(self):
        self.db = DatabaseManager()
        self.study = None
        self.best_models = {}
        self.optimization_history = {}
        print("🎯 OTIMIZADOR AVANÇADO DE IA INICIALIZADO")

    # [TODO: COLE TODO O RESTO DO CÓDIGO AQUI...]
    # Cole todo o resto da classe AdvancedAIOptimizer aqui
    # Incluindo todos os métodos: create_feature_engineering_suite, prepare_optimization_data, objective, etc.

    def create_feature_engineering_suite(self, df):
        """Suite avançada de feature engineering"""
        if len(df) < 100:
            return pd.DataFrame()
            
        close = df['close'].values.astype(np.float64)
        high = df['high'].values.astype(np.float64)
        low = df['low'].values.astype(np.float64)
        
        features = {}
        
        try:
            # === PRICE TRANSFORMATIONS ===
            features['log_price'] = np.log(close[-1])
            features['price_change'] = (close[-1] - close[-5]) / close[-5] if len(close) > 5 else 0
            
            # === MULTI-TIMEFRAME INDICATORS ===
            timeframes = [5, 10, 20, 50]
            for tf in timeframes:
                if len(close) >= tf:
                    # Moving averages
                    sma = pd.Series(close).rolling(tf).mean().iloc[-1]
                    ema = pd.Series(close).ewm(span=tf).mean().iloc[-1]
                    features[f'SMA_{tf}'] = sma
                    features[f'EMA_{tf}'] = ema
                    features[f'price_vs_SMA_{tf}'] = (close[-1] - sma) / sma
                    
                    # Volatility
                    returns = pd.Series(close).pct_change().rolling(tf).std().iloc[-1]
                    features[f'volatility_{tf}'] = returns if not np.isnan(returns) else 0
            
            # === TECHNICAL INDICATORS SUITE ===
            import talib
            
            # Trend indicators
            features['ADX'] = talib.ADX(high, low, close, 14)[-1]
            features['ADXR'] = talib.ADXR(high, low, close, 14)[-1]
            features['CCI'] = talib.CCI(high, low, close, 14)[-1]
            
            # Momentum indicators
            for period in [7, 14, 21]:
                rsi = talib.RSI(close, period)
                features[f'RSI_{period}'] = rsi[-1] if not np.isnan(rsi[-1]) else 50
                
            # MACD variations
            macd, macd_signal, macd_hist = talib.MACD(close)
            features['MACD'] = macd[-1] if not np.isnan(macd[-1]) else 0
            features['MACD_signal'] = macd_signal[-1] if not np.isnan(macd_signal[-1]) else 0
            features['MACD_hist'] = macd_hist[-1] if not np.isnan(macd_hist[-1]) else 0
            
            # Bollinger Bands advanced
            for period in [20, 50]:
                bb_upper, bb_middle, bb_lower = talib.BBANDS(close, period, 2, 2)
                features[f'BB_upper_{period}'] = bb_upper[-1] if not np.isnan(bb_upper[-1]) else close[-1]
                features[f'BB_lower_{period}'] = bb_lower[-1] if not np.isnan(bb_lower[-1]) else close[-1]
                features[f'BB_width_{period}'] = (bb_upper[-1] - bb_lower[-1]) / bb_middle[-1] if bb_middle[-1] != 0 else 0
            
            # Stochastic variations
            slowk, slowd = talib.STOCH(high, low, close)
            fastk, fastd = talib.STOCHF(high, low, close)
            features['STOCH_slowk'] = slowk[-1] if not np.isnan(slowk[-1]) else 50
            features['STOCH_slowd'] = slowd[-1] if not np.isnan(slowd[-1]) else 50
            features['STOCH_fastk'] = fastk[-1] if not np.isnan(fastk[-1]) else 50
            features['STOCH_fastd'] = fastd[-1] if not np.isnan(fastd[-1]) else 50
            
            # === VOLATILITY INDICATORS ===
            features['ATR'] = talib.ATR(high, low, close, 14)[-1]
            features['NATR'] = talib.NATR(high, low, close, 14)[-1]
            features['TRANGE'] = talib.TRANGE(high, low, close)[-1]
            
            # === CYCLICAL INDICATORS ===
            features['HT_TRENDLINE'] = talib.HT_TRENDLINE(close)[-1]
            sine, leadsine = talib.HT_SINE(close)
            features['HT_SINE'] = sine[-1] if not np.isnan(sine[-1]) else 0
            features['HT_LEADSINE'] = leadsine[-1] if not np.isnan(leadsine[-1]) else 0
            
            # === STATISTICAL FEATURES ===
            features['skewness_20'] = pd.Series(close[-20:]).skew() if len(close) >= 20 else 0
            features['kurtosis_20'] = pd.Series(close[-20:]).kurtosis() if len(close) >= 20 else 0
            features['zscore_20'] = (close[-1] - np.mean(close[-20:])) / np.std(close[-20:]) if len(close) >= 20 and np.std(close[-20:]) != 0 else 0
            
            # === LAG FEATURES ===
            for lag in [1, 2, 3, 5]:
                if len(close) > lag:
                    features[f'lag_{lag}'] = close[-1-lag]
                    features[f'return_lag_{lag}'] = (close[-1] - close[-1-lag]) / close[-1-lag]
            
            # === ROLLING CORRELATIONS ===
            if len(close) >= 50:
                rolling_corr = pd.Series(close).rolling(20).corr(pd.Series(close).shift(5))[-1]
                features['autocorr_5'] = rolling_corr if not np.isnan(rolling_corr) else 0
            
            # === PRICE PATTERNS ===
            open_data = df['open'].values.astype(np.float64) if 'open' in df.columns else close
            features['CDLDOJI'] = talib.CDLDOJI(open_data, high, low, close)[-1]
            features['CDLHAMMER'] = talib.CDLHAMMER(open_data, high, low, close)[-1]
            features['CDLENGULFING'] = talib.CDLENGULFING(open_data, high, low, close)[-1]
            
        except Exception as e:
            print(f"⚠️ Erro feature engineering avançado: {e}")
            # Fallback para features básicas
            features = self._basic_features(close[-1] if len(close) > 0 else 1.0)
        
        return pd.DataFrame([features])

    def _basic_features(self, price):
        """Features básicas de fallback"""
        return {
            'close': price,
            'SMA_20': price,
            'RSI_14': 50,
            'MACD': 0,
            'volatility_20': 0.01
        }

    def prepare_optimization_data(self, par, test_size=0.2):
        """Preparar dados para otimização com split temporal"""
        conn = self.db.get_connection()
        
        try:
            query = f"""
                SELECT datetime, open, high, low, close, volume
                FROM precios_forex 
                WHERE par = ? 
                ORDER BY datetime
            """
            df = pd.read_sql_query(query, conn, params=(par,))
            
            if len(df) < 1000:
                print(f"❌ Dados insuficientes para otimização: {len(df)} registros")
                return None, None, None, None
            
            # Split temporal (não shuffle para time series)
            split_idx = int(len(df) * (1 - test_size))
            train_df = df.iloc[:split_idx]
            test_df = df.iloc[split_idx:]
            
            print(f"📊 Split temporal: {len(train_df)} train, {len(test_df)} test")
            
            # Feature engineering para treino
            X_train_list, y_train_list = [], []
            for i in range(100, len(train_df) - 10):
                window_data = train_df.iloc[i-100:i]
                features = self.create_feature_engineering_suite(window_data)
                
                if not features.empty:
                    future_idx = min(i + 10, len(train_df) - 1)
                    price_change = (train_df.iloc[future_idx]['close'] - train_df.iloc[i]['close']) / train_df.iloc[i]['close']
                    target = 1 if price_change > 0.001 else 0  # 0.1% threshold
                    
                    X_train_list.append(features)
                    y_train_list.append(target)
            
            X_train = pd.concat(X_train_list, ignore_index=True) if X_train_list else pd.DataFrame()
            y_train = np.array(y_train_list) if y_train_list else np.array([])
            
            # Feature engineering para teste
            X_test_list, y_test_list = [], []
            for i in range(100, len(test_df) - 10):
                window_data = test_df.iloc[i-100:i]
                features = self.create_feature_engineering_suite(window_data)
                
                if not features.empty:
                    future_idx = min(i + 10, len(test_df) - 1)
                    price_change = (test_df.iloc[future_idx]['close'] - test_df.iloc[i]['close']) / test_df.iloc[i]['close']
                    target = 1 if price_change > 0.001 else 0
                    
                    X_test_list.append(features)
                    y_test_list.append(target)
            
            X_test = pd.concat(X_test_list, ignore_index=True) if X_test_list else pd.DataFrame()
            y_test = np.array(y_test_list) if y_test_list else np.array([])
            
            # Limpeza
            X_train = X_train.fillna(0).replace([np.inf, -np.inf], 0)
            X_test = X_test.fillna(0).replace([np.inf, -np.inf], 0)
            
            print(f"✅ Dados otimização: {len(X_train)} train, {len(X_test)} test")
            
            return X_train, X_test, y_train, y_test
            
        except Exception as e:
            print(f"❌ Erro preparando dados otimização {par}: {e}")
            return None, None, None, None
        finally:
            conn.close()

    def objective(self, trial, X_train, X_test, y_train, y_test):
        """Função objetivo para otimização com Optuna"""
        
        # Sugerir classificador
        classifier_name = trial.suggest_categorical('classifier', ['RF', 'XGB', 'LGB', 'SVM'])
        
        if classifier_name == 'RF':
            n_estimators = trial.suggest_int('rf_n_estimators', 50, 300)
            max_depth = trial.suggest_int('rf_max_depth', 5, 20)
            min_samples_split = trial.suggest_int('rf_min_samples_split', 2, 20)
            min_samples_leaf = trial.suggest_int('rf_min_samples_leaf', 1, 10)
            
            model = RandomForestClassifier(
                n_estimators=n_estimators,
                max_depth=max_depth,
                min_samples_split=min_samples_split,
                min_samples_leaf=min_samples_leaf,
                random_state=42,
                n_jobs=-1
            )
            
        elif classifier_name == 'XGB':
            n_estimators = trial.suggest_int('xgb_n_estimators', 50, 300)
            max_depth = trial.suggest_int('xgb_max_depth', 3, 10)
            learning_rate = trial.suggest_float('xgb_learning_rate', 0.01, 0.3)
            subsample = trial.suggest_float('xgb_subsample', 0.6, 1.0)
            
            model = xgb.XGBClassifier(
                n_estimators=n_estimators,
                max_depth=max_depth,
                learning_rate=learning_rate,
                subsample=subsample,
                random_state=42,
                n_jobs=-1
            )
            
        elif classifier_name == 'LGB':
            n_estimators = trial.suggest_int('lgb_n_estimators', 50, 300)
            max_depth = trial.suggest_int('lgb_max_depth', 3, 12)
            learning_rate = trial.suggest_float('lgb_learning_rate', 0.01, 0.3)
            num_leaves = trial.suggest_int('lgb_num_leaves', 20, 100)
            
            model = lgb.LGBMClassifier(
                n_estimators=n_estimators,
                max_depth=max_depth,
                learning_rate=learning_rate,
                num_leaves=num_leaves,
                random_state=42,
                n_jobs=-1
            )
            
        else:  # SVM
            C = trial.suggest_float('svm_C', 0.1, 10.0)
            kernel = trial.suggest_categorical('svm_kernel', ['linear', 'rbf'])
            gamma = trial.suggest_categorical('svm_gamma', ['scale', 'auto'])
            
            model = SVC(
                C=C,
                kernel=kernel,
                gamma=gamma,
                probability=True,
                random_state=42
            )
        
        # Feature selection
        n_features = trial.suggest_int('n_features', 10, min(50, X_train.shape[1]))
        
        # Scaling
        scaler = RobustScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Feature selection
        selector = SelectKBest(f_classif, k=n_features)
        X_train_selected = selector.fit_transform(X_train_scaled, y_train)
        X_test_selected = selector.transform(X_test_scaled)
        
        # Treinar e avaliar
        model.fit(X_train_selected, y_train)
        y_pred = model.predict(X_test_selected)
        
        # Métrica: F1-score balanceado
        score = f1_score(y_test, y_pred, average='weighted')
        
        return score

    def optimize_with_optuna(self, par, n_trials=100):
        """Otimização avançada com Optuna"""
        print(f"🎯 INICIANDO OTIMIZAÇÃO AVANÇADA PARA {par}...")
        print(f"🔬 Executando {n_trials} trials...")
        
        X_train, X_test, y_train, y_test = self.prepare_optimization_data(par)
        
        if X_train is None or len(X_train) == 0:
            print(f"❌ Dados insuficientes para otimização {par}")
            return None
        
        # Criar estudo Optuna
        study = optuna.create_study(
            direction='maximize',
            sampler=optuna.samplers.TPESampler(seed=42)
        )
        
        # Executar otimização
        study.optimize(
            lambda trial: self.objective(trial, X_train, X_test, y_train, y_test),
            n_trials=n_trials,
            show_progress_bar=True
        )
        
        # Resultados
        print(f"✅ OTIMIZAÇÃO CONCLUÍDA - {par}")
        print(f"🎯 Melhor score: {study.best_value:.4f}")
        print(f"⚙️  Melhores parâmetros: {study.best_params}")
        
        # Treinar melhor modelo
        best_model = self.train_best_model(study.best_params, X_train, X_test, y_train, y_test)
        
        # Avaliação detalhada
        self.evaluate_model(best_model, X_train, X_test, y_train, y_test, par)
        
        # Salvar resultados
        self.best_models[par] = {
            'model': best_model,
            'params': study.best_params,
            'score': study.best_value,
            'features': X_train.columns.tolist()
        }
        
        self.save_optimization_results(par, study)
        
        return best_model

    def train_best_model(self, best_params, X_train, X_test, y_train, y_test):
        """Treinar o melhor modelo com os parâmetros otimizados"""
        classifier_name = best_params['classifier']
        
        if classifier_name == 'RF':
            model = RandomForestClassifier(
                n_estimators=best_params['rf_n_estimators'],
                max_depth=best_params['rf_max_depth'],
                min_samples_split=best_params['rf_min_samples_split'],
                min_samples_leaf=best_params['rf_min_samples_leaf'],
                random_state=42,
                n_jobs=-1
            )
        elif classifier_name == 'XGB':
            model = xgb.XGBClassifier(
                n_estimators=best_params['xgb_n_estimators'],
                max_depth=best_params['xgb_max_depth'],
                learning_rate=best_params['xgb_learning_rate'],
                subsample=best_params['xgb_subsample'],
                random_state=42,
                n_jobs=-1
            )
        elif classifier_name == 'LGB':
            model = lgb.LGBMClassifier(
                n_estimators=best_params['lgb_n_estimators'],
                max_depth=best_params['lgb_max_depth'],
                learning_rate=best_params['lgb_learning_rate'],
                num_leaves=best_params['lgb_num_leaves'],
                random_state=42,
                n_jobs=-1
            )
        else:  # SVM
            model = SVC(
                C=best_params['svm_C'],
                kernel=best_params['svm_kernel'],
                gamma=best_params['svm_gamma'],
                probability=True,
                random_state=42
            )
        
        # Feature selection e scaling
        scaler = RobustScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        selector = SelectKBest(f_classif, k=best_params['n_features'])
        X_train_selected = selector.fit_transform(X_train_scaled, y_train)
        
        # Treinar
        model.fit(X_train_selected, y_train)
        
        return {
            'model': model,
            'scaler': scaler,
            'selector': selector,
            'feature_names': X_train.columns.tolist()
        }

    def evaluate_model(self, best_model, X_train, X_test, y_train, y_test, par):
        """Avaliação detalhada do modelo"""
        print(f"\n📊 AVALIAÇÃO DETALHADA - {par}")
        print("=" * 50)
        
        # Preparar dados
        X_test_scaled = best_model['scaler'].transform(X_test)
        X_test_selected = best_model['selector'].transform(X_test_scaled)
        
        # Previsões
        y_pred = best_model['model'].predict(X_test_selected)
        y_pred_proba = best_model['model'].predict_proba(X_test_selected)
        
        # Métricas
        precision = precision_score(y_test, y_pred)
        recall = recall_score(y_test, y_pred)
        f1 = f1_score(y_test, y_pred)
        
        print(f"🎯 Precision: {precision:.4f}")
        print(f"📈 Recall: {recall:.4f}")
        print(f"⚖️  F1-Score: {f1:.4f}")
        print(f"📊 Acurácia: {np.mean(y_pred == y_test):.4f}")
        
        # Feature importance (se disponível)
        if hasattr(best_model['model'], 'feature_importances_'):
            importances = best_model['model'].feature_importances_
            feature_names = best_model['feature_names']
            selected_indices = best_model['selector'].get_support(indices=True)
            selected_features = [feature_names[i] for i in selected_indices]
            
            print(f"\n🔝 TOP 10 FEATURES MAIS IMPORTANTES:")
            feature_imp = list(zip(selected_features, importances))
            feature_imp.sort(key=lambda x: x[1], reverse=True)
            for feature, importance in feature_imp[:10]:
                print(f"   {feature}: {importance:.4f}")

    def save_optimization_results(self, par, study):
        """Salvar resultados da otimização"""
        try:
            os.makedirs('optimization', exist_ok=True)
            
            # Salvar estudo
            joblib.dump(study, f'optimization/{par}_study.pkl')
            
            # Salvar resultados em CSV
            results_df = study.trials_dataframe()
            results_df.to_csv(f'optimization/{par}_results.csv', index=False)
            
            # Salvar melhor modelo
            joblib.dump(self.best_models[par], f'optimization/{par}_best_model.pkl')
            
            print(f"💾 Resultados salvos em optimization/{par}_*")
            
        except Exception as e:
            print(f"⚠️ Erro salvando resultados: {e}")

    def create_ensemble_model(self, par_list):
        """Criar ensemble com os melhores modelos de cada par"""
        print("🤝 CRIANDO MODELO ENSEMBLE...")
        
        ensemble_models = []
        
        for par in par_list:
            if par in self.best_models:
                ensemble_models.append(
                    (f'{par}_model', self.best_models[par]['model'])
                )
                print(f"   ✅ {par} adicionado ao ensemble")
        
        if not ensemble_models:
            print("❌ Nenhum modelo disponível para ensemble")
            return None
        
        # Criar ensemble com voting
        ensemble = VotingClassifier(
            estimators=ensemble_models,
            voting='soft',
            n_jobs=-1
        )
        
        print(f"✅ Ensemble criado com {len(ensemble_models)} modelos")
        return ensemble

    def run_complete_optimization(self, pares=None, n_trials=50):
        """Executar otimização completa para todos os pares"""
        if pares is None:
            pares = ['EURUSD=X', 'GBPUSD=X', 'USDJPY=X', 'USDCHF=X', 'AUDUSD=X', 'USDCAD=X']
        
        print("🚀 INICIANDO OTIMIZAÇÃO COMPLETA DA IA")
        print("=" * 60)
        
        optimized_models = {}
        
        for par in pares:
            print(f"\n🎯 OTIMIZANDO {par}...")
            try:
                best_model = self.optimize_with_optuna(par, n_trials)
                if best_model:
                    optimized_models[par] = best_model
                    print(f"✅ {par} otimizado com sucesso!")
                else:
                    print(f"❌ Falha na otimização de {par}")
            except Exception as e:
                print(f"❌ Erro otimizando {par}: {e}")
        
        # Criar ensemble final
        ensemble = self.create_ensemble_model(pares)
        
        print(f"\n🎉 OTIMIZAÇÃO COMPLETA CONCLUÍDA!")
        print(f"📊 Modelos otimizados: {len(optimized_models)}/{len(pares)}")
        
        return optimized_models, ensemble

# Função de conveniência para uso rápido
def otimizar_ia_rapido():
    """Otimização rápida para testes"""
    optimizer = AdvancedAIOptimizer()
    return optimizer.run_complete_optimization(n_trials=30)

if __name__ == "__main__":
    # Teste do otimizador
    optimizer = AdvancedAIOptimizer()
    
    print("🧪 TESTANDO OTIMIZADOR AVANÇADO...")
    optimized_models, ensemble = optimizer.run_complete_optimization(
        pares=['EURUSD=X'],  # Testar apenas um par para demo
        n_trials=10
    )
    
    if optimized_models:
        print("✅ OTIMIZADOR FUNCIONANDO CORRETAMENTE!")
    else:
        print("❌ OTIMIZADOR COM PROBLEMAS")