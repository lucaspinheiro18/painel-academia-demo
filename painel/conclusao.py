"""Aba 'Conclusão': fechamento da apresentação (resultados das hipóteses do app e agradecimento)."""
import numpy as np
import streamlit as st
from scipy import stats

import hipoteses

INTEGRANTES = ["Arthur Berruezo", "Jenyfer Martins", "Lucas Pinheiro", "Paulo Vítor Baltoré", "Pedro Saboia"]

CSS = """
<style>
.fim {
    background: linear-gradient(135deg, #0b2447 0%, #1d5fb8 58%, #1baf7a 135%);
    color: #ffffff; text-align: center; border-radius: 24px; padding: 40px 24px 34px; margin-top: 8px;
    box-shadow: 0 14px 40px rgba(11, 36, 71, .22);
}
.fim .obrigado {font-size: 2.4rem; font-weight: 800; margin: 0 0 8px;}
.fim .sub {font-size: 1.1rem; opacity: .92; margin: 0 0 18px;}
.fim .nomes span {
    display: inline-block; margin: 4px; padding: 6px 16px; border-radius: 999px; font-size: .95rem;
    background: rgba(255,255,255,.16); border: 1px solid rgba(255,255,255,.30);
}
</style>
"""


def _resultados(d):
    """Recalcula as duas hipóteses mostradas no app (mesma lógica da aba Hipóteses)."""
    cont = d["curso"].value_counts()
    grupos = [c for c in cont.index if cont[c] >= 5]
    b = d[d["curso"].isin(grupos)].dropna(subset=["dur_online"])
    _, p1 = stats.kruskal(*[b.loc[b["curso"] == g, "dur_online"] for g in grupos])
    med = b.groupby("curso")["dur_online"].median().sort_values()
    obs = d["mes"].dropna().astype(int).value_counts().reindex(range(1, 13), fill_value=0)
    _, p2 = stats.chisquare(obs.values)
    return p1, med, p2, obs


def mostrar(caminho: str, aba: str, assinatura=None):
    st.markdown(CSS, unsafe_allow_html=True)
    st.subheader("Conclusão")
    try:
        d = hipoteses.carregar(caminho, aba, assinatura)
        p1, med, p2, obs = _resultados(d)
    except Exception as e:  # noqa: BLE001
        st.error(f"Não consegui calcular os resultados: {e}")
        return

    meses = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
    top = sorted(obs.sort_values(ascending=False).index[:2])
    st.markdown("#### O que os testes mostraram")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**H1 · Duração da fase online × curso**")
        decisao = "rejeitamos H₀" if p1 < 0.05 else "não rejeitamos H₀"
        st.markdown(f"p-valor {hipoteses.p_(p1)} → **{decisao}**. A duração do online depende do curso: "
                    f"vai de {med.iloc[0]:.0f} dias ({med.index[0]}) a {med.iloc[-1]:.0f} dias ({med.index[-1]}), na mediana.")
    with c2:
        st.markdown("**H2 · Distribuição das turmas pelos meses**")
        decisao = "rejeitamos H₀" if p2 < 0.05 else "não rejeitamos H₀"
        st.markdown(f"p-valor {hipoteses.p_(p2)} → **{decisao}**. O início das turmas não é uniforme: "
                    f"os picos são {meses[top[0] - 1]} e {meses[top[1] - 1]}.")

    st.markdown("#### O que isso significa para a gestão")
    st.markdown(
        "- Planejar a plataforma online e as salas **por tipo de curso**, e não turma a turma.\n"
        "- Reforçar equipe, salas e contas de videoconferência nos **meses de pico**.\n"
        "- Usar o painel no dia a dia: avisos e respostas prontos em segundos, com os testes recalculados "
        "sempre que a planilha muda.")

    st.markdown("#### Próximos passos")
    st.markdown(
        "- Ligar o painel à planilha oficial, para os dados se atualizarem sozinhos.\n"
        "- Testar as hipóteses com o calendário real de 2027 assim que ele for fechado.")

    nomes = "".join(f"<span>{n}</span>" for n in INTEGRANTES)
    st.markdown(
        f'<div class="fim"><div class="obrigado">Obrigado! 🙌</div>'
        f'<div class="sub">Agradecemos ao professor e à turma pela atenção. Ficamos à disposição para perguntas.</div>'
        f'<div class="nomes">{nomes}</div></div>', unsafe_allow_html=True)
