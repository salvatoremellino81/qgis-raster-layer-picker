"""
Raster Layer Picker — QGIS Plugin
Click on the map to identify and select among overlapping raster layers.
"""


def classFactory(iface):
    """Entry point required by QGIS Plugin Manager."""
    from .plugin import RasterLayerPickerPlugin
    return RasterLayerPickerPlugin(iface)
