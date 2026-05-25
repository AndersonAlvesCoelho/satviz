import ee
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

from satviz.utils import apply_theme


def _extract_timeseries(
    collection,
    band,
    region,
    scale,
    reducer,
):
    reducer_map = {
        "mean": ee.Reducer.mean(),
        "median": ee.Reducer.median(),
        "min": ee.Reducer.min(),
        "max": ee.Reducer.max(),
    }

    ee_reducer = reducer_map.get(
        reducer,
        ee.Reducer.mean(),
    )

    image_list = collection.toList(collection.size())

    size = collection.size().getInfo()

    records = []

    for index in range(size):

        image = ee.Image(image_list.get(index))

        stats = (
            image.select(band)
            .reduceRegion(
                reducer=ee_reducer,
                geometry=region,
                scale=scale,
                maxPixels=1e9,
            )
            .getInfo()
        )

        value = stats.get(band)

        date = ee.Date(image.get("system:time_start")).format("YYYY-MM-dd").getInfo()

        if value is not None:

            records.append(
                {
                    "date": date,
                    "value": value,
                }
            )

    return pd.DataFrame(records)


def timeseries(
    collection,
    band,
    region,
    scale: int = 30,
    reducer: str = "mean",
    figsize: tuple[int, int] = (12, 5),
    theme: str = "dark",
    linewidth: float = 2.5,
    marker: str = "o",
    markersize: int = 5,
    title: str | None = None,
):
    apply_theme(theme)

    df = _extract_timeseries(
        collection=collection,
        band=band,
        region=region,
        scale=scale,
        reducer=reducer,
    )

    if df.empty:
        raise ValueError("No valid temporal data found.")

    df["date"] = pd.to_datetime(df["date"])

    fig, ax = plt.subplots(
        figsize=figsize,
        constrained_layout=True,
    )

    ax.plot(
        df["date"],
        df["value"],
        linewidth=linewidth,
        marker=marker,
        markersize=markersize,
    )

    ax.set_title(
        title or f"{band.upper()} Time Series",
        fontsize=16,
        fontweight="bold",
        pad=14,
    )

    ax.set_xlabel(
        "Date",
        fontsize=12,
    )

    ax.set_ylabel(
        band.upper(),
        fontsize=12,
    )

    ax.grid(
        alpha=0.2,
        linestyle="--",
    )

    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m"))

    fig.autofmt_xdate()

    return fig, ax, df
