# Midterm Assignment – Answer Sheet

**Student name:** Sachin Ravi (S-3563545)
**Date:** 16 December 2026
**Case study:** a 3D PM2.5 digital twin of a University of Twente campus test site, built on my MSc thesis *Fusing static, bicycle and UAV low-cost sensors: effects on PM2.5 prediction error and uncertainty*.

> This is a plan, not results. The thesis campaign sessions run from December to February, so the twin is designed to work with **as little as one session with one UAV flight** (section 5). Using thesis data here needs the course coordinator's approval, which I am requesting; the fallback is open data only (section 2.1).

## Preparation: existing Digital Twins

### Example 1: Twekkelerveld neighbourhood twin (energy and ecology)

**Link for access:** https://a-neighbourhood-scale-urban-digital-twin-for-energy-ecolog.pages.dev/

| Question | Answer |
| --- | --- |
| What is the goal of the Digital Twin? | Test energy and ecology interventions for one Enschede neighbourhood before money is spent. |
| What questions can it answer? | How trees, PV, insulation and green roofs change heat, energy, CO₂ and cost; trade-offs (shade vs PV); the best scenario within a budget. |
| What is positive? | Clear scenario controls and role presets; restricted data kept out; cross-domain. |
| What would you have done differently? | Mostly 2D, although roofs and shading drive the results; no uncertainty next to modelled values; no live data, so it is closer to a scenario model than a twin. |
| Who are the target audience and stakeholders? | Municipal planners, housing corporations, community groups, researchers. |
| How are outcomes measured? | UHI (°C), NDVI, demand and PV (MWh), CO₂ (kt/yr), % vulnerable households, cost (€), NPV, a weighted score. |

### Example 2: RIVM Samen Meten data portal

**Link for access:** https://samenmeten.rivm.nl (API: https://api-samenmeten.rivm.nl/v1.0)

| Question | Answer |
| --- | --- |
| What is the goal of the Digital Twin? | Collect, show and share air-quality and noise data from citizen and municipal low-cost sensors. |
| What questions can it answer? | What a sensor measured and when; how it compares with reference stations; where sensors are. |
| What is positive? | About 4,000 public sensors; an OGC SensorThings API that my thesis and Exercise 9 use directly; calibration against the national network. |
| What would you have done differently? | Points on a 2D map only: no interpolated surface, no uncertainty *between* sensors, nothing above street level. That gap is what my twin addresses. |
| Who are the target audience and stakeholders? | Citizen initiatives, municipalities, RIVM, researchers. |
| How are outcomes measured? | Sensors and initiatives active, data availability, agreement with reference stations. |

## 1. Decision Making

### 1.1 Your study case

**Study case:** a campaign site of about 500 m on the University of Twente campus, Enschede, with a 543 m bicycle loop, water along its east side and a cycle path along its south side. The surrounding campus (about 1.5 × 2 km) is included for 3D context.

*Why this area?* It is my thesis site, so the twin answers a real research question with data I collect myself, and drone, bike and node fieldwork is feasible there. It has a source edge (cycle path), open space (water) and buildings of 10–30 m, inside the UAV's 10–45 m range. It is small enough for 9 weeks, and the method is not specific to Enschede.

**What is your Digital Twin goal?**

To show how well PM2.5 can be mapped **at ground level and at height** with each combination of low-cost platforms (static nodes, bicycle, UAV), and **where the map is still uncertain**, so the next campaign can be designed with evidence.

**What questions can your Digital Twin answer?**

- **Decision question (primary user):** *For the next campaign at this site, which platform combination should be deployed, and where and at which heights should extra measurements go, to bring PM2.5 prediction uncertainty below an agreed level?*
- How much do bike and UAV data reduce error and uncertainty at ground level compared with static nodes alone (thesis RQ2)?
- At which heights and places is PM2.5 still uncertain, and do UAV profiles beat extending ground values upwards (RQ3)?
- What is PM2.5 at the nodes now, and how far are they from the RIVM reference?
- What PM2.5 (± uncertainty) is expected at roof level of each building?

**Who are your target audience and stakeholders?**

| Stakeholder | Who are they? | What would make them happy? | What do they demand from a Digital Twin? | Geoinformation literacy (low / medium / high) | Domain knowledge of the theme (low / medium / high) |
| --- | --- | --- | --- | --- | --- |
| **Primary user:** campaign / network planner | Designs low-cost air-quality monitoring, e.g. a Municipality of Enschede air-quality officer working with Samen Meten, or me planning the next session | Knowing which platform mix is worth its cost and where to measure next | Error and uncertainty per combination, maps of high uncertainty, provenance | Medium: uses viewers, not code | High |
| Thesis supervisors (ITC) | Scientific owners of the method | Results traceable and reproducible | Measured, modelled and assumed values kept apart; validation on held-out data | High | High |
| ITC UAV centre | Flies the drone, owns the logs | Safe flights, correct use and credit | Building heights near profiles; no publication without agreement | High | Medium |
| UT Campus & Facility Management | Manages the buildings | Knowing whether roof-level air (air intakes) is affected | Click a building: PM2.5 ± SD at roof height | Low | Low |
| Samen Meten / AD4GD community | Data providers and re-users | Data reused correctly, results flow back | A standard interface to the results | High | High |

**Summary of the user requirements: what are the expected outcomes and measurements?**

The planner wants to see (1) for each combination – static only (S), S+bike, S+UAV, all three – a ground map of predicted PM2.5 **with** its uncertainty and one number for its quality; (2) how PM2.5 and its uncertainty change from 10 to 45 m, and whether UAV profiles improve on "same as the ground"; (3) the live situation at the nodes against the RIVM station. No value is shown without its uncertainty and provenance, and outputs must be reusable by other tools.

**How will you measure these outcomes?**

| Indicator name | Description | Unit of measurement | Frequency |
| --- | --- | --- | --- |
| I1 Ground prediction error | RMSE at the 2 held-out static nodes and held-out road-segment blocks, per combination | µg/m³ | Per campaign session flown (1–4, Dec–Feb) |
| I2 Ground uncertainty | Mean and 90th percentile kriging SD over the 5 m ground grid, per combination | µg/m³ | Per session |
| I3 Uncertainty reduction | Change of I2 against static-only | % | Per session |
| I4 Vertical prediction error | RMSE at held-out UAV levels (leave-one-profile-out): 3D kriging vs extending ground values upwards | µg/m³ | Per UAV flight |
| I5 High-uncertainty air volume | Share of voxels (0–45 m) with SD above a threshold (initially 5 µg/m³, revised after session 1) | % of volume | Per session |
| I6 Roof-level PM2.5 | Prediction ± SD at each building's 3DBAG roof height | µg/m³ | Per session |
| I7 QC pass rate | Records kept after quality control, per platform | % | Per session |
| I8 Live node offset | Latest hourly PM2.5 per node minus RIVM NL10821 | µg/m³ | Hourly |

### 1.2 Requirements and functionalities (worked backwards from the question)

Decision → question → indicators → functionalities (Cárdenas-León et al., 2026a). Priorities: MoSCoW.

| Need | Indicator | Functionality | Priority |
| --- | --- | --- | --- |
| Compare platform mixes | I1–I3 | **F4** combination switch: prediction / SD / difference maps + comparison chart | Must |
| Know what was measured where | I7 | **F3** campaign layer: bike and UAV points by PM2.5, session selector | Must |
| Understand the site in 3D | context for I4–I6 | **F1** 3D scene: 3DBAG LoD2.2, terrain, site, nodes, profiles | Must |
| Live situation | I8 | **F2** live node layer (hourly) with RIVM reference | Must |
| Others can use the results | all | **F7** provided OGC API – Features service | Must |
| Uncertainty at height | I4, I5 | **F5** height slider through the voxel grid | Should |
| Roof-level question | I6 | **F6** building click → roof height, PM2.5 ± SD | Should |
| Trust in the data | I7 | **F8** QC panel | Could |
| Natural-language access | – | AI agent calling F7 | Won't (this course) |

## 2. Collection and Interactions

### 2.1 Data needs

| Data needed | Purpose in the Digital Twin | Available? (yes / no / partly) | Open source or proprietary | Source and link | How you will collect or access it | Format | Licence | Share publicly? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 7 static senseBox:home nodes (SDS011, T/RH) | Ground observations, F2, I1, I8 | Partly (being installed) | Open | openSenseMap API https://api.opensensemap.org | Thesis deployment; API, hourly | JSON | PDDL 1.0 | Yes |
| senseBox:bike (SPS30) | Ground observations on the loop (S+B) | No (Dec–Feb) | Open | openSenseMap / device export | Export per session | JSON/CSV | PDDL 1.0 once on openSenseMap | Yes |
| UAV profiles (Winsen ZEHS04) | Observations at 10–45 m (S+U), I4–I5 | No (Dec–Feb) | Restricted until agreed | ITC UAV centre | CSV log per flight | CSV | To agree with ITC UAV centre and supervisors | **Not yet**: described in `final/data/README.md`, aggregates only |
| RIVM NL10821 and Ohnics OHN-2 | Co-location offsets, I8 | Yes | Open | Samen Meten SensorThings API https://api-samenmeten.rivm.nl/v1.0 | API, hourly | JSON | To confirm on the portal (RIVM LML hourly data: CC BY 4.0) | Yes, with attribution |
| 3DBAG LoD2.2 | Buildings (F1), roof heights (F6) | Yes | Open | https://3dbag.nl | 3D Tiles or CityJSON | 3D Tiles / CityJSON | CC BY 4.0 | Yes |
| AHN DTM 0.5 m | Height above ground | Yes | Open | PDOK WCS | WCS | GeoTIFF | CC0 1.0 | Yes |
| BRT Achtergrondkaart | Basemap | Yes | Open | PDOK WMTS | WMTS | PNG tiles | CC BY 4.0 | Yes (as a service) |
| OpenStreetMap paths | Road-segment validation blocks (I1) | Yes | Open | Overpass API | osmnx | GeoJSON | ODbL 1.0 | Yes, attribution + share-alike |
| KNMI hourly wind (Twenthe) | Interpreting gradients | Yes | Open | https://www.knmi.nl | Download | CSV | To confirm | Yes |

**IP and sharing.** The fork is public. Open sources are fetched by code, so the repository holds code and small derived files. UAV logs and anything under a thesis agreement stay out of GitHub until supervisors and the ITC UAV centre agree; the repository then holds their description, access route and aggregated outputs.

## 3. Process and Analysis

### 3.1 How can the data interact with each other?

Every observation joins one **spine**: device/platform ID, session ID, UTC timestamp, and position in EPSG:28992 with height in m NAP. The AHN DTM turns NAP heights into heights above ground, so static (≈2 m), bike (≈1 m) and UAV (10–45 m) values share one vertical axis. The background node and NL10821 tie all sessions to one reference: the background is subtracted before kriging and added back after. 3DBAG links to predictions through position and roof height (F6); OSM paths define the validation blocks. It is the same spine idea as the Exercise 8 twin.

### 3.2 How can you process the data?

Ingest (hourly APIs, per-session files) → harmonise time, units, CRS and height → **quality control (RQ1)**: flags, range checks, a humidity filter (optical sensors over-read at high RH), time alignment, co-location offsets kept **as uncertainty**, not as corrections → background normalisation → **kriging refitted per combination** on a 5 m ground grid and a 10 × 10 × 5 m voxel grid (0–45 m, matching the UAV steps), anisotropic in height → validation (held-out nodes, road-segment blocks, leave-one-profile-out) → indicators → database → service → interface.

### 3.3 Flowchart

![Flowchart of the Digital Twin](figures/flowchart.png)

### 3.4 Methods and tools

| Step | Method | Tool | Why this choice? |
| --- | --- | --- | --- |
| Ingest, QC | Scripted pipeline, cached downloads, provenance per column | Python (pandas, geopandas, httpx) | Reproducible; pattern from Exercises 8 and 9 |
| Storage | Spatial database | PostGIS (fallback GeoPackage) | Time series and 3D points together; read directly by pygeoapi |
| Interpolation | Ordinary kriging, 2D and 3D | gstools / PyKrige | The thesis method; gives a value **and** its variance |
| Buildings | Existing LoD2.2 | 3DBAG (fallback CityJSON → glTF with cjio) | Open and ready; hand-modelling (Exercise 3) adds nothing here |
| Provided service | OGC API – Features | pygeoapi | Open standard with OpenAPI docs; works in QGIS, web, agents |
| Interface | Web 3D globe | CesiumJS | Streams 3D Tiles, shows points and voxels at true height, browser-based |

### 3.5 Architecture design

![Architecture of the Digital Twin](figures/architecture.png)

- **Consumed:** openSenseMap REST API, RIVM Samen Meten **OGC SensorThings API**, 3DBAG **3D Tiles**, PDOK **WCS** (AHN) and **WMTS** (BRT), OSM **Overpass API**.
- **Provided:** an **OGC API – Features** service (pygeoapi) with collections `nodes`, `observations`, `predictions` (3D points: value, SD, combination, session, height) and `indicators`, as GeoJSON with an OpenAPI description, usable from QGIS, dashboards or an AI agent.
- **Why:** data, processing, storage, service and interface are separate, so each can be replaced, and the interface reads only from my own service, so every client sees the same numbers.
  - *Against a desktop game-engine twin* (Twinmotion/Unreal): better visuals, but no service, weak support for hourly data and voxel uncertainty, and output is video rather than queryable results. I will still use it for the presentation video.
  - *Against OGC SensorThings (FROST) as the provided service:* semantically ideal for observations and used by RIVM, but it needs a Java/Tomcat stack and does not model prediction grids. OGC API – Features carries observations **and** predictions with one light Python server; a SensorThings mirror is a "could".

### 3.6 3D representation: which level of detail does the user need?

- **Buildings: 3DBAG LoD2.2 at the site, LoD1.2 elsewhere.** The questions concern air at height and at roof level. LoD1.2 can misplace sloped roofs by metres, comparable to the 5 m UAV step; LoD2.2 gets roof heights right for F6 and the drone obstacle check. LoD3 adds nothing because the kriging does not model air–building interaction: a higher LoD is not better here (Biljecki et al., 2016).
- **Terrain:** AHN DTM, used for heights above ground; the campus is flat, so a simple surface suffices visually.
- **The air** is the main 3D object: voxels of 10 × 10 × 5 m from 0–45 m with value and SD. The size follows the data (5 m profile steps, ~10 m bike sampling); finer voxels would only show interpolation artefacts.
- **Semantics:** each voxel and point carries provenance (measured/modelled/assumed), combination and session, so the twin is queryable, not only visual.

## 4. Insights

### 4.1 UI mockup

![UI mockup of the Digital Twin](figures/ui-mockup.png)

*Values in the mock-up are placeholders.*

### 4.2 User interaction and expected outcomes

**How does the user interact with the Digital Twin?**

The planner picks a session and a platform combination, switches between prediction, uncertainty and difference from static-only, and moves a height slice from 0 to 45 m. Clicking a node, building or voxel shows its value ± SD (and, for nodes, the live offset from RIVM). The right panel shows I1–I8; other tools read the same numbers through the API.

**What are the expected outcomes?**

Per session, an evidence-based answer to "is bike and/or UAV data worth adding, and where?" (I1–I5); maps of uncertain places and heights that feed the next campaign design; a standard, reusable service; and a first, uncertainty-aware roof-level estimate for facility management.

## 5. Work plan, risks and fallback

Final: 29 Jan; presentation/video: 22 Jan 17:00. **I am abroad 29 Dec–21 Jan (landing the evening of 21 Jan)**, so no fieldwork then and data-independent work in that period. The assignment allows a recorded video instead of live slides; I will record the demo video before travelling back, so a late flight cannot affect the deadline, and attend the Q&A.

| Week | Dates | Work | Deliverable |
| --- | --- | --- | --- |
| 51 | 16–20 Dec | Midterm; data approvals (coordinator, supervisors, UAV centre); ingest openSenseMap + RIVM | Hourly ingest, data README |
| 52 | 21–28 Dec | PostGIS schema; pygeoapi `nodes` + `observations`; Cesium + 3DBAG; QC on session 1 if flown | Service v0.1 (tag), 3D scene |
| 1 | 29 Dec–4 Jan | (abroad) 2D kriging on available data, `predictions` | Grids for S and S+B |
| 2 | 5–11 Jan | (abroad) 3D voxel kriging + baseline; F4, F5 | Interface v0.2 |
| 3 | 12–18 Jan | (abroad) F6, indicator panel, HOW documentation; record demo video | Draft final, video |
| 4 | 19–25 Jan | Video in by 22 Jan 17:00, Q&A; add newest session | Presentation |
| 5 | 26–29 Jan | Final runs, reflections, AI section, final tag | Final submission |

| Risk | Likelihood | Fallback |
| --- | --- | --- |
| Sessions delayed (weather, flight permission) | High | Build on static nodes + RIVM (live) and a documented synthetic 3D test field; add real sessions as they come |
| UAV data not shareable | Medium | Raw logs private; publish aggregated voxels and indicators |
| Only 1–2 UAV flights before the final | High | Indicators per flight, not per session; one flight still gives 4 profiles × 8 levels (32 points) + the bike-follow track, enough for leave-one-profile-out (4 folds) and for showing the method; results presented as a demonstration, not a statistical comparison |
| Too few points for a variogram (5 static training nodes; few UAV points) | High | Fit the variogram on the dense bike data and reuse it for static-only; fixed or pooled vertical anisotropy; wider SD reported honestly; profile-wise 1D fallback |
| Low-cost sensor bias, humidity | High | Offsets as uncertainty (thesis design); flag high-RH periods |
| CesiumJS / 3D Tiles problems | Medium | deck.gl or QGIS 3D on the same API |
| Hosting the service | Medium | Local run with documented commands (as in Exercise 9) |
| Working abroad | Medium | Everything on GitHub and laptop; video recorded before 21 Jan |

## References

Biljecki, F., Ledoux, H., & Stoter, J. (2016). An improved LOD specification for 3D building models. *Computers, Environment and Urban Systems, 59*, 25–37.
Cárdenas-León, I., Nourian, P., Koeva, M., & Pfeffer, K. (2026a). Where to start with urban digital twins? Backward-chaining key indicators for cross-sector water, heat, and housing impact analysis. *Computers, Environment and Urban Systems, 131*, 102512.
RIVM (2024). *Data, dialoog en infrastructuur: de opbrengst van acht jaar Samen Meten* (RIVM-rapport 2024-0186).
openSenseMap data licence: https://sensebox.de/en/opensensemap (PDDL 1.0).
