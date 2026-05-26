from io import BytesIO

import geemap
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap


def apply_theme(theme: str = "dark") -> None:
    if theme == "dark":
        plt.style.use("dark_background")
    else:
        plt.style.use("default")


def build_cmap(cmap):
    if isinstance(cmap, list):
        return LinearSegmentedColormap.from_list(
            "geocanvas_custom",
            cmap,
        )

    return cmap


def ee_to_array(
    image,
    bands,
    region,
    scale,
    norm,
):
    array = geemap.ee_to_numpy(
        image.select(bands),
        region=region,
        scale=scale,
    )

    if len(bands) > 1:
        array = array.astype("float32")

        p2 = np.nanpercentile(array, 2)
        p98 = np.nanpercentile(array, 98)

        array = (array - p2) / (p98 - p2)

        return np.clip(array, 0, 1)

    return np.ma.masked_where(
        (array == 0) | np.isnan(array),
        array,
    )


def hide_unused_axes(axes, used):
    for ax in axes[used:]:
        ax.remove()


def flatten_axes(axes):
    if isinstance(axes, np.ndarray):
        return axes.flatten()

    return np.array([axes])
