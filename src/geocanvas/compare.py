import math

import matplotlib.pyplot as plt
import numpy as np

from geocanvas.debug.prints import debug_layer
from geocanvas.layer import Layer
from geocanvas.utils import (
    apply_theme,
    build_cmap,
    ee_to_array,
    flatten_axes,
    hide_unused_axes,
)
from geocanvas.statistics import calculate_range

MAX_LAYERS = 4


def compare(
    layers: list[Layer],
    region,
    scale: int = 10,
    theme: str = "dark",
    figsize: tuple[int, int] | None = None,
    dpi: int = 150,
    debug: bool = True,
):
    if len(layers) == 0:
        raise ValueError("At least one layer is required.")

    if len(layers) > MAX_LAYERS:
        raise ValueError(f"geocanvas currently supports up to {MAX_LAYERS} layers.")

    apply_theme(theme)

    total = len(layers)

    if total == 1:
        rows, cols = 1, 1

    elif total == 2:
        rows, cols = 1, 2

    elif total == 3:
        rows, cols = 1, 3

    else:
        rows, cols = 2, 2

    if figsize is None:

        if total == 1:
            figsize = (12, 12)

        elif total == 2:
            figsize = (18, 9)

        elif total == 3:
            figsize = (24, 8)

        else:
            figsize = (16, 16)

    fig, axes = plt.subplots(
        rows,
        cols,
        figsize=figsize,
        dpi=dpi,
        constrained_layout=True,
    )

    axes = flatten_axes(axes)

    for ax, layer in zip(axes, layers):

        # if debug:
        #     debug_layer(layer)

        array = ee_to_array(
            image=layer.image,
            bands=layer.bands,
            region=region,
            scale=scale,
            norm=layer.norm,
        )

        if (
            layer.render_mode == "single"
            and layer.auto_range
            and (layer.vmin is None or layer.vmax is None)
        ):

            vmin, vmax = calculate_range(
                image=layer.image,
                band=layer.bands[0],
                region=region,
                scale=scale,
                percentiles=layer.stretch_percentiles,
            )

        else:

            vmin = layer.vmin
            vmax = layer.vmax

        cmap = build_cmap(layer.cmap)

        if layer.render_mode == "rgb":

            image = ax.imshow(
                array,
                interpolation="bilinear",
            )

        else:

            image = ax.imshow(
                array,
                cmap=cmap,
                vmin=vmin,
                vmax=vmax,
                interpolation="bilinear",
            )

        ax.set_title(
            layer.title,
            fontsize=15,
            fontweight="bold",
            pad=14,
        )

        ax.set_xticks([])
        ax.set_yticks([])

        should_show_colorbar = (
            layer.colorbar
            if layer.colorbar is not None
            else layer.render_mode == "single"
        )

        if should_show_colorbar and layer.render_mode == "single":

            cbar = fig.colorbar(
                image,
                ax=ax,
                fraction=0.045,
                pad=0.02,
            )

            cbar.outline.set_linewidth(1.2)

            cbar.ax.tick_params(
                labelsize=10,
                width=0.8,
            )

            label = layer.metadata.get(
                "colorbar_label",
                layer.title,
            )

            cbar.set_label(
                label,
                fontsize=11,
                labelpad=12,
            )

            cbar.ax.tick_params(labelsize=9)

    hide_unused_axes(axes, total)

    fig.patch.set_alpha(0)

    return fig, axes
