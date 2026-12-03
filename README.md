# Public Transport Demand & Delay Analysis

## 1. Project Overview

Public Transport Demand & Delay Analysis is a data analytics project based on Chennai Metropolitan Transport Corporation (MTC) bus data.

The project analyses scheduled bus services, identifies busy routes and bus stops, studies hourly service patterns, and presents the results through an interactive dashboard.

## 2. Objectives

- Analyse scheduled bus services in Chennai.
- Identify the busiest bus routes and stops.
- Study the hourly distribution of scheduled stop visits.
- Demonstrate passenger demand and delay analysis using simulated data.
- Display bus-stop locations on a Chennai map.
- Present the analysis through an interactive dashboard.

## 3. Technologies Used

- **Python** – Main programming language.
- **Pandas** – Data cleaning and analysis.
- **NumPy** – Numerical calculations and simulated data.
- **Matplotlib** – Data visualisation.
- **Plotly** – Interactive charts.
- **Streamlit** – Interactive dashboard.
- **GTFS** – Public transport schedule data format.

## 4. Dataset

The project uses Chennai MTC GTFS data.

The dataset includes:

- `stops.txt` – Bus-stop names and geographical coordinates.
- `routes.txt` – Route information.
- `trips.txt` – Trip and service information.
- `stop_times.txt` – Scheduled arrival and departure times.
- `calendar.txt` – Service operating days.
- `agency.txt` – Transport agency information.
- `feed_info.txt` – Dataset information.

## 5. Project Workflow

1. Collected and extracted the MTC GTFS dataset.
2. Explored the individual dataset files.
3. Checked the data structure and missing values.
4. Combined stop times, trips, routes, and stops.
5. Analysed the busiest scheduled routes and stops.
6. Studied hourly scheduled stop visits.
7. Generated illustrative passenger demand and delay data.
8. Created charts and visualisations.
9. Developed an interactive Streamlit dashboard.
10. Added a geographical map of Chennai bus stops.

## 6. Key Findings

- The combined dataset contains 1,360,443 records.
- The busiest scheduled route by stop-time record count is M.G.R. Koyambedu to Kilambakkam B.T.
- M.G.R. Koyambedu Bus Terminus has the highest scheduled stop-time record count.
- The highest number of scheduled stop-time records occurs during 3 PM (15:00–15:59), with 87,406 records.
- The dashboard displays bus-stop locations using geographical coordinates.

## 7. Dashboard Features

- Summary metrics.
- Hourly scheduled stop-visit analysis.
- Busiest route analysis.
- Busiest bus-stop analysis.
- Simulated passenger demand chart.
- Simulated delay analysis.
- Chennai bus-stop geographical map.
- Interactive filters and charts.

## 8. Project Structure

```text
Public_Transport_Analysis/
│
├── data/
│   ├── raw/
│   │   └── gtfs/
│   └── processed/
│
├── notebooks/
├── visualizations/
├── app.py
├── requirements.txt
└── README.md
```

## 9. How to Run the Project

**Step 1:** Open the project folder in VS Code.

**Step 2:** Activate the virtual environment.

Windows:

```bash
.venv\Scripts\activate
```

**Step 3:** Install the required libraries.

```bash
pip install -r requirements.txt
```

**Step 4:** Run the dashboard.

```bash
streamlit run app.py
```

## 10. Limitations

- The GTFS dataset contains scheduled information, not actual passenger counts or observed bus arrival times.
- Passenger demand values are simulated for demonstration.
- Delay values are also simulated and do not represent actual MTC bus delays.
- The analysis of scheduled stop-time records should not be interpreted as actual passenger demand or live bus activity.

## 11. Future Improvements

- Integrate real passenger boarding and alighting data.
- Use GPS-based bus arrival data to calculate actual delays.
- Improve geographical analysis of routes and stops.
- Add real-time bus tracking.
- Use predictive analytics to estimate passenger demand and delays.

## 12. Conclusion

This project demonstrates how public transport schedule data can be explored, analysed, and presented through an interactive dashboard. It provides a foundation for further analysis using real passenger and bus tracking data.