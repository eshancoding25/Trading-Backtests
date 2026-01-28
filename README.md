# Opening Range Breakout (ORB) backtesting project 

## Overview 
    This project implements and backtests a simple Opening Range Breakout (ORB) strategy on historical AAPL price data using python. 

## Motivation 
    This project is used for learning purposes, specifically to gain a beginner understanding of quantitative trading strategies, backtesting, and strategy behavior. 

## Strategy Overview
    Opening Range breakout is a strategy where you set a certain timeframe after the market open, record the highs and lows in the timeframe, and take specific actions if price crosses either threshold. 

    Step-by-step(for this backtest):
    1. Define Opening range(first 15 mins of market open)
        a. define OR high and OR low values 
    2. Enter long if price breaks OR high; short if price breaks OR low 
    3. Set Stop Loss (Midpoint of Opening Range)
    4. Set Take Profit using R-multiples 
        a. Risk = (exit - entry) / (entry - stop loss)
        b. Set Take Profit at 1.5R 
    5. Exit occurs at TP, SL, or 60 mins after entry if neither have been hit. 

## Data 

    - Asset: AAPL
    - Date Range: 2026-1-09 to 2026-1-20
    - Frequency: 1-minute bars
    - Data Source: Yahoo finance library 

    Data preprocessing: 
    - Handling missing timestamps 
    - Basic cleaning and formatting 
    - Splitting to record specific market times

## Backtesting Methodology 
This backtest simulates simple ORB trades on historic price data using the following steps:

    1. Compute Opening Range for each trading day.
    2. Create entry signals when price breaks Opening Range.
    3. Simulate trades using the close price of each bar. 
    4. Track position level and plot cumulative returns over time

    Assumptions: 
    - No transaction costs are included 
    - Orders are assumed to be filled at market price of the bar

## Evaluation Metrics 
The following metrics were computed: 
- Cumulative return 
- Daily return 
- Win rate 

## Results
This current implemntation has been tested on 
- 7 trading days 
- 1 asset 

Thus, results are preliminary. 
This backtest is only to validate code correctness and basic strategy behavior. 
The results cannot be interpreted as evidence of real-world profitability. 

## Limitations 
Limitations on the current implementation include: 
- Small sample size 
- Limited to 1 asset 
- Simplified execution assumptions
- Disregarded transaction costs 

These limitations immensely affect the realisticness of the performance results

## Project Structure 

## Project Structure

ORBACKTESTING/           ← top-level project folder
├── Tool_testing/        ← folder for exploratory/testing scripts
│   ├── numpys_testing.py        # experiments and learning exercises with numpy
│   ├── pandas_testing.py        # experiments and learning exercises with pandas
│   └── simple_ORB_testing.py    # main ORB trading code and backtesting
├── equity_curve.png      # plot of cumulative R from ORB backtest
├── my_trades.csv         # CSV of all trades including date, direction, entry/exit, R, exit reason, cumulative R
└── README.md             # project documentation (this file)

## How to Run 

1. install required packages 
    pip install pandas numpy matplotlib
2. Run backtesting script 
    python Tool_testing/simple_ORB_testing.py
3. View results 
    - equity_curve.png - cumulative R plot 
    - my_trades.csv - all trades and cumulative R recorded in detail 

## Future plans 
This is my first coded finance project. 

In the future, I plan to test this strategy again with: 
- More assets 
- Longer date ranges
- Transaction costs 
- Additional indicators (e.g. volume)

## Disclaimer
This project is COMPLETELY for education and research purposes only. No trading/investment/financial decisions should be based on this code or its outputs. 