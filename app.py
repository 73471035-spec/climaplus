import streamlit as st
import requests
from datetime import date

st.set_page_config(page_title="ClimaPlus", page_icon="☀️")
st.title("☀️ ClimaPlus — Riesgo Climático Simplificado")

st.write("Selecciona un lugar y una fecha para conocer la probabilidad de lluvia, nubosidad, viento y radiación UV. La app te dará un índice de riesgo y recomendaciones prácticas.")

# Entrada de datos
lat = st.number_input("Latitud", value=-12.0464, format="%.6f")   # Ejemplo: Lima
lon = st.number_input("Longitud", value=-77.0428, format="%.6f")  # Ejemplo: Lima
d = st.date_input("Fecha", value=date.today())

if st.button("Consultar"):
    # Usamos API gratuita Open-Meteo
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&daily=precipitation_sum,cloudcover_mean,windspeed_10m_max,uv_index_max&timezone=auto&start_date={d}&end_date={d}"
    r = requests.get(url).json()

    if "daily" in r:
        precip = r["daily"]["precipitation_sum"][0]   # lluvia en mm
        cloud = r["daily"]["cloudcover_mean"][0] / 100  # nubosidad normalizada
        wind = r["daily"]["windspeed_10m_max"][0]     # viento en m/s
        uv = r["daily"]["uv_index_max"][0]            # índice UV

        # Cálculo simple de riesgo
        lluvia_score = min(100, 100 * (precip / 20.0))
        nube_score = 100 * min(1, cloud)
        viento_score = 100 * min(1, wind / 15.0)
        uv_score = 100 * min(1, uv / 11.0)

        riesgo = 0.5*lluvia_score + 0.2*nube_score + 0.2*viento_score + 0.1*uv_score

        st.metric("Índice de Riesgo Climático", f"{riesgo:.1f} / 100")

        # Mostrar detalles
        st.subheader("📊 Detalles del clima")
        st.write(f"- **Precipitación**: {precip} mm")
        st.write(f"- **Nubosidad**: {cloud*100:.1f} %")
        st.write(f"- **Viento**: {wind} m/s")
        st.write(f"- **Índice UV**: {uv}")

        # Recomendaciones
        st.subheader("✅ Recomendaciones")
        if riesgo > 80:
            rec = "Muy alto riesgo: evita actividades al aire libre."
        elif riesgo > 50:
            rec = "Alto riesgo: considera reprogramar o llevar impermeable."
        elif riesgo > 20:
            rec = "Moderado: lleva paraguas plegable, por precaución."
        else:
            rec = "Bajo riesgo: ideal para actividades al aire libre."

        if uv >= 6:
            rec += " ☀️ Radiación UV alta: usa protector solar SPF 30+ y sombrero."

        st.info(rec)
    else:
        st.error("No se pudieron obtener datos para esa fecha/ubicación.")
