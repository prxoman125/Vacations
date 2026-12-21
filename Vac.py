import streamlit as st
import sympy as sp

# Configuración de la página
st.set_page_config(page_title="Creador de Fórmulas", page_icon="🧮")

st.title("🧮 Creador de Fórmulas Matemáticas")
st.write(
    "Escribe tu propia fórmula usando letras como variables. La app detectará"
    " las variables automáticamente para que les des el valor que quieras."
)

# Entrada de la fórmula por parte del usuario
formula_texto = st.text_input(
    "Escribe tu fórmula aquí:",
    value="m * a",
    help=(
        "Usa + para sumar, - para restar, * para multiplicar, / para dividir y"
        " ** para potencias. También puedes usar sin(), cos(), sqrt(), etc."
    ),
)

if formula_texto:
  try:
    # Convertir el texto en una expresión matemática usando SymPy
    expresion = sp.sympify(formula_texto)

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
          # Crear un campo numérico para cada variable
          valores[var] = st.number_input(
              f"Valor para '{var}':",
              value=1.0,
              format="%.4f",
              key=f"input_{var}",
          )

      # Botón o cálculo automático del resultado
      resultado = expresion.subs(valores).evalf()

      st.markdown("### Resultado:")
      st.success(f"**{resultado:.4f}**")

    else:
      # Si el usuario solo puso números (ej. 5 + 3 * 2)
      resultado = expresion.evalf()
      st.markdown("### Resultado:")
      st.success(f"**{resultado:.4f}**")

  except (sp.SympifyError, TypeError, ValueError):
    st.error(
        "No pude entender la fórmula. Revisa que esté bien escrita (por ejemplo,"
        " usa `2 * x` en lugar de `2x`)."
    )
