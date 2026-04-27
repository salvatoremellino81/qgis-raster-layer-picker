"""
Main plugin class — handles toolbar, menu entry, and tool activation.
"""

import os
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QAction
from .tool import RasterLayerPicker


class RasterLayerPickerPlugin:
    """QGIS plugin wrapper for the Raster Layer Picker map tool."""

    def __init__(self, iface):
        self.iface = iface
        self.canvas = iface.mapCanvas()
        self.action = None
        self.tool = None
        self.plugin_dir = os.path.dirname(__file__)

    # ----- lifecycle -------------------------------------------------------

    def initGui(self):
        """Called by QGIS when the plugin is loaded."""
        icon_path = os.path.join(self.plugin_dir, "icon.svg")
        icon = QIcon(icon_path)

        self.action = QAction(
            icon,
            "Raster Layer Picker",
            self.iface.mainWindow(),
        )
        self.action.setCheckable(True)
        self.action.setToolTip(
            "Click on the map to pick among overlapping raster layers"
        )
        self.action.triggered.connect(self._toggle_tool)

        # Add to Raster menu and toolbar
        self.iface.addRasterToolBarIcon(self.action)
        self.iface.addPluginToRasterMenu("&Raster Layer Picker", self.action)

        # Create the map tool (but don't activate yet)
        self.tool = RasterLayerPicker(self.iface, band=1)
        self.tool.deactivated.connect(self._tool_deactivated)

    def unload(self):
        """Called by QGIS when the plugin is unloaded."""
        self.iface.removeRasterToolBarIcon(self.action)
        self.iface.removePluginRasterMenu("&Raster Layer Picker", self.action)

        if self.canvas.mapTool() == self.tool:
            self.canvas.unsetMapTool(self.tool)

        self.action = None
        self.tool = None

    # ----- tool management -------------------------------------------------

    def _toggle_tool(self, checked):
        """Activate or deactivate the picker tool."""
        if checked:
            self.canvas.setMapTool(self.tool)
        else:
            self.canvas.unsetMapTool(self.tool)

    def _tool_deactivated(self):
        """Keep the toolbar button in sync when the user switches tool."""
        if self.action is not None:
            self.action.setChecked(False)
