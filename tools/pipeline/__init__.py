"""Pet Shop Tycoon asset pipeline.

Deterministic, offline, zero-API asset generation:

    svgkit   author vector geometry carrying colour + height + material
    raster   rasterise each document three times (albedo / height / material)
    shade    differentiate height into normals and run a real shading model
    palette  the single colour and lighting authority for the whole project

See docs/ART_BIBLE.md for the art direction these modules implement.
"""

__all__ = ['palette', 'svgkit', 'raster', 'shade']
