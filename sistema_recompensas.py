# sistema_recompensas.py 
import streamlit as st
import json, os
import pandas as pd
from datetime import datetime

st.set_page_config(page_title="Domino's - Sistema de Recompensas", page_icon="🍕", layout="centered")

# ---- Estilos ----
st.markdown("""
<style>
section.main {background: linear-gradient(180deg,#ffffff,#f5f6fa);}
.title {font-size:30px; font-weight:800; color:#E31837;}
.subtitle {font-size:16px; color:#004B91; margin-bottom:20px;}
.card {
  background: white; padding:16px; border-radius:15px;
  box-shadow: 0 6px 16px rgba(0,0,0,0.08); margin-bottom:18px;
}
.stButton>button {
  background: linear-gradient(90deg,#004B91,#0072CE);
  color:white; font-weight:600; border-radius:10px; padding:10px 18px;
}
.stButton>button:hover {
  background: linear-gradient(90deg,#E31837,#ff4b5c);
  color:white;
}
.points {font-size:28px; font-weight:800; color:#E31837;}
.rank-box {background:#f8f8f8;padding:10px;border-radius:10px;font-size:14px;}
</style>
""", unsafe_allow_html=True)

# ---- Archivos ----
DATA_FILE = "empleados.json"

def cargar_datos():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    else:
        return {}

def guardar_datos(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

empleados = cargar_datos()

# ---- Datos de ejemplo ----
if not empleados:
    empleados = {
        "juan perez": {"puntos": 820, "ventas": 3200, "puntualidad": 95, "servicio": 90, "historial": []},
        "maria lopez": {"puntos": 430, "ventas": 2100, "puntualidad": 88, "servicio": 92, "historial": []},
        "sofia chavez": {"puntos": 500, "ventas": 2500, "puntualidad": 94, "servicio": 91, "historial": []}
    }
    guardar_datos(empleados)

# ---- Catálogo de recompensas ----
RECOMPENSAS = [
    {"nombre": "🍕 Pizza Gratis", "costo": 300, "desc": "Una pizza personal gratuita"},
    {"nombre": "🥤 Combo completo", "costo": 400, "desc": "Pizza + gaseosa + postre"},
    {"nombre": "🕐 Medio día libre", "costo": 500, "desc": "Descanso adicional de medio día"},
    {"nombre": "🏖️ Día libre completo", "costo": 1000, "desc": "Un día libre remunerado"},
    {"nombre": "💸 Bonificación S/100", "costo": 1500, "desc": "Bonificación económica"},
    {"nombre": "🏅 Empleado del mes", "costo": 200, "desc": "Reconocimiento especial en el equipo"},
]

# ---- Rangos ----
RANGOS = [
    ("🥉 Bronce", 0, 499),
    ("🥈 Plata", 500, 999),
    ("🥇 Oro", 1000, 99999)
]

def obtener_nivel(puntos):
    for nombre, low, high in RANGOS:
        if low <= puntos <= high:
            progreso = (puntos - low) / (high - low + 1)
            return nombre, progreso
    return "🥉 Bronce", 0.0

# ---- Encabezado ----
col1, col2 = st.columns([1,5])
with col1:
    if os.path.exists("logo.png"):
        st.image("logo.png", width=80)
with col2:
    st.markdown("<div class='title'>Domino's Pizza</div>", unsafe_allow_html=True)
    st.markdown("<div class='subtitle'>Sistema Interno de Recompensas y Beneficios</div>", unsafe_allow_html=True)

st.markdown("---")

# ---- Login principal ----
st.markdown("<div class='card'>", unsafe_allow_html=True)
rol = st.radio("Selecciona tu rol:", ["Empleado", "Gerente"], horizontal=True)

if rol == "Empleado":
    nombre = st.text_input("Nombre del empleado (ejemplo: sofia chavez)").lower().strip()
    if st.button("Entrar como empleado"):
        if nombre in empleados:
            st.session_state["empleado"] = nombre
            st.session_state["rol"] = "Empleado"
            st.success(f"Bienvenido/a, {nombre.title()} 🍕")
        else:
            st.error("Empleado no encontrado.")
elif rol == "Gerente":
    contraseña = st.text_input("Contraseña del gerente:", type="password")
    if st.button("Entrar como gerente"):
        if contraseña == "empleados":
            st.session_state["rol"] = "Gerente"
            st.success("Acceso concedido ✅")
        else:
            st.error("Contraseña incorrecta.")
st.markdown("</div>", unsafe_allow_html=True)

# ---- Vista de EMPLEADO ----
if st.session_state.get("rol") == "Empleado":
    nombre = st.session_state["empleado"]
    emp = empleados[nombre]

    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.markdown(f"### 👋 Hola, {nombre.title()}")
    st.markdown(f"<div class='points'>{emp['puntos']} puntos</div>", unsafe_allow_html=True)
    nivel, progreso = obtener_nivel(emp["puntos"])
    st.progress(progreso)
    st.markdown(f"Nivel actual: **{nivel}**")
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("#### Rangos de puntos:")
    for r in RANGOS:
        st.markdown(f"- {r[0]}: {r[1]} a {r[2]} pts")

    st.markdown("</div>", unsafe_allow_html=True)

    # Recompensas
    st.markdown("### 🎁 Catálogo de recompensas")
    for r in RECOMPENSAS:
        st.markdown(f"**{r['nombre']}** — {r['costo']} pts")
        st.caption(r['desc'])
        if st.button(f"Canjear {r['nombre']}", key=r['nombre']):
            if emp["puntos"] >= r["costo"]:
                emp["puntos"] -= r["costo"]
                emp["historial"].append({
                    "acción": "Canje",
                    "recompensa": r["nombre"],
                    "fecha": datetime.now().strftime("%d/%m/%Y %H:%M")
                })
                guardar_datos(empleados)
                st.success(f"Canje realizado: {r['nombre']} ✅")
            else:
                st.warning("No tienes puntos suficientes para canjear esta recompensa.")

    st.markdown("### 📈 Mi desempeño")
    df = pd.DataFrame({
        "Métrica": ["Ventas (S/)", "Puntualidad (%)", "Servicio (%)"],
        "Valor": [emp["ventas"], emp["puntualidad"], emp["servicio"]]
    })
    st.table(df)

    st.markdown("### 📜 Historial de acciones")
    if emp["historial"]:
        hist = pd.DataFrame(emp["historial"])
        st.dataframe(hist)
    else:
        st.info("Aún no tienes historial registrado.")

    if st.button("🔒 Cerrar sesión"):
        del st.session_state["rol"]
        del st.session_state["empleado"]
        st.experimental_rerun()

# ---- Vista de GERENTE ----
elif st.session_state.get("rol") == "Gerente":
    st.markdown("## 👨‍💼 Panel del Gerente")
    st.markdown("Aquí puedes revisar el rendimiento general de todos los empleados:")

    df = pd.DataFrame([
        {
            "Empleado": k.title(),
            "Puntos": v["puntos"],
            "Ventas (S/)": v["ventas"],
            "Puntualidad (%)": v["puntualidad"],
            "Servicio (%)": v["servicio"]
        }
        for k,v in empleados.items()
    ])
    st.dataframe(df)

    st.markdown("### ✏️ Actualizar datos de empleado")
    emp_select = st.selectbox("Selecciona empleado:", list(empleados.keys()))
    puntos_add = st.number_input("Añadir puntos", min_value=0, max_value=5000, step=50)
    ventas_add = st.number_input("Añadir ventas (S/)", min_value=0, max_value=10000, step=100)
    motivo = st.text_input("Motivo (opcional):", "Buen desempeño")
    if st.button("Actualizar empleado"):
        empleados[emp_select]["puntos"] += puntos_add
        empleados[emp_select]["ventas"] += ventas_add
        empleados[emp_select]["historial"].append({
            "acción": "Actualización del gerente",
            "puntos añadidos": puntos_add,
            "ventas añadidas": ventas_add,
            "motivo": motivo,
            "fecha": datetime.now().strftime("%d/%m/%Y %H:%M")
        })
        guardar_datos(empleados)
        st.success(f"Actualizado correctamente a {emp_select.title()} ✅")

    st.markdown("### 📊 Estadísticas generales")
    total_empleados = len(empleados)
    promedio_puntos = sum([e["puntos"] for e in empleados.values()]) / total_empleados
    mejor = max(empleados, key=lambda x: empleados[x]["puntos"])
    st.write(f"- Total de empleados: {total_empleados}")
    st.write(f"- Promedio de puntos: {promedio_puntos:.1f}")
    st.write(f"- Empleado con más puntos: {mejor.title()} ({empleados[mejor]['puntos']} pts)")

    if st.button("🔒 Cerrar sesión del gerente"):
        del st.session_state["rol"]
        st.experimental_rerun()

st.markdown("---")
st.caption("🍕 Domino's Pizza · Sistema de Recompensas Internas · Proyecto académico 2025")