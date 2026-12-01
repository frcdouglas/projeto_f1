"""Construtores puros de DataFrames e especificações gráficas para as 3 páginas."""

from typing import Any

import pandas as pd

from projeto_f1.domain.analytics import (
    ChampionshipStandingRow,
    DriverFastestLapCount,
    GrandPrixWinnerRow,
    RaceClassificationRow,
    SeasonFastestLapRow,
)
from projeto_f1.processing.formatters import format_points


def build_race_classification_df(
    classification: list[RaceClassificationRow],
) -> pd.DataFrame:
    """Constrói DataFrame da tabela de classificação da última corrida."""
    rows = [
        {
            "Posição": row.position_display,
            "Piloto": row.driver.full_name,
            "Bandeira": row.driver.nationality_flag_url,
            "Nacionalidade": row.driver.nationality_name,
            "Equipe": row.driver.team_name,
            "Largada": row.grid_display,
            "Posições Ganhas": row.positions_gained_display,
            "Tempo / Diferença": row.time_or_gap,
            "Pontos": format_points(row.points),
            "Situação": row.status,
        }
        for row in classification
    ]
    return pd.DataFrame(rows)


def build_championship_top5_df(
    standings: list[ChampionshipStandingRow],
) -> pd.DataFrame:
    """Constrói DataFrame da tabela Top 5 do campeonato de pilotos."""
    rows = [
        {
            "Posição": f"{row.position}º",
            "Piloto": row.driver.full_name,
            "Bandeira": row.driver.nationality_flag_url,
            "Nacionalidade": row.driver.nationality_name,
            "Equipe": row.driver.team_name,
            "Pontos": format_points(row.points),
        }
        for row in standings
    ]
    return pd.DataFrame(rows)


def build_season_points_chart_data(
    standings: list[ChampionshipStandingRow],
) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Constrói DataFrame e spec Vega-Lite do gráfico de pontuação da temporada.

    Exibe sigla abreviada do piloto com bandeira gráfica da nacionalidade ao lado,
    barras coloridas pela equipe oficial e rótulos de dados em branco (#FFFFFF).
    """
    rows = [
        {
            "PilotoLabel": row.driver.name_acronym,
            "BandeiraUrl": row.driver.nationality_flag_url,
            "Piloto": row.driver.full_name,
            "Nacionalidade": row.driver.nationality_name,
            "Equipe": row.driver.team_name,
            "Cor": row.driver.team_colour or "#E10600",
            "Pontos": row.points,
            "PontosLabel": format_points(row.points),
            "Posição": f"{row.position}º",
        }
        for row in standings
    ]
    df = pd.DataFrame(rows)
    ordered_labels = [row["PilotoLabel"] for row in rows]
    max_points = max((float(row["Pontos"]) for row in rows), default=0.0)
    x_domain_max = max(max_points * 1.15, 10.0)

    chart_height = max(380, len(rows) * 28)
    spec: dict[str, Any] = {
        "height": chart_height,
        "padding": {"left": 8, "right": 32, "top": 8, "bottom": 8},
        "layer": [
            {
                "mark": {"type": "bar", "cornerRadiusEnd": 4},
                "encoding": {
                    "y": {
                        "field": "PilotoLabel",
                        "type": "nominal",
                        "sort": ordered_labels,
                        "title": None,
                        "axis": {
                            "labelFontSize": 12,
                            "labelFontWeight": "bold",
                            "labelPadding": 34,
                            "labelLimit": 120,
                        },
                    },
                    "x": {
                        "field": "Pontos",
                        "type": "quantitative",
                        "title": "Pontos no Campeonato",
                        "scale": {"domain": [0, x_domain_max]},
                    },
                    "color": {
                        "field": "Cor",
                        "type": "nominal",
                        "scale": None,
                        "legend": None,
                    },
                    "tooltip": [
                        {"field": "Posição", "type": "nominal", "title": "Posição"},
                        {"field": "Piloto", "type": "nominal", "title": "Piloto"},
                        {
                            "field": "Nacionalidade",
                            "type": "nominal",
                            "title": "Nacionalidade",
                        },
                        {"field": "Equipe", "type": "nominal", "title": "Equipe"},
                        {"field": "Pontos", "type": "quantitative", "title": "Pontos"},
                    ],
                },
            },
            {
                "mark": {
                    "type": "image",
                    "width": 20,
                    "height": 14,
                    "clip": False,
                },
                "encoding": {
                    "y": {
                        "field": "PilotoLabel",
                        "type": "nominal",
                        "sort": ordered_labels,
                    },
                    "x": {"value": -17},
                    "url": {"field": "BandeiraUrl", "type": "nominal"},
                },
            },
            {
                "mark": {
                    "type": "text",
                    "align": "left",
                    "baseline": "middle",
                    "dx": 6,
                    "fontSize": 12,
                    "fontWeight": "bold",
                    "color": "#FFFFFF",
                },
                "encoding": {
                    "y": {
                        "field": "PilotoLabel",
                        "type": "nominal",
                        "sort": ordered_labels,
                    },
                    "x": {"field": "Pontos", "type": "quantitative"},
                    "text": {"field": "PontosLabel", "type": "nominal"},
                },
            },
        ],
    }
    return df, spec


def build_gp_winners_df(gp_winners: list[GrandPrixWinnerRow]) -> pd.DataFrame:
    """Constrói DataFrame da tabela de vencedores por GP na temporada."""
    rows = [
        {
            "GP": row.gp_name,
            "Data": row.date_display,
            "Vencedor": row.winner.full_name,
            "Bandeira": row.winner.nationality_flag_url,
            "Nacionalidade": row.winner.nationality_name,
            "Equipe": row.winner.team_name,
        }
        for row in gp_winners
    ]
    return pd.DataFrame(rows)


def build_fastest_lap_ranking_df(
    driver_counts: list[DriverFastestLapCount],
) -> pd.DataFrame:
    """Constrói DataFrame do ranking de pilotos por quantidade de voltas rápidas."""
    rows = [
        {
            "Piloto": item.driver.full_name,
            "Bandeira": item.driver.nationality_flag_url,
            "Nacionalidade": item.driver.nationality_name,
            "Equipe": item.driver.team_name,
            "Voltas Mais Rápidas": item.count,
        }
        for item in driver_counts
    ]
    return pd.DataFrame(rows)


def build_fastest_laps_df(
    rows: list[SeasonFastestLapRow], include_session_column: bool = False
) -> pd.DataFrame:
    """Constrói DataFrame da tabela de voltas mais rápidas da temporada."""
    table_rows: list[dict[str, str | None]] = []
    for row in rows:
        item: dict[str, str | None] = {"GP": row.gp_name}
        if include_session_column:
            item["Sessão"] = row.session_name
        item["Piloto"] = row.driver.full_name
        item["Bandeira"] = row.driver.nationality_flag_url
        item["Nacionalidade"] = row.driver.nationality_name
        item["Equipe"] = row.driver.team_name
        item["Tempo de Volta"] = row.formatted_time
        table_rows.append(item)
    return pd.DataFrame(table_rows)
