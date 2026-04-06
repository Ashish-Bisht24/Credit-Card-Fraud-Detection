import streamlit as st
import pandas as pd
import joblib
from sklearn.ensemble import IsolationForest

# Load model
model = joblib.load('xgb_fraud_model.pkl')

st.title("🚨 Fraud Detection App")
st.write("Upload raw transaction data (CSV) and predict fraud.")

uploaded_file = st.file_uploader("Upload CSV file", type="csv")

if uploaded_file is not None:
    data = pd.read_csv(uploaded_file)
    
    st.subheader("Uploaded Data Preview")
    st.write(data.head())

    # ---------- Feature Engineering ----------
    data['Hour'] = (data['Time'] / 3600) % 24
    data['Avg_Amount_Last_50'] = data['Amount'].rolling(window=50, min_periods=1).mean()
    data['Deviation_Amount'] = data['Amount'] - data['Avg_Amount_Last_50']

    # Isolation Forest score
    iso_forest = IsolationForest(n_estimators=100, contamination=0.001, random_state=42)
    iso_forest.fit(data[data.columns.difference(['Class'])])  # Fit on all features excluding 'Class' if present
    data['Anomaly_Score'] = iso_forest.decision_function(data[data.columns.difference(['Class'])])

    # Drop 'Class' column if exists
    if 'Class' in data.columns:
        data = data.drop(columns=['Class'])

    # ---------- Prediction ----------
    predictions = model.predict(data)
    probabilities = model.predict_proba(data)[:, 1]

    data['Fraud_Prediction'] = predictions
    data['Fraud_Probability'] = probabilities

    st.subheader("Prediction Results")
    st.write(data[['Fraud_Prediction', 'Fraud_Probability']].head())

    csv = data.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="Download Results as CSV",
        data=csv,
        file_name='fraud_predictions.csv',
        mime='text/csv'
    )
else:
    st.info("👈 Please upload a CSV file to start.")

