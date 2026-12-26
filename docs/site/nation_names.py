"""National teams' names in the page's language, for the Nations League's pages (the user to scope, 14 Dec 2026:
« oui, découpe par ligue »). The crawler names them in English (backend/highlights/teams.py, NATIONS); here their
FIFA code gives the country (country_names.json, from ICU, every language but French), with French and the four
British teams written out. Slugs keep the English names: the addresses do not move with the language.
"""
FIFA_ISO = {
    "ALB": "AL", "AND": "AD", "ARM": "AM", "AUT": "AT", "AZE": "AZ", "BEL": "BE", "BIH": "BA", "BLR": "BY",
    "BUL": "BG", "CRO": "HR", "CYP": "CY", "CZE": "CZ", "DEN": "DK", "ESP": "ES", "EST": "EE", "FIN": "FI",
    "FRA": "FR", "FRO": "FO", "GEO": "GE", "GER": "DE", "GIB": "GI", "GRE": "GR", "HUN": "HU", "IRL": "IE",
    "ISL": "IS", "ISR": "IL", "ITA": "IT", "KAZ": "KZ", "KOS": "XK", "LIE": "LI", "LTU": "LT", "LUX": "LU",
    "LVA": "LV", "MDA": "MD", "MKD": "MK", "MLT": "MT", "MNE": "ME", "NED": "NL", "NOR": "NO", "POL": "PL",
    "POR": "PT", "ROU": "RO", "SMR": "SM", "SRB": "RS", "SUI": "CH", "SVK": "SK", "SVN": "SI", "SWE": "SE",
    "TUR": "TR", "UKR": "UA",
    "BRU": "BN", "CAM": "KH", "IDN": "ID", "LAO": "LA", "MAS": "MY", "MYA": "MM", "PHI": "PH", "SGP": "SG",
    "THA": "TH", "TLS": "TL", "VIE": "VN",
}
FR = {
    "ALB": "Albanie", "AND": "Andorre", "ARM": "Arménie", "AUT": "Autriche", "AZE": "Azerbaïdjan", "BEL": "Belgique",
    "BIH": "Bosnie-Herzégovine", "BLR": "Biélorussie", "BUL": "Bulgarie", "CRO": "Croatie", "CYP": "Chypre",
    "CZE": "Tchéquie", "DEN": "Danemark", "ESP": "Espagne", "EST": "Estonie", "FIN": "Finlande", "FRA": "France",
    "FRO": "Îles Féroé", "GEO": "Géorgie", "GER": "Allemagne", "GIB": "Gibraltar", "GRE": "Grèce", "HUN": "Hongrie",
    "IRL": "Irlande", "ISL": "Islande", "ISR": "Israël", "ITA": "Italie", "KAZ": "Kazakhstan", "KOS": "Kosovo",
    "LIE": "Liechtenstein", "LTU": "Lituanie", "LUX": "Luxembourg", "LVA": "Lettonie", "MDA": "Moldavie",
    "MKD": "Macédoine du Nord", "MLT": "Malte", "MNE": "Monténégro", "NED": "Pays-Bas", "NOR": "Norvège",
    "POL": "Pologne", "POR": "Portugal", "ROU": "Roumanie", "SMR": "Saint-Marin", "SRB": "Serbie", "SUI": "Suisse",
    "SVK": "Slovaquie", "SVN": "Slovénie", "SWE": "Suède", "TUR": "Turquie", "UKR": "Ukraine",
    "BRU": "Brunei", "CAM": "Cambodge", "IDN": "Indonésie", "LAO": "Laos", "MAS": "Malaisie", "MYA": "Birmanie",
    "PHI": "Philippines", "SGP": "Singapour", "THA": "Thaïlande", "TLS": "Timor oriental", "VIE": "Vietnam",
}
# England, Scotland, Wales, Northern Ireland: no country code of their own.
BRITISH = {
    "fr": ("Angleterre", "Écosse", "Pays de Galles", "Irlande du Nord"),
    "en": ("England", "Scotland", "Wales", "Northern Ireland"),
    "es": ("Inglaterra", "Escocia", "Gales", "Irlanda del Norte"),
    "pt": ("Inglaterra", "Escócia", "País de Gales", "Irlanda do Norte"),
    "pt-br": ("Inglaterra", "Escócia", "País de Gales", "Irlanda do Norte"),
    "de": ("England", "Schottland", "Wales", "Nordirland"),
    "it": ("Inghilterra", "Scozia", "Galles", "Irlanda del Nord"),
    "nl": ("Engeland", "Schotland", "Wales", "Noord-Ierland"),
    "tr": ("İngiltere", "İskoçya", "Galler", "Kuzey İrlanda"),
    "ja": ("イングランド", "スコットランド", "ウェールズ", "北アイルランド"),
    "th": ("อังกฤษ", "สกอตแลนด์", "เวลส์", "ไอร์แลนด์เหนือ"),
    "vi": ("Anh", "Scotland", "Xứ Wales", "Bắc Ireland"),
    "el": ("Αγγλία", "Σκωτία", "Ουαλία", "Βόρεια Ιρλανδία"),
    "ar": ("إنجلترا", "اسكتلندا", "ويلز", "أيرلندا الشمالية"),
    "zh-hant": ("英格蘭", "蘇格蘭", "威爾斯", "北愛爾蘭"),
    "id": ("Inggris", "Skotlandia", "Wales", "Irlandia Utara"),
}


def nation_name(key: str, lang: str, country_names: dict, default: str) -> str:
    """"nations:ESP" -> "Espagne" on a French page; the crawler's English name when unknown."""
    code = key.rsplit(":", 1)[-1]
    if code in ("ENG", "SCO", "WAL", "NIR"):
        return BRITISH.get(lang, BRITISH["en"])[("ENG", "SCO", "WAL", "NIR").index(code)]
    if lang == "fr":
        return FR.get(code, default)
    return country_names.get(lang, {}).get(FIFA_ISO.get(code, ""), default)
