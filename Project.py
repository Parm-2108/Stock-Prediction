import tkinter as tk
from tkinter import ttk
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from statsmodels.tsa.arima.model import ARIMA
import numpy as np
from textblob import TextBlob

def download_stock_data(stock_symbol):
    try:
        stock_data = yf.download(stock_symbol, start='2019-07-10', end='2024-07-10')
        return stock_data
    except Exception as e:
        print(f"Error downloading data for {stock_symbol}: {e}")
        return None

def display_data(stock_data):
    if stock_data is not None:
        df = pd.DataFrame(stock_data)
        df = df[['Open', 'High', 'Low', 'Close', 'Volume']]  

        new_window = tk.Toplevel(root)
        new_window.title("Stock Data")
        table = ttk.Treeview(new_window, columns=list(df.columns), show="headings")
        for col in df.columns:
            table.heading(col, text=col)
        for index, row in df.iterrows():
            table.insert("", "end", values=list(row))
        table.pack()
    else:
        print("Failed to download data. Check your internet connection or stock symbol.")

def plot_candlestick_chart(stock_data):
    if stock_data is not None:
        df = pd.DataFrame(stock_data)
        df['Date'] = pd.to_datetime(df.index)
        
        new_window = tk.Toplevel(root)
        new_window.title(f"Candlestick Chart for {selected_stock.get()}")
        
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.set_title(f'Candlestick Chart for {selected_stock.get()}')
        ax.set_xlabel('Date')
        ax.set_ylabel('Price')
        
        candlestick_data = zip(df['Date'].index, df['Open'], df['High'], df['Low'], df['Close'])
        ax.plot(df['Date'], df['Close'], label='Closing Price', color='blue', linewidth=2)
        ax.fill_between(df['Date'], df['Open'], df['Close'], where=df['Close'] >= df['Open'], facecolor='green', edgecolor='black')
        ax.fill_between(df['Date'], df['Open'], df['Close'], where=df['Close'] < df['Open'], facecolor='red', edgecolor='black')
        ax.legend()
        
        canvas = FigureCanvasTkAgg(fig, master=new_window)
        canvas.draw()
        canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        toolbar = NavigationToolbar2Tk(canvas, new_window)
        toolbar.update()
        canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

    else:
        print("No data available for plotting.")


def plot_moving_average(stock_data):
    if stock_data is not None:
        df = pd.DataFrame(stock_data)
        df['Close'].rolling(window=50).mean().plot(label='50-Day Moving Average')
        df['Close'].rolling(window=200).mean().plot(label='200-Day Moving Average')
        plt.title('Moving Average Analysis')
        plt.xlabel('Date')
        plt.ylabel('Price')
        plt.legend()
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()
    else:
        print("No data available for plotting.")

# Function to perform sentiment analysis (placeholder function)
def perform_sentiment_analysis(stock_data):
    try:
        # Assuming stock_data is the file path to your CSV file
        df = pd.read_csv(stock_data)
        
        # Analyzing sentiments for each tweet
        sentiments = []
        for tweet in df['tweet']:
            analysis = TextBlob(str(tweet))  # Perform sentiment analysis on each tweet
            sentiment = analysis.sentiment.polarity
            sentiments.append(sentiment)
        
        # Plotting sentiment distribution
        plt.figure(figsize=(8, 6))
        plt.hist(sentiments, bins=20, edgecolor='black')
        plt.title('Sentiment Analysis')
        plt.xlabel('Sentiment Polarity')
        plt.ylabel('Frequency')
        plt.grid(True)
        plt.show()
        
    except Exception as e:
        print(f"Error performing sentiment analysis: {e}")


# Function to plot in-sample vs out-of-sample prices
def plot_in_out_sample_prices(stock_data, in_sample_data, out_of_sample_data):
    if stock_data is not None and in_sample_data is not None and out_of_sample_data is not None:
        plt.figure(figsize=(10, 6))
        plt.plot(in_sample_data.index, in_sample_data['Adj Close'], color='blue', label='In-sample')
        plt.plot(out_of_sample_data.index, out_of_sample_data['Adj Close'], color='red', label='Out-of-sample')
        plt.title('Stock Prices - In-sample vs Out-of-sample')
        plt.xlabel('Date')
        plt.ylabel('Price')
        plt.legend()
        plt.grid(True)
        plt.show()
    else:
        print("No data available for plotting.")


def predict_price_arima(stock_data):
    if stock_data is not None:
        df = pd.DataFrame(stock_data)
        df['Date'] = pd.to_datetime(df.index)
        df['Close'] = df['Close'].astype(float)


        try:
            arima_model = ARIMA(df['Close'], order=(5, 1, 0))  
            arima_result = arima_model.fit()

            forecast_steps = 30
            forecast = arima_result.forecast(steps=forecast_steps)
           
            new_window = tk.Toplevel(root)
            new_window.title("ARIMA Forecasted Prices")

            fig, ax = plt.subplots(figsize=(8, 6))
            ax.plot(df['Date'], df['Close'], label='Actual Prices', color='blue')
            ax.plot(df['Date'][-1] + pd.DateOffset(days=1) + pd.to_timedelta(range(1, forecast_steps + 1), unit='D'), forecast, label='Forecasted Prices', linestyle='--', color='orange')
            ax.set_title('Forecasted Stock Prices using ARIMA')
            ax.set_xlabel('Date')
            ax.set_ylabel('Price')
            ax.legend()
            ax.tick_params(rotation=45)
            fig.tight_layout()

            canvas = FigureCanvasTkAgg(fig, master=new_window)
            canvas.draw()
            canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

            toolbar = NavigationToolbar2Tk(canvas, new_window)
            toolbar.update()
            canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        except Exception as e:
            print(f"Error fitting ARIMA model: {e}")
    else:
        print("No data available for prediction.")


root = tk.Tk()
root.title("Stock Prediction GUI")
root.geometry('800x600')  

stocks = {
    'HDFC Bank': 'HDFCBANK.NS',
    'Reliance': 'RELIANCE.NS',
    'Infosys': 'INFY.NS',
    'Wipro': 'WIPRO.NS',
    'ICICI Bank': 'ICICIBANK.NS'
}

selected_stock = tk.StringVar()
selected_stock.set(list(stocks.keys())[0])  


header_label = tk.Label(root, text="Stock Price Prediction and Analysis", font=("Arial", 18, "bold"), pady=10)
header_label.pack()


stock_label = tk.Label(root, text="Select Stock:", font=("Arial", 12))
stock_label.pack()

stock_dropdown = ttk.Combobox(root, textvariable=selected_stock, values=list(stocks.keys()), font=("Arial", 12))
stock_dropdown.pack()


def download_and_display_data():
    stock_symbol = stocks[selected_stock.get()]
    stock_data = download_stock_data(stock_symbol)
    display_data(stock_data)

download_button = tk.Button(root, text="Download Data", command=download_and_display_data, font=("Arial", 12))
download_button.pack(pady=10)

plot_candlestick_button = tk.Button(root, text="Plot Candlestick Chart", command=lambda: plot_candlestick_chart(download_stock_data(stocks[selected_stock.get()])), font=("Arial", 12))
plot_candlestick_button.pack(pady=10)

plot_ma_button = tk.Button(root, text="Plot Moving Average", command=lambda: plot_moving_average(download_stock_data(stocks[selected_stock.get()])), font=("Arial", 12))
plot_ma_button.pack(pady=10)

sentiment_analysis_button = tk.Button(root, text="Perform Sentiment Analysis", command=lambda: perform_sentiment_analysis('tweets.csv'), 
                                      font=("Arial", 12))
sentiment_analysis_button.pack(pady=10)

def plot_in_out_sample_button():
    stock_symbol = stocks[selected_stock.get()]
    stock_data = download_stock_data(stock_symbol)
    in_sample_data = stock_data.loc['2019-07-10':'2021-07-10']  # Example in-sample date range
    out_of_sample_data = stock_data.loc['2021-07-11':]  # Example out-of-sample date range
    plot_in_out_sample_prices(stock_data, in_sample_data, out_of_sample_data)

plot_in_out_sample_button = tk.Button(root, text="Plot In-sample vs Out-of-sample Prices", command=plot_in_out_sample_button, font=("Arial", 12))
plot_in_out_sample_button.pack(pady=10)

# Predict button for ARIMA
def predict_and_show_chart_arima():
    stock_symbol = stocks[selected_stock.get()]
    stock_data = download_stock_data(stock_symbol)
    predict_price_arima(stock_data)

predict_button_arima = tk.Button(root, text="Predict (ARIMA)", command=predict_and_show_chart_arima, font=("Arial", 12))
predict_button_arima.pack(pady=10)

# Footer label
footer_label = tk.Label(root, text="© 2024 Stock Prediction App. All rights reserved.", font=("Arial", 10), pady=5)
footer_label.pack(side=tk.BOTTOM)

root.mainloop()
