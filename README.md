# Used Car Price Analysis from Craigslist Listings

## Project Info

- **Project title:** Used Car Price Analysis from Craigslist Listings  
- **Team members:**
  - Kairui (Richard) Fang – USC ID: 1406916410  |  kairuifa@usc.edu    data collection, data cleaning  
  - Zion Wang – USC ID: 3831926701   |  zwang068@usc.edu     data analysis, visualization  
- **Course:** DSCI 510 – Principles of Programming for Data Science  
- **Research question:**  
  How do used car prices vary across different cities in U.S. Craigslist listings?

In this project, we scrape used car listings from Craigslist, clean and structure the data, and perform exploratory analysis to understand how prices differ across cities. 

---
## Quickstart

### 1) Create and activate a virtual environment

macOS / Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```
Windows (PowerShell):
```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```
### 2) Install dependencies
```bash
python -m pip install -r requirements.txt
```
### 3) Run the full pipeline (from repo root)
(Optional) Re-scrape raw data:
```bash
python src/get_data.py
```
Clean the raw data:
```bash
python src/clean_data.py
```
Run analysis + visualizations (notebook):
```bash
jupyter notebook
```
Then open: 
```bash
src/analysis.ipynb
```
and run all cells.
### 4) Expected outputs
```bash
data/raw/used_cars_raw.csv

data/processed/used_cars_clean.csv
```
Visualizations and tables are generated inside 
```bash
src/analysis.ipynb
```
### 5) Deactivate environment when finished

```bash
deactivate
```
All commands should be run from the repository root (same level as README.md).

---
## 1. Environment & Installation

### 1.1. Requirements

Python 3.x with the following packages:

- `requests`
- `beautifulsoup4`
- `pandas`
- `matplotlib`
- `jupyter` / VS Code with Jupyter extension (for running the notebook)

We provide a `requirements.txt` file. To install all dependencies:

```bash
pip install -r requirements.txt

1.2. Repository structure
text

<repo_root>/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/
│   │   └── used_cars_raw.csv          # Raw scraped data
│   └── processed/
│       └── used_cars_clean.csv        # Cleaned data used for analysis
├── project_proposal.pdf               # Proposal (from earlier deadline)
├── results/
│   └── final_report.pdf               # Final written report
└── src/
    ├── analysis.ipynb                 # Jupyter notebook: analysis + plots
    ├── get_data.py                    # Web scraping: data collection
    └── clean_data.py                  # Data cleaning using pandas
Note: Visualization (plots, charts, and tables are stored within the analysis.ipynb file)

2. Data Collection (src/get_data.py)
2.1. Overview
We collect data directly from Craigslist using a custom Python web-scraping script. The script targets the cars+trucks (cta) section for multiple U.S. metropolitan areas, for example:

https://losangeles.craigslist.org/search/cta

https://sfbay.craigslist.org/search/cta

https://newyork.craigslist.org/search/cta

The script uses the requests library to download HTML pages and BeautifulSoup to parse them, following the “list page → detail page” workflow taught in class.

2.2. What fields are collected?
For each listing, we attempt to extract:

city, url, title

price

year, manufacturer, model

odometer (mileage)

fuel

area (sub-region, if available)

posted_at (posting time, if available)

All raw records are stored as a list of dictionaries and written to:

data/raw/used_cars_raw.csv

The raw dataset contains 1,052 rows (listings) and 11 columns.

2.3. How to run data collection
From the repository root:

python src/get_data.py
This will:

Create the data/raw/ folder if it does not exist.

Scrape multiple cities and multiple list pages per city.

Save the combined raw dataset to data/raw/used_cars_raw.csv.

If you do not want to rescrape the data, you can directly use the existing used_cars_raw.csv.

3. Data Cleaning (src/clean_data.py)
3.1. Overview
We use pandas to clean the raw CSV and prepare a structured dataset for analysis. The cleaning script:

Strips whitespace from string columns.

Converts key fields (price, year, odometer) to numeric types.

Drops records with missing prices.

Uses Boolean indexing to remove clearly impossible values.

Standardizes selected text fields to lowercase.

Removes duplicate records based on listing URL.

Sorts the data by city, year, and price.

The cleaned data are saved to:

data/processed/used_cars_clean.csv

After cleaning, we obtain 1,002 usable listings.

3.2. Cleaning steps (summary)
Key cleaning operations in clean_data.py:

Load raw data

df = pd.read_csv("data/raw/used_cars_raw.csv")
Strip whitespace from string columns

str_cols = df.select_dtypes(include=["object"]).columns
df[str_cols] = df[str_cols].apply(lambda s: s.str.strip())
Convert numeric columns

for col in ["price", "year", "odometer"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")
Filter rows with dropna + Boolean indexing

Require price to be present.

Keep prices in a reasonable range (e.g., $500–$200,000).

Allow missing year, but when present it must be between 1980 and 2026.

Allow missing odometer, but when present it must be between 0 and 500,000.

Standardize text columns

for col in ["city", "manufacturer", "fuel"]:
    if col in df.columns and df[col].dtype == "object":
        df[col] = df[col].str.strip().str.lower()
Remove duplicate URLs and sort

drop_duplicates(subset="url")

Sort by city, year, and price (if those columns exist).

3.3. How to run data cleaning
From the repository root:

python src/clean_data.py
This will:

Read data/raw/used_cars_raw.csv.

Apply all cleaning steps.

Save the cleaned dataset to data/processed/used_cars_clean.csv.

All subsequent analysis is based on this cleaned file.

4. Data Analysis & Visualizations (src/analysis.ipynb)
4.1. Overview
The notebook src/analysis.ipynb performs exploratory data analysis (EDA) and generates visualizations using the cleaned dataset.

The analysis focuses on:

The overall distribution of used car prices.

Differences in price distributions across cities.

The impact of extreme outliers (very high-priced listings).

We use descriptive statistics (mean, median, quartiles, etc.) and simple group comparisons instead of building predictive models.

4.2. How to run the notebook
You can run the notebook in either:

Jupyter Notebook / JupyterLab, or

VS Code with the Jupyter extension.

Steps:

Make sure you have installed dependencies:

pip install -r requirements.txt
From the repository root, start Jupyter:
jupyter notebook

Then open src/analysis.ipynb.

The notebook will:

Load data/processed/used_cars_clean.csv into a pandas DataFrame.

Compute summary statistics (mean, median, quantiles) for prices overall and by city.

Create the following main visualizations:

Histogram of used car prices (all cities combined):

x-axis: asking price (USD).

y-axis: number of listings in each price bin.

Shows a right-skewed distribution with a long upper tail.

Boxplot of prices by city (Los Angeles, SF Bay Area, New York):

x-axis: city.

y-axis: asking price (USD).

Each box: interquartile range (25th–75th percentile).

Line in the box: median price.

Whiskers: typical range outside the IQR.

Points beyond whiskers: outliers.

Produce a table of the highest-priced listings to inspect what kinds of vehicles create extreme outliers (e.g., luxury, specialty, or collector cars).

4. Reproducing the Entire Pipeline
To reproduce the results from scratch on another machine:


# 1. Clone the repository (example)
git clone https://github.com/<your-username>/dsci510-used-car-project.git
cd dsci510-used-car-project

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) Re-scrape the raw data from Craigslist
python src/get_data.py

# 4. Clean the raw data
python src/clean_data.py

# 5. Run analysis and generate plots
#    Option A: open src/analysis.ipynb in Jupyter and "Run All"
#    Option B: open in VS Code and run all cells
After these steps, you should have:

data/raw/used_cars_raw.csv – raw scraped listings

data/processed/used_cars_clean.csv – cleaned dataset

All figures and tables generated inside src/analysis.ipynb

Final written summary in results/final_report.pdf