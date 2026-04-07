import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import seaborn as sns

sns.set(style="whitegrid")

COLOR_MAP = {"Positivo": "green", "Neutro": "gray", "Negativo": "red"}


def fig_panel_principal(
    df: pd.DataFrame,
    proporciones: pd.Series,
    sent_kw: pd.DataFrame,
    titulo: str,
    fecha_inicio: str,
    fecha_fin: str,
) -> plt.Figure:
    """Panel 2×2: histograma, evolución diaria, barras por categoría y por keyword."""
    fig = plt.figure(figsize=(13, 9))
    gs  = gridspec.GridSpec(2, 2, figure=fig, height_ratios=[2.1, 1.9])

    plt.suptitle(
        f"Análisis de Sentimiento – {titulo}\n({fecha_inicio} → {fecha_fin})",
        fontsize=14, fontweight="bold",
    )

    # ── (1) Histograma ─────────────────────────────────────────
    ax1 = fig.add_subplot(gs[0, :])
    sns.histplot(df["sentimiento"], bins=20, kde=True, color="skyblue", ax=ax1)
    ax1.axvline(0, color="gray", linestyle="--", linewidth=1)
    ax1.set_title("Distribución General de Sentimiento (VADER)", fontsize=12)
    ax1.set_xlabel("Puntuación de Sentimiento")
    ax1.set_ylabel("Frecuencia")
    ax1.text(
        0.02, 0.95,
        f"Media global: {df['sentimiento'].mean():.2f}\n"
        f"Titulares: {len(df)}",
        transform=ax1.transAxes, fontsize=10,
        bbox=dict(boxstyle="round,pad=0.3", facecolor="white", edgecolor="gray", alpha=0.8),
        ha="left", va="top",
    )

    # ── (2) Proporción por categoría ───────────────────────────
    ax2 = fig.add_subplot(gs[1, 0])
    colors = [COLOR_MAP.get(c, "steelblue") for c in proporciones.index]
    sns.barplot(
        y=proporciones.index, x=proporciones.values,
        hue=proporciones.index, palette=colors,
        legend=False, ax=ax2,
    )
    ax2.set_title("Proporción por Categoría", fontsize=12)
    ax2.set_xlabel("Porcentaje (%)")
    ax2.set_ylabel("")
    for i, v in enumerate(proporciones.values):
        ax2.text(v + 0.5, i, f"{v:.1f}%", va="center", fontweight="bold")

    # ── (3) Sentimiento por keyword ────────────────────────────
    ax3 = fig.add_subplot(gs[1, 1])
    sns.barplot(
        data=sent_kw, y="keyword", x="sentimiento",
        hue="keyword", palette="coolwarm",
        legend=False, ax=ax3,
    )
    ax3.set_title("Sentimiento Medio por Keyword", fontsize=12)
    ax3.set_xlabel("Puntuación Media (VADER)")
    ax3.set_ylabel("")
    for i, (val, _) in enumerate(zip(sent_kw["sentimiento"], sent_kw["keyword"])):
        ax3.text(val + 0.002, i, f"{val:.2f}", va="center", fontweight="bold")

    plt.tight_layout(rect=[0, 0, 1, 0.92], h_pad=2.0, w_pad=2.5)
    return fig


def fig_evolucion_diaria(sent_dia: pd.DataFrame) -> plt.Figure:
    """Línea de sentimiento medio por día."""
    fig, ax = plt.subplots(figsize=(11, 3))
    ax.plot(sent_dia["date"], sent_dia["media_diaria"],
            marker="o", color="steelblue", linewidth=1.8)
    ax.axhline(0, color="gray", linestyle="--", linewidth=0.9)
    ax.fill_between(
        sent_dia["date"], sent_dia["media_diaria"], 0,
        where=sent_dia["media_diaria"] > 0, color="green", alpha=0.2,
    )
    ax.fill_between(
        sent_dia["date"], sent_dia["media_diaria"], 0,
        where=sent_dia["media_diaria"] < 0, color="red", alpha=0.2,
    )
    ax.set_title("Evolución Diaria del Sentimiento Medio", fontsize=12, fontweight="bold")
    ax.set_xlabel("Fecha")
    ax.set_ylabel("Sentimiento Medio")
    ax.grid(alpha=0.3)
    fig.tight_layout()
    return fig
