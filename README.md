# PROTOTERRA: Planetary Analog Finder for the Moon and Mars

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/images/prototerra-logo-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/images/prototerra-logo-light.svg">
    <img alt="PROTOTERRA Official Logo" src="docs/images/prototerra-logo-dark.svg" width="460">
  </picture>
</p>

<p align="center">
  <em>Grounded in Earth. Built for beyond.</em>
</p>

<p align="center">
  <strong>NASA Space Apps Challenge 2026 · Team Endurance CXXV · NASA Space Apps Sonora (Hermosillo, Mexico)</strong>
</p>

<p align="center">
  <a href="https://prototerra.web.app/#/"><img src="https://img.shields.io/badge/Live_App-prototerra.web.app-10b981?style=for-the-badge&logo=firebase&logoColor=white" alt="Live App"></a>
  <a href="https://github.com/OwenSolis03/prototerra"><img src="https://img.shields.io/badge/GitHub-Repository-24292e?style=for-the-badge&logo=github&logoColor=white" alt="GitHub Repo"></a>
  <a href="https://www.spaceappschallenge.org/"><img src="https://img.shields.io/badge/NASA_Space_Apps-2026-0B3D91?style=for-the-badge&logo=nasa&logoColor=white" alt="NASA Space Apps"></a>
  <a href="#high-performance-supercomputing-acarus--yuca"><img src="https://img.shields.io/badge/Supercomputing-ACARUS_Yuca_HPC-6b21a8?style=for-the-badge" alt="Yuca HPC"></a>
  <a href="#the-crew--acknowledgments"><img src="https://img.shields.io/badge/Team-Endurance_CXXV-ff8500?style=for-the-badge" alt="Team Endurance CXXV"></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Vue.js_3-4FC08D?style=flat-square&logo=vuedotjs&logoColor=white" alt="Vue 3">
  <img src="https://img.shields.io/badge/TypeScript-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript">
  <img src="https://img.shields.io/badge/Vite-646CFF?style=flat-square&logo=vite&logoColor=white" alt="Vite">
  <img src="https://img.shields.io/badge/Python_3.11+-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11">
  <img src="https://img.shields.io/badge/Slurm_HPC-00599C?style=flat-square&logo=linux&logoColor=white" alt="Slurm">
  <img src="https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square&logo=scikitlearn&logoColor=white" alt="Scikit-Learn">
  <img src="https://img.shields.io/badge/NumPy_%26_SciPy-013243?style=flat-square&logo=numpy&logoColor=white" alt="NumPy">
  <img src="https://img.shields.io/badge/GDAL_%26_Rasterio-2C5D3B?style=flat-square&logo=qgis&logoColor=white" alt="GDAL">
  <img src="https://img.shields.io/badge/Leaflet-199900?style=flat-square&logo=leaflet&logoColor=white" alt="Leaflet">
  <img src="https://img.shields.io/badge/Three.js-000000?style=flat-square&logo=threedotjs&logoColor=white" alt="Three.js">
  <img src="https://img.shields.io/badge/Firebase_Hosting-FFCA28?style=flat-square&logo=firebase&logoColor=black" alt="Firebase">
</p>

<p align="center">
  <a href="https://prototerra.web.app/#/"><b>🚀 Launch Deployed Web App</b></a> •
  <a href="#quick-access--qr-code"><b>📱 Scan QR Code</b></a> •
  <a href="https://prototerra.web.app/diagrams/system-architecture.html" target="_blank"><b>🏛 Interactive Architecture (Live)</b></a> •
  <a href="docs/submission.md"><b>📑 Submission Guide</b></a> •
  <a href="#map-of-contents"><b>🗺 Map of Contents</b></a>
</p>

---

## Map of Contents

1. [About the Project & Challenge](#about-the-project--the-challenge)
2. [Why PROTOTERRA? Key Differentiators](#why-prototerra-key-differentiators)
3. [Quick Access & QR Code](#quick-access--qr-code)
4. [High-Performance Supercomputing (ACARUS / Yuca)](#high-performance-supercomputing-acarus--yuca)
5. [Pipeline Architecture & System Design](#pipeline-architecture--system-design)
6. [NASA & Space Agency Open Datasets](#nasa--space-agency-open-datasets)
7. [Scientific Methodology & Mathematical Formulation](#scientific-methodology--mathematical-formulation)
   - [Standardized 32 km Local AEQD Patches](#1-standardized-32-km-local-aeqd-patches)
   - [Scale-Invariant Morphometric Feature Vector](#2-scale-invariant-morphometric-feature-vector)
   - [Explainable Mission Similarity Index (MSI) via RBF Kernels](#3-explainable-mission-similarity-index-msi-via-rbf-kernels)
   - [Mission Presets](#4-mission-presets)
   - [Informative Orbital Mineralogy](#5-informative-orbital-mineralogy-context--not-scored)
8. [Where the Analogy Breaks: Physical Limitations](#where-the-analogy-breaks-physical-limitations)
9. [Social Impact & Democratizing Space Exploration](#social-impact--democratizing-space-exploration)
10. [Web Application Overview](#web-application-overview)
11. [Technologies, Libraries & Frameworks](#technologies-libraries--frameworks)
12. [Quick Start & Installation](#quick-start--installation)
    - [Frontend Web App](#frontend-web-app-vue-3--vite)
    - [High-Performance Python Pipeline](#high-performance-python-pipeline)
13. [Use of Artificial Intelligence](#use-of-artificial-intelligence)
14. [Repository Structure](#repository-structure)
15. [The Crew & Acknowledgments](#the-crew--acknowledgments)

---

## About the Project & The Challenge

### The NASA Challenge
Addressing the 2026 challenge: **[Identify Earth Locations that Analog the Permanent Moon Base Locations and Mars](https://www.spaceappschallenge.org/2026/challenges/permanent-moon-base-locations-and-mars/)**.

The challenge task:
1. Identify terrestrial locations, environments, or processes that can stand in for future lunar permanent bases (e.g., Artemis III landing zones) and Mars exploration outposts.
2. Characterize them rigorously with open datasets from NASA and partner space agencies.
3. Quantify what makes the analogy scientifically valid, **detail where the analogy breaks**, and explain how the analog accelerates mission planning and instrument testing.

### The Problem with Traditional Analogs
Astronaut training and aerospace hardware trials have historically relied on a handful of world-famous sites (Atacama Desert, Antarctica Dry Valleys, Haughton Crater, Hawaii basalts, Iceland). These locations were chosen predominantly through visual intuition and qualitative tradition. This poses three critical bottlenecks:
- **Repetitive & Cost-Prohibitive Logistics:** Preparing missions in extreme polar or remote island environments requires massive budgets, excluding emerging space programs, universities, and small research institutions.
- **Visual Resemblance is Not Quantitative Data:** A landscape that "looks like Mars" in photographs may have vastly different roughness, slope distributions, or thermal behaviors.
- **One Analog Does Not Fit Every Test:** A terrain ideal for rover suspension testing might be completely unrepresentative of polar cold traps or thermal amplitude cycling.

### The PROTOTERRA Solution
**PROTOTERRA** is an open-source, planetary-scale search engine and analytics suite. It measures terrain patches across Earth, the Moon, and Mars in **exactly the same mathematical manner** (32 × 32 km local Azimuthal Equidistant patches at 500 m/px). Processing tens of gigabytes of raw altimetry and planetary sensor data on the **Yuca supercomputer** (Universidad de Sonora), PROTOTERRA ranks terrestrial candidate sites against 76 planetary targets with an explainable, customizable **Mission Similarity Index (MSI)**, factors in real-world road and airport logistics, and transparently outputs **where the analogy breaks**.

---

## Why PROTOTERRA? Key Differentiators

| Traditional Analog Studies | The PROTOTERRA Standard | Why It Matters for NASA & Space Agility |
| :--- | :--- | :--- |
| **Pre-selected locations:** Starts with known sites (Atacama, Devon Island) and evaluates them. | **Global systematic sweep:** Evaluates every bare-ground 32 km patch on Earth (~45,000 candidates). | Discovers previously unconsidered, accessible candidate sites worldwide. |
| **Subjective visual inspection:** "It looks like the Martian red desert." | **Quantitative multiscale morphometry:** 8 peak-robust, scale-invariant physical features (incl. anisotropy & Hurst scaling) extracted identically on all bodies. | Scientifically auditable, reproducible, and mathematically grounded. |
| **Static one-size-fits-all score:** Single static ranking. | **Dynamic Mission Similarity Index (MSI):** Re-weights dimensions according to engineering test goals. | Optimizes site selection specifically for Rover Mobility, Habitat Construction, or Thermal testing. |
| **Analogy limitations treated as footnotes.** | **"Where the Analogy Breaks" as a primary result:** Explicitly flags deviations >1.5σ and immutable planetary physics. | Prevents dangerous engineering false-positives (accounting for 1/6th g, vacuum, and radiation). |
| **No logistical grounding.** | **Logistics-aware scoring:** Distance to nearest road and airport calculated from global vector networks. | Empowers cost-effective field expeditions close to academic hubs. |

---

## Quick Access & QR Code

Test the platform instantly on any desktop, tablet, or smartphone:

<table>
  <tr>
    <td align="center" width="280">
      <a href="https://prototerra.web.app/#/">
        <img src="docs/assets/prototerra_qr.png" alt="Scan QR Code to access PROTOTERRA" width="220">
      </a>
      <br>
      <sub><b>Scan to open on mobile</b></sub>
    </td>
    <td>
      <h3>Experience the Live Platform</h3>
      <p>The interactive web app is fully deployed on Firebase Hosting with high-performance edge caching and strict HTTP security headers.</p>
      <p>👉 <b>Direct URL:</b> <a href="https://prototerra.web.app/#/"><b>https://prototerra.web.app/#/</b></a></p>
      <ul>
        <li><b>Explore the Solar System:</b> Interactive 3D orbital selector for Moon and Mars targets.</li>
        <li><b>Dynamic Mission Tuning:</b> Drag weights in real time (&lt;50 ms re-sorting) for <i>Mobility</i>, <i>Construction</i>, or <i>Thermal</i> tests.</li>
        <li><b>Interactive Earth Analog Map:</b> High-resolution Leaflet cartography with satellite overlays and field accessibility metrics.</li>
        <li><b>Full Algorithmic Explainability:</b> Live inspection of 7-dimensional RBF kernel distance breakdowns and coordinate mismatch vectors.</li>
      </ul>
    </td>
  </tr>
</table>

---

## High-Performance Supercomputing (ACARUS / Yuca)

Global planetary terrain analysis across three celestial bodies is computationally intensive. PROTOTERRA was engineered and executed in collaboration with **ACARUS** (*Área de Cómputo de Alto Rendimiento de la Universidad de Sonora*) utilizing the **Yuca supercomputer**.

```text
================================================================================
                    YUCA HPC CLUSTER PROCESSING PIPELINE
================================================================================
  [Lunar LOLA DEM]       [Mars MOLA & THEMIS]        [Copernicus DEM GLO-90]
     (118 m/px)              (463 m / 100 m)           (26,475 tiles, 90 m)
          │                        │                            │
          ▼                        ▼                            ▼
  Slurm Task T3            Slurm Task T3                Slurm Task T5 & T6
  36,741 Lunar Patches     140,916 Mars Patches         ~45,000 Bare-Land Patches
  (Local AEQD 32 km)       (Local AEQD 32 km)           (MODIS NDVI Masked)
          │                        │                            │
          └────────────────────────┼────────────────────────────┘
                                   │
                                   ▼
                       Slurm Tasks T4, T7 & T8
               Target Clustering & Multi-Criteria Matching
             (RBF Kernel Distance & Mission Presets Assembly)
                                   │
                                   ▼
                      analogs_universe.json (1.8 MB)
                     Exported to Vue 3 Web Application
================================================================================
```

- **Over 80 GB of Raw Planetary Data:** MOLA, LOLA, THEMIS, Diviner, MODIS, and Copernicus tiles processed in parallel.
- **Slurm Automated Workload Management:** Production job definitions located in [`scripts/jobs/`](scripts/jobs/) orchestrating feature extraction, target clustering, and export.
- **Reproducible Python Pipeline:** Modular architecture with 100% synthetic unit test coverage (`pytest tests/`) runnable without cluster access.

---

## Pipeline Architecture & System Design

```mermaid
flowchart TD
    subgraph DATA["1. Planetary & Terrestrial Open Data (+80 GB)"]
        direction LR
        LOLA["Moon: LRO LOLA LDEM (118m)<br>& Diviner PRP / LROC WAC"]
        MOLA["Mars: MGS MOLA DEM (463m)<br>& THEMIS IR Day/Night (100m)"]
        EARTH["Earth: ESA Copernicus DEM GLO-90<br>& MODIS NDVI / LST (5.6 km)"]
    end

    subgraph HPC["2. High-Performance Supercomputing (ACARUS / Yuca Cluster)"]
        direction TB
        T3["<b>T3: Planet Grid Sweep</b><br>140,916 Mars + 36,741 Moon Patches<br><i>32 km Local AEQD @ 500 m/px</i>"]
        T4["<b>T4: Target Extraction & Clustering</b><br>Artemis III + Mars Landing Sites<br><i>30 K-Means Archetypes per body</i>"]
        T6["<b>T6: Earth Context Layers</b><br>MODIS NDVI Mask + LST Cycling<br><i>Roads & Airports Proximity</i>"]
        T5["<b>T5: Bare-Land Earth Sweep</b><br>~45,000 Unvegetated Patches<br><i>Identical 32 km Local AEQD</i>"]
        T7["<b>T7: Multi-Dimensional Matching Engine</b><br>Gaussian RBF Distance Kernels<br><i>Topography, Roughness, Aridity, Thermal</i>"]
        T8["<b>T8: Universe Serializer</b><br>Physical Limits & Mismatch Vectors<br><i>analogs_universe.json (1.8 MB)</i>"]

        LOLA --> T3
        MOLA --> T3
        T3 --> T4
        EARTH --> T6
        T6 --> T5
        T4 & T5 --> T7
        T7 --> T8
    end

    subgraph CLIENT["3. Client-Side Web Application (Vue 3 + Vite)"]
        direction TB
        APP["<b>PROTOTERRA Reactive SPA</b><br>Deployed on Firebase Hosting"]
        ORBIT["<b>3D Planetary Orbit Browser</b><br>Interactive Celestial Navigation"]
        MSI["<b>Real-Time MSI Engine</b><br>Dynamic Slider Weights (&lt;50ms)"]
        BREAK["<b>'Where the Analogy Breaks'</b><br>&gt;1.5σ Outliers & Physical Limits"]
        MAP["<b>Leaflet Tactical Cartography</b><br>Satellite Overlays & Road Logistics"]

        T8 -.->|Static Delivery| APP
        APP --> ORBIT
        APP --> MSI
        APP --> BREAK
        APP --> MAP
    end

    classDef hpc fill:#2d1b4e,stroke:#9333ea,stroke-width:2px,color:#fff;
    classDef data fill:#1e293b,stroke:#3b82f6,stroke-width:2px,color:#fff;
    classDef client fill:#064e3b,stroke:#10b981,stroke-width:2px,color:#fff;
    class DATA,LOLA,MOLA,EARTH data;
    class HPC,T3,T4,T5,T6,T7,T8 hpc;
    class CLIENT,APP,ORBIT,MSI,BREAK,MAP client;
```

> **Interactive Architecture Blueprints (Live Web Viewers):**
> Experience our deep-dive interactive diagrams with smooth pan, semantic zoom, radar minimaps, and component inspectors, served live on our deployment:
> - 🏛 [**Interactive System Architecture**](https://prototerra.web.app/diagrams/system-architecture.html)
> - 🔄 [**Interactive Pipeline Lineage & Data Flow**](https://prototerra.web.app/diagrams/pipeline-lineage.html)
> - ⚙️ [**Interactive Pipeline Execution Stages**](https://prototerra.web.app/diagrams/pipeline-stages.html)
> - ⚡ [**Interactive Frontend Sequence & Event Bus**](https://prototerra.web.app/diagrams/app-sequence.html)

---

## NASA & Space Agency Open Datasets

PROTOTERRA is grounded in rigorous scientific datasets published by NASA, the European Space Agency (ESA), the International Astronomical Union (IAU), and the USGS:

| Body | Dataset / Instrument | Resolution | Scientific Application | Primary Source |
| :--- | :--- | :---: | :--- | :--- |
| **Mars** | **MGS MOLA** (Mars Orbiter Laser Altimeter) MEGDR | 463 m/px | Global digital elevation model & morphometric feature extraction | [NASA PDS / USGS](https://astrogeology.usgs.gov/search) |
| **Mars** | **Mars Odyssey THEMIS** (Thermal Emission Imaging) | 100 m/px | Global day & night brightness temperature; relative thermal inertia | [NASA PDS Geosciences](https://pds-geosciences.wustl.edu/) |
| **Mars** | **MGS TES** (Thermal Emission Spectrometer — Bandfield 2002) | 3 km/px | Global primary rock-forming silicates (olivine, pyroxenes, plagioclase) | [NASA PDS / ASU](https://tes.asu.edu/) |
| **Moon** | **LRO LOLA** (Lunar Orbiter Laser Altimeter) LDEM | 118 m/px | Polar & equatorial digital elevation model; terrain slope and roughness | [USGS Astrogeology](https://astrogeology.usgs.gov/) |
| **Moon** | **LRO LROC WAC** (Wide Angle Camera) Mosaic | 100 m/px | Surface visual albedo percentile benchmarking | [NASA / ASU](https://wms.lroc.asu.edu/) |
| **Moon** | **LRO Diviner** Polar Resource Products (PRP) | 240 m/px | Maximum/mean surface temperature & subsurface ice stability depth | [NASA PDS Geosciences](https://pds-geosciences.wustl.edu/lro/urn-nasa-pds-lro_diviner_derived1/data_derived_prp/) |
| **Moon** | **JAXA Kaguya Multiband Imager (MI)** | 500 m/px | FeO, plagioclase, olivine, pyroxenes & optical maturity index (OMAT) | [JAXA / DARTS](https://www.darts.isas.jaxa.jp/planet/pdap/selene/) |
| **Moon** | **Artemis III Candidate Landing Regions** | Vector | South Polar candidate exploration zones (NASA 2024 announcements) | [NASA Artemis](https://www.nasa.gov/artemis/) |
| **Earth** | **ESA Copernicus DEM GLO-90** (26,475 tiles) | 90 m/px | High-resolution global terrestrial elevation baseline | [ESA / AWS Open Data](https://registry.opendata.aws/copernicus-dem/) |
| **Earth** | **Terra/Aqua MODIS MOD13C2** (NDVI) | 0.05° (~5.6 km) | Vegetation suppression mask (retaining only arid & bare land) | [NASA Earthdata](https://doi.org/10.5067/MODIS/MOD13C2.061) |
| **Earth** | **Terra/Aqua MODIS MOD11C3** (LST) | 0.05° (~5.6 km) | Land Surface Temperature day/night amplitude cycling | [NASA Earthdata](https://doi.org/10.5067/MODIS/MOD11C3.061) |
| **Earth** | **NASA EMIT L3** (Earth Surface Mineral Dust Investigation) | 60 m/px | Terrestrial arid mineral composition context (clays, carbonates, hematite) | [NASA LP DAAC](https://lpdaac.usgs.gov/products/emitl3asa_mineralv001/) |
| **All** | **Gazetteer of Planetary Nomenclature** | Point / Feature | Official feature anchors, crater rim names, and spatial coordinates | [USGS / IAU](https://planetarynames.wr.usgs.gov/) |
| **Earth** | **Natural Earth Data** (1:10m Cultural/Physical) | Vector | Global roads, commercial/military airports, and administrative borders | [Natural Earth](https://www.naturalearthdata.com/) |

---

## Scientific Methodology & Mathematical Formulation

### 1. Standardized 32 km Local AEQD Patches
Elevation datums on the Moon and Mars are fundamentally different from Earth's geoid (mean sea level). Direct comparison of raw elevations is mathematically invalid. PROTOTERRA reprojects every terrain patch around its own local geographic center using an **Azimuthal Equidistant (AEQD)** projection:
- **Patch Grid:** 64 × 64 pixels at 500 meters per pixel (32.0 × 32.0 km footprint).
- **Invariance:** Geodesic distances, true slopes, and surface curvatures are preserved uniformly regardless of planetary latitude or body curvature.

### 2. Datum-Invariant, Peak-Robust Multiscale Morphometric Feature Vector (v3)
From each 64 × 64 patch, a deterministic vector of 8 robust matching metrics is computed (`scripts/pipeline/features.py`, alongside diagnostic means and multiscale TRI; raw mean elevation is stored for context only and never matched across bodies):
- **Relief ($\Delta h$):** Robust vertical relief $P_{95}(h) - P_{5}(h)$ within the 32 km window.
- **Median Slope ($p_{50,\theta}$) & 90th Percentile Slope ($p_{90,\theta}$):** Calculated using 2nd-order central differences in degrees; pairing median and $P_{90}$ prevents isolated steep peaks from masquerading as uniformly sloped terrain.
- **Directional Anisotropy ($A_\nabla$):** Structure-tensor eigenvalue coherence $(\lambda_1 - \lambda_2)/(\lambda_1 + \lambda_2) \in [0, 1]$, distinguishing oriented ridges/dunes from isotropic cratered plains.
- **Median Terrain Ruggedness Index ($\text{TRI}_{50}$):** Median over interior pixels of Riley's $\sqrt{\sum_{k \in \mathcal{N}_8} (h_k - h_{ij})^2}$ across the 8 adjacent pixels (plus $\text{TRI}_{2\text{km}}$ and $\text{TRI}_{8\text{km}}$).
- **Huber-Detrended Robust Roughness ($\text{MAD}_{\text{detrend}}$):** $1.4826 \cdot \operatorname{MAD}(h - \hat{h})$ after subtracting a Huber IRLS 2D planar trend so isolated peaks do not tilt the reference plane.
- **Hypsometric Integral ($HI$):** Normalized area-elevation distribution:
  $$HI = \frac{\bar{h} - h_{\min}}{h_{\max} - h_{\min}}$$
- **Hurst Exponent ($H$):** Log-log slope of $\text{TRI}_\ell$ across $\ell \in \{500\text{ m}, 2\text{ km}, 8\text{ km}\}$, quantifying multiscale roughness persistence.

### 3. Explainable Mission Similarity Index (MSI) via Regularized Mahalanobis RBF
Rather than opaque "black-box" neural scores, heavy-tailed features (`relief_m`, `detrended_mad_m`, `tri_median_m`) are transformed with $\ln(1+x)$ and all 8 morphometric features are standardized into **Earth units** via robust z-scores ($z_k = (x'_k - \operatorname{med}_E) / (1.4826 \cdot \operatorname{MAD}_E)$). Each physical dimension $d$ produces a similarity score $S_d \in [0, 1]$ via a Gaussian Radial Basis Function (RBF) kernel—using Winsorized ($\pm 5\sigma$) shrinkage-regularized ($\alpha = 0.05$) **Mahalanobis distance** for `topography` (5 features) and `roughness` (3 features), one-sided NDVI penalty for `environment`, within-planet percentile ranks for `thermal`, `dust`, and `ice`, and an 8-class matrix for `geology`:
$$S_d(E, T) = \exp\left( -\frac{D_d(E, T)^2}{2\sigma_d^2} \right)$$

The composite **Mission Similarity Index (MSI)** supports both **Standard (weighted arithmetic)** and **Strict (non-compensatory weighted geometric)** aggregation over the target's available dimensions $\mathcal{D}_T$ (with missing Earth measurements scored as `0.0` under Case C), plus real-time country filtering and road-accessibility trade-offs in the web explorer:
$$\text{MSI}_{\text{arith}} = \frac{\sum_{d \in \mathcal{D}_T} w_d \cdot \tilde{S}_d}{\sum_{d \in \mathcal{D}_T} w_d}, \qquad \text{MSI}_{\text{geom}} = \exp\!\left(\frac{\sum_{d \in \mathcal{D}_T} w_d \ln \max(\tilde{S}_d, 10^{-3})}{\sum_{d \in \mathcal{D}_T} w_d}\right)$$

### 4. Mission Presets
Engineers can instantly tailor site rankings for specific operational testing goals (calibrated in `scripts/pipeline/match.py`):
- 🚗 **Rover mobility and traction** (`mobility_and_traction`): Focuses on slope limits, surface roughness, and terrain ruggedness (TRI).
- 🏗 **Base construction and landing** (`construction_and_base`): Emphasizes flat relief, low slopes, and stable regolith foundation analogs.
- 🪨 **Geology and surface materials** (`geology_and_materials`): Heavy weight on lithologic, rock substrate, and regional stratigraphic compatibility.
- 🌪 **Dust storms and seasons** (`dust_and_seasons`): Focuses on atmospheric aerosols, aeolian saltation, and seasonal thermal swings (Mars).
- 🧊 **Water ice and cold traps (ISRU)** (`isru_and_ice`): Prioritizes volatiles stability, subsurface permafrost, and permanently shadowed regions (Moon & Mars).

### 5. Informative Orbital Mineralogy (`CONTEXT · NOT SCORED`)
A critical scientific principle embedded in PROTOTERRA is the distinction between primary igneous mineralogy and secondary terrestrial weathering:
- **Planetary Sensors:** JAXA Kaguya MI on the Moon and MGS TES (Bandfield 2002) on Mars measure **primary igneous rock-forming silicates** (plagioclase feldspar, olivine, clinopyroxene, orthopyroxene, FeO).
- **Terrestrial Remote Sensing:** NASA EMIT L3 on Earth measures **secondary alteration minerals** formed in the presence of water and atmosphere (kaolinite, illite, montmorillonite, carbonates, gypsum, hematite).
- **The Scientific Boundary:** Computing a direct mathematical distance between pristine extraterrestrial igneous rocks and aqueous weathering products would be scientifically flawed. Therefore, PROTOTERRA treats orbital mineralogy as a transparent, high-value **contextual layer** (`CONTEXT · NOT SCORED`) displayed directly on the Site Dossier without introducing false-equivalence artifacts into the MSI scoring.

---

## Where the Analogy Breaks: Physical Limitations

A core requirement emphasized by NASA judges is understanding that **Earth cannot replicate space completely**. Uncritical analog claims can lead to catastrophic mission design failures.

PROTOTERRA explicitly calculates and displays **"Where the Analogy Breaks"** for every single site:
1. **Statistical Outlier Flagging:** Any environmental feature where the Earth candidate deviates from the target by more than $1.5\sigma$ is explicitly listed in red with physical units (e.g., *"+14.2° steeper 90th-percentile slope"*, *"-22.1 K lower thermal amplitude"*).
2. **Immutable Planetary Physics:** Every match report includes a mandatory physical boundary matrix:

| Planetary Variable | The Moon | Mars | Earth Analogs (Cannot Replicate) |
| :--- | :---: | :---: | :--- |
| **Surface Gravity** | $0.166\,g$ ($1.62\,\text{m/s}^2$) | $0.380\,g$ ($3.72\,\text{m/s}^2$) | **$1.000\,g$ ($9.81\,\text{m/s}^2$)**: Soil traction, rover rolling resistance, and structural loads must be mathematically scaled. |
| **Atmospheric Pressure** | $\sim 10^{-10}\,\text{Pa}$ (Hard Vacuum) | $\sim 610\,\text{Pa}$ ($\text{CO}_2$ hypobaric) | **$101,325\,\text{Pa}$**: Aerodynamic drag, convective cooling, and plume impingement differ drastically. |
| **Radiation Environment** | Solar cosmic rays & GCRs (unshielded) | Solar UV & GCRs (thin atmosphere) | **Magnetosphere & Ozone Shield**: Earth surface cannot test cosmic radiation dosage or solar proton events. |
| **Hydrological History** | 100% Impact & Volcanic morphology | Past water + current aeolian hyper-arid | **Continuous Biotic & Fluvial Reworking**: Earth rocks undergo precipitation weathering and biological weathering. |

---

## Social Impact & Democratizing Space Exploration

- **Accessible Field Testing for Emerging Nations:** Most analog missions spend tens of thousands of dollars traveling to the Arctic or Hawaii. PROTOTERRA identifies candidate analog sites across Mexico, Latin America, Africa, and Central Asia with verified logistical proximity to highways and regional airports.
- **Academic Empowerment:** Built by public university students in Sonora, Mexico, utilizing open data and local supercomputing (ACARUS / Yuca), proving that high-level planetary engineering tools can be developed anywhere.
- **STEM Education & Public Engagement:** Allows students, educators, and science centers to discover that a mountain range or volcanic field in their own state shares quantified morphometric characteristics with Jezero Crater or the Artemis III South Pole rim.

---

## Web Application Overview

The client application is built with **Vue 3**, **Vite**, and **TypeScript**, operating as an ultra-fast, client-side reactive Single-Page Application (SPA):

- 🪐 **Interactive Orbit Navigation:** Hash-routed 3D visual planetary browser spanning 7 dedicated views:
  - `/#/` — **Home:** 3D celestial system, mission selector, real-time planetary metrics.
  - `/#/results` — **Explorer & Site Sheet:** Interactive 3D celestial sphere, dynamic weight sliders, tactical Leaflet cartography, site dossier with orbital mineralogy, and planetary distribution charts.
  - `/#/challenge` — **The Challenge:** Formal NASA challenge framing, qualitative analog pitfalls, and core differentiators.
  - `/#/how-it-works` — **Pipeline Tour:** Interactive 6-stage architectural walkthrough explaining how raw rasters become actionable analog pairs.
  - `/#/algorithm` — **Mathematical Foundation:** RBF kernel formulations, scale-invariant geomorphometry, and sensitivity curves.
  - `/#/data` — **Data & Provenance:** Open dataset index and 10 high-resolution, full-color scientific EDA control maps.
  - `/#/about` — **The Crew:** Team Endurance CXXV roles, ACARUS supercomputing acknowledgments, and institutional sponsors.
- ⚡ **Real-Time Client-Side Filtering:** Moving any weight slider re-calculates MSI across all targets and re-sorts thousands of candidate pairings in **&lt;50 ms** without server round-trips.
- 🗺 **Spatial Radar & Leaflet Mapping:** High-contrast tactical cartography showing candidate site coordinates, satellite imagery, and road network proximity. Unselected candidates gently fade while selected targets pop as high-contrast beacons.
- 🔒 **Hardened Security Posture:** Zero external runtime vulnerabilities, self-hosted typography (eliminating third-party CDN tracking), and strict HTTP security headers (`Content-Security-Policy`, `X-Frame-Options: DENY`, `Strict-Transport-Security`).

---

## Technologies, Libraries & Frameworks

PROTOTERRA combines modern reactive web technologies, high-performance supercomputing libraries, and planetary GIS frameworks:

| Domain | Technology / Library | Application in PROTOTERRA |
| :--- | :--- | :--- |
| **Frontend Reactive Core** | **Vue 3 (Composition API)** | Reactive Single Page Application (SPA), state management, and real-time DOM updates |
| **Tooling & Bundler** | **Vite 6 / 8 & Rolldown** | Sub-second HMR development and optimized production asset bundling |
| **Type Safety** | **TypeScript 5.6** | Strict end-to-end typed data contracts (`Universe`, `AnalogMatch`, `Target`) |
| **Cartography & GIS** | **Leaflet 1.9** | Interactive geospatial tactical mapping, satellite tiles, and candidate coordinates |
| **3D Celestial Engine** | **Three.js** | Interactive 3D celestial orbital selector for Moon and Mars destinations |
| **Design System** | **RETÍCULA (SCSS)** | Custom telemetry console design system, technical layouts, and chamfered panels |
| **Micro-Interactions** | **Anime.js 4.5** | Smooth orbital transitions and planetary navigation animation engine |
| **Math & Formulas** | **KaTeX 0.19** | Fast client-side LaTeX formula rendering for algorithmic explainability |
| **HPC & Analytics** | **Python 3.11+** | High-performance planetary data processing and scientific feature extraction |
| **Job Scheduling** | **Slurm Workload Manager** | Batch computing orchestration across parallel nodes on the Yuca supercomputer |
| **Geoprocessing** | **GDAL / OGR & Rasterio** | Reprojection to 32 km local AEQD, raster tiling, and geospatial transform operations |
| **Scientific Computing** | **NumPy & SciPy** | Fast vectorized morphometric operations (slopes, TRI, hypsometry) and RBF distance kernels |
| **Machine Learning** | **Scikit-Learn** | Unsupervised K-Means clustering generating 30 global geomorphological archetypes |
| **Unit Testing** | **Pytest** | Automated test suite validating feature extraction and pipeline math with synthetic data |
| **Cloud & Deployment** | **Firebase Hosting** | Global edge CDN hosting with strict HTTP security headers (`CSP`, `HSTS`, `X-Frame`) |

---

## Quick Start & Installation

### Frontend Web App (Vue 3 + Vite)

**Prerequisites:** Node.js 20+

```bash
# Clone the repository
git clone https://github.com/OwenSolis03/prototerra.git
cd prototerra/app

# Install dependencies
npm install

# Start local development server
npm run dev
```
Open `http://localhost:5173` in your browser.

To generate a production build:
```bash
npm run build
```

---

### High-Performance Python Pipeline

**Prerequisites:** Python 3.11+, GDAL, Rasterio, NumPy, SciPy, Scikit-Learn

```bash
# Create and activate virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install pipeline dependencies
pip install -r scripts/pipeline/requirements.txt

# Run synthetic unit test suite (no cluster data required)
pytest -q tests
```

To run a task manually:
```bash
PYTHONPATH=scripts python -m pipeline.targets --help
```

---

## Use of Artificial Intelligence

In compliance with NASA Space Apps Challenge regulations, AI usage in PROTOTERRA was dual-faceted and transparently documented:

1. **Algorithmic Machine Learning:**
   - **K-Means Clustering:** Applied via Scikit-Learn to segment high-dimensional planetary terrain vectors into 30 representative geomorphological archetypes per celestial body.
   - **RBF Distance Kernel Modeling:** Deterministic multivariate distance computation across non-linear environmental dimensions.
2. **AI-Assisted Software Development:**
   - **Claude (Anthropic):** Utilized for initial system architecture planning, mathematical formulations, documentation structuring, and cluster data inspection.
   - **Gemini (Google Antigravity Orchestrator):** Utilized for pipeline module implementation, Slurm batch scripting, synthetic unit test suite generation (`pytest`), frontend reactivity optimization, and security audits.
   - **Human Oversight:** All algorithm definitions, planetary coordinate anchors, cluster job launches, and final scientific conclusions were reviewed, validated, and approved by human team members.

---

## Repository Structure

```text
prototerra/
├── app/                          # Official Vue 3 + Vite web application
│   ├── public/                   # Static assets, analogs_universe.json, icons
│   ├── src/                      # TypeScript components, views, algorithms, styles
│   └── package.json              # Frontend dependencies and build scripts
├── data/                         # Hand-written definitions (targets, limits, overrides)
├── docs/                         # Scientific documentation, implementation plans, lineage
│   ├── assets/                   # Vector logos, visual assets & QR codes
│   ├── diagrams/                 # Interactive HTML system architecture diagrams
│   ├── submission.md             # Space Apps submission checklists & timelines
│   ├── value_proposition.md      # Pitch deck talking points & differentiators
│   └── HISTORY.md                # Comprehensive development logbook
├── models/                       # Mathematical similarity model documentation
├── scripts/                      # High-performance processing code
│   ├── pipeline/                 # Core Python modules (geo, features, matching, export)
│   ├── jobs/                     # Slurm cluster submission scripts for Yuca HPC
│   └── tools/                    # Data downloaders and verification utilities
├── tests/                        # Automated unit tests (synthetic data, pytest)
└── README.md                     # Project documentation & overview
```

---

## The Crew & Acknowledgments

### Team Endurance CXXV
We are Computer Science students from Hermosillo, Sonora, Mexico, united by a passion for aerospace technologies, high-performance computing, and scientific problem-solving.

| Member | Focus Area & Role Contributions | Profile |
| :--- | :--- | :--- |
| **Ángel Fernando Bórquez Guerrero** | **Frontend Aesthetic & Development Lead:** Designed the visual aesthetic and user interface styling; programmed and integrated the web application (AI-assisted). | [LinkedIn](https://www.linkedin.com/in/fernandoborquez/) |
| **Elías Peregrina Cázares** | **Pitch Script & Presentation Strategy:** Co-developed the presentation script and pitch narrative in collaboration with Emily and Flor; presentation preparation. | [LinkedIn](https://www.linkedin.com/in/el%C3%ADas-peregrina-c%C3%A1zares-4886503a7/) |
| **Flor María Machado Félix** | **Branding Co-Design, Speech Scripting & Lead Speaker:** Co-created the PROTOTERRA project name; illustrated original logo concepts and drafts; authored the presentation speech and serves as the lead pitch speaker. | [LinkedIn](https://www.linkedin.com/in/flor-maria-machado-felix-a318633a8/) |
| **Emily Margarita Beltrán Zazueta** | **Branding Co-Design, Slide Deck & Content Strategy:** Co-created the PROTOTERRA project name; designed the presentation slide deck layout and visual assets; led research content curation. | [LinkedIn](https://www.linkedin.com/in/emily-beltran-b712a2421/) |
| **Javier Leonardo Miranda Sánchez** | **Frontend Design Architecture:** Conceived and created the initial frontend design proposal, user journey mockups, and early interactive interface concepts. | [LinkedIn](https://www.linkedin.com/in/javier-miranda-sanchez-201aa1383/) |
| **Owen Adiel Solis Zatarain** | **HPC Orchestration & Systems Architecture Lead:** Designed and orchestrated the planetary data processing pipeline on the Yuca supercomputer (ACARUS); core pipeline programming, data engineering, and technical coordination. | [LinkedIn](https://www.linkedin.com/in/owen-solis/) |

### Institutional Acknowledgments
This project was made possible through the generous collaboration and computational resources provided by **ACARUS** (*Área de Cómputo de Alto Rendimiento de la Universidad de Sonora*), granting access to the **Yuca supercomputer**. We also extend our gratitude to the organizing committee and mentors of **[NASA Space Apps Sonora 2026](https://spaceappssonora.org/)** hosted at **Tecnológico de Monterrey, Campus Sonora Norte**.

<p align="center">
  <b>PROTOTERRA · Endurance CXXV · 2026</b><br>
  <em>From Data to Action. Grounded in Earth. Built for Beyond.</em>
</p>
