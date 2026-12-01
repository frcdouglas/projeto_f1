"""Testes unitários para construtores de tabelas e gráficos da UI."""

from projeto_f1.domain.analytics import (
    ChampionshipStandingRow,
    DriverFastestLapCount,
    DriverIdentity,
    GrandPrixWinnerRow,
    RaceClassificationRow,
    SeasonFastestLapRow,
)
from projeto_f1.ui.builders import (
    build_championship_top5_df,
    build_fastest_lap_ranking_df,
    build_fastest_laps_df,
    build_gp_winners_df,
    build_race_classification_df,
    build_season_points_chart_data,
)


def _sample_identity() -> DriverIdentity:
    return DriverIdentity(
        driver_number=5,
        full_name="Gabriel BORTOLETO",
        name_acronym="BOR",
        team_name="Audi",
        team_colour="#C0C0C0",
        country_code="BRA",
        nationality_flag="🇧🇷",
        nationality_flag_url="https://flagcdn.com/w40/br.png",
        nationality_name="Brasil",
    )


def test_build_race_classification_and_top5_dfs() -> None:
    """Valida colunas obrigatórias com bandeira ao lado do nome e nacionalidade."""
    identity = _sample_identity()
    race_df = build_race_classification_df(
        [
            RaceClassificationRow(
                position=1,
                position_display="1º",
                driver=identity,
                grid_position=5,
                grid_display="P5",
                positions_gained=4,
                positions_gained_display="+4",
                time_or_gap="1:23:58.209",
                points=25.0,
                status="Finalizou",
            )
        ]
    )
    assert list(race_df.columns) == [
        "Posição",
        "Piloto",
        "Bandeira",
        "Nacionalidade",
        "Equipe",
        "Largada",
        "Posições Ganhas",
        "Tempo / Diferença",
        "Pontos",
        "Situação",
    ]
    assert race_df.iloc[0]["Bandeira"] == "https://flagcdn.com/w40/br.png"
    assert race_df.iloc[0]["Nacionalidade"] == "Brasil"
    assert race_df.iloc[0]["Pontos"] == "25"

    top5_df = build_championship_top5_df(
        [ChampionshipStandingRow(position=1, driver=identity, points=150.0)]
    )
    assert list(top5_df.columns) == [
        "Posição",
        "Piloto",
        "Bandeira",
        "Nacionalidade",
        "Equipe",
        "Pontos",
    ]
    assert top5_df.iloc[0]["Posição"] == "1º"
    assert top5_df.iloc[0]["Bandeira"] == "https://flagcdn.com/w40/br.png"


def test_build_season_chart_and_gp_winners_df() -> None:
    """Valida bandeira gráfica, rótulo branco (#FFFFFF) e tabela de vencedores."""
    identity = _sample_identity()
    standings = [ChampionshipStandingRow(position=1, driver=identity, points=150.0)]
    chart_df, spec = build_season_points_chart_data(standings)

    assert chart_df.iloc[0]["PilotoLabel"] == "BOR"
    assert chart_df.iloc[0]["BandeiraUrl"] == "https://flagcdn.com/w40/br.png"
    assert chart_df.iloc[0]["Cor"] == "#C0C0C0"
    assert chart_df.iloc[0]["PontosLabel"] == "150"

    assert len(spec["layer"]) == 3
    bar_layer, flag_layer, text_layer = spec["layer"]
    assert bar_layer["encoding"]["y"]["sort"] == ["BOR"]
    assert flag_layer["mark"]["type"] == "image"
    assert flag_layer["encoding"]["url"]["field"] == "BandeiraUrl"
    assert text_layer["mark"]["type"] == "text"
    assert text_layer["mark"]["color"] == "#FFFFFF"

    winners_df = build_gp_winners_df(
        [
            GrandPrixWinnerRow(
                meeting_key=1299,
                gp_name="São Paulo Grand Prix",
                date_display="08/11/2026",
                date_sort="2026-11-08",
                winner=identity,
            )
        ]
    )
    assert list(winners_df.columns) == [
        "GP",
        "Data",
        "Vencedor",
        "Bandeira",
        "Nacionalidade",
        "Equipe",
    ]
    assert winners_df.iloc[0]["Vencedor"] == "Gabriel BORTOLETO"
    assert winners_df.iloc[0]["Bandeira"] == "https://flagcdn.com/w40/br.png"


def test_build_fastest_laps_and_ranking_dfs() -> None:
    """Valida colunas com bandeira nas tabelas de voltas mais rápidas e ranking."""
    identity = _sample_identity()
    rows = [
        SeasonFastestLapRow(
            meeting_key=1299,
            session_key=11412,
            gp_name="São Paulo Grand Prix",
            gp_date="08/11/2026",
            session_category="GP (Corrida)",
            session_name="GP (Corrida)",
            driver=identity,
            lap_duration=72.584,
            formatted_time="1:12.584",
            lap_number=60,
        )
    ]

    gp_df = build_fastest_laps_df(rows, include_session_column=False)
    assert list(gp_df.columns) == [
        "GP",
        "Piloto",
        "Bandeira",
        "Nacionalidade",
        "Equipe",
        "Tempo de Volta",
    ]

    mixed_df = build_fastest_laps_df(rows, include_session_column=True)
    assert list(mixed_df.columns) == [
        "GP",
        "Sessão",
        "Piloto",
        "Bandeira",
        "Nacionalidade",
        "Equipe",
        "Tempo de Volta",
    ]

    ranking_df = build_fastest_lap_ranking_df(
        [DriverFastestLapCount(driver=identity, count=3)]
    )
    assert list(ranking_df.columns) == [
        "Piloto",
        "Bandeira",
        "Nacionalidade",
        "Equipe",
        "Voltas Mais Rápidas",
    ]
    assert ranking_df.iloc[0]["Voltas Mais Rápidas"] == 3
