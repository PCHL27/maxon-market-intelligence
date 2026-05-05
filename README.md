# Market Intelligence Tool – maxon MVP

A Streamlit-based market intelligence prototype for identifying relevant companies, mapping locations, and structuring sub-market insights to support Business Development and Sales Engineering.

## Versions

| File | Description |
|---|---|
| `app.py` | Original MVP – company list, world map, sub-market info, add company form |
| `app_enhanced.py` | Enhanced MVP – adds maxon Fit, Sub-market Requirements, Competitors / Top Players, and Contacts tabs |

## Features

- Filter companies by sub-market and country
- Search by company name, city, or application
- Interactive world map (Plotly)
- Company detail view
- Add new companies to session
- **Enhanced only:** maxon product fit per company
- **Enhanced only:** sub-market technical and commercial requirements
- **Enhanced only:** top player and competitor analysis
- **Enhanced only:** relevant contact roles per company

## Data files

| File | Content |
|---|---|
| `data/companies.csv` | Company dataset with location and application info |
| `data/submarkets.csv` | Sub-market descriptions and market context |
| `data/maxon_fit.csv` | Possible maxon products and fit reasoning per company |
| `data/requirements.csv` | Technical and commercial requirements per sub-market |
| `data/competitors.csv` | Top players and motion-drive competitors per sub-market |
| `data/contacts.csv` | Relevant contact roles per company (manually curated) |

## Run locally

```bash
pip install -r requirements.txt

# Original version
streamlit run app.py

# Enhanced version
streamlit run app_enhanced.py
```

## Limitations

- Dataset currently covers one sub-market (Lab Automation – Liquid Handling) with 6 companies
- Enhanced data (fit, requirements, competitors, contacts) is manually curated sample data
- No persistent storage – added companies are session-only
- Contact data contains roles only, no scraped personal information

## Next steps

- Expand dataset to additional sub-markets (e.g. Semiconductor – Metrology Equipment)
- Enrich contact data via compliant sources (LinkedIn Sales Navigator, company websites)
- Add prioritization logic for accounts based on maxon-fit score
- Connect to live data sources or internal CRM