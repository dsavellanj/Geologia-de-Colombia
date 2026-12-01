import streamlit as st
import geopandas as gpd
import pyogrio
import tempfile
import os
import zipfile
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="Geología de Colombia", layout="wide")
st.title("Explorador de Geodatabase - Mapa Geológico de Colombia")

uploaded_file = st.file_uploader(
    "Cargue una geodatabase (.zip con carpeta .gdb)",
    type=["zip"]
)

if uploaded_file:
    temp_dir = tempfile.mkdtemp()
    zip_path = os.path.join(temp_dir, uploaded_file.name)

    with open(zip_path, 'wb') as f:
        f.write(uploaded_file.getbuffer())

    with zipfile.ZipFile(zip_path, 'r') as z:
        z.extractall(temp_dir)

    gdb_path = None
    for root, dirs, files in os.walk(temp_dir):
        for d in dirs:
            if d.lower().endswith('.gdb'):
                gdb_path = os.path.join(root, d)
                break

    if not gdb_path:
        st.error('No se encontró una geodatabase (.gdb).')
        st.stop()

    capas_df = pyogrio.list_layers(gdb_path)
    capas = capas_df[:,0].tolist()

    st.subheader('Capas disponibles')
    st.write(capas)

    capa_attr = st.selectbox('Seleccione una capa para ver atributos', capas)

    if capa_attr:
        gdf = gpd.read_file(gdb_path, layer=capa_attr)
        st.write(list(gdf.columns))

    capa_mapa = st.selectbox('Seleccione la capa de polígonos geológicos', capas, key='mapa')

    if st.button('Graficar mapa'):
        try:
            gdf = gpd.read_file(gdb_path, layer=capa_mapa)
            gdf = gdf.to_crs(4326)
            centro = [gdf.total_bounds[1:4:2].mean(), gdf.total_bounds[0:3:2].mean()]

            m = folium.Map(location=centro, zoom_start=5, tiles='OpenTopoMap')

            folium.GeoJson(
                gdf,
                style_function=lambda x: {
                    'fillOpacity': 0,
                    'color': 'black',
                    'weight': 1
                }
            ).add_to(m)

            st_folium(m, height=700, width=None)

        except Exception as e:
            st.error(str(e))
