import pandas as pd
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer

from config import UMBRAL_POSITIVO, UMBRAL_NEGATIVO

nltk.download("vader_lexicon", quiet=True)
_sia = SentimentIntensityAnalyzer()


def aplicar_vader(df: pd.DataFrame) -> pd.DataFrame:
    """
    Agrega columnas 'sentimiento' (score VADER compound) y 'categoria'
    al DataFrame. Filtra titulares con score == 0 (sin señal).

    El score compound de VADER va de -1 (muy negativo) a +1 (muy positivo).
    """
    df = df.copy()
    df["sentimiento"] = df["title"].apply(_score_vader)
    df = df[df["sentimiento"].notna()].copy()
    df["sentimiento"] = df["sentimiento"].round(2)
    df = df[df["sentimiento"] != 0].reset_index(drop=True)
    df["categoria"] = df["sentimiento"].apply(_clasificar)
    return df


def _score_vader(text: str) -> float | None:
    try:
        return _sia.polarity_scores(text)["compound"]
    except Exception:
        return None


def _clasificar(score: float) -> str:
    if score > UMBRAL_POSITIVO:
        return "Positivo"
    elif score < UMBRAL_NEGATIVO:
        return "Negativo"
    else:
        return "Neutro"


def resumen_estadistico(df: pd.DataFrame) -> dict:
    """Métricas rápidas para las tarjetas del dashboard."""
    return {
        "media":       df["sentimiento"].mean(),
        "mediana":     df["sentimiento"].median(),
        "std":         df["sentimiento"].std(),
        "n_titulares": len(df),
    }


def proporciones_categoria(df: pd.DataFrame) -> pd.Series:
    return df["categoria"].value_counts(normalize=True) * 100


def sentimiento_por_keyword(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("keyword")["sentimiento"]
        .mean()
        .reset_index()
        .sort_values("sentimiento", ascending=True)
    )


def sentimiento_por_dia(df: pd.DataFrame) -> pd.DataFrame:
    return (
        df.groupby("date")["sentimiento"]
        .mean()
        .reset_index()
        .rename(columns={"sentimiento": "media_diaria"})
    )
