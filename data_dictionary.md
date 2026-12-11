# Multan Road Accident Intelligence AI Agent
## Data Dictionary

### 1. Project Overview
This project analyzes historical road accident records in Multan to support Traffic Police decision-making.

The system uses historical accident records, GPS data, and candidate locations to identify accident patterns and potential hotspots.

### 2. Dataset Inventory

| Dataset | File Name | Purpose |
|---|---|---|
| Accident 2023 | Accident - 2023(1).xlsx | Historical accident records |
| Accident 2024 | Accident - 2024(1).xlsx | Historical accident records |
| Accident 2025 | Accident - 2025(1).xlsx | Historical accident records |
| GPS Dataset | Multan_GPS_Map_Dataset_743.csv | Geographic accident analysis |
| Candidate Locations | Multan_Candidate_Locations_26.csv | Candidate location analysis |

### 3. Accident Records

The yearly Excel files contain historical road accident information.

The exact column names, data types, and meanings must be verified directly from each Excel sheet before analysis.

| Field | Description |
|---|---|
| Accident ID | Unique accident record identifier, if available |
| Date | Accident date, if available |
| Time | Accident time, if available |
| Location | Accident location, if available |
| Accident Type | Recorded accident category, if available |
| Cause | Recorded accident cause, if available |
| Severity | Recorded accident severity, if available |
| Latitude | Geographic latitude, if available |
| Longitude | Geographic longitude, if available |

Note: These are expected analytical fields, not confirmed column names.

### 4. GPS Dataset

File: `Multan_GPS_Map_Dataset_743.csv`

Purpose:
- Geographic accident visualization.
- Accident concentration analysis.
- Identification of repeated accident locations.
- Spatial hotspot exploration.

Reported dataset size: 743 records. This count must be verified against the actual file.

### 5. Candidate Locations

File: `Multan_Candidate_Locations_26.csv`

Purpose:
- Examine candidate locations.
- Compare accident concentration around locations.
- Support further field investigation.

Reported candidate locations: 26. This count must be verified against the actual file.

### 6. Data Quality

The AI Agent must check:
- Missing values.
- Duplicate records.
- Invalid dates and times.
- Invalid GPS coordinates.
- Inconsistent location names.
- Invalid or unknown categories.

### 7. Data Limitations

- Accident counts do not automatically represent accident risk.
- Traffic volume and vehicle exposure data are needed to calculate accident rates.
- Predictions must only be produced after suitable model validation.
- Missing information must never be invented.
- Findings must identify the dataset and date range used.

### 8. AI Agent Data Policy

The agent must:
1. Use actual repository datasets.
2. Report evidence-based statistics.
3. Explain the source of each finding.
4. Ask clarification when a question is ambiguous.
5. Clearly state when data is insufficient.
6. Avoid unsupported conclusions.
7. Provide practical road-safety recommendations.

### 9. Future Improvements

- Verified column-level documentation.
- Traffic volume data.
- Road network information.
- Weather information.
- Validated accident prediction models.
-### 10. Verified GPS Dataset Columns

| Column | Meaning |
|---|---|
| record_id | Unique accident record identifier |
| year | Accident year |
| latitude | GPS latitude |
| longitude | GPS longitude |
| area_label | Recorded area category |
| cause | Recorded accident cause |
| time_slot | Recorded accident time slot |
| fatal | Fatal indicator (0/1) |
| candidate_rank | Associated candidate rank |
| flag | Additional record flag |

### 11. Verified Candidate Location Columns

| Column | Meaning |
|---|---|
| rank | Candidate ranking |
| tier | Candidate priority category |
| latitude | Candidate latitude |
| longitude | Candidate longitude |
| radius_m | Analysis radius in meters |
| accidents | Recorded accidents |
| years_present | Number of years represented |
| n2023 | Accident count in 2023 |
| n2024 | Accident count in 2024 |
| n2025 | Accident count in 2025 |
| fatal | Fatal indicator/count as recorded |
| fatal_share | Recorded fatal share |
| deaths | Recorded deaths |
| injured | Recorded injuries |
| top_cause | Most frequent recorded cause |
| top_area_label | Associated area category |

Note: These descriptions follow the actual CSV headers. Their calculation methodology will be verified separately.
