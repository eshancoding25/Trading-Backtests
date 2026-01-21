# imports
import yfinance as yf 
import pandas as pd 
import numpy as np 
import matplotlib.pyplot as plt

# Helps visualize sections of data easier
def print_header(header, leading = 10, trailing = 10):
    print("-" * leading, header, "-" * trailing)

# Step 1: Download and organize data

aapl = yf.download('AAPL', interval= '1m', period= '7d', auto_adjust = True, progress = False)

# if data is a tuple, choose first column
# else pick every column out of the original columns 
aapl.columns = [col[0] if isinstance(col, tuple) else col for col in aapl.columns]

# view the data
print_header("Head")
print(aapl.head()) # first 5 rows
print_header("Tail")
print(aapl.tail()) # last 5 rows

# Datetime is not in the column list
print_header("Before reset") 
print(aapl.columns)

# Reset index so Datetime is now a column
aapl = aapl.reset_index()
print_header("After reset")
print(aapl.columns)

# Create date column for grouping 
aapl["date"] = aapl["Datetime"].dt.date 
aapl["time"] = aapl["Datetime"].dt.time 

print_header("Head with new date and time columns")
print(aapl[["Datetime", "date", "time"]].head())


# Step 2: Opening Range and levels computation

# Identify OR window: first 15 mins after open 
# Measuring in UTC Time (14:30 UTC = 9:30 NYC Market Open)
or_window = aapl[
    (aapl["time"] >= pd.to_datetime("14:30:00").time()) & 
    (aapl["time"] <= pd.to_datetime("14:44:00").time())
]

# Compute OR high / low per day 
or_levels = (
    or_window
    .groupby("date")
    .agg(OR_high=("High", "max"), OR_low=("Low","min")) # Computes highest high and lowest low
    .reset_index()
)

print_header("OR Levels")
print(or_levels.head())

# Step 3: Merge OR levels to minute data 
aapl = aapl.merge(or_levels, on="date", how="left")

print_header("Data with OR Levels merged")
print(aapl[["Datetime", "date", "time", 
            "OR_high", "OR_low"]].head(15)
)

# Step 4: Simulating ORB trades 

trades = []

# parameters 
# Will exit if time expires without TP or SL hit
MAX_HOLD_MINUTES = 60 

grouped = aapl.groupby("date")

print_header("Raw Grouped Data")
print(grouped) 

for date, day_data in grouped: 

    # skip days with missing OR 
    if day_data["OR_high"].isna().any():
        continue 

    OR_high = day_data["OR_high"].iloc[0]
    OR_low = day_data["OR_low"].iloc[0]
    OR_mid = (OR_high + OR_low) / 2

    # only trade after OR window 
    trade_data = day_data[day_data["time"] > 
                          pd.to_datetime("9:45").time() 
                          ]
    
    in_trade = False

    for i in range(len(trade_data)): 
        
        row = trade_data.iloc[i]

        if not in_trade:

            # Entry logic: Long
            if row["High"] > OR_high: 
                direction = "LONG"
                entry = row["Close"]
                stop = OR_mid
                risk = entry - stop 
                target = entry + (1.5 * risk)
                entry_time = row["Datetime"]
                in_trade = True

            # Entry logic: Short
            elif row["Low"] < OR_low: 
                direction = "SHORT"
                entry = row["Close"]
                stop = OR_mid
                risk = stop - entry 
                target = entry - (1.5 * risk)
                entry_time = row["Datetime"]
                in_trade = True

        else: 

            held_minutes = (row["Datetime"] - entry_time).total_seconds() / 60

            exit_reason = None 

            # Exit Logic: Long
            if direction == "LONG" :
                if row["Low"] <= stop: 
                    exit_price = stop 
                    exit_reason = "SL"
                elif row["High"] >= target: 
                    exit_price = target 
                    exit_reason = "TP"
            
            # Exit Logic: Short 
            if direction == "SHORT":
                if row["High"] >= stop: 
                    exit_price = stop 
                    exit_reason = "SL"
                elif row["Low"] <= target: 
                    exit_price = target 
                    exit_reason = "TP"

            # Exit Logic: Time
            if exit_reason is None and held_minutes >= MAX_HOLD_MINUTES:
                exit_price = row["Close"]
                exit_reason = "TIME"
            
            if exit_reason is not None: 

                if direction == "LONG":
                    R = (exit_price - entry) / risk
                else:
                    R = (entry - exit_price) / risk

                print(f"Trade executed: {date}, {direction}, entry {entry}, exit {exit_price}")
                trades.append({
                    "date": date, 
                    "direction" : direction, 
                    "entry" : entry, 
                    "Exit" : exit_price, 
                    "R" : R, 
                    "exit_reason" : exit_reason 
                    }) 
              
                # one trade per day
                break 

# results dataframe 
trades_aapl = pd.DataFrame(trades)
print(trades_aapl)
print("Actual trades executed:", len(trades_aapl))

# Step 5: performance analysis 

if len(trades_aapl) == 0: 
    print("No trades were executed in the given period.")
else:

    # Win rate 
    wins = trades_aapl[trades_aapl["R"] > 0]
    win_rate = len(wins) / len(trades_aapl) * 100 

    # Average R 
    avg_R = trades_aapl["R"].mean()
    
    # Equity curve (cumulative R)
    trades_aapl["cum_R"] = trades_aapl["R"].cumsum()

    print(f"Total trades executed {len(trades_aapl)}")
    print(f"Win rate: {win_rate: 0.2f}%")
    print(f"Average R: {avg_R: 0.2f}")

    # Plot equity curve 
    plt.figure(figsize=(10,5))
    plt.plot(trades_aapl["date"][0:7], trades_aapl["cum_R"], marker="o")
    plt.xlabel("Date")
    plt.ylabel("Cumulative R")
    plt.title("ORB Backtest Equity Curve")
    plt.grid(True)

    # Saves trades to a CSV file
    trades_aapl.to_csv("aapl_orb_trades.csv", index=False)

    # Save Equity Curve Plot 
    plt.savefig("equity_curve.png")

    plt.show()

   
