"""Estilos CSS e helpers visuais compartilhados do F1 Dashboard no Streamlit."""

import html
from typing import Any

import streamlit as st


def get_flag_column_config() -> dict[str, Any]:
    """Configura a coluna gráfica de bandeira para tabelas st.dataframe."""
    return {
        "Bandeira": st.column_config.ImageColumn(
            "🏳️",
            help="Bandeira da nacionalidade do piloto",
            width="small",
            alignment="center",
        )
    }


def render_kpi_card(
    label: str,
    value: str,
    subtitle_html: str = "",
    accent_color: str = "#e10600",
) -> None:
    """Renderiza um card KPI padronizado com suporte a bandeira HTML inline."""
    safe_label = html.escape(label)
    safe_value = html.escape(value)
    safe_color = html.escape(accent_color, quote=True)
    sub_block = (
        f'<div class="f1-kpi-sub">{subtitle_html}</div>' if subtitle_html else ""
    )
    st.markdown(
        f'<div class="f1-kpi-card" style="border-top-color: {safe_color};">'
        f'  <div class="f1-kpi-label">{safe_label}</div>'
        f'  <div class="f1-kpi-value">{safe_value}</div>'
        f"  {sub_block}"
        f"</div>",
        unsafe_allow_html=True,
    )


def inject_custom_styles() -> None:
    """Injeta CSS customizado compatível com tema claro e escuro do Streamlit."""
    st.markdown(
        """
        <style>
            .f1-gp-banner {
                border-radius: 12px;
                padding: 18px 22px;
                margin-bottom: 18px;
                background: linear-gradient(
                    135deg,
                    rgba(225, 6, 0, 0.14),
                    rgba(128, 128, 128, 0.08)
                );
                border-left: 6px solid #e10600;
            }
            .f1-gp-title {
                font-size: 1.75rem;
                font-weight: 800;
                margin: 0;
                line-height: 1.2;
                display: flex;
                align-items: center;
                gap: 10px;
            }
            .f1-gp-subtitle {
                font-size: 0.95rem;
                opacity: 0.8;
                margin-top: 6px;
            }
            .f1-kpi-card {
                border-radius: 10px;
                padding: 14px 16px;
                background-color: var(--secondary-background-color);
                border-top: 4px solid #e10600;
                box-shadow: 0 2px 6px rgba(0, 0, 0, 0.1);
                min-height: 108px;
            }
            .f1-kpi-label {
                font-size: 0.82rem;
                font-weight: 700;
                opacity: 0.8;
                margin-bottom: 6px;
            }
            .f1-kpi-value {
                font-size: 1.65rem;
                font-weight: 800;
                line-height: 1.2;
            }
            .f1-kpi-sub {
                font-size: 0.86rem;
                opacity: 0.88;
                margin-top: 6px;
                display: flex;
                align-items: center;
                flex-wrap: wrap;
                gap: 4px;
            }
            .f1-podium-card {
                border-radius: 12px;
                padding: 16px;
                text-align: center;
                background-color: var(--secondary-background-color);
                border-top: 5px solid #e10600;
                box-shadow: 0 4px 10px rgba(0, 0, 0, 0.12);
                height: 100%;
            }
            .f1-podium-first {
                margin-top: 0px;
                border-top-width: 6px;
            }
            .f1-podium-second {
                margin-top: 18px;
            }
            .f1-podium-third {
                margin-top: 28px;
            }
            .f1-podium-medal {
                font-size: 1.8rem;
                line-height: 1;
                margin-bottom: 6px;
            }
            .f1-podium-avatar {
                width: 72px;
                height: 72px;
                border-radius: 50%;
                object-fit: cover;
                margin: 6px auto 10px auto;
                border: 2px solid rgba(128, 128, 128, 0.3);
            }
            .f1-podium-driver {
                font-size: 1.15rem;
                font-weight: 800;
                margin-bottom: 4px;
            }
            .f1-podium-team {
                font-size: 0.88rem;
                opacity: 0.85;
                margin-bottom: 10px;
            }
            .f1-podium-time {
                font-size: 1.05rem;
                font-weight: 700;
                color: #e10600;
            }
            .f1-podium-pts {
                font-size: 0.85rem;
                opacity: 0.85;
                margin-top: 4px;
            }
            .f1-highlight-card {
                border-radius: 10px;
                padding: 14px 16px;
                background-color: var(--secondary-background-color);
                border-left: 5px solid #e10600;
                box-shadow: 0 2px 6px rgba(0, 0, 0, 0.08);
                height: 100%;
            }
            .f1-highlight-label {
                font-size: 0.82rem;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 0.03em;
                opacity: 0.78;
                margin-bottom: 6px;
            }
            .f1-highlight-value {
                font-size: 1.45rem;
                font-weight: 800;
                color: #e10600;
                margin-bottom: 6px;
            }
            .f1-highlight-driver {
                font-size: 0.96rem;
                font-weight: 700;
            }
            .f1-highlight-meta {
                font-size: 0.82rem;
                opacity: 0.75;
                margin-top: 2px;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )
