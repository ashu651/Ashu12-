import logging
import asyncio
from datetime import datetime
from typing import Dict, List, Optional
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import pandas as pd
import matplotlib.pyplot as plt
import io
import base64
from PIL import Image
import yaml

logger = logging.getLogger(__name__)

class TelegramBot:
    """Advanced Telegram Bot Interface for AI Trading Bot"""
    
    def __init__(self, config: Dict):
        self.config = config
        self.bot_token = config.get('telegram_bot_token', '')
        self.admin_users = config.get('telegram', {}).get('admin_users', [])
        self.app = None
        self.trader_bot = None  # Will be set by main trader
        
    async def start(self):
        """Start the Telegram bot"""
        if not self.bot_token:
            logger.error("Telegram bot token not provided")
            return
        
        self.app = Application.builder().token(self.bot_token).build()
        
        # Register handlers
        self.register_handlers()
        
        # Start the bot
        await self.app.initialize()
        await self.app.start()
        
        logger.info("Telegram bot started successfully")
    
    def register_handlers(self):
        """Register all command handlers"""
        # Command handlers
        self.app.add_handler(CommandHandler("start", self.start_command))
        self.app.add_handler(CommandHandler("help", self.help_command))
        self.app.add_handler(CommandHandler("status", self.status_command))
        self.app.add_handler(CommandHandler("balance", self.balance_command))
        self.app.add_handler(CommandHandler("positions", self.positions_command))
        self.app.add_handler(CommandHandler("performance", self.performance_command))
        self.app.add_handler(CommandHandler("trades", self.trades_command))
        self.app.add_handler(CommandHandler("predictions", self.predictions_command))
        self.app.add_handler(CommandHandler("risk", self.risk_command))
        self.app.add_handler(CommandHandler("settings", self.settings_command))
        self.app.add_handler(CommandHandler("stop", self.stop_command))
        self.app.add_handler(CommandHandler("restart", self.restart_command))
        self.app.add_handler(CommandHandler("logs", self.logs_command))
        self.app.add_handler(CommandHandler("alerts", self.alerts_command))
        
        # Callback query handler for inline keyboards
        self.app.add_handler(CallbackQueryHandler(self.button_callback))
    
    def check_admin(self, user_id: int) -> bool:
        """Check if user is admin"""
        return user_id in self.admin_users or len(self.admin_users) == 0
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Start command handler"""
        user_id = update.effective_user.id
        
        if not self.check_admin(user_id):
            await update.message.reply_text("❌ Access denied. You are not authorized to use this bot.")
            return
        
        keyboard = [
            [InlineKeyboardButton("📊 Status", callback_data='status'),
             InlineKeyboardButton("💰 Balance", callback_data='balance')],
            [InlineKeyboardButton("📈 Positions", callback_data='positions'),
             InlineKeyboardButton("🎯 Performance", callback_data='performance')],
            [InlineKeyboardButton("🔮 Predictions", callback_data='predictions'),
             InlineKeyboardButton("⚡ Risk", callback_data='risk')],
            [InlineKeyboardButton("⚙️ Settings", callback_data='settings'),
             InlineKeyboardButton("📋 Logs", callback_data='logs')]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        welcome_message = """
🤖 **AI Omega Ultra Trading Bot**

Welcome to the most advanced crypto trading bot! 

🚀 **Features:**
• Real-time market analysis
• AI-powered predictions
• Advanced risk management
• Multi-exchange trading
• Sentiment analysis
• On-chain analytics

Use the buttons below to navigate:
        """
        
        await update.message.reply_text(welcome_message, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Help command handler"""
        help_text = """
🔧 **Available Commands:**

📊 **Trading Commands:**
• `/status` - Bot status and health
• `/balance` - Account balance
• `/positions` - Current positions
• `/trades` - Recent trades
• `/performance` - Performance metrics

🤖 **AI Commands:**
• `/predictions` - AI predictions
• `/risk` - Risk assessment
• `/alerts` - Set up alerts

⚙️ **Control Commands:**
• `/settings` - Bot settings
• `/stop` - Stop trading
• `/restart` - Restart bot
• `/logs` - View logs

💡 **Tips:**
• Use inline buttons for quick access
• Set up alerts for important events
• Monitor performance regularly
• Adjust settings based on market conditions
        """
        
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Status command handler"""
        if not self.check_admin(update.effective_user.id):
            await update.message.reply_text("❌ Access denied.")
            return
        
        # Get system status
        status_info = self.get_system_status()
        
        status_text = f"""
🤖 **Bot Status**

🟢 **System:** {status_info['system_status']}
🔄 **Trading:** {status_info['trading_status']}
⚡ **Uptime:** {status_info['uptime']}
🏦 **Exchanges:** {status_info['exchanges_connected']}
📊 **Data Sources:** {status_info['data_sources']}
🧠 **AI Models:** {status_info['models_loaded']}

📈 **Market Info:**
• **Active Symbols:** {status_info['active_symbols']}
• **Last Update:** {status_info['last_update']}
• **Market Regime:** {status_info['market_regime']}
        """
        
        await update.message.reply_text(status_text, parse_mode='Markdown')
    
    async def balance_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Balance command handler"""
        if not self.check_admin(update.effective_user.id):
            await update.message.reply_text("❌ Access denied.")
            return
        
        balance_info = self.get_balance_info()
        
        balance_text = f"""
💰 **Account Balance**

💵 **Total Portfolio:** ${balance_info['total_value']:,.2f}
📊 **Available:** ${balance_info['available']:,.2f}
🔒 **In Positions:** ${balance_info['in_positions']:,.2f}

📈 **Performance:**
• **Today:** {balance_info['daily_pnl']:+.2f}% (${balance_info['daily_pnl_usd']:+,.2f})
• **This Week:** {balance_info['weekly_pnl']:+.2f}%
• **This Month:** {balance_info['monthly_pnl']:+.2f}%
• **All Time:** {balance_info['total_pnl']:+.2f}%

🏆 **Top Holdings:**
        """
        
        for holding in balance_info['top_holdings']:
            balance_text += f"• {holding['symbol']}: ${holding['value']:,.2f} ({holding['percentage']:.1f}%)\n"
        
        await update.message.reply_text(balance_text, parse_mode='Markdown')
    
    async def positions_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Positions command handler"""
        if not self.check_admin(update.effective_user.id):
            await update.message.reply_text("❌ Access denied.")
            return
        
        positions = self.get_current_positions()
        
        if not positions:
            await update.message.reply_text("📊 No active positions")
            return
        
        positions_text = "📈 **Current Positions**\n\n"
        
        for pos in positions:
            emoji = "🟢" if pos['pnl'] > 0 else "🔴"
            positions_text += f"""
{emoji} **{pos['symbol']}**
• Size: {pos['size']:.4f}
• Entry: ${pos['entry_price']:.4f}
• Current: ${pos['current_price']:.4f}
• PnL: {pos['pnl']:+.2f}% (${pos['pnl_usd']:+,.2f})
• Duration: {pos['duration']}

            """
        
        await update.message.reply_text(positions_text, parse_mode='Markdown')
    
    async def performance_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Performance command handler"""
        if not self.check_admin(update.effective_user.id):
            await update.message.reply_text("❌ Access denied.")
            return
        
        # Generate performance chart
        chart_data = self.get_performance_chart()
        
        if chart_data:
            await update.message.reply_photo(
                photo=chart_data,
                caption="📊 **Performance Chart**"
            )
        
        # Send performance metrics
        performance = self.get_performance_metrics()
        
        perf_text = f"""
🎯 **Performance Metrics**

📈 **Returns:**
• **Today:** {performance['daily_return']:+.2f}%
• **Week:** {performance['weekly_return']:+.2f}%
• **Month:** {performance['monthly_return']:+.2f}%
• **All Time:** {performance['total_return']:+.2f}%

📊 **Risk Metrics:**
• **Sharpe Ratio:** {performance['sharpe_ratio']:.2f}
• **Max Drawdown:** {performance['max_drawdown']:.2f}%
• **Win Rate:** {performance['win_rate']:.1f}%
• **Profit Factor:** {performance['profit_factor']:.2f}

📋 **Trade Stats:**
• **Total Trades:** {performance['total_trades']}
• **Winning Trades:** {performance['winning_trades']}
• **Average Trade:** {performance['avg_trade']:+.2f}%
• **Best Trade:** {performance['best_trade']:+.2f}%
• **Worst Trade:** {performance['worst_trade']:+.2f}%
        """
        
        await update.message.reply_text(perf_text, parse_mode='Markdown')
    
    async def predictions_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Predictions command handler"""
        if not self.check_admin(update.effective_user.id):
            await update.message.reply_text("❌ Access denied.")
            return
        
        predictions = self.get_ai_predictions()
        
        pred_text = "🔮 **AI Predictions**\n\n"
        
        for pred in predictions:
            confidence_emoji = "🟢" if pred['confidence'] > 0.7 else "🟡" if pred['confidence'] > 0.5 else "🔴"
            direction_emoji = "📈" if pred['direction'] == 'bullish' else "📉"
            
            pred_text += f"""
{direction_emoji} **{pred['symbol']}**
• Prediction: {pred['direction'].title()}
• Confidence: {confidence_emoji} {pred['confidence']:.1%}
• Target: ${pred['target_price']:.4f}
• Time Horizon: {pred['time_horizon']}
• Model: {pred['model']}

            """
        
        await update.message.reply_text(pred_text, parse_mode='Markdown')
    
    async def risk_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Risk command handler"""
        if not self.check_admin(update.effective_user.id):
            await update.message.reply_text("❌ Access denied.")
            return
        
        risk_info = self.get_risk_assessment()
        
        risk_text = f"""
⚡ **Risk Assessment**

🎯 **Current Risk Level:** {risk_info['risk_level']}
📊 **Portfolio Risk:** {risk_info['portfolio_risk']:.2f}%
🔥 **VaR (95%):** ${risk_info['var_95']:,.2f}
📈 **Expected Return:** {risk_info['expected_return']:+.2f}%

🏦 **Risk Allocation:**
• **Conservative:** {risk_info['conservative_allocation']:.1f}%
• **Moderate:** {risk_info['moderate_allocation']:.1f}%
• **Aggressive:** {risk_info['aggressive_allocation']:.1f}%

🌍 **Market Conditions:**
• **Volatility:** {risk_info['volatility']:.2f}%
• **Market Regime:** {risk_info['market_regime']}
• **Fear & Greed:** {risk_info['fear_greed_index']}/100
• **Correlation Risk:** {risk_info['correlation_risk']}

⚠️ **Risk Warnings:**
        """
        
        for warning in risk_info['warnings']:
            risk_text += f"• {warning}\n"
        
        await update.message.reply_text(risk_text, parse_mode='Markdown')
    
    async def trades_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Trades command handler"""
        if not self.check_admin(update.effective_user.id):
            await update.message.reply_text("❌ Access denied.")
            return
        
        recent_trades = self.get_recent_trades()
        
        if not recent_trades:
            await update.message.reply_text("📊 No recent trades")
            return
        
        trades_text = "📋 **Recent Trades**\n\n"
        
        for trade in recent_trades:
            emoji = "🟢" if trade['pnl'] > 0 else "🔴"
            trades_text += f"""
{emoji} **{trade['symbol']}** {trade['side'].upper()}
• Size: {trade['size']:.4f}
• Price: ${trade['price']:.4f}
• PnL: {trade['pnl']:+.2f}% (${trade['pnl_usd']:+,.2f})
• Time: {trade['timestamp']}

            """
        
        await update.message.reply_text(trades_text, parse_mode='Markdown')
    
    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle inline button callbacks"""
        query = update.callback_query
        await query.answer()
        
        if not self.check_admin(query.from_user.id):
            await query.message.reply_text("❌ Access denied.")
            return
        
        # Route to appropriate command
        if query.data == 'status':
            await self.status_command(update, context)
        elif query.data == 'balance':
            await self.balance_command(update, context)
        elif query.data == 'positions':
            await self.positions_command(update, context)
        elif query.data == 'performance':
            await self.performance_command(update, context)
        elif query.data == 'predictions':
            await self.predictions_command(update, context)
        elif query.data == 'risk':
            await self.risk_command(update, context)
        elif query.data == 'logs':
            await self.logs_command(update, context)
    
    async def logs_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Logs command handler"""
        if not self.check_admin(update.effective_user.id):
            await update.message.reply_text("❌ Access denied.")
            return
        
        # Get recent logs
        logs = self.get_recent_logs()
        
        log_text = "📋 **Recent Logs**\n\n"
        log_text += "```\n"
        
        for log in logs[-20:]:  # Last 20 logs
            log_text += f"{log['timestamp']} - {log['level']} - {log['message']}\n"
        
        log_text += "```"
        
        await update.message.reply_text(log_text, parse_mode='Markdown')
    
    async def stop_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Stop command handler"""
        if not self.check_admin(update.effective_user.id):
            await update.message.reply_text("❌ Access denied.")
            return
        
        # Stop trading (but keep monitoring)
        keyboard = [
            [InlineKeyboardButton("✅ Confirm Stop", callback_data='confirm_stop'),
             InlineKeyboardButton("❌ Cancel", callback_data='cancel')]
        ]
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "⚠️ **Are you sure you want to stop trading?**\n\n"
            "This will:\n"
            "• Stop opening new positions\n"
            "• Keep existing positions\n"
            "• Continue monitoring\n",
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    def get_system_status(self) -> Dict:
        """Get system status information"""
        # This would be implemented to get real status from the main trader
        return {
            'system_status': 'Online',
            'trading_status': 'Active',
            'uptime': '2d 14h 32m',
            'exchanges_connected': '3/3',
            'data_sources': '5/5',
            'models_loaded': '7/7',
            'active_symbols': '5',
            'last_update': '2 minutes ago',
            'market_regime': 'Bullish'
        }
    
    def get_balance_info(self) -> Dict:
        """Get balance information"""
        # This would be implemented to get real balance from the position tracker
        return {
            'total_value': 50000.00,
            'available': 15000.00,
            'in_positions': 35000.00,
            'daily_pnl': 2.5,
            'daily_pnl_usd': 1250.00,
            'weekly_pnl': 12.3,
            'monthly_pnl': 28.7,
            'total_pnl': 156.8,
            'top_holdings': [
                {'symbol': 'BTC', 'value': 20000.00, 'percentage': 40.0},
                {'symbol': 'ETH', 'value': 10000.00, 'percentage': 20.0},
                {'symbol': 'SOL', 'value': 5000.00, 'percentage': 10.0}
            ]
        }
    
    def get_current_positions(self) -> List[Dict]:
        """Get current positions"""
        # This would be implemented to get real positions from the position tracker
        return [
            {
                'symbol': 'BTCUSDT',
                'size': 0.5,
                'entry_price': 45000.00,
                'current_price': 47000.00,
                'pnl': 4.44,
                'pnl_usd': 1000.00,
                'duration': '2h 15m'
            },
            {
                'symbol': 'ETHUSDT',
                'size': 5.0,
                'entry_price': 3000.00,
                'current_price': 3150.00,
                'pnl': 5.0,
                'pnl_usd': 750.00,
                'duration': '1h 30m'
            }
        ]
    
    def get_performance_chart(self) -> Optional[bytes]:
        """Generate performance chart"""
        try:
            # Create sample chart
            plt.figure(figsize=(10, 6))
            dates = pd.date_range('2024-01-01', periods=100, freq='D')
            performance = np.cumsum(np.random.randn(100) * 0.01) * 100
            
            plt.plot(dates, performance, linewidth=2, color='#00C853')
            plt.fill_between(dates, performance, alpha=0.3, color='#00C853')
            plt.title('Portfolio Performance', fontsize=16, fontweight='bold')
            plt.xlabel('Date')
            plt.ylabel('Cumulative Return (%)')
            plt.grid(True, alpha=0.3)
            plt.tight_layout()
            
            # Save to bytes
            buffer = io.BytesIO()
            plt.savefig(buffer, format='png', dpi=300, bbox_inches='tight')
            buffer.seek(0)
            plt.close()
            
            return buffer.getvalue()
            
        except Exception as e:
            logger.error(f"Error generating performance chart: {e}")
            return None
    
    def get_performance_metrics(self) -> Dict:
        """Get performance metrics"""
        return {
            'daily_return': 2.5,
            'weekly_return': 12.3,
            'monthly_return': 28.7,
            'total_return': 156.8,
            'sharpe_ratio': 2.45,
            'max_drawdown': -8.2,
            'win_rate': 68.5,
            'profit_factor': 1.85,
            'total_trades': 247,
            'winning_trades': 169,
            'avg_trade': 1.2,
            'best_trade': 15.6,
            'worst_trade': -4.3
        }
    
    def get_ai_predictions(self) -> List[Dict]:
        """Get AI predictions"""
        return [
            {
                'symbol': 'BTCUSDT',
                'direction': 'bullish',
                'confidence': 0.85,
                'target_price': 48500.00,
                'time_horizon': '24h',
                'model': 'Deep Ensemble'
            },
            {
                'symbol': 'ETHUSDT',
                'direction': 'bullish',
                'confidence': 0.72,
                'target_price': 3300.00,
                'time_horizon': '12h',
                'model': 'XGBoost'
            }
        ]
    
    def get_risk_assessment(self) -> Dict:
        """Get risk assessment"""
        return {
            'risk_level': 'Moderate',
            'portfolio_risk': 15.2,
            'var_95': 2500.00,
            'expected_return': 1.8,
            'conservative_allocation': 30.0,
            'moderate_allocation': 50.0,
            'aggressive_allocation': 20.0,
            'volatility': 22.5,
            'market_regime': 'Bullish',
            'fear_greed_index': 75,
            'correlation_risk': 'Low',
            'warnings': [
                'High correlation between BTC and ETH positions',
                'Approaching max position size for SOL'
            ]
        }
    
    def get_recent_trades(self) -> List[Dict]:
        """Get recent trades"""
        return [
            {
                'symbol': 'BTCUSDT',
                'side': 'buy',
                'size': 0.25,
                'price': 46000.00,
                'pnl': 2.17,
                'pnl_usd': 250.00,
                'timestamp': '2024-01-15 14:30:00'
            },
            {
                'symbol': 'ETHUSDT',
                'side': 'sell',
                'size': 2.0,
                'price': 3100.00,
                'pnl': -1.5,
                'pnl_usd': -93.00,
                'timestamp': '2024-01-15 13:45:00'
            }
        ]
    
    def get_recent_logs(self) -> List[Dict]:
        """Get recent log entries"""
        return [
            {
                'timestamp': '2024-01-15 14:35:00',
                'level': 'INFO',
                'message': 'Trade executed: BUY 0.25 BTCUSDT at 46000'
            },
            {
                'timestamp': '2024-01-15 14:34:00',
                'level': 'INFO',
                'message': 'Signal generated: BTCUSDT bullish (confidence: 0.85)'
            },
            {
                'timestamp': '2024-01-15 14:33:00',
                'level': 'INFO',
                'message': 'Data pipeline completed successfully'
            }
        ]
    
    async def send_alert(self, message: str, alert_type: str = 'info'):
        """Send alert to admin users"""
        emoji_map = {
            'info': 'ℹ️',
            'warning': '⚠️',
            'error': '🚨',
            'success': '✅'
        }
        
        emoji = emoji_map.get(alert_type, 'ℹ️')
        formatted_message = f"{emoji} **Alert**\n\n{message}"
        
        for admin_id in self.admin_users:
            try:
                await self.app.bot.send_message(
                    chat_id=admin_id,
                    text=formatted_message,
                    parse_mode='Markdown'
                )
            except Exception as e:
                logger.error(f"Failed to send alert to {admin_id}: {e}")
    
    async def send_daily_report(self, performance_data: Dict):
        """Send daily performance report"""
        report = f"""
📊 **Daily Performance Report**
Date: {datetime.now().strftime('%Y-%m-%d')}

💰 **Portfolio:**
• Total Value: ${performance_data.get('total_value', 0):,.2f}
• Daily PnL: {performance_data.get('daily_pnl', 0):+.2f}%
• Weekly PnL: {performance_data.get('weekly_pnl', 0):+.2f}%

📈 **Trading:**
• Trades Today: {performance_data.get('trades_today', 0)}
• Win Rate: {performance_data.get('win_rate', 0):.1f}%
• Best Trade: {performance_data.get('best_trade', 0):+.2f}%

🎯 **Performance:**
• Sharpe Ratio: {performance_data.get('sharpe_ratio', 0):.2f}
• Max Drawdown: {performance_data.get('max_drawdown', 0):.2f}%
• Active Positions: {performance_data.get('active_positions', 0)}
        """
        
        for admin_id in self.admin_users:
            try:
                await self.app.bot.send_message(
                    chat_id=admin_id,
                    text=report,
                    parse_mode='Markdown'
                )
            except Exception as e:
                logger.error(f"Failed to send daily report to {admin_id}: {e}")
    
    async def shutdown(self):
        """Shutdown the bot"""
        if self.app:
            await self.app.stop()
            logger.info("Telegram bot stopped")

if __name__ == "__main__":
    # Example usage
    config = {
        'telegram_bot_token': 'your_bot_token_here',
        'telegram': {
            'admin_users': [123456789]  # Replace with actual user IDs
        }
    }
    
    bot = TelegramBot(config)
    asyncio.run(bot.start())