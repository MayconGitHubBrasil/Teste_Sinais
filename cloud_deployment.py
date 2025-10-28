# modules/cloud_deployment.py
import time
import schedule
import psutil
import logging
from datetime import datetime
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class CloudDeployment:
    """Gerenciador de Deploy em Cloud"""
    
    def __init__(self):
        self.setup_logging()
        self.setup_directories()
        self.performance_metrics = {}
        print("CLOUD DEPLOYMENT INICIALIZADO")
    
    def setup_logging(self):
        """Configurar sistema de logging robusto"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('logs/cloud_system.log'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def setup_directories(self):
        """Criar diretórios necessários"""
        os.makedirs('logs', exist_ok=True)
        os.makedirs('backups', exist_ok=True)
        os.makedirs('reports', exist_ok=True)
        self.logger.info("DIRETÓRIOS DE SISTEMA CONFIGURADOS")
    
    def check_system_health(self):
        """Verificar saúde do sistema"""
        health_status = {
            'timestamp': datetime.now(),
            'cpu_usage': psutil.cpu_percent(interval=1),
            'memory_usage': psutil.virtual_memory().percent,
            'disk_usage': psutil.disk_usage('/').percent,
            'system_online': True
        }
        
        # Verificar limites
        alerts = []
        if health_status['cpu_usage'] > 80:
            alerts.append("CPU usage > 80%")
        if health_status['memory_usage'] > 85:
            alerts.append("Memory usage > 85%")
        if health_status['disk_usage'] > 90:
            alerts.append("Disk usage > 90%")
        
        self.performance_metrics[datetime.now()] = health_status
        
        if alerts:
            self.logger.warning(f"ALERTAS DE SAÚDE: {', '.join(alerts)}")
        else:
            self.logger.info("SISTEMA SAUDÁVEL")
        
        return health_status
    
    def backup_database(self):
        """Realizar backup do banco de dados"""
        try:
            import shutil
            from datetime import datetime
            
            backup_file = f"backups/forex_arena_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            shutil.copy2('data/forex_arena.db', backup_file)
            
            self.logger.info(f"BACKUP REALIZADO: {backup_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"ERRO NO BACKUP: {e}")
            return False
    
    def generate_daily_report(self):
        """Gerar relatório diário de performance"""
        try:
            from modules.notification_system import NotificationManager
            
            # Coletar métricas do dia
            report_data = {
                'date': datetime.now().strftime('%Y-%m-%d'),
                'system_uptime': self.get_system_uptime(),
                'health_checks': len(self.performance_metrics),
                'average_cpu': self.calculate_daily_average('cpu_usage'),
                'average_memory': self.calculate_daily_average('memory_usage'),
                'backups_count': self.count_today_files('backups'),
                'alerts_count': self.count_today_alerts()
            }
            
            # Gerar relatório
            report_content = f"""
📊 RELATÓRIO DE SISTEMA - {report_data['date']}

🖥️  Performance:
  • Uptime: {report_data['system_uptime']}
  • CPU Médio: {report_data['average_cpu']:.1f}%
  • Memória Médio: {report_data['average_memory']:.1f}%

🔧 Operações:
  • Verificações de Saúde: {report_data['health_checks']}
  • Backups Realizados: {report_data['backups_count']}
  • Alertas do Sistema: {report_data['alerts_count']}

✅ Status: SISTEMA OPERACIONAL
            """.strip()
            
            # Salvar relatório
            report_file = f"reports/system_report_{report_data['date']}.txt"
            with open(report_file, 'w') as f:
                f.write(report_content)
            
            # Enviar notificação
            notifier = NotificationManager()
            notifier.enviar_notificacao_console(
                "RELATÓRIO DIÁRIO DE SISTEMA", 
                report_content, 
                "INFO"
            )
            
            self.logger.info(f"RELATÓRIO GERADO: {report_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"ERRO NO RELATÓRIO: {e}")
            return False
    
    def get_system_uptime(self):
        """Obter tempo de atividade do sistema"""
        boot_time = datetime.fromtimestamp(psutil.boot_time())
        uptime = datetime.now() - boot_time
        return str(uptime).split('.')[0]
    
    def calculate_daily_average(self, metric):
        """Calcular média diária de uma métrica"""
        today = datetime.now().date()
        today_metrics = [
            m[metric] for m in self.performance_metrics.values() 
            if m['timestamp'].date() == today
        ]
        return np.mean(today_metrics) if today_metrics else 0
    
    def count_today_files(self, directory):
        """Contar arquivos criados hoje em um diretório"""
        try:
            today = datetime.now().date()
            files = os.listdir(directory)
            count = 0
            for file in files:
                file_path = os.path.join(directory, file)
                if os.path.isfile(file_path):
                    file_time = datetime.fromtimestamp(os.path.getctime(file_path))
                    if file_time.date() == today:
                        count += 1
            return count
        except:
            return 0
    
    def count_today_alerts(self):
        """Contar alertas de hoje"""
        today = datetime.now().date()
        return sum(1 for m in self.performance_metrics.values() 
                  if m['timestamp'].date() == today and m['cpu_usage'] > 80)

class SystemMonitor:
    """Monitoramento 24/7 do sistema"""
    
    def __init__(self):
        self.cloud = CloudDeployment()
        self.running = True
        self.setup_monitoring_schedule()
        print("MONITORAMENTO DE SISTEMA INICIALIZADO")
    
    def setup_monitoring_schedule(self):
        """Configurar tarefas agendadas de monitoramento"""
        # Verificar saúde a cada 5 minutos
        schedule.every(5).minutes.do(self.cloud.check_system_health)
        
        # Backup a cada 6 horas
        schedule.every(6).hours.do(self.cloud.backup_database)
        
        # Relatório diário às 8:00
        schedule.every().day.at("08:00").do(self.cloud.generate_daily_report)
        
        print("AGENDAMENTO DE MONITORAMENTO CONFIGURADO")
    
    def start_monitoring(self):
        """Iniciar monitoramento contínuo"""
        self.cloud.logger.info("INICIANDO MONITORAMENTO 24/7")
        
        # Verificação inicial
        self.cloud.check_system_health()
        self.cloud.backup_database()
        
        print("🔄 SISTEMA DE MONITORAMENTO INICIADO")
        print("   • Saúde do sistema: A cada 5 minutos")
        print("   • Backup de dados: A cada 6 horas") 
        print("   • Relatório diário: 08:00 todo dia")
        print("   • Pressione Ctrl+C para parar")
        
        try:
            while self.running:
                schedule.run_pending()
                time.sleep(30)  # Verificar a cada 30 segundos
                
        except KeyboardInterrupt:
            self.cloud.logger.info("MONITORAMENTO INTERROMPIDO PELO USUÁRIO")
            print("\n⏹️  MONITORAMENTO PARADO")
        except Exception as e:
            self.cloud.logger.error(f"ERNO NO MONITORAMENTO: {e}")
            time.sleep(60)  # Esperar 1 minuto e tentar novamente

def deploy_production_system():
    """Configurar sistema de produção completo"""
    print("🚀 CONFIGURANDO SISTEMA DE PRODUÇÃO FOREX ARENA")
    print("=" * 50)
    
    # Inicializar todos os componentes
    cloud = CloudDeployment()
    monitor = SystemMonitor()
    
    # Verificação inicial do sistema
    cloud.check_system_health()
    cloud.backup_database()
    
    print("✅ SISTEMA DE PRODUÇÃO CONFIGURADO")
    print("📊 Dashboard: http://127.0.0.1:8050")
    print("📝 Logs: logs/cloud_system.log")
    print("💾 Backups: backups/")
    print("📋 Relatórios: reports/")
    
    return cloud, monitor

if __name__ == "__main__":
    # Teste do sistema de cloud
    cloud, monitor = deploy_production_system()
    
    # Iniciar monitoramento (opcional - comentado para teste rápido)
    # monitor.start_monitoring()
    
    print("\n🧪 TESTE DE CLOUD DEPLOYMENT CONCLUÍDO")
    print("💡 Para monitoramento 24/7, execute: monitor.start_monitoring()")