import matplotlib.pyplot as plt
import numpy as np

from geocanvas.layer import Layer
from geocanvas.utils import apply_theme

DEFAULT_COLORS = [
    "limegreen",
    "deepskyblue",
    "orange",
    "magenta",
]


def _extract_band_values(
    image,
    band,
    region,
    scale,
    num_pixels,
):
    data = (
        image.select(band)
        .sample(
            region=region,
            scale=scale,
            numPixels=num_pixels,
        )
        .aggregate_array(band)
        .getInfo()
    )

    values = np.asarray(data, dtype=float)

    values = values[~np.isnan(values)]

    return values


def _build_statistics(values):
    return {
        "mean": np.mean(values),
        "std": np.std(values),
        "min": np.min(values),
        "max": np.max(values),
        "p2": np.percentile(values, 2),
        "p98": np.percentile(values, 98),
    }


def histogram(
    layers: list[Layer],
    region,
    scale: int = 30,
    bins: int = 40,
    num_pixels: int = 5000,
    figsize: tuple[int, int] = (12, 6),
    theme: str = "dark",
    alpha: float = 0.45,
    density: bool = False,
    kde: bool = False,
    show_mean: bool = True,
    show_percentiles: bool = True,
    show_statistics: bool = True,
):
    if len(layers) == 0:
        raise ValueError("At least one layer is required.")

    apply_theme(theme)

    fig, ax = plt.subplots(
        figsize=figsize,
        constrained_layout=True,
    )

    statistics_text = []

    for index, layer in enumerate(layers):

        if layer.render_mode != "single":
            raise ValueError("Histogram only supports single-band layers.")

        band = layer.bands[0]

        values = _extract_band_values(
            image=layer.image,
            band=band,
            region=region,
            scale=scale,
            num_pixels=num_pixels,
        )

        stats = _build_statistics(values)

        color = DEFAULT_COLORS[index % len(DEFAULT_COLORS)]

        ax.hist(
            values,
            bins=bins,
            alpha=alpha,
            density=density,
            label=layer.title or band,
            color=color,
        )

        if kde:

            try:
                from scipy.stats import gaussian_kde

                kde_curve = gaussian_kde(values)

                x = np.linspace(
                    values.min(),
                    values.max(),
                    500,
                )

                y = kde_curve(x)

                ax.plot(
                    x,
                    y,
                    linewidth=2.2,
                    color=color,
                )

            except ImportError:

                print("[geocanvas] scipy not installed. " "KDE disabled.")

        if show_mean:

            ax.axvline(
                stats["mean"],
                linestyle="--",
                linewidth=2,
                color=color,
                alpha=0.9,
            )

        if show_percentiles:

            ax.axvline(
                stats["p2"],
                linestyle=":",
                linewidth=1.6,
                color=color,
                alpha=0.8,
            )

            ax.axvline(
                stats["p98"],
                linestyle=":",
                linewidth=1.6,
                color=color,
                alpha=0.8,
            )

        if show_statistics:

            statistics_text.append(
                (
                    f"{layer.title}\n"
                    f"Mean: {stats['mean']:.3f}\n"
                    f"Std: {stats['std']:.3f}\n"
                    f"P2: {stats['p2']:.3f}\n"
                    f"P98: {stats['p98']:.3f}"
                )
            )

    ax.set_title(
        "Spectral Distribution",
        fontsize=16,
        fontweight="bold",
        pad=14,
    )

    ax.set_xlabel(
        "Pixel Value",
        fontsize=12,
    )

    ax.set_ylabel(
        "Frequency",
        fontsize=12,
    )

    ax.grid(
        alpha=0.15,
        linestyle="--",
    )

    ax.legend()

    if show_statistics:

        stats_block = "\n\n".join(statistics_text)

        ax.text(
            1.02,
            1.0,
            stats_block,
            transform=ax.transAxes,
            fontsize=10,
            verticalalignment="top",
            bbox={
                "boxstyle": "round",
                "facecolor": "black",
                "alpha": 0.4,
                "edgecolor": "white",
            },
        )

    return fig, ax
