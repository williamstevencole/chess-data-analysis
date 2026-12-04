import streamlit as st

MANUAL = "https://heyzine.com/flip-book/059238a6a9.html#page/1"


def render(_filters=None) -> None:
    st.markdown(
        """
        <div class="intro-wrap">
          <section class="intro-hero">
            <div class="intro-kicker">BIENVENIDA</div>
            <h2>Explora cómo se juega y cómo termina el ajedrez</h2>
            <p>Este dashboard usa una muestra de partidas para ver qué ritmos
            se juegan más, cómo terminan las partidas y qué aperturas dan mejores
            resultados según el nivel de los jugadores.</p>
            <p class="intro-note">Los resultados son asociaciones observadas en la
            muestra, no garantías.</p>
          </section>
          <div class="intro-grid">
            <section class="intro-panel">
              <div class="intro-title">Cómo empezar</div>
              <div class="intro-step"><span class="intro-num red">1</span>
                <span>Elige una pestaña en la barra superior.</span></div>
              <div class="intro-step"><span class="intro-num red">2</span>
                <span>Ajusta los filtros del panel izquierdo. Se aplican a toda la pestaña.</span></div>
              <div class="intro-step"><span class="intro-num red">3</span>
                <span>Observa indicadores y gráficos. Para llevarte los datos, usa
                <b>Exportar datos a Excel</b>.</span></div>
            </section>
            <section class="intro-panel">
              <div class="intro-title">Pestañas del dashboard</div>
              <div class="intro-tab"><span class="intro-num">1</span>
                <div><b>Panorama competitivo</b><span>Cuántas partidas hay, quién gana más y en qué ritmo se juega.</span></div></div>
              <div class="intro-tab"><span class="intro-num">2</span>
                <div><b>Auditoría de aperturas</b><span>Qué aperturas se juegan más y cómo terminan.</span></div></div>
              <div class="intro-tab"><span class="intro-num">3</span>
                <div><b>Probabilidades y supervivencia de reloj</b><span>Cómo y en qué turno terminan las partidas.</span></div></div>
              <div class="intro-tab"><span class="intro-num">4</span>
                <div><b>Recomendador estratégico</b><span>Qué aperturas y ritmos tienen menor tasa de derrota.</span></div></div>
            </section>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.link_button("Abrir manual de usuario", MANUAL, key="manual_link",
                   width="stretch")
