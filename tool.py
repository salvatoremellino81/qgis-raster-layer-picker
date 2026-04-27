"""
Raster Layer Picker — Map Tool
Samples every visible raster at the clicked point and lets the user
choose among those with valid (non-NoData) pixel values.
"""

import math
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QInputDialog
from qgis.gui import QgsMapTool
from qgis.core import (
    QgsProject,
    QgsRasterLayer,
    QgsCoordinateTransform,
    QgsPointXY,
)


class RasterLayerPicker(QgsMapTool):
    """Interactive map tool that samples every visible raster at the
    clicked point and lets the user choose among those with valid data."""

    def __init__(self, iface, band: int = 1):
        super().__init__(iface.mapCanvas())
        self.iface = iface
        self.canvas = iface.mapCanvas()
        self.band = band
        self.setCursor(Qt.CrossCursor)

    # ----- internal helpers ------------------------------------------------

    def _to_layer_crs(self, layer, point_map: QgsPointXY) -> QgsPointXY:
        """Reproject a map-canvas point into the layer's own CRS."""
        transform = QgsCoordinateTransform(
            self.canvas.mapSettings().destinationCrs(),
            layer.crs(),
            QgsProject.instance(),
        )
        return transform.transform(point_map)

    def _sample(self, layer: QgsRasterLayer, point_layer: QgsPointXY):
        """Return the pixel value at *point_layer*, or ``None`` when the
        value is missing, NoData, NaN, or outside the layer extent."""
        if not layer.extent().contains(point_layer):
            return None

        value, ok = layer.dataProvider().sample(
            QgsPointXY(point_layer), self.band
        )
        if not ok or value is None:
            return None

        if isinstance(value, float) and math.isnan(value):
            return None

        # Check provider-level NoData
        try:
            nodata = layer.dataProvider().sourceNoDataValue(self.band)
            if nodata is not None and value == nodata:
                return None
        except Exception:
            pass

        return value

    # ----- map interaction -------------------------------------------------

    def canvasReleaseEvent(self, event):
        """Handle a left-click on the map canvas."""
        if event.button() != Qt.LeftButton:
            return

        point_map = self.toMapCoordinates(event.pos())

        # Traverse the layer tree in panel order (top → bottom)
        root = QgsProject.instance().layerTreeRoot()
        tree_layers = [
            node.layer()
            for node in root.findLayers()
            if node.layer() is not None
        ]

        hits = []
        for layer in tree_layers:
            if not isinstance(layer, QgsRasterLayer):
                continue

            # Skip layers toggled off in the Layers panel
            node = root.findLayer(layer.id())
            if node and not node.isVisible():
                continue

            try:
                point_layer = self._to_layer_crs(layer, point_map)
            except Exception:
                continue

            value = self._sample(layer, point_layer)
            if value is not None:
                hits.append((layer, value))

        if not hits:
            self.iface.messageBar().pushWarning(
                "Raster Layer Picker",
                "No raster with valid data at this point "
                "(NoData or outside extent).",
            )
            return

        # Present from topmost to bottommost
        hits.reverse()

        labels = [
            f"{lyr.name()}  (band {self.band} = {val})"
            for lyr, val in hits
        ]

        if len(labels) == 1:
            chosen_index = 0
        else:
            choice, ok = QInputDialog.getItem(
                None,
                "Raster Layer Picker",
                "Rasters with valid data at this point (top → bottom):",
                labels,
                0,
                False,
            )
            if not ok or not choice:
                return
            chosen_index = labels.index(choice)

        selected_layer = hits[chosen_index][0]
        selected_value = hits[chosen_index][1]

        # Activate the chosen layer
        self.iface.setActiveLayer(selected_layer)
        try:
            self.iface.layerTreeView().setCurrentLayer(selected_layer)
        except Exception:
            pass

        self.iface.messageBar().pushInfo(
            "Raster Layer Picker",
            f"Active layer → {selected_layer.name()} "
            f"(band {self.band} = {selected_value})",
        )
