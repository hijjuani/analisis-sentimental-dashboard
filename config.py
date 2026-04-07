# ─────────────────────────────────────────────
#  Configuración del analizador de sentimiento
# ─────────────────────────────────────────────

# API Key de NewsAPI (https://newsapi.org)
API_KEY = "26d19361916f459eac75c6d0abe21104"

# Opciones predeterminadas del sidebar
DEFAULT_KEYWORDS  = ["Bitcoin", "BTC", "Ethereum", "ETH"]
DEFAULT_TITULO    = "Bitcoin y Ethereum"
DEFAULT_DIAS      = 3

DIAS_OPCIONES     = [1, 3, 7, 14, 30]
IDIOMAS           = {"Inglés": "en", "Español": "es", "Francés": "fr"}
MAX_ARTICULOS     = 100   # límite por keyword en NewsAPI free tier

# Umbrales VADER para clasificación de categorías
UMBRAL_POSITIVO   =  0.05
UMBRAL_NEGATIVO   = -0.05
