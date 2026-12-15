# Midterm Assignment – Answer Sheet

**Student name:** Sachin Ravi (S-3563545), MSc M-GEO (GeoAI)
**Date:** 16 December 2026
**Case study:** a 3D PM2.5 digital twin of a University of Twente campus test site, built on my MSc thesis *Fusing static, bicycle and UAV low-cost sensors: effects on PM2.5 prediction error and uncertainty*.

> A plan, not results. Existing data: a test campaign (13 Nov 2026: drone profiles, bike, two nodes, background unit) and an RIVM co-location (16 Nov). The four thesis sessions are not yet flown, so the twin is built on the test campaign first and must work with **one session and one flight**. Thesis-data use needs the coordinator's approval (requested); the fallback is open data only.

## Preparation: existing Digital Twins

### Example 1: Twekkelerveld neighbourhood twin (energy and ecology)

**Link for access:** https://a-neighbourhood-scale-urban-digital-twin-for-energy-ecolog.pages.dev/

| Question | Answer |
| --- | --- |
| What is the goal of the Digital Twin? | Test energy and ecology interventions for one Enschede neighbourhood before money is spent. |
| What questions can it answer? | How trees, PV, insulation and green roofs change heat, energy, CO₂ and cost; trade-offs (shade vs PV); the best scenario within a budget. |
| What is positive? | Clear scenario controls and role presets; restricted data kept out; cross-domain. |
| What would you have done differently? | Add 3D (roofs and shade drive the results), uncertainty next to modelled values, and live data. |
| Who are the target audience and stakeholders? | Municipal planners, housing corporations, community groups, researchers. |
| How are outcomes measured? | UHI (°C), NDVI, energy and PV (MWh), CO₂, cost (€), a weighted score. |

### Example 2: RIVM Samen Meten data portal

**Link for access:** https://samenmeten.rivm.nl (API: https://api-samenmeten.rivm.nl/v1.0)

| Question | Answer |
| --- | --- |
| What is the goal of the Digital Twin? | Share air-quality data from citizen and municipal low-cost sensors. |
| What questions can it answer? | What a sensor measured and when; how it compares with reference stations; where sensors are. |
| What is positive? | About 4,000 public sensors; an OGC SensorThings API that my thesis and Exercise 9 use directly; calibration against the national network. |
| What would you have done differently? | Add an interpolated surface, uncertainty *between* sensors, and height – the gap my twin addresses. |
| Who are the target audience and stakeholders? | Citizen initiatives, municipalities, RIVM, researchers. |
| How are outcomes measured? | Active sensors, data availability, agreement with reference stations. |

## 1. Decision Making

### 1.1 Your study case

**Study case:** an open block of about 80 × 200 m on the UT campus, enclosed by a 543 m bicycle loop: Drienerlolaan (traffic) on the west, a cycle path on the south, water on the east, tree belts around it. Inside: four UAV profile columns (U1–U4), six static nodes (S1–S4 next to the columns, S5–S6 held out for validation) and a background unit (N).

![Area of interest with the campaign layout](figures/aoi.png)

*Why this area?* It is my thesis site, so the twin answers a real question with data I collect myself, and fieldwork is permitted there. A traffic edge, open grass, water and tall trees let PM2.5 vary across the site and with height; the main 3D obstacles are **trees, not buildings** (section 3.6). It fits 9 weeks, and the method transfers to other sites.

**What is your Digital Twin goal?**

To show how well PM2.5 can be mapped **at ground level and at height** with each combination of low-cost platforms (static nodes, bicycle, UAV), and **where the map is still uncertain**, so the next campaign can be designed with evidence.

**What questions can your Digital Twin answer?**

- **Decision question (primary user):** *For the next campaign at this site, which platform combination should be deployed, and where and at which heights should extra measurements go, to bring PM2.5 prediction uncertainty below an agreed level?*
- How much do bike and UAV data reduce ground-level error and uncertainty compared with static nodes alone?
- Where and at which heights is PM2.5 still uncertain; do UAV profiles beat holding the ground value upward?
- Are planned positions clear of trees and buildings?
- What do the nodes read now, against a reference?

**Who are your target audience and stakeholders?**

| Stakeholder | Who are they? | What would make them happy? | What do they demand from a Digital Twin? | Geoinformation literacy (low / medium / high) | Domain knowledge of the theme (low / medium / high) |
| --- | --- | --- | --- | --- | --- |
| **Primary user:** campaign planner | Designs low-cost monitoring, e.g. an Enschede air-quality officer working with Samen Meten, or me | Knowing which platform mix is worth it and where to measure next | Error and uncertainty per combination, provenance | Medium: viewers, not code | High |
| Thesis supervisors (ITC) | Owners of the method | Reproducible results | Measured vs modelled kept apart; held-out validation | High | High |
| ITC UAV centre (pilot) | Flies the drone, owns the logs | Safe flights | Obstacle heights; no publication without agreement | High | Medium |
| Samen Meten / AD4GD community | Data providers, re-users | Results flow back | A standard interface | High | High |

**Summary of the user requirements: what are the expected outcomes and measurements?**

Per combination – static only (S), S+bike, S+UAV, all three – a ground map of PM2.5 **with** its uncertainty and one quality number; PM2.5 and uncertainty from 10 to 45 m against the "same as the ground" baseline; obstacle clearance of planned positions; live readings against a reference. No value without its uncertainty and provenance; outputs reusable by other tools.

**How will you measure these outcomes?**

| Indicator name | Description | Unit of measurement | Frequency |
| --- | --- | --- | --- |
| I1 Ground prediction error | RMSE and mean error at held-out nodes (S5, S6) and held-out blocks of bike-route segments, per combination, also against a plain mean | µg/m³ | Per campaign session flown |
| I2 Ground uncertainty | Mean and 90th percentile kriging SD over the ground grid, plus standardised error (error ÷ SD) to check that the SD is honest | µg/m³; – | Per session |
| I3 Uncertainty reduction | Change of I2 against static-only | % | Per session |
| I4 Vertical prediction error | RMSE at a held-out UAV column: ground prediction + learned vertical adjustment vs ground value held upward | µg/m³ | Per UAV flight |
| I5 Uncertain air | Share of grid cells × height levels (10–45 m) with SD above a threshold (set after the first session) | % | Per flight |
| I6 Placement clearance | Share of node and profile positions ≥ 5 m from any object taller than 2.5 m (AHN, 3DBAG) | % of positions | Per layout revision |
| I7 QC pass rate | Records kept after quality control, per platform | % | Per session |
| I8 Live node offset | Latest hourly PM2.5 per node minus the campus Ohnics units and RIVM NL10821 | µg/m³ | Hourly |

### 1.2 Requirements and functionalities (worked backwards from the question)

Decision → question → indicators → functionalities (Cárdenas-León et al., 2026a). Priorities: MoSCoW.

| Need | Indicator | Functionality | Priority |
| --- | --- | --- | --- |
| Compare platform mixes | I1–I3 | **F4** combination switch: prediction / SD / difference maps + comparison chart | Must |
| Know what was measured where | I7 | **F3** campaign layer: bike track and UAV columns coloured by PM2.5, session selector | Must |
| Understand the site in 3D | context for I4–I6 | **F1** 3D scene: terrain, trees (AHN), buildings (3DBAG), loop, nodes, columns | Must |
| Live situation | I8 | **F2** live node layer (hourly) with reference | Must |
| Others can use the results | all | **F7** provided OGC API – Features service | Must |
| Uncertainty at height | I4, I5 | **F5** height slider through the 8 levels | Should |
| Safe, valid positions | I6 | **F6** clearance check for nodes and columns | Should |
| Trust in the data | I7 | **F8** QC panel | Could |
| Natural-language access | – | AI agent calling F7 | Won't (this course) |

## 2. Collection and Interactions

### 2.1 Data needs

| Data needed | Purpose in the Digital Twin | Available? (yes / no / partly) | Open source or proprietary | Source and link | How you will collect or access it | Format | Licence | Share publicly? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Static nodes: 6 senseBox:home (SDS011, T/RH) | Ground observations, F2, I1, I8 | Partly (2 nodes in the test; 6 for the sessions) | Open | openSenseMap, via LoRaWAN → TTN | API / CSV export, 60 s during sessions | CSV, UTC | PDDL 1.0 | Yes |
| senseBox:bike (SPS30) | Ground observations on the loop (S+B) | Partly (test campaign) | Open | senseBox:bike app → openSenseMap | CSV export per ride | CSV, UTC | PDDL 1.0 once published | Yes, after trimming start and end (my own route) |
| UAV PM (Winsen ZEHS04) + drone positions (PX4 logs) | Observations at 10–45 m (S+U), I4–I5 | Partly (test campaign) | Restricted | ITC UAV centre | Logger CSV per flight; `.ulg` logs from the pilot | CSV (local time), ULG | To agree with the UAV centre and supervisors | **Not yet**: described in `final/data/README.md`; aggregates only |
| Background unit Ohnics OHN-2 (tw-5005) | Background normalisation | Partly | Open hourly; minute data via login | Hourly: Samen Meten; minute: Twente Ohnics dashboard | API (hourly); CSV (minute) | JSON / CSV, UTC | Hourly: as Samen Meten; minute: not stated | Hourly yes; minute data aggregated only (credentials never in the repo) |
| Campus Ohnics tw-4222, tw-5004 | Live comparison (I8) | Yes | Open | Samen Meten SensorThings API | API, hourly | JSON | To confirm on the portal | Yes, with attribution |
| RIVM NL10821 (Palas Fidas 200), 4.6 km away | Co-location reference, I8 | Yes | Open | Luchtmeetnet API | API, hourly | JSON | RIVM LML hourly data: CC BY 4.0 | Yes, with attribution |
| 3DBAG | Buildings (F1, F6) | Yes | Open | https://3dbag.nl | 3D Tiles / CityJSON | 3D Tiles | CC BY 4.0 | Yes |
| AHN DSM + DTM 0.5 m | Ground height, tree heights (F1, F6) | Yes | Open | PDOK WCS | WCS | GeoTIFF | CC0 1.0 | Yes |
| BRT Achtergrondkaart | Basemap | Yes | Open | PDOK WMTS | WMTS | tiles | CC BY 4.0 | Yes (as a service) |
| OpenStreetMap paths | Bike-route segments (I1) | Yes | Open | Overpass API | osmnx | GeoJSON | ODbL 1.0 | Yes, attribution + share-alike |

**IP and sharing.** The fork is public. Open sources are fetched by code, so the repository holds code and small derived files. Drone logs, the minute-level Ohnics data (the hourly series is public on Samen Meten) and anything under a thesis agreement stay out of GitHub; the repository describes them and how to request them, and publishes aggregated outputs only. Sensor keys and credentials are never committed. Only I ride the bike; the track is trimmed at start and end before publication.

## 3. Process and Analysis

### 3.1 How can the data interact with each other?

Every observation joins one **spine**: device ID, session ID, UTC time, and EPSG:28992 position with height in m NAP (the WGS84 layout is converted once). ZEHS04 local time is converted to UTC and matched to the drone's PX4 GPS time for position and height; the AHN DTM gives heights above ground, so nodes (~1.5 m), bike (~1 m) and UAV (10–45 m) share one vertical axis. The background unit N, subtracted at the same minute, links all platforms. AHN and 3DBAG link to positions (clearance); OSM paths define validation blocks.

### 3.2 How can you process the data?

1. **QC (thesis RQ1):** drop ZEHS04 frames failing the checksum (~44 % in the test), decode PM from raw bytes, keep the last 10 s of each drone hover stop, 5 s means, humidity flags; co-location offsets kept **as uncertainty**, not corrections.
2. **Background normalisation:** subtract N.
3. **Ground kriging with measurement error**, exponential variogram refitted per combination (S, S+B, S+U, S+B+U).
4. **Height:** ground prediction + a vertical adjustment learned from the UAV columns; zero without UAV data (baseline). Four columns are too few for full 3D kriging.
5. **Validate** on held-out nodes, route blocks and a held-out column → indicators → database → service → interface.

### 3.3 Flowchart

![Flowchart of the Digital Twin](figures/flowchart.png)

### 3.4 Methods and tools

| Step | Method | Tool | Why this choice? |
| --- | --- | --- | --- |
| Ingest, QC | Scripted pipeline, provenance per column | Python (pandas, geopandas, httpx) | Reproducible; pattern from Exercises 8–9 |
| Storage | Spatial database | PostGIS (fallback GeoPackage) | Time series and 3D points together; read directly by pygeoapi |
| Interpolation | Kriging with measurement error + vertical adjustment | gstools or PyKrige (to be fixed) | Same method as the thesis; gives a value **and** its variance |
| Obstacles | Canopy height = DSM − DTM; building heights | AHN, 3DBAG | Open and ready; trees are the main obstacles at this site |
| Provided service | OGC API – Features | pygeoapi | Open standard with OpenAPI docs; works in QGIS, web, agents |
| Interface | Web 3D globe | CesiumJS | 3D Tiles and points at true height, in a browser |

### 3.5 Architecture design

![Architecture of the Digital Twin](figures/architecture.png)

- **Consumed:** openSenseMap REST API, RIVM Samen Meten **OGC SensorThings API**, Luchtmeetnet API, 3DBAG **3D Tiles**, PDOK **WCS** (AHN) and **WMTS** (BRT), OSM **Overpass API**.
- **Provided:** an **OGC API – Features** service (pygeoapi) with collections `nodes`, `observations`, `predictions` (points: value, SD, combination, session, height level) and `indicators`, as GeoJSON with an OpenAPI description, usable from QGIS, dashboards or an AI agent.
- **Why:** separate layers can each be replaced, and every client – including my own interface – reads the same numbers from one service.
  - *Against a game-engine twin* (Twinmotion/Unreal): better visuals, but no service, weak for hourly data and uncertainty, video instead of queryable results. Still useful for the presentation video.
  - *Against OGC SensorThings (FROST) as provided service:* ideal for observations and used by RIVM, but a heavy Java stack that does not model prediction grids. OGC API – Features carries both in one light Python server.

### 3.6 3D representation: which level of detail does the user need?

- **Trees over buildings:** the placement rule (≥ 5 m from anything > 2.5 m) and the pilot's clearance depend on tree heights, so the key obstacle layer is an **AHN canopy height model** (DSM − DTM).
- **Buildings: 3DBAG LoD1.2.** The nearest buildings are ~40 m east and only give context and heights; LoD2.2 roofs or LoD3 facades would change no indicator, so a higher LoD is not better here (Biljecki et al., 2016).
- **Terrain:** AHN DTM, for heights above ground.
- **The air** is the main 3D object: the ground grid at 8 levels (10–45 m), each cell with value, SD and provenance (measured/modelled/assumed). Cell size follows the data; finer cells would only show artefacts.

## 4. Insights

### 4.1 UI mockup

![UI mockup of the Digital Twin](figures/ui-mockup.png)

*Values in the mock-up are placeholders.*

### 4.2 User interaction and expected outcomes

**How does the user interact with the Digital Twin?**

The planner picks a session and combination, switches between prediction, uncertainty and difference from static-only, and moves a height slice. Clicking a node, column or cell shows value ± SD; dragging a planned position shows its clearance. A panel shows I1–I8; other tools use the API.

**What are the expected outcomes?**

An evidence-based answer to "is bike and/or UAV data worth adding, and where?" (I1–I5) – honest even when, as in the test, sensor offsets exceed real differences; uncertainty maps for the next campaign design; checked positions for the pilot; a reusable service.

## 5. Work plan, risks and fallback

Final: 29 Jan. Presentation: 22 Jan – a **recorded video** (allowed), as I am abroad 29 Dec–21 Jan (landing the evening before) and present for another course that day. No fieldwork while away, so the build starts on the test campaign.

| Week | Dates | Work | Deliverable |
| --- | --- | --- | --- |
| 51 | 16–20 Dec | Midterm; data approvals; load test campaign + co-location; live ingest | Data in PostGIS, data README |
| 52 | 21–28 Dec | pygeoapi; Cesium scene (trees, buildings); F6 | Service v0.1 (tag) |
| 1 | 29 Dec–4 Jan | (abroad) ground kriging per combination on the test data; `predictions` | Grids S, S+B, S+U, S+B+U |
| 2 | 5–11 Jan | (abroad) vertical adjustment + baseline; F4, F5 | Interface v0.2 |
| 3 | 12–18 Jan | (abroad) indicator panel, HOW documentation; record the presentation video | Draft final, video |
| 4 | 19–25 Jan | Submit video by 22 Jan 17:00; Q&A; add any newly flown session | Presentation |
| 5 | 26–29 Jan | Final runs, reflections, AI section, final tag | Final submission |

| Risk | Likelihood | Fallback |
| --- | --- | --- |
| No session flown before the final (pilot, weather) | High | Run on the 13 Nov test campaign; add sessions through the same pipeline |
| Only 1–2 flights | High | Indicators per flight; 4 columns × 8 levels allow leave-one-column-out; shown as a demonstration |
| Too few points for a variogram | High | Nugget-only fallback or bike-fitted variogram; wider SD reported |
| Offsets larger than real differences (seen in the test) | High | Show it: offsets as uncertainty, plain-mean comparison (I1) |
| Drone data not shareable | Medium | Raw logs private; publish aggregated levels and indicators |
| CesiumJS / 3D Tiles problems | Medium | deck.gl or QGIS 3D on the same API |
| Hosting the service | Medium | Local run with documented commands (as in Exercise 9) |

## References

Biljecki, F., Ledoux, H., & Stoter, J. (2016). An improved LOD specification for 3D building models. *Computers, Environment and Urban Systems, 59*, 25–37.
Cárdenas-León, I., Nourian, P., Koeva, M., & Pfeffer, K. (2026a). Where to start with urban digital twins? Backward-chaining key indicators for cross-sector water, heat, and housing impact analysis. *Computers, Environment and Urban Systems, 131*, 102512.
RIVM (2024). *Data, dialoog en infrastructuur: de opbrengst van acht jaar Samen Meten* (RIVM-rapport 2024-0186).
openSenseMap data licence: https://sensebox.de/en/opensensemap (PDDL 1.0).
