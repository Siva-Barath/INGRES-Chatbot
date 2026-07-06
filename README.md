# INGRES Groundwater AI Chatbot

AI-driven Groundwater Intelligence Platform for Tamil Nadu, India.
Built for NGOs, government officials, and common people to understand groundwater conditions in simple language.

---

## What This Project Does

This is a full-stack AI chatbot that reads groundwater data from a CSV dataset (38 districts, 500+ taluks, 2019–2025) and answers natural language questions about groundwater status, trends, comparisons, and district listings — with charts, gauges, and color-coded visuals.

---

## Project Structure

```
INGRES CHATBOT/
├── backend/
│   ├── main.py                  # FastAPI server
│   ├── chatbot.py               # Query processing engine
│   ├── groundwater_data.csv     # Tamil Nadu dataset
│   └── location_uuids.json      # Location UUID mappings
├── frontend/
│   ├── src/
│   │   ├── App.jsx              # Main chat UI
│   │   ├── App.css              # Styles
│   │   ├── components/
│   │   │   ├── Message.jsx      # Message renderer
│   │   │   └── InputBar.jsx     # Text + voice input
│   │   └── services/
│   │       └── api.js           # Axios API calls
│   └── package.json
├── requirements.txt
└── README.md
```

---

## Tech Stack

| Layer    | Technology                        |
|----------|-----------------------------------|
| Backend  | Python, FastAPI, Pandas, Uvicorn  |
| Frontend | React 19, Vite, Recharts, Axios   |
| Data     | CSV (Tamil Nadu groundwater data) |
| Charts   | Recharts (LineChart, ResponsiveContainer) |

---

## How to Run

### Backend
```bash
cd backend
pip install -r requirements.txt
python main.py
```
Runs on: `http://localhost:8000`

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Runs on: `http://localhost:5173`

---

## Dataset

- **Source:** INGRES (India Ground Water Resource Estimation System)
- **Coverage:** 38 districts, 500+ taluks across Tamil Nadu
- **Years:** 2019-2020 to 2024-2025
- **Fields:** Total Recharge (MCM), Total Draft/Extraction (MCM), Total Availability (MCM), Stage Category

### Groundwater Categories

| Category       | Meaning                                          | Color  |
|----------------|--------------------------------------------------|--------|
| Safe           | Extraction is within safe recharge limits        | Green  |
| Semi-Critical  | Approaching the safe limit, needs monitoring     | Yellow |
| Critical       | At the safe limit, immediate action needed       | Orange |
| Over-Exploited | Extraction exceeds recharge, levels dropping     | Red    |
| Salinity       | High salt content, water quality issue           | Gray   |

---

## Features

### 1. Status Query
Ask about any district or taluk to get its current groundwater health.

**Example queries:**
- "What is the status of Salem?"
- "Is groundwater safe in Coimbatore?"
- "Tell me about Namakkal"

**Response includes:**
- Location name + color-coded status badge
- Circular gauge showing usage % (e.g. 111%)
- Recharge vs Extraction values in MCM
- Simple explanation in plain language
- 5-year trend line chart (auto-shown when no year specified)
- Taluk-level breakdown table (expandable)
- Conservation recommendations based on severity
- Follow-up suggestion buttons

**Smart context:** If you don't specify a year, the bot automatically shows the latest data + 5-year trend + recommendations. If you specify a year (e.g. "Salem in 2022-23"), it shows only that year.

---

### 2. Trend Query
View multi-year groundwater trends for any location.

**Example queries:**
- "Show trend for Coimbatore"
- "Groundwater trend in Salem"
- "How has Namakkal changed over the years?"

**Response includes:**
- Line chart: Natural Recharge vs Water Pumped (2019–2025)
- Summary table with year-wise data
- Trend insights (e.g. "Extraction peaked in 2022 at 1031 MCM")
- Overall status label (Mostly Over-Exploited / Generally Safe / etc.)

---

### 3. District Listing
List all districts in a specific groundwater category.

**Example queries:**
- "List over-exploited districts"
- "List safe districts"
- "List semi-critical districts"
- "List critical districts"
- "List salinity districts"

**Response includes:**
- Category title with color coding
- Plain-language explanation of the category
- Total districts + total taluks count
- Battery-style meter showing % of Tamil Nadu in that category
- Ranked table of all districts by taluks affected (shows top 5, expandable to all)
- Intelligent insight about the top districts
- Suggested action buttons (Compare top 2, View status of top district)

**Current data (2024-25):**

| Category       | Districts | Taluks | % of State |
|----------------|-----------|--------|------------|
| Over-Exploited | 10        | 103    | 27%        |
| Semi-Critical  | 10        | 61     | 16%        |
| Safe           | 10        | 121    | 31%        |
| Critical       | 10        | 23     | 6%         |
| Salinity       | variable  | 83     | 22%        |

---

### 4. Comparison Query
Compare two districts side by side.

**Example queries:**
- "Compare Salem and Coimbatore"
- "Salem vs Namakkal"
- "Difference between Chennai and Madurai"

**Response includes:**
- Side-by-side table: Recharge, Extraction, Usage %, Status
- Horizontal bar chart comparing extraction volumes
- Intelligent comparative insight

---

### 5. Voice Input
Click the microphone button to speak your query instead of typing.

- Uses Web Speech API (Chrome/Edge)
- Language: English (Indian accent, `en-IN`)
- Visual feedback: mic turns red while listening
- Falls back to text if speech not supported

---

### 6. Glossary Popup
Click the `?` button in the header to open a glossary explaining all technical terms:
- Recharge, Extraction, Usage, MCM
- Over-Exploited, Semi-Critical, Critical, Safe

---

## API Endpoints

| Method | Endpoint         | Description                        |
|--------|------------------|------------------------------------|
| POST   | `/chat`          | Main chatbot endpoint              |
| GET    | `/api/data/summary` | Dataset summary (districts, years) |
| GET    | `/api/data/search`  | Search by district/taluk/year      |
| GET    | `/api/locations`    | List all locations in UUID DB      |

### Chat Request Format
```json
POST /chat
{ "query": "What is the status of Salem?" }
```

### Chat Response Format
```json
{
  "type": "status | trend | list | compare | error | help",
  "answer": "Plain language explanation",
  "data": { "location": "SALEM", "recharge": 925, "draft": 1031, ... },
  "trend": [ { "year": "2024-2025", "recharge": 925, "draft": 1031, ... } ],
  "trend_summary": "Insight text",
  "recommendations": { "title": "...", "actions": ["..."] },
  "taluk_data": { "2024-2025": { "taluks": [...], "insight": "..." } },
  "formatted": { ... }
}
```

---

## UI Layout

```
┌─────────────────────────────────────────────────────┐
│  💧 INGRES Groundwater AI                      [?]  │  ← Header
├─────────────────────────────────────────────────────┤
│                                                     │
│  [Bot message with charts, tables, gauges]          │  ← Chat area
│                                                     │
│                          [User message on right]    │
│                                                     │
│  [Bot response...]                                  │
│                                                     │
├─────────────────────────────────────────────────────┤
│  [🎤] [ Ask about groundwater...          ] [Send]  │  ← Input bar
└─────────────────────────────────────────────────────┘
```

- Dark theme: `#0f172a` background, `#38bdf8` accent
- User messages: right-aligned, blue bubble, auto-width
- Bot messages: left-aligned, full-width dark bubble
- Responsive for desktop and mobile

---

## Query Processing Logic (`chatbot.py`)

1. **extract_location(query)** — Scans query for district/taluk names
2. **extract_year(query)** — Regex match for year patterns (2022, 2022-23, 2022-2023)
3. **detect_intent(query)** — Classifies as: `status | trend | list | compare`
4. **get_status(location, year)** — Aggregates taluk data for district, computes usage %
5. **get_trend(location)** — Groups by year, returns multi-year array
6. **list_by_category(category)** — Filters dataset by stage_category, ranks districts
7. **format_*()** functions — Format data for frontend rendering
8. **generate_friendly_explanation()** — Converts technical data to plain language
9. **get_simple_recommendations()** — Returns severity-based action list

---

## Example Conversations

**User:** "Is groundwater safe in Salem?"
**Bot:** Shows Salem's status (Over-Exploited, 111% usage), gauge, 5-year trend chart, taluk breakdown, and conservation actions.

**User:** "List over-exploited districts"
**Bot:** Shows ranked table of 10 districts, battery meter (27% of state stressed), insight about Chennai and Salem, buttons to compare or view details.

**User:** "Compare Salem and Coimbatore"
**Bot:** Side-by-side table with recharge, extraction, usage %, status for both districts + bar chart.

**User:** "Show trend for Coimbatore"
**Bot:** Line chart of recharge vs extraction from 2019 to 2025, summary table, trend insights.

---

## Conservation Recommendations by Category

| Category       | Key Actions                                                  |
|----------------|--------------------------------------------------------------|
| Safe           | Continue rainwater harvesting, monitor regularly             |
| Semi-Critical  | Reduce extraction 20%, promote drip irrigation               |
| Critical       | Restrict new borewells, mandatory rainwater harvesting       |
| Over-Exploited | Prohibit new drilling, reduce extraction 40%, artificial recharge |

---

## Target Users

- **NGOs** — Community education and water conservation programs
- **Common People** — Understand local groundwater conditions
- **Government Officials** — Policy decisions and resource allocation
- **Researchers** — Data analysis and trend studies
- **Students** — Educational purposes

---

## Future Enhancements

- Interactive Tamil Nadu map with color-coded districts
- Export reports as PDF
- Multi-language support (Tamil, Hindi)
- Predictive analytics using ML
- Real-time data integration from INGRES API
- WhatsApp bot integration
