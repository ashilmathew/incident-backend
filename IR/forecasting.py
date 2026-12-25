"""Forecast the next day's reports for each crime category with linear regression."""
import base64
import io
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
from matplotlib.figure import Figure
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

DATA_FILE = Path(__file__).resolve().parent / 'data' / 'daily_counts.csv'


def build_forecast(window=30):
    """Return the forecast table and chart for the Forecasting page."""
    data = pd.read_csv(DATA_FILE, parse_dates=['date'])
    daily = data.pivot_table(index='date', columns='category', values='count', fill_value=0).tail(window)

    # The dataset skips some dates, so use real day numbers and not row numbers.
    day = (daily.index - daily.index[0]).days.to_numpy().reshape(-1, 1)
    next_day = np.array([[day[-1][0] + 1]])

    rows, lines = [], {}
    for category in daily.columns:
        counts = daily[category].to_numpy()
        if counts.sum() == 0:
            continue
        model = LinearRegression().fit(day, counts)
        change = model.coef_[0] * day[-1][0]
        lines[category] = model.predict(day)
        rows.append({
            'category': category.title(),
            'key': category,
            'average': round(float(counts.mean()), 1),
            'forecast': round(max(0.0, float(model.predict(next_day)[0])), 1),
            'trend': 'Rising' if change > 1 else 'Falling' if change < -1 else 'Steady',
        })
    rows.sort(key=lambda row: row['average'], reverse=True)

    figure = Figure(figsize=(11, 6), layout='constrained')
    for axis, row in zip(figure.subplots(2, 3).flat, rows):
        axis.scatter(day, daily[row['key']], s=14, color='#4b49ac')
        axis.plot(day, lines[row['key']], color='#d9534f')
        axis.scatter(next_day, [row['forecast']], marker='x', color='#1b7f4b')
        axis.set_title(row['category'], fontsize=10)
        axis.set_ylim(bottom=0)
    figure.supxlabel('Days since the start of the window')
    figure.supylabel('Reports per day')
    image = io.BytesIO()
    figure.savefig(image, format='png', dpi=110)

    return {
        'rows': rows,
        'days': len(daily),
        'next_day': (daily.index[-1] + pd.Timedelta(days=1)).date(),
        'chart': base64.b64encode(image.getvalue()).decode(),
    }
