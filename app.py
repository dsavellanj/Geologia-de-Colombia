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

    with open(zip_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    with zipfile.ZipFile(zip_path, "r") as z:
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

    capas_info = pyogrio.list_layers(gdb_path)
    capas = sorted(capas_info[:, 0].tolist())

    st.subheader('Capas disponibles')
    st.write(capas)

    capa_attr = st.selectbox(
        'Seleccione una capa para ver atributos',
        capas
    )

    if capa_attr:
        gdf_attr = gpd.read_file(gdb_path, layer=capa_attr)
        atributos = sorted(gdf_attr.columns.tolist())
        st.subheader('Atributos de la capa')
        st.write(atributos)

    st.subheader('Mapa geológico')

    capa_mapa = st.selectbox(
        'Seleccione la capa de polígonos geológicos',
        capas,
        key='mapa'
    )

    if st.button('Graficar mapa'):
        try:
            gdf = gpd.read_file(gdb_path, layer=capa_mapa)
            gdf = gdf.to_crs(epsg=4326)

            xmin, ymin, xmax, ymax = gdf.total_bounds
            centro = [(ymin + ymax) / 2, (xmin + xmax) / 2]

            m = folium.Map(
                location=centro,
                zoom_start=5,
                tiles='OpenTopoMap',
                control_scale=True
            )

            folium.GeoJson(
                gdf.__geo_interface__,
                style_function=lambda feature: {
                    'fillOpacity': 0,
                    'color': 'black',
                    'weight': 1
                },
                name='Unidades geológicas'
            ).add_to(m)

            m.fit_bounds([[ymin, xmin], [ymax, xmax]])
            folium.LayerControl().add_to(m)

            st_folium(
                m,
                width=None,
                height=750,
                returned_objects=[]
            )

        except Exception as e:
            st.error(f'Error al graficar el mapa: {e}')
else:
    st.info('Cargue una geodatabase para comenzar.')
