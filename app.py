import streamlit as st
import pandas as pd
import numpy as np
import joblib

# Konfigurasi Halaman
st.set_page_config(page_title="Dashboard Prediksi Kelulusan", page_icon="", layout="wide")

# ===================== DATA & MODEL =====================
@st.cache_resource
def load_model():
    try:
        model = joblib.load('model_kelulusan.pkl')
        features = joblib.load('model_features.pkl')
        return model, features
    except Exception as e:
        st.error(f"Error loading model: {e}")
        return None, None

@st.cache_data
def load_data():
    try:
        df = pd.read_csv('data_mahasiswa.csv')
        if 'Warning_Kaprodi' not in df.columns:
            df['Warning_Kaprodi'] = 0
        return df
    except FileNotFoundError:
        return None

model, feature_names = load_model()
df_all = load_data()

# ===================== AKUN DUMMY =====================
USERS = {
    'rektor': {'password': 'rektor123', 'role': 'rektor', 'nama': 'Prof. Dr. H. Ahmad Thib Raya', 'scope': 'Universitas'},
    'dekan_fst': {'password': 'dekan123', 'role': 'dekan', 'nama': 'Dr. Nashrul Hakiem', 'scope': 'FST'},
    'dekan_fitk': {'password': 'dekan123', 'role': 'dekan', 'nama': 'Dr. Sururin, M.Ag', 'scope': 'FITK'},
    'dekan_febi': {'password': 'dekan123', 'role': 'dekan', 'nama': 'Dr. Yusro Rahma', 'scope': 'FEBI'},
    'kaprodi_si': {'password': 'kaprodi123', 'role': 'kaprodi', 'nama': 'Meinarini Catur Utami, MT', 'scope': 'Sistem Informasi'},
    'kaprodi_biologi': {'password': 'kaprodi123', 'role': 'kaprodi', 'nama': 'Dr. Nani Radiastuti', 'scope': 'Biologi'},
    'kaprodi_kimia': {'password': 'kaprodi123', 'role': 'kaprodi', 'nama': 'Tarwadi, Ph.D', 'scope': 'Kimia'},
    'kaprodi_pai': {'password': 'kaprodi123', 'role': 'kaprodi', 'nama': 'Dr. Abdul Mujib', 'scope': 'PAI'},
    'kaprodi_pgmi': {'password': 'kaprodi123', 'role': 'kaprodi', 'nama': 'Dr. Fauzan, MA', 'scope': 'PGMI'},
    'kaprodi_ps': {'password': 'kaprodi123', 'role': 'kaprodi', 'nama': 'Dr. Nurhasanah', 'scope': 'Perbankan Syariah'},
    'kaprodi_as': {'password': 'kaprodi123', 'role': 'kaprodi', 'nama': 'Yusro Rahma, SE', 'scope': 'Akuntansi Syariah'},
}

# Status Skripsi — teks untuk tampilan, angka untuk model
STATUS_SKRIPSI_OPTIONS = ['Belum', 'Judul ACC', 'Sempro', 'Semhas', 'Skripsi Selesai']
STATUS_SKRIPSI_ENCODE = {'Belum': 0, 'Judul ACC': 1, 'Sempro': 2, 'Semhas': 3, 'Skripsi Selesai': 4}

# ===================== LOGIN =====================
def login_page():
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("## Sistem Prediksi Kelulusan")
        st.markdown("#### Silakan Login")
        
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Masukkan username...")
            password = st.text_input("Password", type="password", placeholder="Masukkan password...")
            submitted = st.form_submit_button("Login", type="primary", use_container_width=True)
        
        if submitted:
            # Cek akun pimpinan
            if username in USERS and USERS[username]['password'] == password:
                u = USERS[username]
                st.session_state.update({'logged_in': True, 'role': u['role'], 'username': username, 'nama': u['nama'], 'scope': u['scope']})
                st.rerun()
            # Cek akun mahasiswa (NIM)
            elif df_all is not None and username in df_all['NIM'].astype(str).values and password == 'mahasiswa123':
                mhs = df_all[df_all['NIM'].astype(str) == username].iloc[0]
                st.session_state.update({'logged_in': True, 'role': 'mahasiswa', 'username': username, 'nama': mhs['Nama'], 'scope': username})
                st.rerun()
            else:
                st.error("Username atau password salah!")
        
        st.markdown("---")
        with st.expander("Akun Demo"):
            st.markdown("""
            | Username | Password | Role |
            |---|---|---|
            | `rektor` | `rektor123` | Rektor |
            | `dekan_fst` | `dekan123` | Dekan FST |
            | `kaprodi_si` | `kaprodi123` | Kaprodi SI |
            | `kaprodi_biologi` | `kaprodi123` | Kaprodi Biologi |
            | *(NIM dari data)* | `mahasiswa123` | Mahasiswa |
            """)

def show_sidebar():
    role_icons = {'rektor': '', 'dekan': '', 'kaprodi': '', 'mahasiswa': ''}
    role_labels = {'rektor': 'Rektor', 'dekan': 'Dekan Fakultas', 'kaprodi': 'Kaprodi', 'mahasiswa': 'Mahasiswa'}
    r = st.session_state.role
    with st.sidebar:
        st.markdown(f"### {role_icons.get(r,'')} {st.session_state.nama}")
        st.markdown(f"**Role:** {role_labels.get(r, r)}")
        st.markdown(f"**Scope:** {st.session_state.scope}")
        st.divider()
        if st.button("Logout", use_container_width=True):
            for k in ['logged_in','role','username','nama','scope']:
                st.session_state.pop(k, None)
            st.rerun()

# ===================== HELPER =====================
def predict_single(tahun_masuk, ipk, mk_gagal, sks_lulus, status_skripsi, jml_bimbingan):
    if model is None:
        return None, None
    # Encode Status_Skripsi dari teks ke angka untuk model
    ss_encoded = STATUS_SKRIPSI_ENCODE.get(status_skripsi, status_skripsi)
    inp = pd.DataFrame([[tahun_masuk, ipk, mk_gagal, sks_lulus, ss_encoded, jml_bimbingan]], columns=feature_names)
    return model.predict(inp)[0], model.predict_proba(inp)[0]

def show_prediction_result(pred, prob):
    if pred == 1:
        st.success(f"**DIPREDIKSI LULUS TEPAT WAKTU (<= 4 Tahun)** — Keyakinan: {prob[1]:.2%}")
    else:
        st.error(f"**BERISIKO LULUS TERLAMBAT (> 4 Tahun)** — Keyakinan: {prob[0]:.2%}")

def show_rekomendasi(row):
    recs = []
    ss = row['Status_Skripsi']
    ss_val = STATUS_SKRIPSI_ENCODE.get(ss, ss) if isinstance(ss, str) else ss
    if row['IPK'] < 3.0: recs.append("Tingkatkan IPK di atas 3.00")
    if row['MK_Gagal'] > 2: recs.append("Segera remidial/ulang mata kuliah yang gagal")
    if row['SKS_Lulus'] < 144: recs.append("Tambah pengambilan SKS per semester")
    if ss_val < 2: recs.append("Segera ajukan judul dan mulai proses skripsi")
    if row['Jml_Bimbingan'] < 10: recs.append("👨‍Perbanyak frekuensi bimbingan dengan dosen")
    if recs:
        st.warning("**Rekomendasi Perbaikan:**")
        for r in recs: st.write(f"  - {r}")
    else:
        st.info("Performa akademik sudah baik. Pertahankan!")

def show_feature_importance():
    if model is not None:
        fi = pd.DataFrame({'Fitur': feature_names, 'Pentingnya (%)': model.feature_importances_ * 100}).sort_values(by='Pentingnya (%)', ascending=False)
        st.bar_chart(fi.set_index('Fitur'))

def show_tentang():
    st.header("Metodologi CRISP-DM")
    st.markdown("""
    **1. Business Understanding:** Mengatasi masalah mahasiswa tidak lulus tepat waktu.
    **2. Data Understanding:** Mengidentifikasi label (Ontime) dan fitur (IPK, SKS, Status Skripsi, dll).
    **3. Data Preparation:** Menghapus fitur Data Leakage, pembagian training/testing.
    **4. Modeling:** Algoritma **Random Forest Classifier**.
    **5. Evaluation:** Akurasi Model > 85%. SKS Lulus dan IPK prediktor terkuat.
    **6. Deployment:** Early Warning Dashboard menggunakan **Streamlit**.
    """)

# ===================== DASHBOARD REKTOR =====================
def dashboard_rektor():
    st.title("Dashboard Rektor — Ringkasan Universitas")
    if df_all is None:
        st.error("Data belum tersedia."); return

    tab1, tab2 = st.tabs(["Dashboard Monitoring", "Tentang Sistem"])
    
    with tab1:
        total = len(df_all)
        ontime = len(df_all[df_all['Ontime'] == 1])
        late = total - ontime

        c1, c2, c3 = st.columns(3)
        c1.metric("Total Mahasiswa", total)
        c2.metric("Lulus Tepat Waktu", f"{ontime} ({ontime/total:.0%})")
        c3.metric("Berisiko Terlambat", f"{late} ({late/total:.0%})")

        st.divider()
        col_a, col_b = st.columns(2)

        with col_a:
            st.subheader("Performa per Fakultas")
            fak_stats = df_all.groupby('Fakultas').agg(
                Total=('Ontime', 'count'), Ontime=('Ontime', 'sum')
            ).reset_index()
            fak_stats['Terlambat'] = fak_stats['Total'] - fak_stats['Ontime']
            fak_stats['% Ontime'] = (fak_stats['Ontime'] / fak_stats['Total'] * 100).round(1)
            st.dataframe(fak_stats, use_container_width=True, hide_index=True)

        with col_b:
            st.subheader("Performa per Prodi")
            prodi_stats = df_all.groupby(['Fakultas', 'Prodi']).agg(
                Total=('Ontime', 'count'), Ontime=('Ontime', 'sum')
            ).reset_index()
            prodi_stats['% Ontime'] = (prodi_stats['Ontime'] / prodi_stats['Total'] * 100).round(1)
            st.dataframe(prodi_stats, use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("Feature Importance (Faktor Paling Berpengaruh)")
        show_feature_importance()

        st.subheader("Distribusi IPK Seluruh Mahasiswa")
        st.bar_chart(df_all['IPK'].value_counts().sort_index())

    with tab2:
        show_tentang()

# ===================== DASHBOARD DEKAN =====================
def dashboard_dekan():
    fak = st.session_state.scope
    st.title(f"Dashboard Dekan — Fakultas {fak}")
    if df_all is None:
        st.error("Data belum tersedia."); return
    
    df_fak = df_all[df_all['Fakultas'] == fak]
    if df_fak.empty:
        st.warning(f"Tidak ada data mahasiswa di fakultas {fak}."); return

    tab1, tab2, tab3 = st.tabs(["Dashboard Fakultas", "Monitoring Prodi", "Tentang Sistem"])

    with tab1:
        total = len(df_fak)
        ontime = len(df_fak[df_fak['Ontime'] == 1])
        c1, c2, c3 = st.columns(3)
        c1.metric("Total Mahasiswa", total)
        c2.metric("Lulus Tepat Waktu", f"{ontime} ({ontime/total:.0%})")
        c3.metric("Berisiko Terlambat", f"{total-ontime} ({(total-ontime)/total:.0%})")

        st.divider()
        st.subheader("Performa per Program Studi")
        prodi_stats = df_fak.groupby('Prodi').agg(
            Total=('Ontime', 'count'), Ontime=('Ontime', 'sum')
        ).reset_index()
        prodi_stats['Terlambat'] = prodi_stats['Total'] - prodi_stats['Ontime']
        prodi_stats['% Ontime'] = (prodi_stats['Ontime'] / prodi_stats['Total'] * 100).round(1)
        st.dataframe(prodi_stats, use_container_width=True, hide_index=True)

        st.subheader("Feature Importance")
        show_feature_importance()

    with tab2:
        st.subheader("Prodi yang Perlu Perhatian Khusus")
        prodi_stats2 = df_fak.groupby('Prodi').agg(
            Total=('Ontime', 'count'), Ontime=('Ontime', 'sum')
        ).reset_index()
        prodi_stats2['Persen_Terlambat'] = ((prodi_stats2['Total'] - prodi_stats2['Ontime']) / prodi_stats2['Total'] * 100).round(1)
        prodi_stats2 = prodi_stats2.sort_values('Persen_Terlambat', ascending=False)

        for _, row in prodi_stats2.iterrows():
            pct = row['Persen_Terlambat']
            if pct > 50:
                st.error(f"**{row['Prodi']}** — {pct}% mahasiswa berisiko terlambat ({int(row['Total'] - row['Ontime'])} dari {int(row['Total'])} mahasiswa)")
                st.write("   **Rekomendasi:** Segera koordinasi dengan Kaprodi untuk evaluasi dan tindakan perbaikan.")
            elif pct > 30:
                st.warning(f"**{row['Prodi']}** — {pct}% mahasiswa berisiko terlambat ({int(row['Total'] - row['Ontime'])} dari {int(row['Total'])} mahasiswa)")
                st.write("   **Rekomendasi:** Pantau perkembangan prodi ini secara berkala.")
            else:
                st.success(f"**{row['Prodi']}** — {pct}% mahasiswa berisiko terlambat. Performa baik.")

    with tab3:
        show_tentang()

# ===================== DASHBOARD KAPRODI =====================
def dashboard_kaprodi():
    prodi = st.session_state.scope
    st.title(f"Dashboard Kaprodi — {prodi}")
    if df_all is None:
        st.error("Data belum tersedia."); return

    df_prodi = df_all[df_all['Prodi'] == prodi]
    if df_prodi.empty:
        st.warning(f"Tidak ada data mahasiswa di prodi {prodi}."); return

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Dashboard Prodi", "Early Warning", "Prediksi Individu", "Prediksi Batch", "Tentang Sistem"
    ])

    with tab1:
        total = len(df_prodi)
        ontime = len(df_prodi[df_prodi['Ontime'] == 1])
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Mahasiswa", total)
        c2.metric("Lulus Tepat Waktu", f"{ontime} ({ontime/total:.0%})")
        c3.metric("Berisiko Terlambat", f"{total-ontime}")
        c4.metric("Rata-rata IPK", f"{df_prodi['IPK'].mean():.2f}")

        st.divider()
        st.subheader("Data Mahasiswa Program Studi")
        st.dataframe(df_prodi[['NIM','Nama','Tahun_Masuk','IPK','MK_Gagal','SKS_Lulus','Status_Skripsi','Jml_Bimbingan','Ontime']].reset_index(drop=True), use_container_width=True, hide_index=True)

        st.subheader("Feature Importance")
        show_feature_importance()

    with tab2:
        st.subheader("Daftar Mahasiswa Berisiko Terlambat")
        st.write("Mahasiswa berikut diprediksi berisiko **tidak lulus tepat waktu** berdasarkan model ML:")
        
        if model is not None:
            X_prodi = df_prodi[feature_names].copy()
            # Encode Status_Skripsi teks ke angka untuk prediksi
            if not pd.api.types.is_numeric_dtype(X_prodi['Status_Skripsi']):
                X_prodi['Status_Skripsi'] = X_prodi['Status_Skripsi'].map(STATUS_SKRIPSI_ENCODE)
            preds = model.predict(X_prodi)
            probs = model.predict_proba(X_prodi)
            
            df_warning = df_prodi.copy()
            df_warning['Prediksi'] = preds
            df_warning['Risiko (%)'] = (probs[:, 0] * 100).round(1)
            df_at_risk = df_warning[df_warning['Prediksi'] == 0].sort_values('Risiko (%)', ascending=False)

            if df_at_risk.empty:
                st.success("Tidak ada mahasiswa yang berisiko terlambat di prodi ini!")
            else:
                st.error(f"Ditemukan **{len(df_at_risk)} mahasiswa** berisiko terlambat.")
                df_show = df_at_risk[['NIM','Nama','Tahun_Masuk','IPK','MK_Gagal','SKS_Lulus','Status_Skripsi','Jml_Bimbingan','Risiko (%)', 'Warning_Kaprodi']].reset_index(drop=True)
                df_show['Kirim SP'] = df_show['Warning_Kaprodi'] == 1
                df_show = df_show.drop(columns=['Warning_Kaprodi'])

                st.write("💡 **Tips:** Centang kotak pada kolom **Kirim SP** di tabel bawah ini, lalu klik **Simpan Perubahan** untuk mengirimkan peringatan ke dashboard mahasiswa.")
                
                edited_df = st.data_editor(
                    df_show,
                    use_container_width=True,
                    hide_index=True,
                    disabled=['NIM','Nama','Tahun_Masuk','IPK','MK_Gagal','SKS_Lulus','Status_Skripsi','Jml_Bimbingan','Risiko (%)']
                )
                
                if st.button("Simpan Perubahan Peringatan", type="primary"):
                    for i, row in edited_df.iterrows():
                        nim = str(row['NIM'])
                        val = 1 if row['Kirim SP'] else 0
                        df_all.loc[df_all['NIM'].astype(str) == nim, 'Warning_Kaprodi'] = val
                    df_all.to_csv('data_mahasiswa.csv', index=False)
                    st.success("Data peringatan berhasil disimpan!")
                    st.cache_data.clear()
                    st.rerun()

                st.markdown("---")
                st.warning("**Rekomendasi Tindakan Lanjutan:**")
                st.markdown("""
                - **Panggil mahasiswa** untuk bimbingan akademik
                - **Evaluasi mata kuliah** yang tertinggal/gagal
                - **Atur jadwal bimbingan** skripsi yang intensif
                - **Lapor ke Dekan** jika jumlah berisiko > 50%
                """)
        else:
            st.error("Model belum dilatih.")

    with tab3:
        st.subheader("Prediksi Individu (Early Warning System)")
        st.write("Masukkan data akademik mahasiswa untuk prediksi:")
        col1, col2 = st.columns(2)
        with col1:
            tahun_masuk = st.selectbox("Tahun Masuk", [2018, 2019, 2020, 2021, 2022, 2023, 2024], key="kp_tm")
            ipk = st.number_input("IPK", 0.0, 4.0, 3.0, 0.01, key="kp_ipk")
            mk_gagal = st.number_input("MK Gagal", 0, 40, 0, key="kp_mk")
        with col2:
            sks_lulus = st.number_input("SKS Lulus", 0, 150, 100, key="kp_sks")
            status_skripsi = st.selectbox("Status Skripsi", STATUS_SKRIPSI_OPTIONS, key="kp_ss")
            jml_bimbingan = st.number_input("Jml Bimbingan", 0, 50, 0, key="kp_jb")
        if st.button("🔮 Prediksi", type="primary", key="kp_pred"):
            pred, prob = predict_single(tahun_masuk, ipk, mk_gagal, sks_lulus, status_skripsi, jml_bimbingan)
            if pred is not None:
                show_prediction_result(pred, prob)
                if pred == 0:
                    st.warning("Rekomendasi: Panggil mahasiswa untuk bimbingan dan evaluasi akademik.")

    with tab4:
        st.subheader("Prediksi Batch (Upload CSV)")
        st.write("Upload `.csv` dengan kolom: Tahun_Masuk, IPK, MK_Gagal, SKS_Lulus, Status_Skripsi, Jml_Bimbingan")
        uploaded = st.file_uploader("Pilih file CSV", type="csv", key="kp_upload")
        if uploaded is not None:
            try:
                batch_df = pd.read_csv(uploaded)
                st.dataframe(batch_df.head())
                if st.button("Jalankan Prediksi Batch", type="primary", key="kp_batch_btn"):
                    if model is not None:
                        missing = [c for c in feature_names if c not in batch_df.columns]
                        if missing:
                            st.error(f"Kolom hilang: {', '.join(missing)}")
                        else:
                            X_b = batch_df[feature_names]
                            result = batch_df.copy()
                            result['Prediksi'] = model.predict(X_b)
                            result['Status'] = result['Prediksi'].map({1: 'Tepat Waktu', 0: 'Berisiko Terlambat'})
                            st.success("Prediksi berhasil!")
                            st.dataframe(result, use_container_width=True)
                            st.download_button("⬇️ Unduh Hasil", result.to_csv(index=False).encode(), "hasil_prediksi.csv", "text/csv")
            except Exception as e:
                st.error(f"Error: {e}")

    with tab5:
        show_tentang()

# ===================== DASHBOARD MAHASISWA =====================
def dashboard_mahasiswa():
    nim = st.session_state.scope
    st.title(f"Dashboard Mahasiswa")
    if df_all is None:
        st.error("Data belum tersedia."); return

    mhs = df_all[df_all['NIM'].astype(str) == str(nim)]
    if mhs.empty:
        st.error("Data mahasiswa tidak ditemukan."); return
    mhs = mhs.iloc[0]

    tab1, tab2, tab3 = st.tabs(["Status Saya", "Simulasi What-If", "Tentang Sistem"])

    with tab1:
        if mhs.get('Warning_Kaprodi', 0) == 1:
            st.error("🚨 **SURAT PERINGATAN (SP) DARI KAPRODI** 🚨\n\nBerdasarkan pantauan sistem, Anda terdeteksi berisiko lulus terlambat. Segera menghadap Kaprodi atau Dosen Pembimbing Akademik untuk evaluasi.")
        
        st.subheader(f"Data Akademik — {mhs['Nama']}")
        c1, c2, c3 = st.columns(3)
        c1.metric("NIM", mhs['NIM'])
        c2.metric("Fakultas", mhs['Fakultas'])
        c3.metric("Prodi", mhs['Prodi'])

        c4, c5, c6 = st.columns(3)
        c4.metric("IPK", mhs['IPK'])
        c5.metric("SKS Lulus", int(mhs['SKS_Lulus']))
        c6.metric("MK Gagal", int(mhs['MK_Gagal']))

        c7, c8 = st.columns(2)
        c7.metric("Status Skripsi", mhs['Status_Skripsi'])
        c8.metric("Jml Bimbingan", int(mhs['Jml_Bimbingan']))

        st.divider()
        st.subheader("🔮 Prediksi Kelulusan Anda")
        pred, prob = predict_single(mhs['Tahun_Masuk'], mhs['IPK'], mhs['MK_Gagal'], mhs['SKS_Lulus'], mhs['Status_Skripsi'], mhs['Jml_Bimbingan'])
        if pred is not None:
            show_prediction_result(pred, prob)
            st.divider()
            show_rekomendasi(mhs)

    with tab2:
        st.subheader("Simulasi: Bagaimana Jika?")
        st.write("Ubah nilai di bawah untuk melihat bagaimana perubahan akademik mempengaruhi prediksi Anda:")
        col1, col2 = st.columns(2)
        with col1:
            sim_ipk = st.number_input("IPK (simulasi)", 0.0, 4.0, float(mhs['IPK']), 0.01, key="sim_ipk")
            sim_mk = st.number_input("MK Gagal (simulasi)", 0, 40, int(mhs['MK_Gagal']), key="sim_mk")
            sim_sks = st.number_input("SKS Lulus (simulasi)", 0, 150, int(mhs['SKS_Lulus']), key="sim_sks")
        with col2:
            sim_ss_idx = STATUS_SKRIPSI_OPTIONS.index(mhs['Status_Skripsi']) if mhs['Status_Skripsi'] in STATUS_SKRIPSI_OPTIONS else 0
            sim_ss = st.selectbox("Status Skripsi (simulasi)", STATUS_SKRIPSI_OPTIONS, index=sim_ss_idx, key="sim_ss")
            sim_jb = st.number_input("Jml Bimbingan (simulasi)", 0, 50, int(mhs['Jml_Bimbingan']), key="sim_jb")
        if st.button("🔮 Simulasi Prediksi", type="primary", key="sim_btn"):
            sim_pred, sim_prob = predict_single(mhs['Tahun_Masuk'], sim_ipk, sim_mk, sim_sks, sim_ss, sim_jb)
            if sim_pred is not None:
                show_prediction_result(sim_pred, sim_prob)

    with tab3:
        show_tentang()

# ===================== MAIN =====================
def main():
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False

    if not st.session_state.logged_in:
        login_page()
    else:
        show_sidebar()
        role = st.session_state.role
        if role == 'rektor':
            dashboard_rektor()
        elif role == 'dekan':
            dashboard_dekan()
        elif role == 'kaprodi':
            dashboard_kaprodi()
        elif role == 'mahasiswa':
            dashboard_mahasiswa()

if __name__ == "__main__":
    main()
