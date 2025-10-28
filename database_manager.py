# modules/database_manager.py
import sqlite3
import pandas as pd
from datetime import datetime
import logging

class DatabaseManager:
    def __init__(self, db_path="data/forex_arena.db"):
        self.db_path = db_path
        self.setup_logging()
        self.setup_database()
        print("DATABASE MANAGER INICIALIZADO")
    
    def setup_logging(self):
        """Configurar logging sem emojis"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/system.log', encoding='utf-8')
            ]
        )
        self.logger = logging.getLogger(__name__)
        self.logger.info("Logging configurado")
    
    def setup_database(self):
        """Criar estrutura do banco de dados"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS precios_forex (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                par TEXT NOT NULL,
                datetime TEXT NOT NULL,
                open REAL, high REAL, low REAL, close REAL, volume INTEGER,
                UNIQUE(par, datetime)
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sinais (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                par TEXT NOT NULL,
                sinal TEXT NOT NULL,
                pontuacao REAL,
                preco_atual REAL,
                datetime TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
        self.logger.info("Banco de dados configurado")
    
    def get_connection(self):
        """Obter conexão com banco"""
        return sqlite3.connect(self.db_path)
    
    def salvar_precos(self, par, dados):
        """Salvar preços no banco - CORRIGIDO para timestamp"""
        conn = self.get_connection()
        try:
            for index, row in dados.iterrows():
                # CONVERTER timestamp para string
                datetime_str = index.strftime('%Y-%m-%d %H:%M:%S')
                
                conn.execute('''
                    INSERT OR IGNORE INTO precios_forex 
                    (par, datetime, open, high, low, close, volume)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (par, datetime_str, row['Open'], row['High'], row['Low'], 
                      row['Close'], row.get('Volume', 0)))
            conn.commit()
            print(f"PRECOS SALVOS: {par}")
        except Exception as e:
            print(f"ERRO AO SALVAR {par}: {e}")
        finally:
            conn.close()
    
    def salvar_sinal(self, sinal):
        """Salvar sinal de trading"""
        conn = self.get_connection()
        try:
            datetime_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            conn.execute('''
                INSERT INTO sinais (par, sinal, pontuacao, preco_atual, datetime)
                VALUES (?, ?, ?, ?, ?)
            ''', (sinal['par'], sinal['sinal'], sinal['pontuacao'], 
                  sinal['preco_atual'], datetime_str))
            conn.commit()
            print(f"SINAL SALVO: {sinal['par']} - {sinal['sinal']}")
        except Exception as e:
            print(f"ERRO AO SALVAR SINAL: {e}")
        finally:
            conn.close()

if __name__ == "__main__":
    db = DatabaseManager()
    print("DATABASE MANAGER TESTADO!")