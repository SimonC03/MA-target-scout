import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import xgboost as xgb
import joblib
import os

def train_model():
    print("1. Laddar fiktiv data...")
    df = pd.read_csv('data/raw/synthetic_companies.csv')
    
    df_encoded = pd.get_dummies(df, columns=['Industry'], drop_first=True)
    
    X = df_encoded.drop(columns=['Company_Name', 'Description', 'Is_Target'])
    y = df_encoded['Is_Target']
    
    os.makedirs('data/processed', exist_ok=True)
    joblib.dump(list(X.columns), 'data/processed/model_features.joblib')
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    print("2. Tränar XGBoost-modellen (Detta går blixtsnabbt)...")
    model = xgb.XGBClassifier(use_label_encoder=False, eval_metric='logloss', random_state=42)
    model.fit(X_train, y_train)
    
    print("\n3. Utvärderar modellen på testdatan:")
    predictions = model.predict(X_test)

    print(classification_report(y_test, predictions))
    
    model_path = 'data/processed/xgboost_ma_model.joblib'
    joblib.dump(model, model_path)
    print(f"\n Modell färdig och sparad till: {model_path}")

if __name__ == "__main__":
    train_model()