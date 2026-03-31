import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.linear_model import LogisticRegression, LinearRegression
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.svm import SVC, SVR
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, 
                             silhouette_score, mean_squared_error, r2_score)
import io
import base64
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

class MLEngine:
    def __init__(self, df):
        self.df = df.copy()
        self.processed_df = None
        self.target = None
        self.features = None
        self.label_encoders = {}
        self.scaler = StandardScaler()

    def preprocess(self, target_column=None):
        """
        Handles missing values, encodes categorical columns, and scales features.
        """
        df = self.df.copy()
        
        # 1. Handle Missing Values
        from pandas.api.types import is_numeric_dtype
        for col in df.columns:
            if is_numeric_dtype(df[col]):
                mean_val = df[col].mean()
                df[col] = df[col].fillna(mean_val if not pd.isna(mean_val) else 0)
            else:
                mode_val = df[col].mode()
                df[col] = df[col].fillna(mode_val.iloc[0] if not mode_val.empty else "Unknown")

        # 2. Encode Categorical Data
        # Select both object and explicit string/category dtypes, ignoring numbers/datetimes.
        for col in df.select_dtypes(include=['object', 'string', 'category']).columns:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
            self.label_encoders[col] = le

        self.processed_df = df
        
        if target_column and target_column in df.columns:
            self.target = target_column
            self.features = [c for c in df.columns if c != target_column]
        
        return df

    def run_supervised(self, algorithm, target_column):
        self.preprocess(target_column)
        X = self.processed_df[self.features]
        y = self.processed_df[self.target]
        
        from pandas.api.types import is_numeric_dtype
        # Auto-detect if this is a Regression or Classification task
        is_regression = is_numeric_dtype(self.df[target_column]) and self.df[target_column].nunique() > 20
        
        X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        if is_regression:
            if algorithm == 'Logistic Regression':
                model = LinearRegression() # Fallback for regression
                algorithm = 'Linear Regression'
            elif algorithm == 'Random Forest':
                model = RandomForestRegressor(n_estimators=100, n_jobs=-1)
                algorithm = 'Random Forest Regressor'
            elif algorithm == 'SVM':
                model = SVR()
                algorithm = 'Support Vector Regressor'
            else:
                return {"error": "Algorithm not supported"}
        else:
            if algorithm == 'Logistic Regression':
                model = LogisticRegression(max_iter=1000)
            elif algorithm == 'Random Forest':
                model = RandomForestClassifier(n_estimators=100, n_jobs=-1)
            elif algorithm == 'SVM':
                model = SVC(probability=True)
            else:
                return {"error": "Algorithm not supported"}

        model.fit(X_train_scaled, y_train)
        y_pred = model.predict(X_test_scaled)

        if is_regression:
            metrics = {
                "type": "regression",
                "mse": round(float(mean_squared_error(y_test, y_pred)), 4),
                "r2": round(float(r2_score(y_test, y_pred)), 4),
                "rmse": round(float(np.sqrt(mean_squared_error(y_test, y_pred))), 4)
            }
            
            # Regression Plot (Actual vs Predicted)
            plt.figure(figsize=(8,6))
            plt.scatter(y_test, y_pred, alpha=0.5)
            plt.plot([y_test.min(), y_test.max()], [y_test.min(), y_test.max()], 'r--', lw=2)
            plt.title(f'Actual vs Predicted - {algorithm}')
            plt.xlabel('Actual Values')
            plt.ylabel('Predicted Values')
        else:
            metrics = {
                "type": "classification",
                "accuracy": round(accuracy_score(y_test, y_pred), 4),
                "precision": round(precision_score(y_test, y_pred, average='weighted', zero_division=0), 4),
                "recall": round(recall_score(y_test, y_pred, average='weighted', zero_division=0), 4),
                "f1": round(f1_score(y_test, y_pred, average='weighted', zero_division=0), 4),
            }

            # Confusion Matrix Plot
            plt.figure(figsize=(8,6))
            cm = confusion_matrix(y_test, y_pred)
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
            plt.title(f'Confusion Matrix - {algorithm}')
            plt.ylabel('Actual')
            plt.xlabel('Predicted')
        
        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        buf.seek(0)
        plot_data = base64.b64encode(buf.read()).decode('utf-8')
        plt.close()

        return {"metrics": metrics, "plot": plot_data, "actual_algo": algorithm}

    def run_unsupervised(self, algorithm, n_clusters=3):
        self.preprocess()
        X = self.processed_df
        X_scaled = self.scaler.fit_transform(X)

        results = {}
        if algorithm == 'K-Means':
            model = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            clusters = model.fit_predict(X_scaled)
            results['silhouette'] = round(silhouette_score(X_scaled, clusters), 4)
            results['clusters'] = clusters.tolist()
            
            # Reduce dimensions for visualization
            pca = PCA(n_components=2)
            X_pca = pca.fit_transform(X_scaled)
            
            plt.figure(figsize=(8,6))
            plt.scatter(X_pca[:, 0], X_pca[:, 1], c=clusters, cmap='viridis', marker='o', alpha=0.6)
            plt.title(f'K-Means Clustering (n={n_clusters})')
            plt.xlabel('PCA 1')
            plt.ylabel('PCA 2')
            
            buf = io.BytesIO()
            plt.savefig(buf, format='png')
            buf.seek(0)
            results['plot'] = base64.b64encode(buf.read()).decode('utf-8')
            plt.close()

        return results

    def get_summary(self):
        return {
            "columns": list(self.df.columns),
            "shape": self.df.shape,
            "head": self.df.head(10).to_dict(orient='records'),
            "description": self.df.describe().to_dict()
        }
