from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class Layer:
    """
    Represents a visual raster layer.

    A layer encapsulates:
    - raster source
    - visual configuration
    - rendering semantics
    """

    image: Any

    bands: list[str]

    title: str = ""

    cmap: str | list[str] | None = None

    vmin: float | None = None

    vmax: float | None = None

    auto_range: bool = True

    stretch_percentiles: tuple[int, int] = (2, 98)

    norm: float = 3000.0

    colorbar: bool | None = None

    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def is_rgb(self) -> bool:
        return len(self.bands) > 1

    @property
    def render_mode(self) -> str:
        return "rgb" if self.is_rgb else "single"
