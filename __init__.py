# main.py
import time
from modules.data_collector import DataCollector
from modules.technical_analyzer import TechnicalAnalyzer
from modules.database_manager import DatabaseManager
import logging

class ForexArenaSystem:
    def __init__(self):
        self.db = DatabaseManager()
        self.collector = DataCollector()
        self.analyzer = TechnicalAnalyzer()
        self.setup_logging()
        
    def setup_logging(self):
        self.logger = logging.getLogger(__name__)
    
    def executar_ciclo_completo(self):
        """Executar um ciclo completo de análise"""
        self.logger.info("\n" + "="*50)
        self.logger.info("EXECUTANDO CICLO COMPLETO")
        self.logger.info("="*50)
        
        try:
            # 1. Coletar dados
            self.logger.info("FASE 1: Coleta de dados...")
            self.collector.coletar_dados_tempo_real()
            
            # 2. Analisar mercado
            self.logger.info("FASE 2: Analise tecnica...")
            resultados = self.analyzer.analisar_mercado()
            
            # 3. Mostrar resultados
            self.logger.info("FASE 3: Resultados...")
            if resultados:
                self.logger.info("MELHORES OPORTUNIDADES:")
                for i, res in enumerate(resultados, 1):
                    self.logger.info(f"  {i}. {res['par']}: {res['sinal']} ({res['pontuacao']}pts) - ${res['preco_atual']:.5f}")
            else:
                self.logger.info("NENHUMA OPORTUNIDADE ENCONTRADA")
            
            self.logger.info("CICLO CONCLUIDO COM SUCESSO!")
            return resultados
            
        except Exception as e:
            self.logger.error(f"ERRO NO CICLO: {e}")
            return None

def main():
    print("FOREX ARENA - SISTEMA INICIANDO")
    print("=" * 40)
    
    sistema = ForexArenaSystem()
    
    # Executar ciclo de teste
    print("EXECUTANDO CICLO DE TESTE...")
    resultados = sistema.executar_ciclo_completo()
    
    if resultados:
        print(f"\nSISTEMA FUNCIONANDO! {len(resultados)} sinais gerados")
        print("\nSINAIS:")
        for res in resultados:
            print(f"  {res['par']}: {res['sinal']} - ${res['preco_atual']:.5f}")
    else:
        print("\nSistema executou, mas sem sinais")
    
    print("\nPROXIMOS PASSOS:")
    print("1. Verifique os logs em 'logs/system.log'")
    print("2. Veja o banco em 'data/forex_arena.db'")
    print("3. Execute 'python main.py' novamente")

if __name__ == "__main__":
    main()