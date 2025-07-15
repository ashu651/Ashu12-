import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import xgboost as xgb
import lightgbm as lgb
import joblib
import logging
from typing import Dict, List, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)

class MLPredictors:
    def __init__(self, config: Dict):
        self.config = config
        self.models = {}
        self.scalers = {}
        self.feature_importance = {}
        self.performance_metrics = {}
        
    def prepare_data(self, df: pd.DataFrame, target_col: str, test_size: float = 0.2) -> Tuple:
        """Prepare data for machine learning"""
        # Remove rows with missing target
        df = df.dropna(subset=[target_col])
        
        # Get feature columns (exclude target and time columns)
        feature_cols = [col for col in df.columns if col not in [
            target_col, 'timestamp', 'date', 'symbol', 'exchange', 'timeframe'
        ] and not col.startswith('future_') and not col.startswith('return_')]
        
        # Handle categorical variables
        categorical_cols = df[feature_cols].select_dtypes(include=['object']).columns
        for col in categorical_cols:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
        
        X = df[feature_cols]
        y = df[target_col]
        
        # Handle infinite values
        X = X.replace([np.inf, -np.inf], np.nan)
        X = X.fillna(X.mean())
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, shuffle=False
        )
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        return X_train_scaled, X_test_scaled, y_train, y_test, feature_cols, scaler
    
    def train_xgboost(self, X_train: np.ndarray, y_train: np.ndarray, 
                     X_test: np.ndarray, y_test: np.ndarray) -> xgb.XGBRegressor:
        """Train XGBoost model"""
        logger.info("Training XGBoost model...")
        
        # Default parameters
        params = {
            'n_estimators': 1000,
            'max_depth': 6,
            'learning_rate': 0.1,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'random_state': 42,
            'early_stopping_rounds': 50
        }
        
        # Create and train model
        model = xgb.XGBRegressor(**params)
        model.fit(
            X_train, y_train,
            eval_set=[(X_test, y_test)],
            verbose=False
        )
        
        # Evaluate
        y_pred = model.predict(X_test)
        metrics = self._calculate_metrics(y_test, y_pred)
        
        self.models['xgboost'] = model
        self.performance_metrics['xgboost'] = metrics
        self.feature_importance['xgboost'] = model.feature_importances_
        
        logger.info(f"XGBoost R² Score: {metrics['r2_score']:.4f}")
        return model
    
    def train_lightgbm(self, X_train: np.ndarray, y_train: np.ndarray, 
                      X_test: np.ndarray, y_test: np.ndarray) -> lgb.LGBMRegressor:
        """Train LightGBM model"""
        logger.info("Training LightGBM model...")
        
        # Default parameters
        params = {
            'n_estimators': 1000,
            'max_depth': 6,
            'learning_rate': 0.1,
            'subsample': 0.8,
            'colsample_bytree': 0.8,
            'random_state': 42,
            'early_stopping_rounds': 50,
            'verbose': -1
        }
        
        # Create and train model
        model = lgb.LGBMRegressor(**params)
        model.fit(
            X_train, y_train,
            eval_set=[(X_test, y_test)],
            callbacks=[lgb.early_stopping(50), lgb.log_evaluation(0)]
        )
        
        # Evaluate
        y_pred = model.predict(X_test)
        metrics = self._calculate_metrics(y_test, y_pred)
        
        self.models['lightgbm'] = model
        self.performance_metrics['lightgbm'] = metrics
        self.feature_importance['lightgbm'] = model.feature_importances_
        
        logger.info(f"LightGBM R² Score: {metrics['r2_score']:.4f}")
        return model
    
    def train_random_forest(self, X_train: np.ndarray, y_train: np.ndarray, 
                           X_test: np.ndarray, y_test: np.ndarray) -> RandomForestRegressor:
        """Train Random Forest model"""
        logger.info("Training Random Forest model...")
        
        # Default parameters
        params = {
            'n_estimators': 500,
            'max_depth': 10,
            'min_samples_split': 5,
            'min_samples_leaf': 2,
            'random_state': 42,
            'n_jobs': -1
        }
        
        # Create and train model
        model = RandomForestRegressor(**params)
        model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = model.predict(X_test)
        metrics = self._calculate_metrics(y_test, y_pred)
        
        self.models['random_forest'] = model
        self.performance_metrics['random_forest'] = metrics
        self.feature_importance['random_forest'] = model.feature_importances_
        
        logger.info(f"Random Forest R² Score: {metrics['r2_score']:.4f}")
        return model
    
    def train_gradient_boosting(self, X_train: np.ndarray, y_train: np.ndarray, 
                               X_test: np.ndarray, y_test: np.ndarray) -> GradientBoostingRegressor:
        """Train Gradient Boosting model"""
        logger.info("Training Gradient Boosting model...")
        
        # Default parameters
        params = {
            'n_estimators': 500,
            'max_depth': 6,
            'learning_rate': 0.1,
            'subsample': 0.8,
            'random_state': 42
        }
        
        # Create and train model
        model = GradientBoostingRegressor(**params)
        model.fit(X_train, y_train)
        
        # Evaluate
        y_pred = model.predict(X_test)
        metrics = self._calculate_metrics(y_test, y_pred)
        
        self.models['gradient_boosting'] = model
        self.performance_metrics['gradient_boosting'] = metrics
        self.feature_importance['gradient_boosting'] = model.feature_importances_
        
        logger.info(f"Gradient Boosting R² Score: {metrics['r2_score']:.4f}")
        return model
    
    def create_ensemble(self, X_test: np.ndarray, y_test: np.ndarray) -> Dict:
        """Create ensemble model from trained models"""
        logger.info("Creating ensemble model...")
        
        if not self.models:
            logger.error("No models trained yet")
            return {}
        
        # Get predictions from all models
        predictions = {}
        for name, model in self.models.items():
            predictions[name] = model.predict(X_test)
        
        # Calculate ensemble weights based on performance
        weights = {}
        total_score = 0
        
        for name in self.models.keys():
            score = self.performance_metrics[name]['r2_score']
            # Use squared R² as weight to favor better models
            weight = max(0, score) ** 2
            weights[name] = weight
            total_score += weight
        
        # Normalize weights
        if total_score > 0:
            for name in weights:
                weights[name] /= total_score
        else:
            # Equal weights if all models perform poorly
            for name in weights:
                weights[name] = 1.0 / len(weights)
        
        # Create ensemble prediction
        ensemble_pred = np.zeros(len(X_test))
        for name, pred in predictions.items():
            ensemble_pred += weights[name] * pred
        
        # Evaluate ensemble
        ensemble_metrics = self._calculate_metrics(y_test, ensemble_pred)
        
        self.performance_metrics['ensemble'] = ensemble_metrics
        
        logger.info(f"Ensemble R² Score: {ensemble_metrics['r2_score']:.4f}")
        logger.info(f"Ensemble Weights: {weights}")
        
        return {
            'predictions': ensemble_pred,
            'weights': weights,
            'metrics': ensemble_metrics
        }
    
    def optimize_hyperparameters(self, X_train: np.ndarray, y_train: np.ndarray, 
                                model_type: str = 'xgboost') -> Dict:
        """Optimize hyperparameters using grid search"""
        logger.info(f"Optimizing hyperparameters for {model_type}...")
        
        if model_type == 'xgboost':
            model = xgb.XGBRegressor(random_state=42)
            param_grid = {
                'n_estimators': [500, 1000],
                'max_depth': [4, 6, 8],
                'learning_rate': [0.05, 0.1, 0.2],
                'subsample': [0.7, 0.8, 0.9],
                'colsample_bytree': [0.7, 0.8, 0.9]
            }
        
        elif model_type == 'lightgbm':
            model = lgb.LGBMRegressor(random_state=42, verbose=-1)
            param_grid = {
                'n_estimators': [500, 1000],
                'max_depth': [4, 6, 8],
                'learning_rate': [0.05, 0.1, 0.2],
                'subsample': [0.7, 0.8, 0.9],
                'colsample_bytree': [0.7, 0.8, 0.9]
            }
        
        elif model_type == 'random_forest':
            model = RandomForestRegressor(random_state=42, n_jobs=-1)
            param_grid = {
                'n_estimators': [200, 500, 1000],
                'max_depth': [8, 10, 12],
                'min_samples_split': [2, 5, 10],
                'min_samples_leaf': [1, 2, 4]
            }
        
        else:
            logger.error(f"Unknown model type: {model_type}")
            return {}
        
        # Perform grid search
        grid_search = GridSearchCV(
            model, param_grid, cv=3, scoring='r2', n_jobs=-1, verbose=1
        )
        
        grid_search.fit(X_train, y_train)
        
        return {
            'best_params': grid_search.best_params_,
            'best_score': grid_search.best_score_,
            'best_model': grid_search.best_estimator_
        }
    
    def _calculate_metrics(self, y_true: np.ndarray, y_pred: np.ndarray) -> Dict:
        """Calculate evaluation metrics"""
        return {
            'mse': mean_squared_error(y_true, y_pred),
            'mae': mean_absolute_error(y_true, y_pred),
            'rmse': np.sqrt(mean_squared_error(y_true, y_pred)),
            'r2_score': r2_score(y_true, y_pred),
            'mape': np.mean(np.abs((y_true - y_pred) / y_true)) * 100 if np.all(y_true != 0) else np.inf
        }
    
    def get_feature_importance(self, feature_names: List[str], top_n: int = 20) -> pd.DataFrame:
        """Get feature importance across all models"""
        importance_df = pd.DataFrame({'feature': feature_names})
        
        for name, importance in self.feature_importance.items():
            importance_df[f'{name}_importance'] = importance
        
        # Calculate average importance
        importance_cols = [col for col in importance_df.columns if col.endswith('_importance')]
        importance_df['avg_importance'] = importance_df[importance_cols].mean(axis=1)
        
        # Sort by average importance
        importance_df = importance_df.sort_values('avg_importance', ascending=False)
        
        return importance_df.head(top_n)
    
    def predict(self, X: np.ndarray, model_name: str = 'ensemble') -> np.ndarray:
        """Make predictions using specified model"""
        if model_name == 'ensemble':
            if not self.models:
                raise ValueError("No models trained yet")
            
            # Get predictions from all models
            predictions = {}
            for name, model in self.models.items():
                predictions[name] = model.predict(X)
            
            # Use stored weights or equal weights
            if 'ensemble' in self.performance_metrics:
                weights = self.performance_metrics['ensemble'].get('weights', {})
            else:
                weights = {name: 1.0 / len(self.models) for name in self.models.keys()}
            
            # Create ensemble prediction
            ensemble_pred = np.zeros(len(X))
            for name, pred in predictions.items():
                ensemble_pred += weights.get(name, 0) * pred
            
            return ensemble_pred
        
        else:
            if model_name not in self.models:
                raise ValueError(f"Model {model_name} not found")
            
            return self.models[model_name].predict(X)
    
    def save_models(self, path: str = "models/"):
        """Save trained models"""
        import os
        os.makedirs(path, exist_ok=True)
        
        for name, model in self.models.items():
            joblib.dump(model, f"{path}/{name}_model.pkl")
        
        for name, scaler in self.scalers.items():
            joblib.dump(scaler, f"{path}/{name}_scaler.pkl")
        
        # Save performance metrics
        metrics_df = pd.DataFrame(self.performance_metrics).T
        metrics_df.to_csv(f"{path}/model_performance.csv")
        
        logger.info(f"Models saved to {path}")
    
    def load_models(self, path: str = "models/"):
        """Load trained models"""
        import os
        
        model_files = [f for f in os.listdir(path) if f.endswith('_model.pkl')]
        
        for file in model_files:
            name = file.replace('_model.pkl', '')
            self.models[name] = joblib.load(f"{path}/{file}")
        
        scaler_files = [f for f in os.listdir(path) if f.endswith('_scaler.pkl')]
        
        for file in scaler_files:
            name = file.replace('_scaler.pkl', '')
            self.scalers[name] = joblib.load(f"{path}/{file}")
        
        # Load performance metrics
        metrics_file = f"{path}/model_performance.csv"
        if os.path.exists(metrics_file):
            metrics_df = pd.read_csv(metrics_file, index_col=0)
            self.performance_metrics = metrics_df.to_dict('index')
        
        logger.info(f"Models loaded from {path}")
    
    def train_all_models(self, df: pd.DataFrame, target_col: str) -> Dict:
        """Train all models and create ensemble"""
        logger.info("Training all ML models...")
        
        # Prepare data
        X_train, X_test, y_train, y_test, feature_cols, scaler = self.prepare_data(df, target_col)
        
        # Store scaler
        self.scalers['main'] = scaler
        
        # Train individual models
        self.train_xgboost(X_train, y_train, X_test, y_test)
        self.train_lightgbm(X_train, y_train, X_test, y_test)
        self.train_random_forest(X_train, y_train, X_test, y_test)
        self.train_gradient_boosting(X_train, y_train, X_test, y_test)
        
        # Create ensemble
        ensemble_result = self.create_ensemble(X_test, y_test)
        
        # Get feature importance
        feature_importance = self.get_feature_importance(feature_cols)
        
        # Save models
        self.save_models()
        
        logger.info("All models trained successfully!")
        
        return {
            'models': self.models,
            'performance': self.performance_metrics,
            'feature_importance': feature_importance,
            'ensemble': ensemble_result
        }

if __name__ == "__main__":
    # Example usage
    df = pd.read_csv("data/featured_data.csv")
    
    config = {
        'ml_models': {
            'ensemble_weights': {
                'xgboost': 0.3,
                'lightgbm': 0.3,
                'random_forest': 0.2,
                'gradient_boosting': 0.2
            }
        }
    }
    
    predictor = MLPredictors(config)
    results = predictor.train_all_models(df, 'return_1h')
    
    print("Model Performance:")
    for name, metrics in results['performance'].items():
        print(f"{name}: R² = {metrics['r2_score']:.4f}")