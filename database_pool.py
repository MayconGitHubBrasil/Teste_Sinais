# modules/database_pool.py
import sqlite3
import threading
from contextlib import contextmanager

class DatabaseConnectionPool:
    def __init__(self, db_path, pool_size=10):
        self.db_path = db_path
        self.pool_size = pool_size
        self.connections = []
        self.lock = threading.Condition()
        self._initialize_pool()
    
    def _initialize_pool(self):
        for _ in range(self.pool_size):
            conn = sqlite3.connect(self.db_path, check_same_thread=False)
            conn.row_factory = sqlite3.Row
            self.connections.append(conn)
    
    @contextmanager
    def get_connection(self):
        with self.lock:
            while not self.connections:
                self.lock.wait()
            conn = self.connections.pop()
        
        try:
            yield conn
        finally:
            with self.lock:
                self.connections.append(conn)
                self.lock.notify()

# Atualizar DatabaseManager
class DatabaseManagerEnhanced:
    def __init__(self, db_path="data/forex_arena.db"):
        self.db_path = db_path
        self.pool = DatabaseConnectionPool(db_path)
        self.setup_database()
        print("✅ DATABASE MANAGER ENHANCED INICIALIZADO")
    
    def get_connection(self):
        return self.pool.get_connection()