"""Mapeamento de nacionalidades, códigos FIA/ISO e bandeiras para pilotos e GPs."""

import html
import unicodedata

FLAGCDN_BASE_URL = "https://flagcdn.com"

# Mapeamento de códigos FIA / ISO 3166-1 alpha-3 para:
# (codigo_iso2, bandeira_emoji, nome_em_pt_br)
COUNTRY_CODE_INFO: dict[str, tuple[str, str, str]] = {
    "ARE": ("ae", "🇦🇪", "Emirados Árabes"),
    "ARG": ("ar", "🇦🇷", "Argentina"),
    "AUS": ("au", "🇦🇺", "Austrália"),
    "AUT": ("at", "🇦🇹", "Áustria"),
    "AZE": ("az", "🇦🇿", "Azerbaijão"),
    "BEL": ("be", "🇧🇪", "Bélgica"),
    "BHR": ("bh", "🇧🇭", "Bahrein"),
    "BRA": ("br", "🇧🇷", "Brasil"),
    "BRN": ("bh", "🇧🇭", "Bahrein"),
    "BUL": ("bg", "🇧🇬", "Bulgária"),
    "CAN": ("ca", "🇨🇦", "Canadá"),
    "CHE": ("ch", "🇨🇭", "Suíça"),
    "CHN": ("cn", "🇨🇳", "China"),
    "COL": ("co", "🇨🇴", "Colômbia"),
    "DEN": ("dk", "🇩🇰", "Dinamarca"),
    "DEU": ("de", "🇩🇪", "Alemanha"),
    "DNK": ("dk", "🇩🇰", "Dinamarca"),
    "ESP": ("es", "🇪🇸", "Espanha"),
    "EST": ("ee", "🇪🇪", "Estônia"),
    "FIN": ("fi", "🇫🇮", "Finlândia"),
    "FRA": ("fr", "🇫🇷", "França"),
    "GBR": ("gb", "🇬🇧", "Reino Unido"),
    "GER": ("de", "🇩🇪", "Alemanha"),
    "HUN": ("hu", "🇭🇺", "Hungria"),
    "IND": ("in", "🇮🇳", "Índia"),
    "IRL": ("ie", "🇮🇪", "Irlanda"),
    "ISR": ("il", "🇮🇱", "Israel"),
    "ITA": ("it", "🇮🇹", "Itália"),
    "JPN": ("jp", "🇯🇵", "Japão"),
    "KOR": ("kr", "🇰🇷", "Coreia do Sul"),
    "KSA": ("sa", "🇸🇦", "Arábia Saudita"),
    "MCO": ("mc", "🇲🇨", "Mônaco"),
    "MEX": ("mx", "🇲🇽", "México"),
    "MON": ("mc", "🇲🇨", "Mônaco"),
    "NED": ("nl", "🇳🇱", "Holanda"),
    "NLD": ("nl", "🇳🇱", "Holanda"),
    "NOR": ("no", "🇳🇴", "Noruega"),
    "NZL": ("nz", "🇳🇿", "Nova Zelândia"),
    "POL": ("pl", "🇵🇱", "Polônia"),
    "POR": ("pt", "🇵🇹", "Portugal"),
    "QAT": ("qa", "🇶🇦", "Catar"),
    "RSA": ("za", "🇿🇦", "África do Sul"),
    "SAU": ("sa", "🇸🇦", "Arábia Saudita"),
    "SGP": ("sg", "🇸🇬", "Singapura"),
    "SIN": ("sg", "🇸🇬", "Singapura"),
    "SUI": ("ch", "🇨🇭", "Suíça"),
    "SWE": ("se", "🇸🇪", "Suécia"),
    "THA": ("th", "🇹🇭", "Tailândia"),
    "UAE": ("ae", "🇦🇪", "Emirados Árabes"),
    "USA": ("us", "🇺🇸", "EUA"),
}

# Fallback por nome completo normalizado (OpenF1 retorna country_code=None em 2025/2026)
DRIVER_NAME_COUNTRY_CODE: dict[str, str] = {
    "alexander albon": "THA",
    "alexander dunne": "IRL",
    "andrea kimi antonelli": "ITA",
    "antonio fuoco": "ITA",
    "arthur leclerc": "MON",
    "arvid lindblad": "GBR",
    "ayumu iwasa": "JPN",
    "caio collet": "BRA",
    "carlos sainz": "ESP",
    "charles leclerc": "MON",
    "cian shields": "GBR",
    "colton herta": "USA",
    "daniel ricciardo": "AUS",
    "dino beganovic": "SWE",
    "esteban ocon": "FRA",
    "felipe drugovich": "BRA",
    "fernando alonso": "ESP",
    "franco colapinto": "ARG",
    "freddie slater": "GBR",
    "frederik vesti": "DEN",
    "gabriel bortoleto": "BRA",
    "gabriele mini": "ITA",
    "george russell": "GBR",
    "guanyu zhou": "CHN",
    "isack hadjar": "FRA",
    "jack doohan": "AUS",
    "jak crawford": "USA",
    "jake dennis": "GBR",
    "kevin magnussen": "DEN",
    "kimi antonelli": "ITA",
    "lance stroll": "CAN",
    "lando norris": "GBR",
    "leonardo fornaroli": "ITA",
    "lewis hamilton": "GBR",
    "liam lawson": "NZL",
    "logan sargeant": "USA",
    "luke browning": "GBR",
    "max verstappen": "NED",
    "nico hulkenberg": "GER",
    "nikola tsolov": "BUL",
    "nyck de vries": "NED",
    "oliver bearman": "GBR",
    "oscar piastri": "AUS",
    "patricio o'ward": "MEX",
    "paul aron": "EST",
    "pierre gasly": "FRA",
    "rafael camara": "BRA",
    "robert shwartzman": "ISR",
    "ryo hirakawa": "JPN",
    "sergio perez": "MEX",
    "theo pourchaire": "FRA",
    "valtteri bottas": "FIN",
    "victor martins": "FRA",
    "yuki tsunoda": "JPN",
    "zak o'sullivan": "GBR",
    "zhou guanyu": "CHN",
}

# Fallback secundário por sigla oficial de 3 letras (FIA)
DRIVER_ACRONYM_COUNTRY_CODE: dict[str, str] = {
    "ALB": "THA",
    "ALO": "ESP",
    "ANT": "ITA",
    "ARO": "EST",
    "BEA": "GBR",
    "BEG": "SWE",
    "BOR": "BRA",
    "BOT": "FIN",
    "BRO": "GBR",
    "CAM": "BRA",
    "COL": "ARG",
    "CRA": "USA",
    "DEV": "NED",
    "DOO": "AUS",
    "DRU": "BRA",
    "DUN": "IRL",
    "FOR": "ITA",
    "FUO": "ITA",
    "GAS": "FRA",
    "HAD": "FRA",
    "HAM": "GBR",
    "HER": "USA",
    "HIR": "JPN",
    "HUL": "GER",
    "IWA": "JPN",
    "LAW": "NZL",
    "LEC": "MON",
    "LEL": "MON",
    "LIN": "GBR",
    "MAG": "DEN",
    "MAR": "FRA",
    "MIN": "ITA",
    "NOR": "GBR",
    "OCO": "FRA",
    "OWA": "MEX",
    "PER": "MEX",
    "PIA": "AUS",
    "POU": "FRA",
    "RIC": "AUS",
    "RUS": "GBR",
    "SAI": "ESP",
    "SAR": "USA",
    "SHI": "GBR",
    "SHW": "ISR",
    "SLA": "GBR",
    "STR": "CAN",
    "TSO": "BUL",
    "TSU": "JPN",
    "VER": "NED",
    "VES": "DEN",
    "ZHO": "CHN",
}


def _normalize_text(value: str) -> str:
    """Remove acentos e normaliza espaços e caixa para comparação segura."""
    decomposed = unicodedata.normalize("NFKD", value)
    ascii_only = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return " ".join(ascii_only.lower().split())


def get_country_info(country_code: str | None) -> tuple[str, str]:
    """Retorna (bandeira_emoji, nome_em_pt_br) para um código de país FIA/ISO."""
    if not country_code:
        return ("🏳️", "Não informada")
    code = country_code.strip().upper()
    if code in COUNTRY_CODE_INFO:
        _, flag, name = COUNTRY_CODE_INFO[code]
        return (flag, name)
    return ("🏳️", code)


def get_country_flag(country_code: str | None) -> str:
    """Retorna apenas o emoji da bandeira para um código de país."""
    flag, _ = get_country_info(country_code)
    return flag


def get_country_flag_url(country_code: str | None, width: int = 40) -> str | None:
    """Retorna a URL PNG da bandeira (FlagCDN) para renderização fiel em Windows/Web."""
    if not country_code:
        return None
    code = country_code.strip().upper()
    info = COUNTRY_CODE_INFO.get(code)
    if info is None:
        return None
    iso2, _, _ = info
    return f"{FLAGCDN_BASE_URL}/w{width}/{iso2}.png"


def format_flag_img_html(flag_url: str | None, alt: str = "", width: int = 22) -> str:
    """Gera tag HTML <img> inline para exibir a bandeira gráfica ao lado de nomes."""
    if not flag_url:
        return ""
    safe_url = html.escape(flag_url, quote=True)
    safe_alt = html.escape(alt, quote=True)
    return (
        f'<img src="{safe_url}" alt="{safe_alt}" width="{width}" '
        'style="vertical-align: middle; border-radius: 2px; '
        'box-shadow: 0 0 2px rgba(0, 0, 0, 0.35); margin-right: 6px;" />'
    )


def resolve_driver_nationality(
    country_code: str | None = None,
    full_name: str | None = None,
    name_acronym: str | None = None,
) -> tuple[str | None, str, str]:
    """Resolve (codigo_pais, bandeira, nome_pais) para um piloto.

    Prioridade:
    1. Código de país explícito retornado pela OpenF1 (se válido).
    2. Registro curado por nome completo do piloto.
    3. Registro curado pela sigla oficial de 3 letras.
    """
    if country_code:
        cleaned = country_code.strip().upper()
        if cleaned in COUNTRY_CODE_INFO:
            _, flag, country_name = COUNTRY_CODE_INFO[cleaned]
            return cleaned, flag, country_name

    if full_name:
        normalized_name = _normalize_text(full_name)
        matched_code = DRIVER_NAME_COUNTRY_CODE.get(normalized_name)
        if matched_code and matched_code in COUNTRY_CODE_INFO:
            _, flag, country_name = COUNTRY_CODE_INFO[matched_code]
            return matched_code, flag, country_name

    if name_acronym:
        cleaned_acronym = name_acronym.strip().upper()
        matched_code = DRIVER_ACRONYM_COUNTRY_CODE.get(cleaned_acronym)
        if matched_code and matched_code in COUNTRY_CODE_INFO:
            _, flag, country_name = COUNTRY_CODE_INFO[matched_code]
            return matched_code, flag, country_name

    if country_code and country_code.strip():
        cleaned = country_code.strip().upper()
        return cleaned, "🏳️", cleaned

    return None, "🏳️", "Não informada"
