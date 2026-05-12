import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, confusion_matrix, classification_report
import joblib

def rule_based_prediction(row):
    """
    Baseline Model: Rule-Based System
    Ontime = 1 (<= 4 Tahun) JIKA:
    - IPK >= 3.00
    - MK Gagal <= 2
    - Jml bimbingan > 10
    - Status skripsi: 0=Belum, 1=Judul ACC, 2=Sempro, 3=Semhas, 4=Skripsi Selesai
    """
    if row['IPK'] >= 3.00 and row['MK_Gagal'] <= 2 and row['Jml_Bimbingan'] > 10:
        return 1
    return 0

def run_pipeline():
    print("--- Memulai Pipeline Prediksi Kelulusan Mahasiswa ---")
    
    # 1. Data Understanding & Preparation
    print("\n1. Loading Data...")
    try:
        df = pd.read_csv('data_mahasiswa.csv')
        print(f"Data berhasil dimuat. Total baris: {len(df)}")
    except FileNotFoundError:
        print("Error: File 'data_mahasiswa.csv' tidak ditemukan. Jalankan generate_dummy_data.py terlebih dahulu.")
        return

    # Mencegah Data Leakage: Menghapus kolom 'Bulan_Lulus' karena itu terjadi di masa depan
    if 'Bulan_Lulus' in df.columns:
        df = df.drop(columns=['Bulan_Lulus'])
        print("Kolom 'Bulan_Lulus' dihapus untuk mencegah Data Leakage.")

    # 2. Baseline Model (Rule-Based System)
    print("\n2. Evaluasi Baseline Model (Rule-Based)...")
    df['Prediksi_RuleBased'] = df.apply(rule_based_prediction, axis=1)
    acc_rb = accuracy_score(df['Ontime'], df['Prediksi_RuleBased'])
    print(f"Akurasi Rule-Based System: {acc_rb:.2%}")

    # 3. Data Preparation untuk Machine Learning
    print("\n3. Data Preparation untuk Machine Learning...")
    
    # Encode Status_Skripsi dari teks ke angka
    status_mapping = {'Belum': 0, 'Judul ACC': 1, 'Sempro': 2, 'Semhas': 3, 'Skripsi Selesai': 4}
    if not pd.api.types.is_numeric_dtype(df['Status_Skripsi']):
        df['Status_Skripsi'] = df['Status_Skripsi'].map(status_mapping)
        print(f"Status_Skripsi di-encode: {status_mapping}")
    
    # Menghapus kolom non-fitur (identitas & kategori untuk filtering)
    cols_to_drop = ['NIM', 'Ontime']
    # Drop kolom tambahan jika ada (Nama, Fakultas, Prodi bukan fitur prediksi)
    for col in ['Nama', 'Fakultas', 'Prodi', 'Prediksi_RuleBased', 'Warning_Kaprodi']:
        if col in df.columns:
            cols_to_drop.append(col)
    # Menentukan Fitur (X) dan Target/Label (y)
    # Fitur: Tahun_Masuk, IPK, MK_Gagal, SKS_Lulus, Status_Skripsi, Jml_Bimbingan
    X = df.drop(columns=cols_to_drop)
    y = df['Ontime']
    
    print(f"Fitur yang digunakan: {list(X.columns)}")
    
    # Split Data: Training (80%) dan Testing (20%)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    print(f"Ukuran Data Training: {len(X_train)} baris")
    print(f"Ukuran Data Testing: {len(X_test)} baris")

    # 4. Modeling
    print("\n4. Training Machine Learning Model (Random Forest)...")
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # 5. Evaluation
    print("\n5. Evaluasi Model Machine Learning...")
    y_pred = model.predict(X_test)
    
    acc = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec = recall_score(y_test, y_pred)
    cm = confusion_matrix(y_test, y_pred)
    
    print(f"Akurasi   : {acc:.2%}")
    print(f"Precision : {prec:.2%}")
    print(f"Recall    : {rec:.2%}")
    print("\nConfusion Matrix:")
    print(cm)
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))

    # Feature Importance (Faktor paling berpengaruh)
    feature_importances = pd.DataFrame({
        'Fitur': X.columns,
        'Pentingnya (%)': model.feature_importances_ * 100
    }).sort_values(by='Pentingnya (%)', ascending=False)
    
    print("\nFaktor Paling Berpengaruh (Feature Importance):")
    print(feature_importances.to_string(index=False))

    # 6. Deployment Preparation
    print("\n6. Menyimpan model untuk Deployment...")
    joblib.dump(model, 'model_kelulusan.pkl')
    # Kita juga perlu menyimpan nama kolom / fitur agar aplikasinya tahu
    joblib.dump(list(X.columns), 'model_features.pkl')
    print("Model berhasil disimpan sebagai 'model_kelulusan.pkl'")
    print("Selesai!")

if __name__ == "__main__":
    run_pipeline()
