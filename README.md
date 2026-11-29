# CHRIST EnergyGuard – Campus Energy Optimization and Management

[![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.36%2B-FF4B4B.svg)](https://streamlit.io/)
[![Theme](https://img.shields.io/badge/UI%2FUX-Nimbus%20BI%20Theme-5B5BD6.svg)](#)
[![Academic Project](https://img.shields.io/badge/CHRIST%20University-MCA%20Python%20C3-green.svg)](#)

> **CHRIST EnergyGuard** is an intelligent campus electricity allocation and optimization platform developed for **CHRIST (Deemed to be University)** as part of the **MCA Python Programming C3 Assignment**. It models, stress-tests, and optimizes electricity distribution across 12 university buildings and 4 energy sources under 5 distinct operational scenarios.

---

## Table of Contents
1. [Project Overview](#project-overview)
2. [Key Differentiators](#key-differentiators)
3. [Project Folder Structure](#project-folder-structure)
4. [Installation & Setup](#installation--setup)
5. [How to Run the Application](#how-to-run-the-application)
6. [Dashboard Modules Walkthrough](#dashboard-modules-walkthrough)
   - [Module 1: Executive Overview](#module-1-executive-overview)
   - [Module 2: Building Analytics](#module-2-building-analytics)
   - [Module 3: Energy Source Analytics](#module-3-energy-source-analytics)
   - [Module 4: Scenario Simulator](#module-4-scenario-simulator)
   - [Module 5: Optimization & Recommendations](#module-5-optimization--recommendations)
7. [Data Processing & Deduplication Logic](#data-processing--deduplication-logic)
8. [Hierarchical Priority Optimization Rule](#hierarchical-priority-optimization-rule)
9. [Technical Requirements Compliance](#technical-requirements-compliance)
10. [Comprehensive Viva Questions & Answers](#comprehensive-viva-questions--answers)
11. [Synthetic Data Disclaimer](#synthetic-data-disclaimer)

---

## 1. Project Overview

Modern university campuses feature diverse facilities with drastically different operational and life-safety requirements—from critical healthcare clinics and research laboratories with temperature-sensitive specimens to large lecture halls, hostels, and sports facilities. 

During grid blackouts, peak tariff hours, or cloud-induced solar deficits, campus administrators face a crucial question:
> **"If the university has limited electricity available, how should that electricity be distributed across buildings to minimize operational disruption while guaranteeing 100% protection for critical infrastructure?"**

**CHRIST EnergyGuard** answers this question by replacing passive consumption monitoring with an **intelligent, priority-driven allocation and optimization engine**.

---

## 2. Key Differentiators

| Feature | Conventional Energy Monitoring | CHRIST EnergyGuard |
| :--- | :--- | :--- |
| **Core Objective** | Records past kWh usage | Optimizes real-time and scenario-based electricity distribution |
| **Critical Facility Logic** | None (all loads treated equally) | **Tier 1 Protection Rule**: 100% minimum operational need guaranteed |
| **Outage Simulation** | None | Real-world stress testing across 5 empirical dataset scenarios |
| **Supply Accounting** | Prone to multi-count inflation | **Strict deduplication** by `(date, time_slot, scenario)` |
| **Technology Stack** | Heavy third-party BI tools | Pure Python: Streamlit, Pandas, NumPy, Matplotlib (Zero Plotly) |
| **UI/UX Design** | Generic dashboards | Dual Light/Dark **Nimbus BI theme** with Geist typography |

---

## 3. Project Folder Structure

```text
christ-energyguard/
│
├── .streamlit/
│   └── config.toml                        # Dual light/dark Nimbus BI theme, Geist fonts, color palettes
│
├── app_pages/
│   ├── overview.py                        # Module 1: Executive Overview (KPIs, Trends, Source Mix, Scenario Benchmark)
│   ├── building_analytics.py              # Module 2: Building Analytics (Facility ledger, Deficits, Priority audit)
│   ├── energy_sources.py                  # Module 3: Energy Source Analytics (Grid, Solar, Battery, Generator breakdown)
│   ├── scenario_simulator.py              # Module 4: Scenario Simulator (Interactive what-if disruption engine)
│   └── optimization.py                    # Module 5: Optimization & Recommendations (Hierarchical dispatch & Viva cards)
│
├── data/
│   └── christ_energyguard_large_dataset.csv  # 7,200 empirical simulated campus records (12 buildings, 5 scenarios)
│
├── utils/
│   ├── __init__.py                        # Package export declarations
│   ├── data_loader.py                     # Caching, column validation, deduplication & interactive filters
│   ├── data.py                            # Re-export bridge for data loader members
│   ├── calculations.py                    # Campus KPIs, priority tiers, deficit aggregation, cost & carbon metrics
│   ├── charts.py                          # 13 publication-grade Matplotlib visualizers matching Nimbus theme
│   ├── components.py                      # Reusable cards, headers, popovers, building drawers & column configs
│   ├── definitions.py                     # Metric catalog, ownership metadata, and analytical warehouse SQL logic
│   ├── formatting.py                      # Unit formatters: format_kwh, format_inr (₹), format_co2, format_pct
│   └── assistant.py                       # "Campus Energy Advisor" simulated AI side drawer
│
├── static/
│   ├── icon.svg                           # Energy bolt vector icon
│   ├── logo-light.svg                     # Vector brand logo (Light theme)
│   └── logo-dark.svg                      # Vector brand logo (Dark theme)
│
├── requirements.txt                       # Clean dependencies: streamlit, pandas, numpy, matplotlib
└── README.md                              # Complete academic documentation and viva defense guide
```

---

## 4. Installation & Setup

### Prerequisites
- Python 3.10, 3.11, or 3.12 (Works on macOS, Windows, Linux)
- Git and a terminal / Command Prompt (or VS Code)

### Step 1: Clone or Navigate to Project
```bash
cd /path/to/bi-dashboard
```

### Step 2: Create a Clean Virtual Environment (Recommended)
```bash
# On macOS / Linux:
python3 -m venv venv
source venv/bin/activate

# On Windows (PowerShell):
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### Step 3: Install Required Dependencies
```bash
pip install -r requirements.txt
```

Verify that only allowed, lightweight libraries are installed:
```bash
python -c "import streamlit, pandas, numpy, matplotlib; print('Environment Ready!')"
```

---

## 5. How to Run the Application

Execute the following terminal command from the project root directory:

```bash
streamlit run streamlit_app.py
```

Streamlit will launch local server services and automatically open your default browser at:
```text
http://localhost:8501
```

---

## 6. Dashboard Modules Walkthrough

### Module 1: Executive Overview (`app_pages/overview.py`)
- **Primary KPIs**:
  1. *Total Electricity Demand (kWh)*: Aggregate energy requested by all campus facilities.
  2. *Available Supply (kWh)*: Deduplicated available generation across Grid, Solar PV, Battery ESS, and Diesel Backup.
  3. *Total Allocated Electricity (kWh)*: Electricity delivered according to priority tiers.
  4. *Unmet Deficit (kWh)*: Campus-wide shortfall during constrained intervals.
  5. *Demand Coverage %*: Overall percentage of requested energy successfully supplied.
  6. *Estimated Electricity Cost (₹)*: Blended cost across utility tariffs and generator fuel.
  7. *Estimated CO₂ Emissions (kg)*: Carbon footprint from grid draw and diesel combustion.
- **Visualizations**:
  - Demand vs. Allocation by Category (grouped Matplotlib bars).
  - Daily Campus Energy Load Profile (time-series trend with shaded deficit area).
  - Source Dispatch Mix across operational time slots.
  - Cross-Scenario Benchmark comparing all 5 operational conditions.

### Module 2: Building Analytics (`app_pages/building_analytics.py`)
- Analyzes all **12 Campus Buildings**:
  - *Academic*: Central Block, Library, Computer Science Block.
  - *Laboratories*: Science Laboratories, Research and Innovation Block.
  - *Healthcare*: Campus Medical Centre.
  - *Administration*: Administrative Block.
  - *Campus Living & Amenities*: Hostel Block A, Hostel Block B, Cafeteria, Auditorium, Sports Complex.
- **Visualizations**:
  - Building Electricity: Demand vs. Allocated (horizontal bar chart).
  - Unmet Deficit color-coded by Priority Level (Critical: Red, High: Orange, Medium: Yellow, Low: Blue).
  - Demand Distribution by Functional Category (donut chart).
  - Priority Tier Compliance Audit (Demand Coverage vs. Minimum Operational Need Coverage).
- **Interactive Ledger**: Dataframe with custom `st.column_config`, progress bars, status badges, and a **View** button opening the **Building Profile Drawer**.

### Module 3: Energy Source Analytics (`app_pages/energy_sources.py`)
- Deep-dive into campus supply assets:
  - **Grid Electricity**: Base load and supplemental utility import.
  - **Solar Rooftop PV**: Zero-carbon renewable daytime generation.
  - **Battery Energy Storage System (BESS)**: Peak shaving and instantaneous buffer.
  - **Diesel Backup Generators**: Emergency resilience during grid blackouts.
- **Visualizations & Metrics**:
  - Available Supply vs. Dispatched Energy by Source.
  - **Campus Grid Dependence Index**: Half-donut gauge tracking utility reliance (<50% Green, 50-75% Yellow, >75% Red).
  - Time-Slot Generation Dynamics (Morning, Afternoon, Evening, Night).
  - Comprehensive source utilization and share percentage ledger.

### Module 4: Scenario Simulator (`app_pages/scenario_simulator.py`)
- Interactive what-if laboratory evaluating 5 operational scenarios using actual dataset records:
  1. **Normal Operation**: Standard grid and solar synchronization; 100% demand coverage.
  2. **Peak Demand**: Daytime cooling and lab surge; battery peak shaving engaged.
  3. **Grid Outage**: External utility supply drops to 0 kWh; campus islanded on Solar, Battery, and Diesel Backup.
  4. **Low Solar Availability**: Monsoonal cloud cover drops solar by ~80%; grid import buffers the shortfall.
  5. **Severe Energy Shortage**: Simultaneous grid outage and depleted reserves; priority-based load shedding protects critical facilities only.
- Dynamic recalculation of deltas against the Normal Operation baseline.
- Interactive facility status: Explicitly lists which buildings are *Fully Supplied*, *Partially Supplied*, or *Unserved (Load Shed)*.

### Module 5: Optimization & Recommendations (`app_pages/optimization.py`)
- Explicitly presents the algorithmic allocation logic designed for university campus defense.
- **Real-Time Deficit Warnings**: Alerts operators when campus deficits occur and confirms load shedding protocols.
- **Critical Facility Minimum Need Audit**: Matplotlib visualization verifying that Tier 1 facilities receive 100% of essential operational thresholds.
- **Empirical Allocation Table**: Breakdown of demand, allocated energy, unmet deficit, and minimum need fulfillment per priority tier.
- **Viva Defense Guidance Cards**: Highlights key engineering decisions, deduplication math, and optimization formulations.

---

## 7. Data Processing & Deduplication Logic

### The Deduplication Rule (Critical Engineering Concept)

In the dataset (`data/christ_energyguard_large_dataset.csv`), each row represents one building at a specific `(date, time_slot, scenario)`. 

For any given interval, all 12 building rows record the **same campus-wide available supply values**:
- `grid_supply_available_kwh`
- `solar_supply_available_kwh`
- `battery_supply_available_kwh`
- `generator_supply_available_kwh`
- `total_campus_supply_kwh`

#### Why Naive Summation Fails:
$$\text{Naive Sum} = \sum_{i=1}^{12} \text{total\_campus\_supply\_kwh}_i = 12 \times \text{Actual Available Campus Supply}$$

Directly summing this column across building rows causes an artificial **12x double-count inflation**, giving a completely false illusion of abundant electricity.

#### The EnergyGuard Solution:
```python
def get_deduplicated_campus_supply(df: pd.DataFrame) -> pd.DataFrame:
    supply_cols = [
        "date", "time_slot", "scenario",
        "grid_supply_available_kwh", "solar_supply_available_kwh",
        "battery_supply_available_kwh", "generator_supply_available_kwh",
        "total_campus_supply_kwh",
    ]
    return df[supply_cols].drop_duplicates(subset=["date", "time_slot", "scenario"])
```
Total campus available supply is calculated by summing `total_campus_supply_kwh` **only on the deduplicated subset**:
$$\text{True Available Supply} = \sum_{(d, t, s) \in \text{Unique Periods}} \text{total\_campus\_supply\_kwh}_{(d, t, s)}$$

Building-level parameters (`energy_demand_kwh`, `allocated_energy_kwh`, `unmet_demand_kwh`, `estimated_energy_cost_inr`, `estimated_co2_kg`) are specific to each facility and are correctly summed across building rows.

---

## 8. Hierarchical Priority Optimization Rule

When total available supply $S_{\text{campus}}$ is less than total requested demand $D_{\text{total}}$, the **EnergyGuard Hierarchical Dispatch Rule** executes:

```mermaid
flowchart TD
    Start["Campus Electricity Deficit Detected (Supply < Demand)"] --> Step1
    
    Step1["Step 1: Protect Tier 1 Critical Facilities\n(Medical Centre, Science Labs, CS Block)"]
    Step1 --> Check1{"Allocated >= Min Operational Need?"}
    Check1 -- Yes --> Step2["Step 2: Allocate Tier 2 High Priority\n(Central Block, Library, Hostels)"]
    Check1 -- No --> ForceCrit["Direct 100% Battery & Generator Supply to Tier 1"]
    
    Step2 --> Step3["Step 3: Modulate Tier 3 Medium Priority\n(Admin Block, Cafeteria HVAC)"]
    Step3 --> Step4["Step 4: Shed Tier 4 Low Priority Loads\n(Auditorium, Sports Complex to 0 kWh)"]
    Step4 --> End["Resilient Campus Operation Maintained"]
```

### Priority Hierarchy:
1. **Tier 1 (Critical – Priority Score 5)**:
   - *Campus Medical Centre*: Emergency lighting, patient refrigeration, medical equipment.
   - *Science Laboratories*: Continuous ventilation, specimen preservation freezers.
   - *Computer Science Block*: Core campus data center, server racks, network backbone.
   - **Constraint**: $\text{Allocated}_i \ge \text{Minimum Operational Need}_i$ (100% Mandatory).
2. **Tier 2 (High – Priority Score 4)**:
   - *Central Block, Library, Hostels A & B*.
   - Essential study areas, student residential lighting, water pumping.
3. **Tier 3 (Medium – Priority Score 3)**:
   - *Administrative Block, Cafeteria*.
   - Non-critical offices and food service cooling modulated during peak deficit.
4. **Tier 4 (Low – Priority Score 1 & 2)**:
   - *Auditorium, Sports Complex*.
   - Non-essential recreational loads; first to be shed to 0 kWh during severe shortages.

---

## 9. Technical Requirements Compliance

- **Permitted Technologies**: Strictly uses **Python**, **Streamlit**, **Pandas**, **NumPy**, and **Matplotlib**.
- **Zero Plotly Dependency**: All 13 dashboard visualizations are implemented using high-DPI, transparent-background Matplotlib figures.
- **Streamlit Component Usage**: Fully implements `st.metric()`, `st.selectbox()`, `st.segmented_control()`, `st.pills()`, `st.columns()`, `st.sidebar`, `st.dataframe()`, `st.dialog()`, and `st.download_button()`.
- **Performance & Caching**: Efficient loading via `@st.cache_data(ttl="1h")` ensures instant filter updates without reloading the CSV.

---

## 10. Comprehensive Viva Questions & Answers

### Q1: What is the main objective of CHRIST EnergyGuard?
**A**: CHRIST EnergyGuard is an intelligent campus electricity allocation and optimization system. Its primary purpose is not just to monitor past energy consumption, but to determine how limited campus electricity should be distributed efficiently across 12 facilities during shortages and grid disruptions while guaranteeing 100% operational protection for critical infrastructure (medical center, science laboratories, and data center).

### Q2: Why is deduplication of campus supply records necessary in your dataset?
**A**: In the dataset, campus supply values (grid, solar, battery, generator, and total supply) represent campus-wide totals for a given date, time slot, and scenario. Because these values are repeated across all 12 building rows in the CSV, a simple `sum()` over the entire table would count the campus generation 12 times. To prevent this 12x inflation error, our `get_deduplicated_campus_supply()` function isolates unique `(date, time_slot, scenario)` records before computing total available campus electricity.

### Q3: How do you differentiate between Demand, Allocated Energy, and Unmet Deficit?
**A**:
- **Energy Demand ($D$)**: The ideal electricity requested by a building for standard operation.
- **Allocated Energy ($A$)**: The actual electricity dispatched to the building based on available supply and its priority level ($A \le D$).
- **Unmet Deficit ($U$)**: The shortfall when demand exceeds allocation ($U = D - A$). In Normal Operation, $U = 0$; during outages or shortages, $U > 0$.

### Q4: How is building prioritization implemented algorithmically?
**A**: Each building is assigned a priority score from 1 (Low) to 5 (Critical) and a Minimum Operational Need threshold. When available supply is insufficient, energy is allocated hierarchically: Tier 1 (Critical) facilities receive 100% of their minimum operational need first. Remaining electricity is then distributed sequentially to Tier 2 (High) and Tier 3 (Medium). Discretionary loads in Tier 4 (Sports Complex, Auditorium) are curtailed first.

### Q5: Why did you use Matplotlib instead of Plotly or ECharts?
**A**: In accordance with the academic constraints of the MCA Python Programming C3 assignment, we avoided external web-heavy charting libraries like Plotly and ECharts. Matplotlib provides pure Python, lightweight, server-side figure generation that produces consistent, publication-grade visualizations styled to match the Nimbus UI theme (transparent backgrounds, custom color palettes, and uncluttered spines).

### Q6: How does the Scenario Simulator work? Does it generate fake data?
**A**: The simulator does NOT generate synthetic or fake random numbers on the fly. It filters and recalculates actual empirical records from the 7,200-row dataset corresponding to 5 validated conditions: Normal Operation, Peak Demand, Grid Outage, Low Solar Availability, and Severe Energy Shortage. When a scenario is selected, all KPIs, deltas, building impact statuses, and charts update dynamically using Pandas aggregations.

### Q7: What are the primary energy sources available to the campus, and what is the Grid Dependence Index?
**A**: The campus utilizes four energy sources: Utility Grid, Rooftop Solar PV, Battery Energy Storage Systems (BESS), and Diesel Backup Generators. The **Grid Dependence Index** measures the proportion of total consumption drawn from the external utility:
$$\text{Grid Dependence Index} = \left(\frac{\text{Grid Energy Allocated}}{\text{Total Allocated Energy}}\right) \times 100$$
A lower index indicates higher campus energy autonomy and lower vulnerability to external grid blackouts.

### Q8: How did you preserve the original dashboard's design and UI/UX?
**A**: We retained the Nimbus BI design system defined in `.streamlit/config.toml`, including the Geist typography, dual light/dark themes, compact metric font sizing (`1.85rem`), and custom color palettes. We preserved top-level multi-page routing (`st.navigation`), section headers with query popovers (`section_header`), card action menus (`card_menu`), and responsive grid layouts (`st.columns`).

---

## 11. Synthetic Data Disclaimer

> [!NOTE]
> **Academic Integrity & Data Notice**:
> All dataset records in `christ_energyguard_large_dataset.csv` are **simulated (synthetic)** for the purpose of academic evaluation in the **MCA Python Programming C3 assignment** at **CHRIST (Deemed to be University)**. 
> The application is an analytical optimization model and is **not connected to physical electricity meters, live IoT sensors, or utility substations**.

---
*Developed by the CHRIST MCA Python Engineering Team.*

