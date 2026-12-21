import streamlit as st
import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

# Configuración de la página
st.set_page_config(page_title="Creador de Fórmulas", page_icon=None)

# Estilos CSS: distancias compactas, espacio entre descripción y input, y resultado más arriba, grande y centrado
st.markdown(
    """
    <style>
        .block-container {
            padding-top: 1.5rem;
            padding-bottom: 1.5rem;
        }
        div[data-testid="stVerticalBlock"] {
            gap: 0.35rem;
        }
        h1, h2, h3 {
            margin-top: 0.15rem !important;
            margin-bottom: 0.25rem !important;
        }
        p {
            margin-top: 0.15rem !important;
            margin-bottom: 0.85rem !important;
        }
        div[data-testid="stTextInput"] label {
            margin-top: 0.35rem !important;
        }
        div[data-testid="stTextInput"], div[data-testid="stNumberInput"] {
            margin-bottom: 0.2rem;
        }
        .resultado-titulo {
            margin-top: 0.05rem !important;
            margin-bottom: 0.05rem !important;
        }
        div[data-testid="stAlert"] {
            margin-top: 0.05rem !important;
            padding-top: 0.45rem !important;
            padding-bottom: 0.45rem !important;
        }
        div[data-testid="stAlert"] p {
            font-size: 1.6rem !important;
            text-align: center !important;
            margin-bottom: 0.05rem !important;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Creador de Fórmulas Matemáticas")
st.write(
    "Escribe tu propia fórmula usando letras como variables. La app detectará"
    " las variables automáticamente para que les des el valor que quieras."
)

# Entrada de la fórmula por parte del usuario (vacía y sin ejemplo)
formula_texto = st.text_input(
    "Escribe tu fórmula aquí:",
    value="",
    placeholder="",
)

if formula_texto.strip():
  try:
    # Configurar las transformaciones para aceptar multiplicación implícita (2b -> 2*b)
    # y potencias con el símbolo ^ (x^2 -> x**2)
    transformaciones = standard_transformations + (
        implicit_multiplication_application,
        convert_xor,
    )

    # Convertir el texto en una expresión matemática usando parse_expr
    expresion = parse_expr(formula_texto, transformations=transformaciones)

    # Mostrar la fórmula en formato matemático bonito (LaTeX)
    st.markdown("### Tu fórmula:")
    st.latex(sp.latex(expresion))

    # Extraer automáticamente las variables (símbolos) y ordenarlas alfabéticamente
    variables = sorted(list(expresion.free_symbols), key=lambda s: s.name)

    if variables:
      st.markdown("### Asigna valores a tus variables:")
      valores = {}

      # Crear columnas para que se vea ordenado
      columnas = st.columns(min(len(variables), 3))

      for i, var in enumerate(variables):
        with columnas[i % 3]:
          # Crear un campo numérico para cada variable con paso de 0.1
          valores[var] = st.number_input(
              f"Valor para '{var}':",
              value=1.0,
              step=0.1,
              format="%.4f",
              key=f"input_{var}",
          )

      # Cálculo automático del resultado
      resultado = expresion.subs(valores).evalf()

      st.markdown('<h3 class="resultado-titulo">Resultado:</h3>', unsafe_allow_html=True)
      st.success(f"**{resultado:.4f}**")

    else:
      # Si el usuario solo puso números (ej. 5 + 3 * 2)
      resultado = expresion.evalf()
      st.markdown('<h3 class="resultado-titulo">Resultado:</h3>', unsafe_allow_html=True)
      st.success(f"**{resultado:.4f}**")

  except Exception:
    st.error(
        "No pude entender la fórmula. Revisa que esté bien escrita "
        "(por ejemplo: `2x + 3y`, `5(a + b)` o `x^2`)."
    )
