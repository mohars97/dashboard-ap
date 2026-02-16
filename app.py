import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime, timedelta
import plotly.express as px

st.set_page_config(
    page_title="🔬 Trazabilidad AP",
    page_icon="🔬",
    layout="wide"
)

@st.cache_data(ttl=300)
def cargar_datos():
    conn = sqlite3.connect('casos.db')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS casos (
            codigo_externo TEXT PRIMARY KEY,
            codigo_interno TEXT,
            hospital TEXT,
            fecha_recepcion TEXT,
            tecnico TEXT,
            tipo_muestra TEXT
        )
    ''')
    
    # Datos de ejemplo (se borran al redeploy)
    datos_ejemplo = [
        ('HOSP-MAD-5678', 'CC-001', 'Hospital Clínico', '2026-02-16 09:00', 'mgarcia', 'Parafina'),
        ('HOSP-VAL-9012', 'CC-002', 'Hospital La Fe', '2026-02-16 10:30', 'jlopez', 'Parafina'),
        ('HOSP-SEV-3456', 'CC-003', 'Virgen Rocío', '2026-02-16 14:15', 'aperez', 'Cristales')
    ]
    
    for row in datos_ejemplo:
        conn.execute('INSERT OR IGNORE INTO casos VALUES(?, ?, ?, ?, ?, ?)', row)
    conn.commit()
    
    df = pd.read_sql_query('SELECT * FROM casos ORDER BY fecha_recepcion DESC', conn)
    conn.close()
    
    if len(df) == 0:
        df = pd.DataFrame({
            'codigo_externo': ['Sin datos'],
            'hospital': ['Registra tu primera muestra']
        })
    
    return df

st.title("🔬 Dashboard Trazabilidad Casos Consulta")

# Sidebar filtro hospital
hospital = st.sidebar.selectbox("Hospital:", ["TODOS", "Hospital Clínico", "Hospital La Fe", "Virgen Rocío"])

df = cargar_datos()

if hospital != "TODOS":
    df = df[df['hospital'].str.contains(hospital, case=False)]

# Métricas
col1, col2 = st.columns(2)
col1.metric("📦 Total recepcionados", len(df))
col2.metric("🏥 Hospitales únicos", df['hospital'].nunique() if len(df)>0 else 0)

# Tabla principal
st.subheader("📋 Tus Casos Consulta")
st.dataframe(df, use_container_width=True)

# Gráfico
if len(df) > 1:
    fig = px.bar(df.head(10), x='hospital', y='codigo_externo', 
                title="Últimos 10 casos por hospital")
    st.plotly_chart(fig, use_container_width=True)

# Descargar
csv = df.to_csv(index=False).encode('utf-8')
st.download_button("📥 CSV", csv, "trazabilidad.csv", "text/csv")
