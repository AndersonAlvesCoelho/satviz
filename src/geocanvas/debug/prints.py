from geocanvas.layer import Layer


def debug_layer(layer: Layer) -> None:
    print("\n[geocanvas] Layer Debug")
    print(f"Title       : {layer.title}")
    print(f"Bands       : {layer.bands}")
    print(f"Render Mode : {layer.render_mode}")
    print(f"Cmap        : {layer.cmap}")
    print(f"Vmin        : {layer.vmin}")
    print(f"Vmax        : {layer.vmax}")
