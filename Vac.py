import streamlit as st
import sympy as sp
import random

# Configuración de la página
st.set_page_config(page_title="Tutor de Álgebra", page_icon="🧮", layout="centered")

st.title("🧮 Tutor Interactivo de Álgebra")
st.write("Aprende conceptos básicos, resuelve ecuaciones paso a paso y pon a prueba tus conocimientos.")

# Menú lateral para navegar
opcion = st.sidebar.radio(
    "Selecciona una sección:",
    ["📚 Lecciones", "🔍 Solucionador Paso a Paso", "🎯 Modo Práctica"]
)

# --- SECCIÓN 1: LECCIONES ---
if opcion == "📚 Lecciones":
    st.header("Conceptos Fundamentales")
    
    tema = st.selectbox("Elige un tema para repasar:", [
        "¿Qué es una variable?",
        "Ecuaciones lineales (1er grado)",
        "Regla de los signos"
    ])
    
    if tema == "¿Qué es una variable?":
        st.subheader("¿Qué es una variable?")
        st.write("""
        En álgebra, usamos letras (como $x$, $y$, $a$, $b$) para representar números que aún no conocemos o que pueden cambiar. A estas letras las llamamos **variables** o **incógnitas**.
        """)
        st.info("Ejemplo: Si decimos que $x + 3 = 7$, la variable $x$ tiene que valer $4$, porque $4 + 3 = 7$.")
        
    elif tema == "Ecuaciones lineales (1er grado)":
        st.subheader("Ecuaciones lineales")
        st.write("""
        Una ecuación es como una balanza: lo que haces de un lado del signo igual ($=$), debes hacerlo del otro lado para mantener el equilibrio.
        
        El objetivo es **despejar** la variable (dejarla sola de un lado).
        """)
        st.latex(r"ax + b = c")
        st.markdown("""
        **Pasos básicos:**
        1. Si un número está **sumando**, pásalo al otro lado **restando**.
        2. Si está **restando**, pásalo **sumando**.
        3. Si está **multiplicando** a la $x$, pásalo **dividiendo**.
        4. Si está **dividiendo** a la $x$, pásalo **multiplicando**.
        """)
        
    elif tema == "Regla de los signos":
        st.subheader("Regla de los signos (Multiplicación y División)")
        st.write("""
        * Signos **iguales** dan **positivo** ($+$):
          * $(+) \\times (+) = (+)$
          * $(-) \\times (-) = (+)$
        * Signos **diferentes** dan **negativo** ($-$):
          * $(+) \\times (-) = (-)$
          * $(-) \\times (+) = (-)$
        """)

# --- SECCIÓN 2: SOLUCIONADOR PASO A PASO ---
elif opcion == "🔍 Solucionador Paso a Paso":
    st.header("Solucionador de Ecuaciones Lineales")
    st.write("Ajusta los valores para una ecuación de la forma $ax + b = c$ y mira cómo se resuelve.")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        a = st.number_input("Valor de a (no puede ser 0):", value=2)
    with col2:
        b = st.number_input("Valor de b:", value=5)
    with col3:
        c = st.number_input("Valor de c:", value=15)
        
    if a == 0:
        st.error("El valor de 'a' no puede ser 0 para que sea una ecuación con 'x'.")
    else:
        st.subheader("Solución:")
        signo_b = f"+ {b}" if b >= 0 else f"- {abs(b)}"
        st.latex(f"{a}x {signo_b} = {c}")
        
        st.write(f"**Paso 1:** Pasamos el término constante ({b}) al otro lado con signo contrario.")
        nuevo_c = c - b
        st.latex(f"{a}x = {c} - ({b})")
        st.latex(f"{a}x = {nuevo_c}")
        
        st.write(f"**Paso 2:** Dividimos ambos lados entre {a} para dejar sola a la $x$.")
        x_sol = sp.Rational(nuevo_c, a)
        st.latex(f"x = \\frac{{{nuevo_c}}}{{{a}}}")
        
        if x_sol.is_integer:
            st.success(f"**Resultado final:** $x = {x_sol}$")
        else:
            st.success(f"**Resultado final:** $x = {sp.latex(x_sol)} \\approx {float(x_sol):.2f}$")

# --- SECCIÓN 3: MODO PRÁCTICA ---
elif opcion == "🎯 Modo Práctica":
    st.header("¡Hora de practicar!")
    st.write("Resuelve la siguiente ecuación para encontrar el valor de $x$.")
    
    # Inicializar el estado de la sesión para mantener el mismo ejercicio
    if "a_ej" not in st.session_state:
        st.session_state.a_ej = random.randint(2, 6)
        st.session_state.x_real = random.randint(-5, 10)
        st.session_state.b_ej = random.randint(-10, 10)
        st.session_state.c_ej = st.session_state.a_ej * st.session_state.x_real + st.session_state.b_ej
        st.session_state.puntaje = 0

    def nuevo_ejercicio():
        st.session_state.a_ej = random.randint(2, 6)
        st.session_state.x_real = random.randint(-5, 10)
        st.session_state.b_ej = random.randint(-10, 10)
        st.session_state.c_ej = st.session_state.a_ej * st.session_state.x_real + st.session_state.b_ej

    a_ej = st.session_state.a_ej
    b_ej = st.session_state.b_ej
    c_ej = st.session_state.c_ej
    signo_b_ej = f"+ {b_ej}" if b_ej >= 0 else f"- {abs(b_ej)}"

    st.metric("Puntaje actual", st.session_state.puntaje)
    st.latex(f"{a_ej}x {signo_b_ej} = {c_ej}")

    respuesta = st.number_input("¿Cuál es el valor de x?", step=1, format="%d")
    
    col_btn1, col_btn2 = st.columns(2)
    with col_btn1:
        if st.button("Comprobar respuesta"):
            if respuesta == st.session_state.x_real:
                st.success("¡Correcto! Muy bien hecho. 🎉")
                st.session_state.puntaje += 1
            else:
                st.error(f"Casi... Inténtalo de nuevo. Pista: Primero resta o suma {abs(b_ej)} a {c_ej}.")
    with col_btn2:
        st.button("Siguiente ejercicio", on_click=nuevo_ejercicio)
