import streamlit as st
import geopandas as gpd
import fiona
import tempfile
import os
import zipfile
import folium
from streamlit_folium import st_folium

st.set_page_config(page_title="Geología de Colombia", layout="wide")

st.title("📍 Explorador de Geodatabase - Mapa Geológico de Colombia")

uploaded_file = st.file_uploader(
    "Cargue una geodatabase comprimida (.zip)",
    type=["zip"]
)

if uploaded_file:
    temp_dir = tempfile.mkdtemp()
    zip_path = os.path.join(temp_dir, uploaded_file.name)

    with open(zip_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(temp_dir)

    gdb_path = None
    for root, dirs, files in os.walk(temp_dir):
        for d in dirs:
            if d.lower().endswith('.gdb'):
                gdb_path = os.path.join(root, d)
                break

    if gdb_path is None:
        st.error("No se encontró una geodatabase (.gdb) dentro del archivo ZIP.")
        st.stop()

    st.success("Geodatabase cargada correctamente")

    capas = fiona.listlayers(gdb_path)

    st.subheader("1. Capas disponibles")
    st.write(capas)

    st.subheader("2. Explorar atributos de una capa")
    capa_atributos = st.selectbox("Seleccione una capa", capas)

    if capa_atributos:
        gdf_attr = gpd.read_file(gdb_path, layer=capa_atributos)
        st.write(list(gdf_attr.columns))

    st.subheader("3. Graficar unidades geológicas")
    capa_mapa = st.selectbox("Seleccione la capa de polígonos geológicos", capas, key="mapa")

    if st.button("Graficar mapa"):
        try:
            gdf = gpd.read_file(gdb_path, layer=capa_mapa)
            gdf = gdf.to_crs(epsg=4326)

            centro = [gdf.geometry.centroid.y.mean(), gdf.geometry.centroid.x.mean()]

            m = folium.Map(
                location=centro,
                zoom_start=5,
                tiles="OpenTopoMap"
            )

            folium.GeoJson(
                gdf,
                style_function=lambda x: {
                    "fillOpacity": 0,
                    "color": "black",
                    "weight": 1
                }
            ).add_to(m)

            st_folium(m, width=1200, height=700)

        except Exception as e:
            st.error(f"Error al graficar: {e}")
else:
    st.info("Cargue una geodatabase comprimida (.zip) para comenzar.")
