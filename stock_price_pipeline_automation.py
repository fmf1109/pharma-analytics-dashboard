#!/usr/bin/env python
# coding: utf-8

# In[ ]:


#all imports
import os
import pandas as pd
import yfinance as yf

from sqlalchemy import create_engine

#tickers list
tickers = [
    "LLY", "JNJ", "ABBV", "MRK", "AMGN", "GILD", "PFE", "BMY",
    "VRTX", "REGN", "BIIB", "MRNA", "ALNY", "INCY", "NBIX",
    "UTHR", "SRPT", "BMRN", "VTRS", "INSM"
]


# In[ ]:


#connect to neon using environment variable
database_url = os.environ["DATABASE_URL"]

engine = create_engine(
    database_url,
    pool_pre_ping = True
)


# In[ ]:


#---begin stock price automation process---


# In[8]:


#find most recent stock date in sql
latest_date_query = """
SELECT MAX(trade_date) AS latest_date
FROM stock_prices;
"""
#sql query to return latest trading date

latest_date_result = pd.read_sql(
    latest_date_query,
    engine
)

#run the sql query in sql and return output in
#python



# In[9]:


#calculate the latest date to retrieve
#most recent stock price

#retrieve latest date from query result
latest_date = latest_date_result.loc[0, "latest_date"]

#calculate the next date after the latest date
#in sql
next_date = pd.to_datetime(latest_date) + pd.Timedelta(days = 1)

#view dates
print("latest date in sql: ", latest_date)
print("next date: ", next_date)


# In[10]:


#calculate end date for stock price retrieval
#since the yfinance function's end date is
#exclusive

#current time in NY for market timezone
current_et = pd.Timestamp.now(tz = "America/New_York")

#today's date
today = current_et.normalize().tz_localize(None)

#time when yf daily close price is avaliable to use
data_ready_time = pd.Timestamp("17:30").time()

if current_et.time() >= data_ready_time:
    end_date = today + pd.Timedelta(days=1)
    #5:30PM ET is when price from today can be used
    #yf has exlcusive end date so use tomorrow
else:
    end_date = today
    #before 5:30PM ET exclude today's price

#view dates
print("current ET time: ", current_et)
print("start date: ", next_date)
print("end date: ", end_date)


# In[18]:


#write loop to store new stock prices

new_stock_data_list = []

for ticker in tickers:
    new_data = yf.download(
        ticker,
        start = next_date,
        end = end_date,
        auto_adjust = False, 
        progress = False
    )
    if new_data.empty:
        print(ticker, "- no new data")
    else:
        #retrieves close price
        ticker_stock = new_data[["Close"]].copy()
        #removes ticker column created by yf
        ticker_stock.columns = ["close_price"]
        #move date from index to column
        ticker_stock = ticker_stock.reset_index()
        #rename date column
        ticker_stock = ticker_stock.rename(
        columns = {"Date": "trade_date"}
        )

        #add ticker
        ticker_stock["ticker"] = ticker

        #reorder columns so they match sql
        ticker_stock = ticker_stock[
        ["ticker", "trade_date", "close_price"]
            ]

        #round price to nearest cent
        ticker_stock["close_price"] = ticker_stock["close_price"].round(2)

        #store cleaned data
        new_stock_data_list.append(ticker_stock)

        print(ticker, "-", len(ticker_stock), "row(s) downloaded")


# In[19]:


#combine stock data only if data 
#was retrieved

if new_stock_data_list:
    new_stock_data = pd.concat(
        new_stock_data_list,
        ignore_index=True
    )

    print("new stock data combined")
    print("rows:", len(new_stock_data))

else:
    new_stock_data = pd.DataFrame(
        columns=["ticker", "trade_date", "close_price"]
    )

    print("no new stock data to combine")


# In[20]:


#quick quality assurance check before upload into
#sql
#should only run qa if new stock data exists

if new_stock_data.empty:
    print("no new stock data to QA")

else:
    print("rows:", len(new_stock_data))

    print("missing value(s):")
    print(new_stock_data.isnull().sum())

    print("duplicate rows:")
    print(
        new_stock_data.duplicated(
            subset=["ticker", "trade_date"]
        ).sum()
    )

    print(
        "unique tickers:",
        new_stock_data["ticker"].nunique()
    )

    print("date range:")
    print(
        new_stock_data["trade_date"].min(),
        new_stock_data["trade_date"].max()
    )

#stop automation if data was not retrieved for all 20 companies

if not new_stock_data.empty and new_stock_data["ticker"].nunique() != len(tickers):
    raise ValueError(
        f"Expected {len(tickers)} tickers, "
        f"but only received {new_stock_data['ticker'].nunique()}. "
        "No data will be inserted"
    )


# In[21]:


#check whether new stock data is already in sql
#only run if new stock data exists
#(done to prevent duplicate data)

if new_stock_data.empty:
    existing_stock_data = pd.DataFrame(
        columns=["ticker", "trade_date"]
    )

    print("no new stock data to check against sql")

else:
    existing_data_query = """
    SELECT ticker, trade_date
    FROM stock_prices
    WHERE trade_date >= %(start_date)s
    AND trade_date <= %(end_date)s;
    """

    existing_stock_data = pd.read_sql(
        existing_data_query,
        engine,
        params={
            "start_date": new_stock_data["trade_date"].min(),
            "end_date": new_stock_data["trade_date"].max()
        }
    )

    #make trade_date types match before duplicate comparison
    new_stock_data["trade_date"] = pd.to_datetime(
        new_stock_data["trade_date"]
    )

    existing_stock_data["trade_date"] = pd.to_datetime(
        existing_stock_data["trade_date"]
    )

    print("existing sql rows found:", len(existing_stock_data))


# In[22]:


#filter out rows that already exist in sql

if new_stock_data.empty:
    stock_data_to_insert = pd.DataFrame(
        columns = ["ticker", "trade_date", "close_price"]
    )

    print("no new stock data to insert")

elif existing_stock_data.empty:
    stock_data_to_insert = new_stock_data.copy()

    print("all new stock data is safe to insert")
    print("rows to insert:", len(stock_data_to_insert))

else:
    stock_data_to_insert = new_stock_data.merge(
        existing_stock_data,
        on = ["ticker", "trade_date"],
        how = "left",
        indicator = True
    )

    stock_data_to_insert = stock_data_to_insert[
        stock_data_to_insert["_merge"] == "left_only"
    ].drop(columns = "_merge")

    print("rows to insert:", len(stock_data_to_insert))


# In[23]:


#insert ONLY new stock data into sql

if stock_data_to_insert.empty:
    print("no stock data inserted")

else:
    stock_data_to_insert.to_sql(
        "stock_prices",
        engine,
        if_exists="append",
        index=False
    )

    print("stock data inserted successfully")
    print("rows inserted:", len(stock_data_to_insert))


# In[ ]:




