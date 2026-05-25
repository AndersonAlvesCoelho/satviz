import ee


def calculate_range(
    image,
    band,
    region,
    scale,
    percentiles=(2, 98),
):
    """
    Calculates visualization range using percentiles.
    """

    p_min, p_max = percentiles

    stats = (
        image.select(band)
        .reduceRegion(
            reducer=ee.Reducer.percentile([p_min, p_max]),
            geometry=region,
            scale=scale,
            maxPixels=1e9,
        )
        .getInfo()
    )

    return (
        stats.get(f"{band}_p{p_min}"),
        stats.get(f"{band}_p{p_max}"),
    )
