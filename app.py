import streamlit as st
import pandas as pd
import re

st.set_page_config(page_title="Harita Koordinat Kontrol Paneli", layout="wide")

st.title("🗺️ Haritacılık İçin Excel Koordinat Kontrol Uygulaması")
st.write("CAD programlarına (Netcad, AutoCAD vb.) veri yüklemeden önce Excel dosyanızdaki hataları otomatik test edin.")

uploaded_file = st.file_uploader("Kontrol edilecek Excel dosyasını seçin (.xlsx)", type=["xlsx"])

def get_sort_key(val):
    """P1, N1 ve sayısal değerler için özel sıralama anahtarı oluşturur."""
    s = str(val).strip()
    if s.upper().startswith('P'):
        prefix = 0
        body = s[1:]
    elif s.upper().startswith('N'):
        prefix = 1
        body = s[1:]
    else:
        prefix = 2
        body = s
    
    # Sayısal kısmı ayıkla (Örn: P10 -> 10)
    num_match = re.search(r'\d+', body)
    num_val = int(num_match.group()) if num_match else float('inf')
    return (prefix, num_val, s)

if uploaded_file is not None:
    try:
        # Yeni dosya yüklendiğinde veya dosya değiştiğinde veriyi yenile
        file_id = f"{uploaded_file.name}_{uploaded_file.size}"
        if 'current_file_id' not in st.session_state or st.session_state.current_file_id != file_id:
            df_loaded = pd.read_excel(uploaded_file)
            df_loaded.columns = [str(c).strip() for c in df_loaded.columns]
            df_loaded['orig_index'] = range(len(df_loaded))
            st.session_state.df = df_loaded
            st.session_state.sort_active = False
            st.session_state.current_file_id = file_id

        df = st.session_state.df
        
        # Başlık ve Sıralama Butonu
        col_title, col_sort = st.columns([4, 1])
        with col_title:
            st.subheader("📊 Yüklenen Veri Önizlemesi")
        with col_sort:
            if st.button("Sıralama"):
                st.session_state.sort_active = not st.session_state.sort_active

        # Veriyi hazırla
        columns = df.columns.tolist()
        available_columns = [c for c in columns if c != 'orig_index']
        num_opts = len(available_columns)
        p_col_default = available_columns[0] if num_opts > 0 else None
        
        if st.session_state.sort_active and p_col_default:
            display_df = df.sort_values(by=p_col_default, key=lambda x: x.map(get_sort_key))
        else:
            display_df = df.sort_values(by='orig_index')
        
        st.dataframe(display_df.drop(columns=['orig_index']), use_container_width=True)
        
        # Kolon eşleştirme
        st.subheader("⚙️ Kolon Eşleştirme")
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            p_col = st.selectbox("Nokta Adı / ID Kolonu", available_columns, index=0 if num_opts > 0 else 0)
        with col2:
            y_col = st.selectbox("Y (Sağa değer - Easting) Kolonu", available_columns, index=1 if num_opts > 1 else 0)
        with col3:
            x_col = st.selectbox("X (Yukarı değer - Northing) Kolonu", available_columns, index=2 if num_opts > 2 else 0)
        with col4:
            z_col = st.selectbox("Z (Kot) Kolonu", available_columns, index=3 if num_opts > 3 else 0)
            
        if st.button("Hataları Denetle 🔍"):
            errors = []

            # Kolon bazlı genel hane sayısı standartlarını (Mode) hesapla
            # Sadece sayısal olan verilerin hane sayılarını toplar
            col_standards = {}
            for col_key in [x_col, y_col, z_col]:
                lengths = []
                for val in df[col_key]:
                    if pd.isna(val) or str(val).strip() == "":
                        continue
                    try:
                        v = float(str(val).replace(',', '.').strip())
                        lengths.append(len(str(int(abs(v)))))
                    except:
                        continue # Sayısal değilse uzunluk listesine ekleme
                
                if lengths:
                    # En çok tekrar eden hane sayısını standart kabul et
                    col_standards[col_key] = pd.Series(lengths).mode()[0]
            
            # Satır Bazlı Kontroller
            for idx, row in df.iterrows():
                row_num = idx + 2 # Excel satır numarası (Başlık dahil)
                p_name = str(row[p_col]) if pd.notna(row[p_col]) else "---"
                
                # 1. Boş Değer Kontrolü (Detaylı)
                missing_fields = []
                if pd.isna(row[p_col]): missing_fields.append("Nokta Adı")
                if pd.isna(row[y_col]): missing_fields.append("Y")
                if pd.isna(row[x_col]): missing_fields.append("X")
                if pd.isna(row[z_col]): missing_fields.append("Z")
                
                if missing_fields:
                    errors.append({"Satır": row_num, "Nokta No": p_name, "Hata Tipi": "Eksik Veri", "Açıklama": "İsim, X, Y veya Z kolonlarında veri eksikliği var."})
                    continue
                
                # 2. Sayısal Veri Kontrolü
                try:
                    x_val = float(row[x_col])
                    y_val = float(row[y_col])
                    z_val = float(row[z_col])
                except ValueError:
                    errors.append({"Satır": row_num, "Nokta No": p_name, "Hata Tipi": "Sayısal Olmayan Veri", "Açıklama": "Koordinat değerleri sayı içermelidir (Nokta/Virgül hatası olabilir)."})
                    continue
                
                # 5. Basamak Sapma Kontrolü (Genel Standartla Kıyaslama)
                for col_key, col_label in zip([x_col, y_col, z_col], ["X", "Y", "Z"]):
                    try:
                        v_clean = float(str(row[col_key]).replace(',', '.'))
                        curr_len = len(str(int(abs(v_clean))))
                        standard_len = col_standards.get(col_key)
                        
                        if standard_len is not None and curr_len != standard_len:
                            errors.append({
                                "Satır": row_num,
                                "Nokta No": p_name,
                                "Hata Tipi": "Basamak Sapması",
                                "Açıklama": "Hane sayısı farklı, yanlış giriş olabilir."
                            })
                    except: pass

            # 3. Birebir Tekrar Kontrolü (Exact Duplicate Row)
            exact_duplicates = df[df.duplicated(subset=[p_col, x_col, y_col, z_col], keep=False)]
            for idx, row in exact_duplicates.iterrows():
                errors.append({"Satır": idx + 2, "Nokta No": row[p_col], "Hata Tipi": "Mükerrer Satır", "Açıklama": "Bu satırın aynısı dosyada mevcut."})

            # 4. Aynı İsim Farklı Koordinat Kontrolü
            # İsimler aynı ama koordinatlardan biri farklı olanları bul
            name_groups = df.groupby(p_col)
            for name, group in name_groups:
                if len(group) > 1:
                    # Koordinat sütunlarını kontrol et, eşsiz satır sayısı 1'den fazlaysa farklı veri vardır
                    unique_coords = group[[x_col, y_col, z_col]].drop_duplicates()
                    if len(unique_coords) > 1:
                        for idx in group.index:
                            errors.append({"Satır": idx + 2, "Nokta No": name, "Hata Tipi": "İsim Çakışması", "Açıklama": "Aynı isimli noktanın koordinatları farklı."})

            # Sonuçları Raporlama
            st.markdown("---")
            if len(errors) == 0:
                st.success("🎉 Harika! Dosyada hiçbir koordinat veya yazım hatası bulunamadı. CAD programına güvenle yükleyebilirsiniz.")
            else:
                error_df = pd.DataFrame(errors)
                error_df = error_df.drop_duplicates(subset=["Satır", "Hata Tipi"]) # Çift raporlamayı engelle
                st.error(f"⚠️ Toplam {len(error_df)} adet hata/risk tespit edildi!")
                st.dataframe(error_df, use_container_width=True)
                
                # Hata raporunu indirme butonu
                csv = error_df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label="Hata Raporunu İndir (CSV)",
                    data=csv,
                    file_name="koordinat_hatalari_raporu.csv",
                    mime="text/csv"
                )
                
    except Exception as e:
        st.error(f"Dosya okunurken bir hata oluştu: {e}")
