# Trade Lens

A working repository on India's trade: a latest-releases brief, a 3D trade globe (three.js), a terminal for 2022 to 2025 data,
structure and analysis pages, a long view since 1990, balance of payments, a trade agreement tracker and a short library.

## Run it
    pip install -r requirements.txt
    python -m streamlit run app.py

## Update it
- Latest trade and balance of payments figures: data/latest.json
- Agreement status: data/agreements.csv
- The short policy list on the Brief page: views/brief.py

Nothing updates by itself.

## Data
DGCI&S (compiled by https://github.com/Vonter/india-export-import), Ministry of Commerce and Industry, RBI.

## Limits
Annual detail, merchandise only, in the terminal. The globe is not ship tracking. Built with AI assistance.
