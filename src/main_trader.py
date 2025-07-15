#!/usr/bin/env python3
"""
AI Omega Ultra Trader Bot - Main Orchestrator
Advanced cryptocurrency trading bot with AI/ML capabilities
"""

import asyncio
import logging
import signal
import sys
from datetime import datetime
from typing import Dict, List
import yaml
import pandas as pd
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import schedule
import time
from pathlib import Path

# Import all modules
from data.data_pipeline import DataPipeline
from data.feature_engineering import FeatureEngineer
from data.sentiment_analyzer import SentimentAnalyzer
from data.macro_scraper import MacroScraper
from data.onchain_analyzer import OnchainAnalyzer
from models.ml_predictors import MLPredictors
from models.deep_ensemble import DeepEnsemble
from models.kalman_pairs_trader import KalmanPairsTrader
from risk.fuzzy_risk_manager import FuzzyRiskManager
from risk.regime_switcher import RegimeSwitcher
from rl.rl_trainer import RLTrainer
from rl.portfolio_allocator import PortfolioAllocator
from execution.order_executor import OrderExecutor
from execution.position_tracker import PositionTracker
from execution.trade_simulator import TradeSimulator
from monitoring.anomaly_detector import AnomalyDetector
from monitoring.self_healer import SelfHealer
from monitoring.gpt_self_coder import GPTSelfCoder
from interfaces.telegram_bot import TelegramBot
from interfaces.dash_dashboard import DashDashboard
from interfaces.api_routes_flask import create_flask_app

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/trader.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

class AITradingBot:
    """Main AI Trading Bot Orchestrator"""
    
    def __init__(self, config_path: str = "config/settings.yaml"):
        """Initialize the AI Trading Bot"""
        self.config_path = config_path
        self.config = self.load_config()
        self.running = False
        self.components = {}
        
        # Initialize core components
        self.initialize_components()
        
        # Set up signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        logger.info("AI Trading Bot initialized successfully")
    
    def load_config(self) -> Dict:
        """Load configuration from YAML file"""
        try:
            with open(self.config_path, 'r') as f:
                config = yaml.safe_load(f)
            
            # Load secrets
            secrets_path = "config/env_secrets.yaml"
            if Path(secrets_path).exists():
                with open(secrets_path, 'r') as f:
                    secrets = yaml.safe_load(f)
                    config.update(secrets)
            
            return config
        except Exception as e:
            logger.error(f"Error loading config: {e}")
            raise
    
    def initialize_components(self):
        """Initialize all bot components"""
        logger.info("Initializing bot components...")
        
        # Data components
        self.components['data_pipeline'] = DataPipeline(self.config_path)
        self.components['feature_engineer'] = FeatureEngineer()
        self.components['sentiment_analyzer'] = SentimentAnalyzer(self.config_path)
        self.components['macro_scraper'] = MacroScraper(self.config)
        self.components['onchain_analyzer'] = OnchainAnalyzer(self.config)
        
        # ML/AI components
        self.components['ml_predictors'] = MLPredictors(self.config)
        self.components['deep_ensemble'] = DeepEnsemble(self.config)
        self.components['kalman_trader'] = KalmanPairsTrader(self.config)
        
        # Risk management
        self.components['risk_manager'] = FuzzyRiskManager(self.config)
        self.components['regime_switcher'] = RegimeSwitcher(self.config)
        
        # Reinforcement learning
        self.components['rl_trainer'] = RLTrainer(self.config)
        self.components['portfolio_allocator'] = PortfolioAllocator(self.config)
        
        # Execution
        self.components['order_executor'] = OrderExecutor(self.config)
        self.components['position_tracker'] = PositionTracker(self.config)
        self.components['trade_simulator'] = TradeSimulator(self.config)
        
        # Monitoring
        self.components['anomaly_detector'] = AnomalyDetector(self.config)
        self.components['self_healer'] = SelfHealer(self.config)
        self.components['gpt_coder'] = GPTSelfCoder(self.config)
        
        # Interfaces
        if self.config.get('interfaces', {}).get('telegram', {}).get('enabled', False):
            self.components['telegram_bot'] = TelegramBot(self.config)
        
        if self.config.get('interfaces', {}).get('dashboard', {}).get('enabled', False):
            self.components['dashboard'] = DashDashboard(self.config)
        
        if self.config.get('interfaces', {}).get('api', {}).get('enabled', False):
            self.components['flask_app'] = create_flask_app(self.config)
        
        logger.info("All components initialized successfully")
    
    async def collect_data(self) -> Dict:
        """Collect data from all sources"""
        logger.info("Collecting data from all sources...")
        
        data_tasks = []
        
        # Price data
        data_tasks.append(self.components['data_pipeline'].run_data_pipeline())
        
        # Sentiment data
        data_tasks.append(self.components['sentiment_analyzer'].run_sentiment_analysis())
        
        # Macro data
        data_tasks.append(self.components['macro_scraper'].collect_macro_data())
        
        # On-chain data
        data_tasks.append(self.components['onchain_analyzer'].collect_onchain_data())
        
        # Execute all data collection tasks
        results = await asyncio.gather(*data_tasks, return_exceptions=True)
        
        # Process results
        data_dict = {}
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Data collection task {i} failed: {result}")
            else:
                data_dict[f'data_{i}'] = result
        
        return data_dict
    
    def process_features(self, data: Dict) -> pd.DataFrame:
        """Process features from collected data"""
        logger.info("Processing features...")
        
        # Get main price data
        main_data = None
        for key, value in data.items():
            if isinstance(value, pd.DataFrame) and 'close' in value.columns:
                main_data = value
                break
        
        if main_data is None:
            logger.error("No price data found")
            return pd.DataFrame()
        
        # Engineer features
        featured_data = self.components['feature_engineer'].engineer_features(main_data)
        
        # Merge with other data sources
        for key, value in data.items():
            if isinstance(value, pd.DataFrame) and key != 'data_0':
                try:
                    featured_data = pd.merge(featured_data, value, on='date', how='left')
                except Exception as e:
                    logger.warning(f"Could not merge {key}: {e}")
        
        return featured_data
    
    async def generate_predictions(self, data: pd.DataFrame) -> Dict:
        """Generate predictions from all models"""
        logger.info("Generating predictions...")
        
        predictions = {}
        
        try:
            # ML predictions
            ml_pred = self.components['ml_predictors'].predict(
                data.select_dtypes(include=[np.number]).fillna(0).values
            )
            predictions['ml_ensemble'] = ml_pred
            
            # Deep learning predictions
            dl_pred = await self.components['deep_ensemble'].predict(data)
            predictions['deep_ensemble'] = dl_pred
            
            # Kalman filter predictions
            kalman_pred = self.components['kalman_trader'].predict(data)
            predictions['kalman'] = kalman_pred
            
        except Exception as e:
            logger.error(f"Error generating predictions: {e}")
        
        return predictions
    
    def assess_risk(self, predictions: Dict, current_positions: Dict) -> Dict:
        """Assess risk and determine position sizing"""
        logger.info("Assessing risk...")
        
        # Check market regime
        regime = self.components['regime_switcher'].detect_regime()
        
        # Calculate risk metrics
        risk_metrics = self.components['risk_manager'].calculate_risk_metrics(
            predictions, current_positions, regime
        )
        
        # Determine position sizes
        position_sizes = self.components['risk_manager'].calculate_position_sizes(
            predictions, risk_metrics
        )
        
        return {
            'regime': regime,
            'risk_metrics': risk_metrics,
            'position_sizes': position_sizes
        }
    
    def optimize_portfolio(self, predictions: Dict, risk_assessment: Dict) -> Dict:
        """Optimize portfolio allocation"""
        logger.info("Optimizing portfolio...")
        
        # Use RL for portfolio optimization
        rl_allocation = self.components['portfolio_allocator'].optimize_allocation(
            predictions, risk_assessment
        )
        
        return rl_allocation
    
    async def execute_trades(self, allocation: Dict) -> Dict:
        """Execute trades based on allocation"""
        logger.info("Executing trades...")
        
        execution_results = {}
        
        try:
            # Get current positions
            current_positions = self.components['position_tracker'].get_current_positions()
            
            # Calculate required trades
            required_trades = self.components['order_executor'].calculate_required_trades(
                current_positions, allocation
            )
            
            # Execute trades
            for trade in required_trades:
                result = await self.components['order_executor'].execute_trade(trade)
                execution_results[trade['symbol']] = result
            
            # Update position tracker
            self.components['position_tracker'].update_positions(execution_results)
            
        except Exception as e:
            logger.error(f"Error executing trades: {e}")
        
        return execution_results
    
    def monitor_performance(self, execution_results: Dict):
        """Monitor trading performance and detect anomalies"""
        logger.info("Monitoring performance...")
        
        # Check for anomalies
        anomalies = self.components['anomaly_detector'].detect_anomalies(execution_results)
        
        if anomalies:
            logger.warning(f"Anomalies detected: {anomalies}")
            
            # Trigger self-healing
            self.components['self_healer'].handle_anomalies(anomalies)
        
        # Log performance metrics
        performance = self.components['position_tracker'].get_performance_metrics()
        logger.info(f"Performance metrics: {performance}")
    
    async def trading_cycle(self):
        """Main trading cycle"""
        logger.info("Starting trading cycle...")
        
        try:
            # 1. Collect data
            data = await self.collect_data()
            
            # 2. Process features
            featured_data = self.process_features(data)
            
            if featured_data.empty:
                logger.warning("No data available for trading")
                return
            
            # 3. Generate predictions
            predictions = await self.generate_predictions(featured_data)
            
            # 4. Assess risk
            current_positions = self.components['position_tracker'].get_current_positions()
            risk_assessment = self.assess_risk(predictions, current_positions)
            
            # 5. Optimize portfolio
            allocation = self.optimize_portfolio(predictions, risk_assessment)
            
            # 6. Execute trades
            execution_results = await self.execute_trades(allocation)
            
            # 7. Monitor performance
            self.monitor_performance(execution_results)
            
            logger.info("Trading cycle completed successfully")
            
        except Exception as e:
            logger.error(f"Error in trading cycle: {e}")
            
            # Trigger self-healing
            self.components['self_healer'].handle_error(e)
    
    def schedule_jobs(self):
        """Schedule recurring jobs"""
        logger.info("Scheduling jobs...")
        
        # Trading cycle every 5 minutes
        schedule.every(5).minutes.do(lambda: asyncio.create_task(self.trading_cycle()))
        
        # Data collection every hour
        schedule.every().hour.do(lambda: asyncio.create_task(self.collect_data()))
        
        # Model retraining daily
        schedule.every().day.at("02:00").do(self.retrain_models)
        
        # Performance report daily
        schedule.every().day.at("08:00").do(self.generate_daily_report)
        
        # System health check every 10 minutes
        schedule.every(10).minutes.do(self.health_check)
        
        # Auto-upgrade check weekly
        schedule.every().sunday.at("03:00").do(self.check_for_upgrades)
    
    def retrain_models(self):
        """Retrain all models with latest data"""
        logger.info("Retraining models...")
        
        try:
            # Load latest data
            data = pd.read_csv("data/featured_data.csv")
            
            # Retrain ML models
            self.components['ml_predictors'].train_all_models(data, 'return_1h')
            
            # Retrain deep learning models
            asyncio.create_task(self.components['deep_ensemble'].train_models(data))
            
            # Retrain RL agent
            asyncio.create_task(self.components['rl_trainer'].train_agent())
            
            logger.info("Model retraining completed")
            
        except Exception as e:
            logger.error(f"Error retraining models: {e}")
    
    def generate_daily_report(self):
        """Generate daily performance report"""
        logger.info("Generating daily report...")
        
        try:
            performance = self.components['position_tracker'].get_performance_metrics()
            
            # Send report via Telegram
            if 'telegram_bot' in self.components:
                self.components['telegram_bot'].send_daily_report(performance)
            
            # Update dashboard
            if 'dashboard' in self.components:
                self.components['dashboard'].update_performance_data(performance)
            
        except Exception as e:
            logger.error(f"Error generating daily report: {e}")
    
    def health_check(self):
        """Perform system health check"""
        logger.info("Performing health check...")
        
        try:
            # Check all components
            health_status = {}
            
            for name, component in self.components.items():
                if hasattr(component, 'health_check'):
                    health_status[name] = component.health_check()
                else:
                    health_status[name] = True
            
            # Check for issues
            issues = [name for name, status in health_status.items() if not status]
            
            if issues:
                logger.warning(f"Health check issues detected: {issues}")
                self.components['self_healer'].handle_health_issues(issues)
            
        except Exception as e:
            logger.error(f"Error in health check: {e}")
    
    def check_for_upgrades(self):
        """Check for system upgrades"""
        logger.info("Checking for upgrades...")
        
        try:
            self.components['gpt_coder'].check_for_upgrades()
        except Exception as e:
            logger.error(f"Error checking for upgrades: {e}")
    
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logger.info(f"Received signal {signum}, shutting down...")
        self.running = False
    
    async def start_interfaces(self):
        """Start user interfaces"""
        logger.info("Starting user interfaces...")
        
        # Start Telegram bot
        if 'telegram_bot' in self.components:
            await self.components['telegram_bot'].start()
        
        # Start dashboard
        if 'dashboard' in self.components:
            self.components['dashboard'].start()
        
        # Start Flask API
        if 'flask_app' in self.components:
            # Run Flask app in separate thread
            import threading
            flask_thread = threading.Thread(
                target=self.components['flask_app'].run,
                kwargs={'host': '0.0.0.0', 'port': 5000}
            )
            flask_thread.daemon = True
            flask_thread.start()
    
    async def run(self):
        """Main run loop"""
        logger.info("Starting AI Trading Bot...")
        
        self.running = True
        
        try:
            # Start interfaces
            await self.start_interfaces()
            
            # Schedule jobs
            self.schedule_jobs()
            
            # Initial data collection and model setup
            await self.collect_data()
            
            # Main loop
            while self.running:
                # Run scheduled jobs
                schedule.run_pending()
                
                # Sleep for 1 second
                await asyncio.sleep(1)
                
        except Exception as e:
            logger.error(f"Error in main loop: {e}")
            self.components['self_healer'].handle_error(e)
        
        finally:
            logger.info("AI Trading Bot shutting down...")
            await self.shutdown()
    
    async def shutdown(self):
        """Shutdown the bot gracefully"""
        logger.info("Shutting down bot...")
        
        # Stop all components
        for name, component in self.components.items():
            if hasattr(component, 'shutdown'):
                try:
                    await component.shutdown()
                except Exception as e:
                    logger.error(f"Error shutting down {name}: {e}")
        
        logger.info("Bot shutdown complete")

def main():
    """Main entry point"""
    # Create logs directory
    Path("logs").mkdir(exist_ok=True)
    Path("data").mkdir(exist_ok=True)
    Path("models").mkdir(exist_ok=True)
    
    # Initialize and run bot
    bot = AITradingBot()
    
    try:
        asyncio.run(bot.run())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()