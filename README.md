# Raster Layer Picker for QGIS

A QGIS plugin that identifies overlapping raster layers at any clicked point and lets you pick the one you need.

## The problem

When working with stacked rasters (bathymetry grids, DEMs, satellite tiles, geophysical surfaces…), clicking on the map gives you information only about the *active* layer. Finding out which rasters actually have valid data at a specific point — and switching between them — means manually toggling layers on and off.

## What this plugin does

1. **Click the toolbar button** to activate the picker (or go to *Raster → Raster Layer Picker*).
2. **Click anywhere** on the map canvas.
3. The tool **samples every visible raster** at that point, respecting layer-tree order and visibility.
4. It **filters out** NoData, NaN, and out-of-extent pixels.
5. If multiple rasters have valid data, a **dialog** shows them from top to bottom with their pixel values — pick one and it becomes the active layer.
6. If only one raster matches, it is **auto-selected**.

All coordinate transforms are handled automatically, so rasters in different CRS work without issues.

## Installation

### From ZIP (recommended)

1. Download this repository as a ZIP file.
2. In QGIS, go to **Plugins → Manage and Install Plugins → Install from ZIP**.
3. Select the ZIP file and click **Install Plugin**.
4. The picker button appears in the **Raster toolbar**.

### Manual

1. Clone or download this repository.
2. Copy the `raster_layer_picker` folder into your QGIS plugins directory:
   - **Linux/macOS:** `~/.local/share/QGIS/QGIS3/profiles/default/python/plugins/`
   - **Windows:** `%APPDATA%\QGIS\QGIS3\profiles\default\python\plugins\`
3. Restart QGIS and enable the plugin in **Plugins → Manage and Install Plugins**.

## Requirements

- QGIS 3.28 or later
- No external Python dependencies — uses only PyQt5 and `qgis` modules bundled with QGIS.

## Use cases

- **Marine geophysics** — picking among overlapping bathymetry grids or backscatter mosaics.
- **Remote sensing** — identifying which satellite tile carries data at a given location.
- **DEM analysis** — switching between resolution levels in a multi-scale terrain stack.
- **Environmental mapping** — navigating layers from different survey campaigns covering the same area.

## Project structure

```
raster_layer_picker/
├── __init__.py      # Plugin entry point (classFactory)
├── plugin.py        # Toolbar, menu, and tool lifecycle
├── tool.py          # Map tool logic (sampling, dialog, layer selection)
├── icon.svg         # Toolbar icon
├── metadata.txt     # QGIS plugin metadata
├── LICENSE
└── README.md
```

## How it works

The tool subclasses `QgsMapTool` and hooks into `canvasReleaseEvent`. On each click it traverses the QGIS layer tree (preserving panel order), reprojects the clicked point into each raster's CRS via `QgsCoordinateTransform`, and calls `QgsRasterDataProvider.sample()`. Results are filtered for NoData and NaN before being presented to the user via `QInputDialog`.

## License

MIT — see [LICENSE](LICENSE).

## Author

**Salvatore Mellino**
Marine geophysicist & GIS specialist — [LinkedIn](https://www.linkedin.com/in/salvatore-mellino)
