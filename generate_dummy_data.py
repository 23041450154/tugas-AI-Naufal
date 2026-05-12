import pandas as pd
import numpy as np
import random
import os

# Set seed for reproducibility
np.random.seed(42)

# Mapping Fakultas dan Prodi (UIN)
FAKULTAS_PRODI = {
    'FST': ['Sistem Informasi', 'Biologi', 'Kimia'],
    'FITK': ['PAI', 'PGMI'],
    'FEBI': ['Perbankan Syariah', 'Akuntansi Syariah']
}

# Daftar nama dummy (Indonesia)
NAMA_DEPAN = [
    'Ahmad', 'Muhammad', 'Siti', 'Nur', 'Andi', 'Dewi', 'Rizki', 'Putri',
    'Fajar', 'Dian', 'Budi', 'Rina', 'Agus', 'Lestari', 'Hendra', 'Wulan',
    'Irfan', 'Mega', 'Yoga', 'Indah', 'Rendi', 'Ayu', 'Bayu', 'Fitri',
    'Galih', 'Nisa', 'Eko', 'Ratna', 'Wahyu', 'Sari', 'Dimas', 'Laila',
    'Arif', 'Zahra', 'Faisal', 'Amira', 'Hadi', 'Salma', 'Ilham', 'Aulia'
]

NAMA_BELAKANG = [
    'Pratama', 'Saputra', 'Hidayat', 'Ramadhani', 'Syahputra', 'Wijaya',
    'Nugroho', 'Firmansyah', 'Hakim', 'Kurniawan', 'Utami', 'Anggraini',
    'Permata', 'Cahyani', 'Puspita', 'Maharani', 'Safitri', 'Handayani',
    'Wibowo', 'Suryadi', 'Maulana', 'Fadillah', 'Ramadhan', 'Setiawan',
    'Santoso', 'Laksono', 'Prasetyo', 'Susanto', 'Gunawan', 'Kusuma'
]

def generate_dummy_data(num_records=1000, output_file='data_mahasiswa.csv'):
    print(f"Generating {num_records} dummy records...")
    
    # Flatten prodi list for random selection
    all_prodi = []
    for fak, prodi_list in FAKULTAS_PRODI.items():
        for prodi in prodi_list:
            all_prodi.append((fak, prodi))
    
    data = []
    for i in range(num_records):
        # Assign Fakultas & Prodi secara random
        fakultas, prodi = random.choice(all_prodi)
        
        # Generate nama dummy
        nama = f"{random.choice(NAMA_DEPAN)} {random.choice(NAMA_BELAKANG)}"
        
        # Fitur dasar
        tahun_masuk = np.random.choice([2018, 2019, 2020, 2021])
        
        # Skenario Ontime atau Terlambat (Ontime = 1, Terlambat = 0)
        # Kita buat korelasi agar model Machine Learning bisa belajar polanya
        
        # Probabilitas dasar ontime adalah 60%
        is_ontime = np.random.choice([1, 0], p=[0.6, 0.4])
        
        if is_ontime == 1:
            # Mahasiswa Ontime (Lulus <= 4 Tahun)
            ipk = round(np.random.uniform(3.0, 4.0), 2)
            mk_gagal = np.random.randint(0, 3) # MK Gagal <= 2
            sks_lulus = np.random.randint(144, 150)
            status_skripsi = random.choice(['Semhas', 'Skripsi Selesai'])
            jml_bimbingan = np.random.randint(10, 20) # Jml bimbingan > 10
            bulan_lulus = np.random.randint(40, 48) # Bulan ke-40 sampai ke-48 (<= 4 tahun)
        else:
            # Mahasiswa Terlambat (Lulus > 4 Tahun)
            ipk = round(np.random.uniform(2.0, 3.5), 2)
            mk_gagal = np.random.randint(1, 8) # Cenderung lebih banyak MK Gagal
            sks_lulus = np.random.randint(120, 145) # SKS mungkin belum penuh atau pas
            status_skripsi = random.choice(['Belum', 'Judul ACC', 'Sempro'])
            jml_bimbingan = np.random.randint(2, 12) # Bimbingan lebih sedikit
            bulan_lulus = np.random.randint(49, 72) # Bulan ke-49 ke atas (> 4 tahun)

        # Tambahkan noise agar data lebih realistis
        if random.random() < 0.1: # 10% anomali
            is_ontime = 1 - is_ontime # Flip label
            
        record = {
            'NIM': f"{tahun_masuk}100{i:03d}",
            'Nama': nama,
            'Fakultas': fakultas,
            'Prodi': prodi,
            'Tahun_Masuk': tahun_masuk,
            'IPK': ipk,
            'MK_Gagal': mk_gagal,
            'SKS_Lulus': sks_lulus,
            'Status_Skripsi': status_skripsi, # Belum, Judul ACC, Sempro, Semhas, Skripsi Selesai
            'Jml_Bimbingan': jml_bimbingan,
            'Bulan_Lulus': bulan_lulus, # Fitur ini HARUS di-drop saat training (Data Leakage)
            'Ontime': is_ontime,
            'Warning_Kaprodi': 0 # 0 = Tidak ada, 1 = Ada Peringatan
        }
        data.append(record)
        
    df = pd.DataFrame(data)
    
    # Save to CSV
    df.to_csv(output_file, index=False)
    print(f"Dataset berhasil disimpan ke '{output_file}' dengan {len(df)} baris.")
    print(f"Fakultas: {df['Fakultas'].unique()}")
    print(f"Prodi: {df['Prodi'].unique()}")

if __name__ == "__main__":
    generate_dummy_data()
