# Midterm Assignment – Answer Sheet

**Student name:** Sachin Ravi (S-3563545), MSc M-GEO (GeoAI)
**Date:** 16 December 2026
**Case study:** a 3D PM2.5 digital twin of a site on the University of Twente campus, based on my MSc thesis *Fusing static, bicycle and UAV low-cost sensors: effects on PM2.5 prediction error and uncertainty*.

> This is a plan, not results. The data I already have: a test campaign (13 Nov 2026: drone profiles, bike, two nodes, a background unit), a co-location with RIVM (16 Nov) and a main campaign (16 Dec 2026: drone profiles, bike, six nodes, a background unit). Three out of four thesis sessions have not been flown yet. So I build the twin on the test campaign and the one main campaign first. I need the coordinator's approval to use thesis data (asked on 16 Dec). If I do not get it, I use open data only.

## Preparation: existing Digital Twins

### Example 1: Twekkelerveld neighbourhood twin (energy and ecology)

**Link for access:** https://a-neighbourhood-scale-urban-digital-twin-for-energy-ecolog.pages.dev/

| Question | Answer |
| --- | --- |
| What is the goal of the Digital Twin? | Test energy and ecology measures for one Enschede neighbourhood before money is spent. |
| What questions can it answer? | How trees, PV, insulation and green roofs change heat, energy, CO₂ and cost; trade-offs (shade vs PV); the best scenario within a budget. |
| What is positive? | Clear scenario controls and presets per role; restricted data is kept out; it combines several domains. |
| What would you have done differently? | Add 3D (roofs and shade drive the results), show uncertainty next to modelled values, and add live data. |
| Who are the target audience and stakeholders? | Municipal planners, housing corporations, community groups, researchers. |
| How are outcomes measured? | UHI (°C), NDVI, energy and PV (MWh), CO₂, cost (€), a weighted score. |

### Example 2: RIVM Samen Meten data portal

**Link for access:** https://samenmeten.rivm.nl (API: https://api-samenmeten.rivm.nl/v1.0)

| Question | Answer |
| --- | --- |
| What is the goal of the Digital Twin? | Share air-quality data from low-cost sensors of citizens and municipalities. |
| What questions can it answer? | What a sensor measured and when; how it compares with reference stations; where the sensors are. |
| What is positive? | About 4,000 sensors (de Ruiter et al., 2024); an OGC SensorThings API that my thesis and Exercise 9 use directly; calibration against the national network. |
| What would you have done differently? | Add an interpolated surface, uncertainty *between* sensors, and height. My twin fills this gap. |
| Who are the target audience and stakeholders? | Citizen initiatives, municipalities, RIVM, researchers. |
| How are outcomes measured? | Number of active sensors, data availability, agreement with reference stations. |

## 1. Decision Making

### 1.1 Study case

An open area of about 120 × 210 m on the UT campus, inside a 543 m bicycle loop. Drienerlolaan (traffic) is on the west, a cycle path on the south, water on the east, and rows of trees around it. Inside are four UAV profile columns (U1–U4), six static nodes (S1–S4 next to the columns; S5–S6 kept apart for validation) and a background unit (N).

![Area of interest with the campaign layout](figures/aoi.png)

*Why this area?* This is my thesis site, so the twin answers a real question with data I collect myself, and I am allowed to do fieldwork there. A busy road, open grass, water and tall trees make PM2.5 change across the site and with height. The main 3D obstacles are **trees, not buildings** (section 3.6). The project fits in 9 weeks, and the method can be used at other sites.

**What is your Digital Twin's goal?**

To show how well PM2.5 can be mapped **at ground level and at height** with each combination of low-cost platforms (static nodes, bicycle, UAV), and **where the map is still uncertain**, so the next campaign can be planned on evidence.

**What questions can your Digital Twin answer?**

- **Decision question (primary user):** *For the next campaign at this site, which combination of platforms should we use, and where and at which heights should we add measurements, to bring the PM2.5 prediction uncertainty below an agreed level?*
- How much do bike and UAV data reduce the ground-level error and uncertainty, compared with static nodes alone?
- Where and at which heights is PM2.5 still uncertain? Do UAV profiles give better predictions than simply using the ground value at all heights?
- Are the planned positions far enough from trees and buildings?
- What do the nodes measure now, compared with a reference?

**Who are your target audience and stakeholders?**

| Stakeholder | Who are they? | What would make them happy? | What do they demand from a Digital Twin? | Geoinformation literacy (low / medium / high) | Domain knowledge of the theme (low / medium / high) |
| --- | --- | --- | --- | --- | --- |
| **Primary user:** campaign planner | Plans low-cost monitoring, for example an Enschede air-quality officer who works with Samen Meten (I am also a user, for my next thesis campaign) | Knowing which mix of platforms is worth it and where to measure next | Error and uncertainty per combination, explained simply; where each value comes from | Medium: uses viewers, not code | Medium to high: knows air quality, not kriging |
| Thesis supervisors (ITC) | Guide and assess the thesis method | Results that can be repeated | Measured and modelled values kept apart; validation on data kept apart | High | High |
| ITC UAV centre (pilot) | Flies the drone, holds the flight logs | Safe flights | Heights of obstacles; no publication without agreement | High | Low |
| Samen Meten network (RIVM, citizen sensor groups) | Provide and reuse sensor data | Results that come back to them | A standard interface | Low to medium (RIVM staff: high) | Medium (RIVM staff: high) |

**Summary of the user requirements: what are the expected outcomes and measurements?**

For each combination – static only (S), S+bike, S+UAV, all three – a ground map of PM2.5 **with** its uncertainty and one quality number; PM2.5 and its uncertainty from 10 to 45 m, compared with the baseline "same as the ground"; a check that planned positions are clear of obstacles; live readings compared with a reference. No value is shown without its uncertainty and its source, and other tools can reuse all outputs.

**How will you measure these outcomes?**

| Indicator name | Description | Unit of measurement | Frequency |
| --- | --- | --- | --- |
| I1 Ground prediction error | RMSE and mean error at the nodes kept apart (S5, S6) and at blocks of bike-route segments kept apart, per combination, also compared with a plain mean | µg/m³ | Per campaign session flown |
| I2 Ground uncertainty | Mean and 90th percentile of the kriging SD over the ground grid, plus the standardised error (error ÷ SD) to check that the SD is realistic | µg/m³; – | Per session |
| I3 Uncertainty reduction | Change of I2 compared with static only | % | Per session |
| I4 Vertical prediction error | RMSE at a UAV column kept apart: ground prediction + learned vertical adjustment, compared with the ground value used at all heights | µg/m³ | Per UAV flight |
| I5 Uncertain air | Share of grid cells × height levels (10–45 m) with an SD above a threshold (set after the first session) | % | Per flight |
| I6 Placement clearance | Share of node and profile positions at least 5 m from any object taller than 2.5 m (AHN, 3DBAG) | % of positions | Per layout change |
| I7 QC pass rate | Share of records kept after quality control, per platform | % | Per session |
| I8 Live node offset | Latest hourly PM2.5 per node minus the campus Ohnics units and RIVM NL10821 | µg/m³ | Hourly |

### 1.2 Requirements and functionalities (worked backwards from the question)

Decision → question → indicators → functionalities (Cárdenas-León et al., 2026). Priorities: MoSCoW.

| Need | Indicator | Functionality | Priority |
| --- | --- | --- | --- |
| Compare platform mixes | I1–I3 | **F4** combination switch: prediction / SD / difference maps + comparison chart | Must |
| Know what was measured where | I7 | **F3** campaign layer: bike track and UAV columns coloured by PM2.5, with a session selector | Must |
| Understand the site in 3D | context for I4–I6 | **F1** 3D scene: terrain, trees (AHN), buildings (3DBAG), loop, nodes, columns | Must |
| Live situation | I8 | **F2** live node layer (hourly) with a reference | Must |
| Others can use the results | all | **F7** OGC API – Features service that I provide | Must |
| Uncertainty at height | I4, I5 | **F5** height slider through the 8 levels | Should |
| Safe, valid positions | I6 | **F6** clearance check for nodes and columns | Should |
| Trust in the data | I7 | **F8** QC panel | Could |
| Access with normal language | – | AI agent that uses F7 | Won't (this course) |

## 2. Collection and Interactions

### 2.1 Data needs

| Data needed | Purpose in the Digital Twin | Available? (yes / no / partly) | Open source or proprietary | Source and link | How you will collect or access it | Format | Licence | Share publicly? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Static nodes: 6 senseBox:home (SDS011, T/RH) | Ground observations, F2, I1, I8 | Partly (2 nodes in the test campaign; 6 in the 16 Dec main campaign) | Open | openSenseMap, via LoRaWAN → TTN | API / CSV export, every 60 s during sessions | CSV, UTC | PDDL 1.0 | Yes |
| senseBox:bike (SPS30) | Ground observations on the loop (S+B) | Partly (test campaign, 16 Dec main campaign) | Open | senseBox:bike app → openSenseMap | CSV export per ride | CSV, UTC | PDDL 1.0 once published | Yes, after cutting the start and end (my own route) |
| UAV PM (Winsen ZEHS04) + drone positions (PX4 logs) | Observations at 10–45 m (S+U), I4–I5 | Partly (test campaign, 16 Dec main campaign) | Restricted | ITC UAV centre | Logger CSV per flight; `.ulg` logs from the pilot | CSV (local time), ULG | To agree with the UAV centre and supervisors | **Not yet**: described in `final/data/README.md`; only summaries |
| Background unit Ohnics OHN-2 (tw-5005) | Background correction | Partly | Registered on Samen Meten, but no public observations yet (checked 15 Dec); minute data needs a login | Twente Ohnics dashboard | CSV (per minute) | CSV, UTC | Not stated | Only summaries (login details never in the repository) |
| Campus Ohnics tw-4222, tw-5004 | Live comparison (I8) | Yes | Open | Samen Meten SensorThings API | API, hourly | JSON | To confirm on the portal | Yes, with credit |
| RIVM NL10821 (Palas Fidas 200), 4.6 km away | Co-location reference, I8 | Yes | Open | Luchtmeetnet API | API, hourly | JSON | RIVM LML hourly data: CC BY 4.0 | Yes, with credit |
| 3DBAG | Buildings (F1, F6) | Yes | Open | https://3dbag.nl | 3D Tiles / CityJSON | 3D Tiles | CC BY 4.0 | Yes |
| AHN DSM + DTM 0.5 m | Ground height, tree heights (F1, F6) | Yes | Open | PDOK WCS | WCS | GeoTIFF | CC0 1.0 | Yes |
| BRT Achtergrondkaart | Basemap | Yes | Open | PDOK WMTS | WMTS | tiles | CC BY 4.0 | Yes (as a service) |
| OpenStreetMap paths | Bike-route segments (I1) | Yes | Open | Overpass API | osmnx | GeoJSON | ODbL 1.0 | Yes, with credit and share-alike |

**IP and sharing.** The repository is public. Code downloads the open sources, so the repository holds code and small derived files. Drone logs, the Ohnics data per minute (the hourly Ohnics series are public on Samen Meten) and anything under a thesis agreement stay out of GitHub. The repository describes these data and how to ask for them, and publishes only summarised outputs. Sensor keys and passwords are never committed. Only I ride the bike, and I cut the start and end of the track before publishing it.

## 3. Process and Analysis

### 3.1 How can the data interact with each other?

Every observation is linked through one **key set**: device ID, session ID, UTC time, and an EPSG:28992 position with height in m NAP (the WGS84 layout is converted once). The ZEHS04 local time is converted to UTC and matched to the drone's PX4 GPS time to get position and height. The AHN DTM gives heights above the ground, so the nodes (~1.5 m), the bike (~1 m) and the UAV (10–45 m) share one vertical axis. The background unit N is subtracted at the same minute and links all platforms. AHN and 3DBAG are linked to positions (clearance), and OSM paths define the validation blocks.

### 3.2 How can you process the data?

1. **QC (thesis RQ1):** remove ZEHS04 frames that fail the checksum (~44 % in the test), decode PM from the raw bytes, keep the last 10 s of each drone hover stop, take 5 s means, and flag high humidity. The co-location offsets are kept **as uncertainty**, not as corrections.
2. **Background correction:** subtract N.
3. **Ground kriging with measurement error**, with an exponential variogram fitted again for each combination (S, S+B, S+U, S+B+U).
4. **Height:** ground prediction + a vertical adjustment learned from the UAV columns; zero without UAV data (baseline). Four columns are too few for full 3D kriging.
5. **Validate** on the nodes, route blocks and UAV column kept apart → indicators → database → service → interface.

### 3.3 Flowchart

![Flowchart of the Digital Twin](figures/flowchart.png)

### 3.4 Methods and tools

| Step | Method | Tool | Why this choice? |
| --- | --- | --- | --- |
| Ingest, QC | Scripts, with the source of every column | Python (pandas, geopandas, httpx) | Repeatable; same pattern as Exercises 8–9 |
| Storage | Spatial database | PostGIS (backup: GeoPackage) | Keeps time series and 3D points together; pygeoapi reads it directly |
| Interpolation | Kriging with measurement error + vertical adjustment | gstools or PyKrige (to be decided) | Same method as the thesis; gives a value **and** its variance |
| Obstacles | Tree height = DSM − DTM; building heights | AHN, 3DBAG | Open and ready to use; trees are the main obstacles at this site |
| Service I provide | OGC API – Features | pygeoapi | Open standard with OpenAPI documentation; works in QGIS, on the web and with agents |
| Interface | Web 3D globe | CesiumJS | Shows 3D Tiles and points at their real height in a browser |

### 3.5 Architecture design

![Architecture of the Digital Twin](figures/architecture.png)

- **Used (consumed):** openSenseMap REST API, RIVM Samen Meten **OGC SensorThings API**, Luchtmeetnet API, 3DBAG **3D Tiles**, PDOK **WCS** (AHN) and **WMTS** (BRT), OSM **Overpass API**.
- **Provided:** an **OGC API – Features** service (pygeoapi) with the collections `nodes`, `observations`, `predictions` (points with value, SD, combination, session, height level) and `indicators`, as GeoJSON with an OpenAPI description. QGIS, dashboards or an AI agent can use it.
- **Why:** each layer can be replaced on its own, and every client – also my own interface – reads the same numbers from one service.
  - *Compared with a game-engine twin* (Twinmotion/Unreal): it looks better, but it gives no service, handles hourly data and uncertainty badly, and gives a video instead of results you can query. It is still useful for the presentation video.
  - *Compared with OGC SensorThings (FROST) as the service I provide:* very good for observations, and RIVM uses it, but it is a heavy Java system and it cannot hold prediction grids. OGC API – Features holds both in one light Python server.

### 3.6 3D representation: which level of detail does the user need?

- **Trees matter more than buildings:** the placement rule (at least 5 m from anything taller than 2.5 m) and the pilot's safety distance depend on tree heights, so the most important obstacle layer is an **AHN tree-height model** (DSM − DTM).
- **Buildings: 3DBAG LoD1.2.** The nearest buildings are ~40 m to the east and only give context and heights. LoD2.2 roofs or LoD3 facades would not change any indicator, so a higher LoD is not better here (Biljecki et al., 2016).
- **Terrain:** AHN DTM, for heights above the ground.
- **The air** is the main 3D object: the ground grid at 8 levels (10–45 m), where each cell has a value, an SD and its source (measured / modelled / assumed). The cell size follows the data; smaller cells would only show artefacts.

## 4. Insights

### 4.1 UI mockup

![UI mockup of the Digital Twin](figures/ui-mockup.png)

*The values in the mock-up are examples.*

### 4.2 User interaction and expected outcomes

**How does the user interact with the Digital Twin?**

The planner chooses a session and a combination, switches between prediction, uncertainty and the difference with static only, and moves a height slice. Clicking a node, column or cell shows the value ± SD. Dragging a planned position shows its clearance. A panel shows I1–I8, and other tools use the API.

**What are the expected outcomes?**

An answer based on evidence to "is it worth adding bike and/or UAV data, and where?" (I1–I5). The answer must be clear even when, as in the test, the differences between sensors are larger than the real differences in PM2.5. Also: uncertainty maps to plan the next campaign, checked positions for the pilot, and a service others can reuse.

## 5. Work plan, risks and fallback

Final: 29 Jan. Presentation: 22 Jan – a **recorded video** (this is allowed), because I am abroad from 29 Dec to 21 Jan (I land the evening before) and I present for another course that day. I cannot do fieldwork while I am away, so I start building on the test campaign and the 16 Dec main campaign.

| Week | Dates | Work | Deliverable |
| --- | --- | --- | --- |
| 51 | 16–20 Dec | Midterm; data approvals; load test campaign, 16 Dec main campaign + co-location; live data import | Data in PostGIS, data README |
| 52 | 21–28 Dec | pygeoapi; Cesium scene (trees, buildings); F6 | Service v0.1 (tag) |
| 1 | 29 Dec–4 Jan | (abroad) ground kriging per combination on the 16 Dec campaign (and the test data); `predictions` | Grids S, S+B, S+U, S+B+U |
| 2 | 5–11 Jan | (abroad) vertical adjustment + baseline; F4, F5 | Interface v0.2 |
| 3 | 12–18 Jan | (abroad) indicator panel, HOW documentation; record the presentation video | Draft final, video |
| 4 | 19–25 Jan | Submit the video by 22 Jan 17:00; Q&A; add any new session that was flown | Presentation |
| 5 | 26–29 Jan | Final runs, reflections, AI section, final tag | Final submission |

| Risk | Likelihood | Fallback |
| --- | --- | --- |
| No more sessions flown before the final (pilot, weather) | High | Use the 16 Dec main campaign and the 13 Nov test campaign; add new sessions through the same pipeline |
| Only 1–2 flights | High | Indicators per flight; 4 columns × 8 levels allow leaving one column out; shown as a demonstration |
| Too few points for a variogram | High | Use a nugget-only variogram or one fitted on the bike data; report the wider SD |
| Differences between sensors larger than real differences (seen in the test) | High | Show it: treat the offsets as uncertainty, compare with a plain mean (I1) |
| Drone data cannot be shared | Medium | Keep raw logs private; publish summarised levels and indicators |
| Problems with CesiumJS / 3D Tiles | Medium | deck.gl or QGIS 3D on the same API |
| Hosting the service | Medium | Run it locally with documented commands (as in Exercise 9) |

## References

Biljecki, F., Ledoux, H., & Stoter, J. (2016). An improved LOD specification for 3D building models. *Computers, Environment and Urban Systems, 59*, 25–37.
Cárdenas-León, I., Nourian, P., Koeva, M., & Pfeffer, K. (2026). Where to start with urban digital twins? Backward-chaining key indicators for cross-sector water, heat, and housing impact analysis. *Computers, Environment and Urban Systems, 131*, 102512.
De Ruiter, H., Hendricx, W., Volten, H., Verhoeven, E., & Woutersen, A. (2024). *Data, dialoog en infrastructuur: de opbrengst van acht jaar Samen Meten* (RIVM-rapport 2024-0186). RIVM. https://doi.org/10.21945/RIVM-2024-0186
openSenseMap data licence: https://sensebox.de/en/opensensemap (PDDL 1.0).
