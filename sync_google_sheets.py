import os
from datetime import date, datetime
from decimal import Decimal

import google.auth
from googleapiclient.discovery import build
from sqlalchemy import create_engine, text


# Load configuration from GitHub Actions
DATABASE_URL = os.environ["DATABASE_URL"]
SPREADSHEET_ID = os.environ["GOOGLE_SHEETS_ID"]

# Connect to PostgreSQL
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# Authenticate with Google using temporary credentials
credentials, _ = google.auth.default(
    scopes=["https://www.googleapis.com/auth/spreadsheets"]
)

service = build("sheets", "v4", credentials=credentials)

# Define tables and their ordering
TABLES = {
    "companies": "ticker",
    "financials": "ticker, fiscal_year",
    "stock_prices": "ticker, trade_date"
}


def convert_value(value):
    """Convert PostgreSQL values into Google Sheets-compatible values."""
    if value is None:
        return ""
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return float(value)
    return value


def sync_tables():
    """Synchronize PostgreSQL tables with Google Sheets."""

    spreadsheet = service.spreadsheets().get(
        spreadsheetId=SPREADSHEET_ID
    ).execute()

    sheets = {
        sheet["properties"]["title"]: sheet["properties"]
        for sheet in spreadsheet["sheets"]
    }

    datasets = {}

    # Retrieve and validate data before modifying Google Sheets
    with engine.connect() as connection:
        for table, order_by in TABLES.items():
            result = connection.execute(
                text(f"SELECT * FROM {table} ORDER BY {order_by}")
            )

            headers = list(result.keys())
            rows = [
                [convert_value(value) for value in row]
                for row in result.fetchall()
            ]

            if not rows:
                raise ValueError(f"No records found in {table}")

            if table not in sheets:
                raise ValueError(f"Missing spreadsheet tab: {table}")

            datasets[table] = [headers] + rows

    # Update each spreadsheet tab
    for table, values in datasets.items():
        properties = sheets[table]
        sheet_id = properties["sheetId"]
        grid = properties["gridProperties"]

        row_count = max(grid["rowCount"], len(values))
        column_count = max(grid["columnCount"], len(values[0]))

        # Expand the spreadsheet when necessary
        service.spreadsheets().batchUpdate(
            spreadsheetId=SPREADSHEET_ID,
            body={
                "requests": [{
                    "updateSheetProperties": {
                        "properties": {
                            "sheetId": sheet_id,
                            "gridProperties": {
                                "rowCount": row_count,
                                "columnCount": column_count
                            }
                        },
                        "fields": "gridProperties.rowCount,gridProperties.columnCount"
                    }
                }]
            }
        ).execute()

        # Overwrite existing data
        service.spreadsheets().values().update(
            spreadsheetId=SPREADSHEET_ID,
            range=f"'{table}'!A1",
            valueInputOption="RAW",
            body={"values": values}
        ).execute()

        # Remove any leftover rows from previous synchronizations
        if row_count > len(values):
            service.spreadsheets().values().clear(
                spreadsheetId=SPREADSHEET_ID,
                range=f"'{table}'!{len(values) + 1}:{row_count}",
                body={}
            ).execute()

        print(f"{table}: {len(values) - 1:,} records synchronized")

    print("Google Sheets synchronization completed successfully.")


if __name__ == "__main__":
    try:
        sync_tables()
    finally:
        engine.dispose()
