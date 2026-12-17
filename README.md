# StockPulse

A sales and inventory intelligence dashboard for business analysis.

## Features
- KPIs and six-month revenue trend
- Sales change broken into stockouts, demand and price
- Region heatmap, inventory risk map and simple demand forecast
- Month, region and product filters

## Run
Open `index.html` in a browser (no build step).

To regenerate the data and forecast test:

    pip install -r requirements.txt
    python stockpulse_clean.py

`index.html` holds its own copy of the cleaned data, so rerunning the script does not update the dashboard.

## Results
On the last six months, forecast error (WAPE) was 8.3% for a six-month average, against 8.8% for repeating the previous month.

## Limitations
- The sales data is synthetic.
- Prices and stock levels are sample values.
- The forecast range (±10%) and price elasticity (-1.5) are assumptions.
- A region view assumes the region holds a quarter of the stock.
