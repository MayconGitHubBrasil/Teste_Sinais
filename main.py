# main.py - SISTEMA COMPLETO COM MONITORAMENTO CONTÍNUO
import sys
import os
import time
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

sys.path.append(os.path.join(os.path.dirname(__file__), 'modules'))

print("🚀 FOREX ARENA - SISTEMA COM MONITORAMENTO CONTÍNUO")
print("=" * 60)

try:
    # ========== CARREGAR MÓDULOS ==========
    from intelligent_cache import system_cache
    from data_validator import ForexDataValidator
    from advanced_backtester_fixed import MultiStrategyBacktesterFixed
    from dynamic_ensemble_enhanced import DynamicEnsembleEnhanced
    from fallback_predictor_enhanced import FallbackPredictorEnhanced
    from confidence_booster_enhanced import ConfidenceBoosterEnhanced
    from ensemble_optimizer_enhanced import EnsembleOptimizerEnhanced
    from meta_analyzer import MetaAnalyzer
    from emergency_trainer import EmergencyTrainer
    
    # Módulos existentes
    from data_collector import DataCollector
    from technical_analyzer import TechnicalAnalyzer
    from ai_decision import ForexAIAgent
    from risk_manager import AdvancedRiskManager
    
    print("✅ TODOS OS MÓDULOS CARREGADOS!")
    
    # ========== INICIALIZAR SISTEMAS ==========
    data_validator = ForexDataValidator()
    multi_backtester = MultiStrategyBacktesterFixed()
    dynamic_ensemble = DynamicEnsembleEnhanced()
    fallback_predictor = FallbackPredictorEnhanced()
    confidence_booster = ConfidenceBoosterEnhanced()
    ensemble_optimizer = EnsembleOptimizerEnhanced()
    meta_analyzer = MetaAnalyzer()
    emergency_trainer = EmergencyTrainer()
    collector = DataCollector()
    analyzer = TechnicalAnalyzer()
    ia_agent = ForexAIAgent()
    risk_manager = AdvancedRiskManager()
    
    # ========== CONFIGURAÇÃO DOS PARES ==========
    PARES_PRINCIPAIS = ['EURUSD=X', 'GBPUSD=X', 'USDJPY=X']
    PARES_SECUNDARIOS = ['USDCHF=X', 'AUDUSD=X', 'USDCAD=X']
    CRYPTO_PAIRS = ['BTC-USD', 'ETH-USD']
    
    # ========== SISTEMA DE MONITORAMENTO ==========
    class PerformanceTracker:
        def __init__(self):
            self.signal_history = []
            self.performance_metrics = {}
            self.last_analysis_time = None
            
        def track_signal_performance(self, signal_data, actual_result=None):
            """Monitora performance dos sinais ao longo do tempo"""
            record = {
                'timestamp': datetime.now(),
                'par': signal_data['par'],
                'direction': signal_data['direcao_final'],
                'confidence': signal_data['confianca_final'],
                'regime': signal_data['regime_mercado'],
                'actual_result': actual_result,
                'signal_quality': self.calculate_signal_quality(signal_data)
            }
            
            self.signal_history.append(record)
            
            # Manter apenas histórico recente (últimas 48h)
            cutoff_time = datetime.now() - timedelta(hours=48)
            self.signal_history = [r for r in self.signal_history 
                                 if r['timestamp'] > cutoff_time]
            
            # Atualizar métricas por par
            self.update_performance_metrics(signal_data['par'])
        
        def calculate_signal_quality(self, signal_data):
            """Calcula qualidade do sinal baseado em múltiplos fatores"""
            quality_score = 0
            
            # Fator confiança (0-50 pontos)
            quality_score += signal_data['confianca_final'] * 50
            
            # Fator regime (0-20 pontos)
            regime_scores = {
                'trending': 20,
                'low_volatility': 15,
                'ranging': 10,
                'high_volatility': 5
            }
            quality_score += regime_scores.get(signal_data['regime_mercado'], 10)
            
            # Fator decisividade da direção (0-30 pontos)
            direction_strength = abs(signal_data['direcao_final'] - 0.5) * 2
            quality_score += direction_strength * 30
            
            return min(100, quality_score)
        
        def update_performance_metrics(self, par):
            """Atualiza métricas de performance por par"""
            par_signals = [s for s in self.signal_history if s['par'] == par]
            
            if len(par_signals) >= 3:  # Mínimo de amostras
                recent_signals = par_signals[-5:]  # Últimos 5 sinais
                
                avg_confidence = np.mean([s['confidence'] for s in recent_signals])
                avg_quality = np.mean([s['signal_quality'] for s in recent_signals])
                
                self.performance_metrics[par] = {
                    'avg_confidence': avg_confidence,
                    'avg_quality': avg_quality,
                    'total_signals': len(par_signals),
                    'last_signal_time': max([s['timestamp'] for s in par_signals])
                }
        
        def get_recommended_pairs(self):
            """Recomenda pares baseado em performance histórica"""
            if not self.performance_metrics:
                return PARES_PRINCIPAIS
            
            # Ordenar pares por qualidade média
            sorted_pairs = sorted(self.performance_metrics.items(), 
                                key=lambda x: x[1]['avg_quality'], reverse=True)
            
            recommended = [pair[0] for pair in sorted_pairs[:3]]  # Top 3
            
            # Adicionar pares secundários se os principais estão performando bem
            if len(recommended) >= 2 and all(metrics['avg_quality'] > 60 
                                           for _, metrics in sorted_pairs[:2]):
                # Adicionar 1 par secundário
                for sec_pair in PARES_SECUNDARIOS:
                    if sec_pair not in recommended:
                        recommended.append(sec_pair)
                        break
            
            return recommended
        
        def should_include_crypto(self):
            """Decide se deve incluir criptomoedas"""
            current_hour = datetime.now().hour
            # Incluir crypto durante horário de pico
            return 8 <= current_hour <= 22
        
        def get_performance_report(self):
            """Relatório de performance do monitoramento"""
            return {
                'total_tracked_signals': len(self.signal_history),
                'tracking_period_hours': 48,
                'performance_by_pair': self.performance_metrics,
                'recommended_pairs': self.get_recommended_pairs(),
                'include_crypto': self.should_include_crypto()
            }
    
    # Inicializar tracker
    performance_tracker = PerformanceTracker()
    
    # ========== FUNÇÕES PRINCIPAIS ==========
    
    def enhanced_data_pipeline(par):
        """Pipeline de dados com validação e cache"""
        cache_key = f"price_data_{par}_{datetime.now().strftime('%Y%m%d_%H')}"
        
        # Tentar cache primeiro
        cached_data = system_cache.get(cache_key)
        if cached_data is not None:
            print(f"💾 Dados de {par} carregados do cache")
            return cached_data
        
        # Coletar novos dados
        with collector.db.get_connection() as conn:
            try:
                query = """
                    SELECT datetime, open, high, low, close, volume
                    FROM precios_forex 
                    WHERE par = ? 
                    ORDER BY datetime DESC 
                    LIMIT 500
                """
                df = pd.read_sql_query(query, conn, params=(par,))
                
                if df.empty:
                    return pd.DataFrame()
                
                # Validar dados
                try:
                    data_validator.validate_price_data(df)
                    df = data_validator.clean_price_data(df)
                except Exception as e:
                    print(f"⚠️  Aviso na validação de {par}: {e}")
                
                # Armazenar em cache
                system_cache.set(cache_key, df, ttl=300)
                
                return df
                
            except Exception as e:
                print(f"❌ Erro coletando dados {par}: {e}")
                return pd.DataFrame()
    
    def get_optimized_prediction(par, df):
        """Previsão otimizada com todos os sistemas"""
        try:
            # Verificar saúde do LSTM primeiro
            lstm_prediction = ia_agent.get_lstm_prediction(par, df)
            lstm_direction, lstm_confidence = lstm_prediction
            
            # Retreinamento de emergência se necessário
            if emergency_trainer.check_lstm_health(par, lstm_confidence):
                print(f"🔄 Retreinamento de emergência para {par}...")
                if emergency_trainer.emergency_retrain_lstm(par, df, ia_agent.lstm_model):
                    # Obter nova previsão após retreinamento
                    lstm_prediction = ia_agent.get_lstm_prediction(par, df)
                    lstm_direction, lstm_confidence = lstm_prediction
                    print(f"✅ LSTM retreinado - Nova confiança: {lstm_confidence:.3f}")
            
            # Previsão do Random Forest
            rf_prediction = ia_agent.predict_direction_final(df)
            rf_direction, rf_confidence = rf_prediction
            
            print(f"   🤖 Modelos Base - RF: {rf_direction:.3f} (conf: {rf_confidence:.3f}), LSTM: {lstm_direction:.3f} (conf: {lstm_confidence:.3f})")
            
            # Ensemble Dinâmico
            model_predictions = {
                'random_forest': rf_prediction,
                'lstm': lstm_prediction
            }
            
            ensemble_direction, ensemble_confidence = dynamic_ensemble.dynamic_predict_enhanced(
                df, model_predictions
            )
            regime = dynamic_ensemble.detect_market_regime_enhanced(df)
            
            # Threshold otimizado
            optimized_threshold = ensemble_optimizer.get_optimized_threshold(par)
            
            # Boost de confiança
            boosted_confidence = confidence_booster.boost_confidence_enhanced(
                par, ensemble_direction, ensemble_confidence, regime
            )
            
            print(f"   📊 Ensemble: {ensemble_confidence:.3f} → Boosted: {boosted_confidence:.3f}")
            
            # Lógica de fallback inteligente
            use_fallback = boosted_confidence < optimized_threshold
            fallback_used = False
            
            if use_fallback:
                print(f"   🔄 Avaliando fallback (threshold: {optimized_threshold:.2f})")
                fallback_dir, fallback_conf = fallback_predictor.get_fallback_prediction(df)
                
                # Só usar fallback se for SIGNIFICATIVAMENTE melhor
                confidence_diff = fallback_conf - boosted_confidence
                min_improvement = 0.08  # Pelo menos 8% de melhoria
                
                if confidence_diff > min_improvement:
                    final_direction, final_confidence = fallback_dir, fallback_conf
                    fallback_used = True
                    print(f"   ✅ Fallback selecionado (+{confidence_diff:.3f} de confiança)")
                else:
                    final_direction, final_confidence = ensemble_direction, boosted_confidence
                    print(f"   ⚡ Mantendo ensemble (melhoria insuficiente: +{confidence_diff:.3f})")
            else:
                final_direction, final_confidence = ensemble_direction, boosted_confidence
                print(f"   🎯 Ensemble mantido (acima do threshold)")
            
            # Track performance para otimização futura
            ensemble_optimizer.analyze_ensemble_performance(
                par, ensemble_confidence, fallback_used, final_confidence, regime
            )
            
            return final_direction, final_confidence, regime, fallback_used
                
        except Exception as e:
            print(f"❌ Erro na previsão de {par}: {e}")
            # Fallback final de emergência
            fallback_dir, fallback_conf = fallback_predictor.get_fallback_prediction(df)
            regime = dynamic_ensemble.detect_market_regime_enhanced(df)
            return fallback_dir, fallback_conf, regime, True
    
    def get_analysis_pairs():
        """Seleciona pares para análise baseado em performance"""
        recommended_pairs = performance_tracker.get_recommended_pairs()
        
        # Adicionar crypto se recomendado
        if performance_tracker.should_include_crypto():
            crypto_to_add = CRYPTO_PAIRS[:1]  # Apenas BTC inicialmente
            recommended_pairs.extend(crypto_to_add)
            print(f"   🔗 Adicionando cripto: {crypto_to_add[0]}")
        
        print(f"🎯 Pares selecionados para análise: {recommended_pairs}")
        return recommended_pairs
    
    def collect_extensive_data():
        """Coleta dados extensos para melhor treinamento"""
        print("\n📊 COLETANDO DADOS EXTENSOS...")
        
        all_pairs = PARES_PRINCIPAIS + PARES_SECUNDARIOS
        total_collected = 0
        
        for par in all_pairs:
            try:
                print(f"   📈 Coletando dados históricos para {par}...")
                
                # Coletar múltiplos períodos
                periods = [('1mo', '1h'), ('3mo', '1h')]
                
                for period, interval in periods:
                    try:
                        import yfinance as yf
                        ticker = yf.Ticker(par)
                        dados = ticker.history(period=period, interval=interval)
                        
                        if not dados.empty:
                            # Salvar no banco
                            conn = collector.db.get_connection()
                            registros_adicionados = 0
                            
                            for index, row in dados.iterrows():
                                datetime_str = index.strftime('%Y-%m-%d %H:%M:%S')
                                try:
                                    conn.execute('''
                                        INSERT OR IGNORE INTO precios_forex 
                                        (par, datetime, open, high, low, close, volume)
                                        VALUES (?, ?, ?, ?, ?, ?, ?)
                                    ''', (par, datetime_str, row['Open'], row['High'], 
                                          row['Low'], row['Close'], row.get('Volume', 0)))
                                    registros_adicionados += 1
                                except:
                                    continue
                            
                            conn.commit()
                            conn.close()
                            
                            total_collected += registros_adicionados
                            print(f"     ✅ {period}/{interval}: {registros_adicionados} registros")
                            
                            time.sleep(0.5)  # Rate limiting
                            
                    except Exception as e:
                        print(f"     ⚠️  Erro em {period}/{interval}: {e}")
                        continue
                        
            except Exception as e:
                print(f"   ❌ Erro coletando {par}: {e}")
                continue
        
        print(f"✅ Coleta extensa concluída: {total_collected} registros adicionados")
        return total_collected
    
    def run_quick_backtest(par, df):
        """Backtesting rápido para análise em tempo real"""
        try:
            multi_backtester.add_strategy('momentum', multi_backtester.momentum_strategy)
            returns = multi_backtester.calculate_strategy_returns(
                df, multi_backtester.momentum_strategy
            )
            
            if len(returns) > 50:
                sharpe = multi_backtester.calculate_sharpe(returns)
                return sharpe
        except:
            pass
        return 0
    
    def optimized_analysis_with_tracking():
        """Ciclo de análise com monitoramento de performance"""
        print("\n🔬 EXECUTANDO ANÁLISE COM MONITORAMENTO...")
        
        # Selecionar pares baseado em performance
        analysis_pairs = get_analysis_pairs()
        resultados = []
        backtest_results = {}
        
        for par in analysis_pairs:
            print(f"\n🎯 PROCESSANDO {par}...")
            
            try:
                # Pipeline de dados
                df = enhanced_data_pipeline(par)
                if len(df) < 100:
                    print(f"   ⚠️  Dados insuficientes: {len(df)} registros")
                    continue
                
                # Previsão otimizada
                direction, confidence, regime, fallback_used = get_optimized_prediction(par, df)
                
                # Análise técnica
                analise_tecnica = analyzer.analisar_par_avancado(par)
                
                if analise_tecnica:
                    resultado = analise_tecnica.copy()
                    resultado.update({
                        'par': par,
                        'direcao_final': direction,
                        'confianca_final': confidence,
                        'regime_mercado': regime,
                        'fallback_used': fallback_used
                    })
                    resultados.append(resultado)
                    
                    # MONITORAR PERFORMANCE
                    performance_tracker.track_signal_performance(resultado)
                    
                    # Determinar sinal
                    if confidence >= 0.75:
                        if direction >= 0.7:
                            sinal, acao, emoji = "COMPRA", "✅ CONSIDERAR", "🟢"
                        elif direction <= 0.3:
                            sinal, acao, emoji = "VENDA", "✅ CONSIDERAR", "🔴"
                        else:
                            sinal, acao, emoji = "COMPRA MODERADA", "🤔 ANALISAR", "🟡"
                    elif confidence >= 0.6:
                        sinal, acao, emoji = "COMPRA MODERADA", "🤔 ANALISAR", "🟡"
                    else:
                        sinal, acao, emoji = "AGUARDAR", "⏳ AGUARDAR", "⚪"
                    
                    print(f"   {emoji} {sinal} (Conf: {confidence:.1%})")
                    print(f"   {acao} | Regime: {regime}")
                
                # Backtesting rápido
                sharpe = run_quick_backtest(par, df)
                backtest_results[par] = {'best_sharpe': sharpe}
                if sharpe != 0:
                    print(f"   📊 Backtesting: Sharpe {sharpe:+.3f}")
                    
            except Exception as e:
                print(f"   ❌ Erro processando {par}: {e}")
                continue
        
        # Atualizar tempo da última análise
        performance_tracker.last_analysis_time = datetime.now()
        
        return resultados, backtest_results
    
    def generate_comprehensive_report(resultados, backtest_results):
        """Gera relatório completo com meta-análise"""
        print("\n🧠 RELATÓRIO DE META-ANÁLISE")
        print("=" * 50)
        
        # Meta-análise
        recomendacoes = meta_analyzer.generate_meta_recommendations(resultados, backtest_results)
        outlook = meta_analyzer.get_market_outlook(resultados, backtest_results)
        insights_historicos = meta_analyzer.get_historical_insights()
        
        print(f"📊 OUTLOOK DO MERCADO: {outlook}")
        print(f"📈 INSIGHTS HISTÓRICOS: {insights_historicos}")
        
        if recomendacoes:
            print("\n💡 RECOMENDAÇÕES ESTRATÉGICAS:")
            for i, rec in enumerate(recomendacoes, 1):
                print(f"  {i}. {rec}")
        
        # Análise detalhada
        correl_analysis = meta_analyzer.analyze_correlation_patterns(resultados)
        regime_analysis = meta_analyzer.analyze_market_regimes(resultados)
        backtest_analysis = meta_analyzer.analyze_backtesting_performance(backtest_results)
        
        print(f"\n📋 ESTATÍSTICAS DETALHADAS:")
        print(f"  • Pares analisados: {correl_analysis['total_pares']}")
        print(f"  • Consistência: {correl_analysis['consistencia_geral']:.1%}")
        print(f"  • Tendência: {correl_analysis['tendencia_mercado']}")
        print(f"  • Força da tendência: {correl_analysis['forca_tendencia']:.1%}")
        print(f"  • Regime dominante: {regime_analysis['regime_dominante']}")
        print(f"  • Sucesso backtesting: {backtest_analysis['taxa_sucesso']:.1%}")
    
    def generate_enhanced_report(resultados, backtest_results):
        """Relatório com monitoramento"""
        print("\n📈 RELATÓRIO DE MONITORAMENTO")
        print("=" * 50)
        
        # Relatório de monitoramento
        monitor_report = performance_tracker.get_performance_report()
        print(f"📊 MONITORAMENTO ATIVO:")
        print(f"  • Sinais trackeados: {monitor_report['total_tracked_signals']}")
        print(f"  • Período: {monitor_report['tracking_period_hours']}h")
        print(f"  • Pares recomendados: {', '.join(monitor_report['recommended_pairs'])}")
        print(f"  • Crypto incluído: {'Sim' if monitor_report['include_crypto'] else 'Não'}")
        
        # Performance por par
        if monitor_report['performance_by_pair']:
            print(f"\n🎯 PERFORMANCE POR PAR:")
            for par, metrics in monitor_report['performance_by_pair'].items():
                print(f"  • {par}: Qualidade {metrics['avg_quality']:.0f}%, "
                      f"Confiança {metrics['avg_confidence']:.1%}")
    
    def generate_trading_signals(resultados):
        """Gera sinais de trading com gestão de risco"""
        print("\n🎯 SINAIS DE TRADING COM GESTÃO DE RISCO")
        print("=" * 50)
        
        if not resultados:
            print("⚠️  Nenhum sinal disponível para trading")
            return
        
        for res in resultados:
            par = res['par']
            direcao = res['direcao_final']
            confianca = res['confianca_final']
            regime = res['regime_mercado']
            fallback_used = res.get('fallback_used', False)
            
            # Classificação de risco
            if confianca >= 0.75:
                if direcao >= 0.7:
                    classificacao = "🟢 COMPRA FORTE"
                    nivel_risco = "MODERADO"
                    tamanho_posicao = "NORMAL"
                    stop_loss = "NORMAL"
                    acao = "CONSIDERAR"
                elif direcao <= 0.3:
                    classificacao = "🔴 VENDA FORTE"
                    nivel_risco = "MODERADO"
                    tamanho_posicao = "NORMAL"
                    stop_loss = "NORMAL"
                    acao = "CONSIDERAR"
                else:
                    classificacao = "🟡 COMPRA MODERADA"
                    nivel_risco = "MODERADO-ALTO"
                    tamanho_posicao = "REDUZIDO"
                    stop_loss = "WIDE"
                    acao = "ANALISAR"
            elif confianca >= 0.6:
                classificacao = "🟡 COMPRA MODERADA"
                nivel_risco = "MODERADO-ALTO"
                tamanho_posicao = "REDUZIDO"
                stop_loss = "WIDE"
                acao = "ANALISAR"
            else:
                classificacao = "⚪ AGUARDAR"
                nivel_risco = "ALTO"
                tamanho_posicao = "ZERO"
                stop_loss = "N/A"
                acao = "AGUARDAR"
            
            # Indicador de origem do sinal
            origem = "Fallback" if fallback_used else "Ensemble"
            
            print(f"\n{par} [{origem}]:")
            print(f"  {classificacao}")
            print(f"  Confiança: {confianca:.1%} | Regime: {regime}")
            print(f"  Risco: {nivel_risco} | Tamanho: {tamanho_posicao}")
            print(f"  Stop Loss: {stop_loss}")
            
            # Ação específica
            if acao == "CONSIDERAR":
                print(f"  ✅ AÇÃO: CONSIDERAR ENTRADA")
            elif acao == "ANALISAR":
                print(f"  🤔 AÇÃO: ANALISAR CONTEXTO")
            else:
                print(f"  ⏳ AÇÃO: AGUARDAR MELHOR OPORTUNIDADE")
    
    # ========== EXECUÇÃO PRINCIPAL ==========
    
    def main_continuous():
        """Sistema principal com monitoramento contínuo"""
        print("\n🧹 INICIANDO SISTEMA DE MONITORAMENTO CONTÍNUO...")
        emergency_trainer.cleanup_corrupted_models()
        
        print("\n" + "="*60)
        print("🚀 FOREX ARENA - MONITORAMENTO CONTÍNUO ATIVADO")
        print("="*60)
        
        # 1. COLETA DE DADOS
        current_hour = datetime.now().hour
        if current_hour in [2, 8, 14, 20]:  # Coletar 4x ao dia
            print("\n📊 FASE 1: COLETA EXTENSA DE DADOS...")
            start_time = time.time()
            collected = collect_extensive_data()
            data_time = time.time() - start_time
            print(f"✅ Dados extensos coletados: {collected} registros em {data_time:.1f}s")
        else:
            print("\n📊 FASE 1: COLETA RÁPIDA...")
            start_time = time.time()
            collector.coletar_dados_tempo_real()
            data_time = time.time() - start_time
            print(f"✅ Dados coletados em {data_time:.1f}s")
        
        # 2. ANÁLISE COM MONITORAMENTO
        print("\n🧠 FASE 2: ANÁLISE COM MONITORAMENTO...")
        start_time = time.time()
        resultados, backtest_results = optimized_analysis_with_tracking()
        analysis_time = time.time() - start_time
        print(f"✅ Análise com monitoramento concluída em {analysis_time:.1f}s")
        
        # 3. RELATÓRIOS AVANÇADOS
        print("\n📈 FASE 3: RELATÓRIOS AVANÇADOS...")
        generate_comprehensive_report(resultados, backtest_results)
        generate_enhanced_report(resultados, backtest_results)
        generate_trading_signals(resultados)
        
        # 4. RELATÓRIO FINAL DO SISTEMA
        print("\n🎉 RELATÓRIO DO SISTEMA CONTÍNUO")
        print("=" * 40)
        
        cache_stats = system_cache.get_stats()
        monitor_report = performance_tracker.get_performance_report()
        
        print(f"📊 PERFORMANCE DO SISTEMA:")
        print(f"  • Tempo total: {data_time + analysis_time:.1f}s")
        print(f"  • Cache hit rate: {cache_stats['hit_rate']:.1%}")
        print(f"  • Sinais monitorados: {monitor_report['total_tracked_signals']}")
        print(f"  • Pares ativos: {len(monitor_report['recommended_pairs'])}")
        
        # Próxima execução recomendada
        next_run = datetime.now() + timedelta(hours=4)
        print(f"\n🔄 PRÓXIMA EXECUÇÃO RECOMENDADA: {next_run.strftime('%H:%M')}")
        
        print(f"\n💡 SISTEMA ATUALIZADO:")
        print(f"  • Monitoramento contínuo ativo")
        print(f"  • Expansão gradual de pares")
        print(f"  • Coleta extensa automática")
        print(f"  • Otimização baseada em performance")
        
        print("\n✨ SISTEMA DE MONITORAMENTO CONTÍNUO ATIVADO!")
        
        return resultados
    
    # Executar sistema contínuo
    if __name__ == "__main__":
        resultados_finais = main_continuous()
        
except Exception as e:
    print(f"❌ ERRO NO SISTEMA CONTÍNUO: {e}")
    import traceback
    traceback.print_exc()
    
    # Tentativa de recuperação
    print("\n🔄 Tentando recuperação básica...")
    try:
        from data_collector import DataCollector
        from technical_analyzer import TechnicalAnalyzer
        collector = DataCollector()
        analyzer = TechnicalAnalyzer()
        print("✅ Recuperação básica bem-sucedida")
    except:
        print("❌ Falha na recuperação")