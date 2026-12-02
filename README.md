# C3S2_414_po_ebro

This repository contains data, model configurations and Python scripts for the regional calibration of the MONICA crop model for durum wheat (`DW`) and winter barley (`WB`) in the Po Valley (Italy) and the Ebro Valley (Spain). The work is part of the C3S2_414 feasibility study.

The calibration aims to improve the simulation of crop phenology and grain yield before applying MONICA in regional agricultural management. Simulations are performed on a 0.1° grid (EPSG:4326), and simulated crop responses are aggregated to NUTS 3 regions for comparison with reference data.

## Repository structure and content

| File or directory | Description |
| --- | --- |
| [`run-calibration.py`](run-calibration.py) | Main calibration script. Reads calibration setups and input files, starts the producer and consumer, runs the optimization and saves the calibrated parameters. |
| [`run-producer_calibration.py`](run-producer_calibration.py) | Creates grid-cell-specific MONICA environments for each sampled parameter set and sends them to the MONICA server. |
| [`run-consumer_calibration.py`](run-consumer_calibration.py) | Receives simulation results, processes phenology and yield outputs, and calculates NUTS3 means. |
| [`calibration_utils.py`](calibration_utils.py) | Applies sampled values to parameters, handles multiplicative factors, physical bounds and linked parameter updates. |
| [`sim_setups_calibration.csv`](sim_setups_calibration.csv) | Defines the calibration setups, including crop, region, parameter-setting file, calibration targets, initial cultivar, simulation period and model settings. Each setup is identified by its `run-id`. |
| [`crop.json`](crop.json) | Defines crop parameter files and management strategies. |
| [`site.json`](site.json) | Defines soil parameter files. |
| [`sim.json`](sim.json) | Defines climate input options, simulation settings, automatic irrigation and model outputs used for calibration. |
| [`data/`](data/) | Spatial input data and regional reference data for calibration. |
| [`weights/`](weights/) | Crop- and region-specific weights for the objective function. |
| [`monica-parameters/`](monica-parameters/) | Parameter files used for calibration, copy of the latest MONICA parameter. |
| [`calibratethese/`](calibratethese/) | Parameter names and search ranges for the different phenology and growth calibration schemes. |

## Input and reference data

The `data/` directory contains separate subdirectories for `po_valley`, `ebro_valley` and `all_region` (combined domain). The current calibration setups use the two individual valleys.

For each region, the main input files are:

| File pattern | Content |
| --- | --- |
| `<region>_soil.sqlite` | Soil profile database based on SoilGrids data. |
| `<region>_soil_4326.asc` | Soil profile IDs linking grid cells to the soil database. |
| `<region>_crop_dw_4326.asc`, `<region>_crop_ba_4326.asc` | Binary crop masks for durum wheat and winter barley. |
| `<region>_dem_4326.asc`, `<region>_slope_4326.asc` | Elevation and slope grids. |
| `<region>_nuts3_regions_4326.asc` | NUTS 3 region IDs for spatial aggregation. |
| `<region>_nuts3_4326.*` | NUTS 3 boundary shapefile and associated files. |
| `<region>_latlon_to_rowcol.json` | Mapping of climate-grid coordinates to row and column indices. |
| `<region>_<crop>_yield.csv` | Regional crop yield data obtained from AGRI4CAST regional yield styatistics (t ha⁻¹). |
| `<region>_<crop>_SOSD.csv`, `MAXD.csv`, `EOSD.csv` | Phenological stage dates regionally aggregated using HR-VPP data (day of year). |

## Calibration strategy

Calibration is divided into two stages: phenology calibration followed by growth calibration. 

The exact parameter names and lower and upper search bounds are defined in the respective CSV files in `calibratethese/`. An exact parameter name indicates an absolute value. Where there is no exact match, an appended `Factor` indicates multiplicative scaling of the initial parameter value. For example, `StageKcFactorFactor` scales the MONICA parameter `StageKcFactor`.

### 1. Phenology calibration

The calibration uses three satellite-derived vegetation phenology indicators as proxies for MONICA developmental events ([Flores et al. (2025)](https://doi.org/10.1080/15481603.2025.2531593) ):

| Reference indicator | MONICA output |
| --- | --- |
| `SOSD` (start-of-season date) | `StemElongationDOY` |
| `MAXD` (maximum vegetation index date) | `AnthesisDOY` |
| `EOSD` (end-of-season date) | `MaturityDOY` |

Temperature sums, vernalization, and daylength parameters were used for phenology calibration. Parameters not included in a scheme retain their initial values.

| Scheme | Parameters considered |
| --- | --- |
| Phenology 1 | Stage temperature sums |
| Phenology 2 | Stage temperature sums + vernalization requirement |
| Phenology 3 | Stage temperature sums + base daylength + daylength requirement |
| Phenology 4 | Stage temperature sums + vernalization requirement + base daylength + daylength requirement |

### 2. Growth calibration

Growth parameters are calibrated against NUTS 3 grain yield statistics.

| Scheme | Parameters considered |
| --- | --- |
| Growth 1 | `SpecificLeafAreaFactor` |
| Growth 2 | `MaxAssimilationRate` |
| Growth 3 | `SpecificLeafAreaFactor`, `MaxAssimilationRate` |
| Growth 4 | Growth 3 parameters + `AssimilateReallocation`, `CropSpecificMaxRootingDepth`, `CriticalTemperatureHeatStress`, `DroughtStressThresholdFactor`, `StageKcFactorFactor` |

## Running the calibration

The scripts are designed for the ZALF HPC environment. Calibration jobs can be submitted through the existing Rundeck workflow.

Example for calibration setups:

Project source
```text
https://github.com/zalf-rpm/C3S2_414_po_ebro.git
```
Python script
```text
C3S2_414_po_ebro/run-calibration.py
```
Parameters to Python script
```text
run-setups=[17,18,19] repetitions=1000
```

## Calibration outputs

The output directory specified by `path_to_out` contains, for each calibration setup, the sampled parameter sets and objective values, the best parameter set, calibrated species and cultivar JSON files, an objective-function trace plot, and log files. For example, for setup 17:

```text
setup17_SCEUA_monica_results.csv
setup17_best.out
setup17_calibrated_species_min.json
setup17_calibrated_cultivar_min.json
setup17_SCEUA_objectivefunctiontrace_MONICA.png
```

Selected calibrated species and cultivar files can be used as inputs for subsequent calibration stages or regional simulations.

## License

See [LICENSE](LICENSE) (Mozilla Public License 2.0) for the repository's software license. The original data providers' terms apply to the underlying input and reference datasets.
