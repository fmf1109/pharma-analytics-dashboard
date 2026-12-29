# Pharmaceutical Performance Analytics Platform

An end-to-end pharmaceutical industry analytics platform designed to evaluate financial performance, research and development investment, market valuation, and historical stock performance across 20 leading US-based pharmaceutical and biotechnology companies.

## Interactive Dashboards

[Explore the Pharmaceutical Performance Analytics Platform](https://public.tableau.com/views/PharmaceuticalPerformanceAnalyticsPlatform/PharmaceuticalPerformanceDashboard)

The platform consists of two interactive Tableau dashboards:

### Pharmaceutical Performance Dashboard

Provides company-specific analysis of financial performance, R&D investment, profitability, and historical stock performance through interactive company, fiscal year, and time-period selectors.

![Pharmaceutical Performance Dashboard](images/Pharmaceutical%20Performance%20Dashboard.png)

### Pharmaceutical Industry Comparison

Enables cross-company benchmarking across key financial and market performance indicators, including market capitalization, net income, net profit margins, and R&D investment.

![Pharmaceutical Industry Comparison](images/Industry%20Comparison%20Dashboard.png)

## Project Objective

This independent project combines my interests in business analytics, information systems, and the pharmaceutical and life sciences industry.

The objective was to develop a centralized, user-friendly analytics platform that enables meaningful comparisons across pharmaceutical companies and provides accessible financial and stock market insights through interactive visualizations and automated daily data updates.

## Key Features

- Financial analysis across 20 pharmaceutical and biotechnology companies
- Historical financial data spanning 2021–2025
- Daily historical stock price data beginning January 2021
- Interactive company-level and industry-wide analysis
- Financial performance and profitability benchmarking
- R&D investment analysis
- Cloud-hosted relational database
- Automated stock price ingestion
- Automated PostgreSQL-to-Google Sheets synchronization
- Tableau data refresh integration

## Technology Stack

| Technology | Application |
|---|---|
| Python | Data ingestion, transformation, and automation |
| SQL | Database queries and data management |
| PostgreSQL | Relational database management |
| Neon | Cloud database hosting |
| pgAdmin | Database development and administration |
| Microsoft Excel | Financial data collection and validation |
| Yahoo Finance | Historical stock market data |
| Google Cloud | API authentication |
| Google Sheets | Automated visualization data source |
| GitHub | Version control |
| GitHub Actions | Scheduled workflow automation |
| Tableau | Interactive dashboards and business intelligence |

## System Architecture

```mermaid
flowchart TD
    A[Annual Financial Reports] --> B[Excel Data Collection and Validation]
    B --> D[Neon PostgreSQL Database]
    C[Yahoo Finance Stock Market Data] --> E[Python Stock Price Pipeline]
    E --> D
    F[GitHub Actions] --> E
    F --> G[Python Synchronization Script]
    D --> G
    G --> H[Google Sheets]
    H --> I[Tableau]
    I --> J[Pharmaceutical Performance Dashboard]
    I --> K[Pharmaceutical Industry Comparison]
```

## Database Design

The platform uses a relational PostgreSQL database containing three core tables.

| Table | Description |
|---|---|
| companies | Company identifiers and descriptive information |
| financials | Annual company-level financial metrics |
| stock_prices | Historical daily stock price observations |

## Data Collection and Validation

Annual financial data was collected from company 10-K financial reports and manually validated before being incorporated into the PostgreSQL database.

Historical stock price data is collected automatically using Python and yfinance.

Data quality procedures include:

- Data type validation
- Duplicate record prevention
- Financial data verification
- Consistent company identifiers
- Historical stock price validation
- Dashboard calculation and formatting checks

## Automated Data Pipeline

GitHub Actions coordinates the scheduled execution of Python scripts responsible for updating the platform.

The automated workflow:

1. Retrieves newly available stock market data
2. Updates the PostgreSQL database
3. Synchronizes database records with Google Sheets
4. Makes updated data available for Tableau's scheduled refresh

Sensitive database and Google Cloud credentials are managed through GitHub Actions Secrets rather than being embedded in the source code.

## Development Journal

Throughout the development of this platform, I maintained a comprehensive development journal documenting my technical implementation, design decisions, data collection and validation procedures, troubleshooting processes, and concepts learned.

The 41-page journal provides a chronological record of the project's development from July to December 2026, covering everything from initial database creation to cloud automation, API integration, and the publication of the interactive analytics platform.

[View the Full Development Journal (PDF)](docs/Development_Journal.pdf)

## Repository Structure

| File or Directory | Description |
|---|---|
| `.github/workflows/` | Scheduled automation workflows |
| `stock_price_pipeline_automation.py` | Automated stock price ingestion |
| `sync_google_sheets.py` | PostgreSQL-to-Google Sheets synchronization |
| `requirements.txt` | Python package dependencies |
| `.gitignore` | Excludes sensitive and unnecessary local files |
| `images/` | Dashboard screenshots and visual previews |
| `docs/` | Project development journal and technical documentation |
| `README.md` | Project documentation |

## Author

**Francesca Fucarino**

Boston University — Class of 2028

Questrom School of Business

Business Analytics & Information Systems

Independent Portfolio Project | 2026
