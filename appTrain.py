# -*- coding: utf-8 -*-
"""
Created on Fri Feb 20 13:23:12 2026

@author: acer
"""

import streamlit as st
from supabase import create_client, Client
import pandas as pd
import requests

# --- CONFIGURACIÓN SEGURA ---
try:
    URL = st.secrets["supabase"]["url"]
    KEY = st.secrets["supabase"]["key"]
except KeyError:
    st.error("Error: Credenciales no encontradas en st.secrets.")
    st.stop()

@st.cache_resource
def init_connection():
    return create_client(URL, KEY)

supabase = init_connection()

# --- CONFIGURACIÓN DE PÁGINA ---
st.set_page_config(page_title="Training Validation | EA Innovation", page_icon="🛡️", layout="wide")

# --- BARRA LATERAL (LOGO Y FIRMA) ---
with st.sidebar:
    try:
        st.image("EA_2.png", use_container_width=True)
    except:
        st.warning("⚠️ Logo EA_2.png no encontrado.")

    st.markdown("### **Master Engineer Erik Armenta**")
    st.write("Electrical Support Engineer")
    st.markdown("---")
    st.info("EA Innovation: Industrial Solutions")

# --- FUNCIONES DE DATOS ---
@st.cache_data(ttl=600)
def obtener_operaciones():
    # Extrae las operaciones únicas de la base de datos
    response = supabase.table("entrenamientos").select("descripcion_competencia").execute()
    df_ops = pd.DataFrame(response.data)
    return sorted(df_ops["descripcion_competencia"].unique()) if not df_ops.empty else []

def registrar_excepcion(emp_id, nombre, estacion, motivo_texto):
    # Registra la justificación en la tabla de excepciones de Supabase
    data = {
        "empleado_id": emp_id,
        "nombre_operador": nombre,
        "estacion_intentada": estacion,
        "motivo": motivo_texto
    }
    supabase.table("excepciones").insert(data).execute()
    st.toast("Excepción guardada correctamente.")

def enviar_whatsapp_prueba(nombre, estacion, motivo):
    import urllib3
    # Esto quita los mensajes rojos feos de advertencia en la consola
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

    # Asegúrate de que el nombre coincida con tu secrets.toml (ultramsg_training)
    token = st.secrets["ultramsg"]["token"]
    instance = st.secrets["ultramsg"]["instance_id"]
    to = st.secrets["ultramsg"]["group_id"]

    url = f"https://api.ultramsg.com/{instance}/messages/chat"

    mensaje = (
        f"🧪 *EA INNOVATION - TRAINING VALIDATION*\n"
        f"------------------------------------\n"
        f"👤 *Operador:* {nombre}\n"
        f"📍 *Estación:* {estacion}\n"
        f"📝 *Motivo:* {motivo}\n"
        f"🕒 *Hora:* {pd.Timestamp.now().strftime('%H:%M:%S')}\n\n"
        f"🚀 _Accuracy is our signature and innovation is our nature_"
    )

    payload = {
        "token": token,
        "to": to,
        "body": mensaje
    }

    try:
        # LA CLAVE: agregamos verify=False para saltar el error de certificado
        requests.post(url, data=payload, verify=False)
    except Exception as e:
        st.error(f"Error en envío de prueba: {e}")


# --- CUERPO PRINCIPAL ---
st.title("🛡️ Validación de Entrenamiento")
st.write("Verificación instantánea de competencias para estaciones de trabajo.")

col1, col2 = st.columns([1, 1])

with col1:
    lista_ops = obtener_operaciones()
    estacion_objetivo = st.selectbox("Seleccione la Estación de Trabajo actual:", options=lista_ops)

with col2:
    # El Keyence funciona como teclado aquí
    barcode = st.text_input("Escanee el gafete del operador:", key="scanner", placeholder="Esperando escaneo...")

st.markdown("---")

if barcode:
    # Consulta a la tabla de entrenamientos cargada previamente
    response = supabase.table("entrenamientos").select("*").eq("empleado_id", barcode).execute()
    data = response.data

    if data:
        nombre_empleado = data[0]['nombre']
        certificaciones = [row['descripcion_competencia'] for row in data]

        st.subheader(f"👤 Operador: {nombre_empleado}")

        if estacion_objetivo in certificaciones:
            st.success(f"✅ **AUTORIZADO** para: {estacion_objetivo}")
            st.balloons()
        else:
            st.error(f"❌ **ALERTA: NO ENTRENADO** para la estación {estacion_objetivo}")

            # Formulario de Excepción
            with st.form("form_excepcion", clear_on_submit=True):
                st.warning("⚠️ Se requiere justificación para autorizar el acceso:")
                motivo = st.text_area("Motivo de la asignación excepcional:")
                enviar = st.form_submit_button("Registrar y Autorizar")

                if enviar:
                    if motivo:
                        # 1. Guardar en tu tabla de excepciones en Supabase
                        registrar_excepcion(barcode, nombre_empleado, estacion_objetivo, motivo)

                        # 2. Enviar por tu instancia actual de UltraMsg
                        enviar_whatsapp_prueba(nombre_empleado, estacion_objetivo, motivo)

                        st.info("Registro de excepción completado y WhatsApp enviado (Modo Prueba).")
                    else:
                        st.error("Por favor, ingresa el motivo de la excepción.")

            with st.expander("Ver historial de certificaciones de este empleado"):
                for cert in certificaciones:
                    st.write(f"- {cert}")
    else:
        st.warning(f"⚠️ El ID **{barcode}** no cuenta con registros en la base de datos.")

# --- PIE DE PÁGINA PERSONALIZADO ---
st.markdown("<br><br>", unsafe_allow_html=True)
st.divider()

# Usamos HTML para centrar el texto y darle estilo
st.markdown(
    """
    <div style='text-align: center;'>
        <p style='margin-bottom: 0px; font-weight: bold;'>Developed by Master Engineer Erik Armenta</p>
        <p style='font-style: italic; color: #555;'>Accuracy is our signature and innovation is our nature</p>
    </div>
    """,
    unsafe_allow_html=True
)