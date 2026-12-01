"""Testes unitários para resolução de nacionalidades e bandeiras."""

from projeto_f1.utils.nationalities import (
    format_flag_img_html,
    get_country_flag,
    get_country_flag_url,
    get_country_info,
    resolve_driver_nationality,
)


def test_get_country_info_known_and_unknown() -> None:
    """Verifica conversão de códigos FIA/ISO conhecidos, desconhecidos e nulos."""
    assert get_country_info("BRA") == ("🇧🇷", "Brasil")
    assert get_country_info("ned") == ("🇳🇱", "Holanda")
    assert get_country_info("MON") == ("🇲🇨", "Mônaco")
    assert get_country_info("XYZ") == ("🏳️", "XYZ")
    assert get_country_info(None) == ("🏳️", "Não informada")


def test_get_country_flag_and_flag_url() -> None:
    """Verifica retorno de emoji, URL PNG (FlagCDN) e tag HTML de bandeira."""
    assert get_country_flag("QAT") == "🇶🇦"
    assert get_country_flag("UAE") == "🇦🇪"
    assert get_country_flag(None) == "🏳️"

    assert get_country_flag_url("BRA") == "https://flagcdn.com/w40/br.png"
    assert get_country_flag_url("mon", width=20) == "https://flagcdn.com/w20/mc.png"
    assert get_country_flag_url("XYZ") is None
    assert get_country_flag_url(None) is None

    img_html = format_flag_img_html(
        "https://flagcdn.com/w40/br.png", alt="Brasil", width=22
    )
    assert '<img src="https://flagcdn.com/w40/br.png"' in img_html
    assert 'alt="Brasil"' in img_html
    assert 'width="22"' in img_html
    assert format_flag_img_html(None) == ""


def test_resolve_driver_nationality_explicit_code() -> None:
    """Prioriza o código de país explícito quando retornado pela OpenF1."""
    code, flag, name = resolve_driver_nationality(
        country_code="NED", full_name="Max Verstappen", name_acronym="VER"
    )
    assert code == "NED"
    assert flag == "🇳🇱"
    assert name == "Holanda"


def test_resolve_driver_nationality_fallback_by_full_name() -> None:
    """Resolve pilotos de 2025/2026 quando country_code retorna None."""
    code, flag, name = resolve_driver_nationality(
        country_code=None, full_name="Gabriel BORTOLETO", name_acronym="BOR"
    )
    assert code == "BRA"
    assert flag == "🇧🇷"
    assert name == "Brasil"

    code_ant, flag_ant, name_ant = resolve_driver_nationality(
        country_code=None, full_name="Kimi ANTONELLI", name_acronym="ANT"
    )
    assert code_ant == "ITA"
    assert flag_ant == "🇮🇹"
    assert name_ant == "Itália"


def test_resolve_driver_nationality_fallback_by_acronym() -> None:
    """Resolve pela sigla oficial quando o nome completo não está cadastrado."""
    code, flag, name = resolve_driver_nationality(
        country_code=None, full_name="Piloto Teste", name_acronym="COL"
    )
    assert code == "ARG"
    assert flag == "🇦🇷"
    assert name == "Argentina"


def test_resolve_driver_nationality_unknown_fallback() -> None:
    """Garante fallback seguro para piloto e código totalmente desconhecidos."""
    assert resolve_driver_nationality(
        country_code="ZZZ", full_name="Piloto X", name_acronym="XXX"
    ) == ("ZZZ", "🏳️", "ZZZ")
    assert resolve_driver_nationality(
        country_code=None, full_name="Desconhecido", name_acronym="UNK"
    ) == (None, "🏳️", "Não informada")
