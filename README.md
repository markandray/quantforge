# QuantForge

**[Launch the live demo](https://markandray.github.io/quantforge/)** · [Open historical backtests](https://markandray.github.io/quantforge/#backtest)

The hosted demo includes the simulator, four sample stocks, and CSV import. Run locally for Yahoo Finance requests.

Compare a neural network and logistic regression against buy and hold across several stocks. Then switch to a simulated exchange to see how spreads, order queues, and fees affect execution.

QuantForge runs locally. The browser trains the models and renders the charts. A small Python server fetches historical prices on demand. No brokerage account or API key is required.

![Three-stock comparison with portfolio returns, drawdown, equity curves, and individual results](docs/comparison.png)

## Quick start

**Offline demo** — Open `QuantForge.html` in a modern browser and select **Backtest**. The bundled data and simulator work without a server.

**Online prices** — Install Git, Python 3.9 or newer with an IANA time zone database, and curl. On systems without time zone data, run `python3 -m pip install tzdata`.

```sh
git clone https://github.com/markandray/quantforge.git
cd quantforge
python3 quantforge.py
```

On macOS you can also double-click **Start QuantForge.command**. On Windows use `py quantforge.py` with curl on your PATH.

The server listens on an available port on `127.0.0.1`. If the browser does not open, copy the URL printed in the terminal. Keep the terminal open during use and press **Ctrl+C** to stop the server.

## Reproduce the comparison

1. Open **Backtest → Multi-ticker** and choose **Offline sample**.
2. Enter `AAPL, MSFT, IBM`. Set **From** to `2012-01-03`, leave **Through** blank, and use 5 basis points per side.
3. Select **Compare stocks**. Switch the chart between the portfolio and individual stocks, or choose **Export results** for a CSV.

| Strategy | Net return | Maximum drawdown | Stocks beating buy and hold |
| --- | ---: | ---: | ---: |
| Neural network | +32.53% | 24.33% | 1 of 3 |
| Logistic regression | +3.66% | 17.69% | 1 of 3 |
| Buy and hold | +61.79% | 21.59% | — |

The neural network beat buy and hold on Apple by 41.87 percentage points but lagged on Microsoft and IBM. Across the three stocks, buy and hold had the highest return. Logistic regression had the smallest drawdown.

For a fresh comparison, choose **Yahoo Finance** and enter exchange-qualified symbols where needed. Check the included ticker count and actual date range before interpreting results. A short trading history can narrow the shared window.

## Single-stock research

![Apple backtest showing equity curves, returns, costs, and trade counts](docs/backtest.png)

Use **Single stock** to inspect a strategy's daily equity, positions, and forecasts through **Export daily CSV**. To bring your own prices, import a CSV with at least 125 unique trading dates in YYYY-MM-DD format and a positive **Adj Close** or **Close** column. Adjusted prices take precedence.

### How the historical test works

- **Training** — Each ticker gets its own logistic regression and eight-unit neural network. Inputs include returns over 1, 2, 5, 10, and 20 sessions and ten-day volatility. Training outcomes precede the test period.
- **Execution** — A forecast above 50% puts the strategy fully into fractional shares at the next close. Otherwise it holds cash. Buy and hold enters at the first test close. All positions close on the last day. Fees apply on both entry and exit.
- **Portfolio** — Each strategy starts with 10,000 units split equally across eligible stocks. There is no rebalancing. The comparison uses common start and end dates and carries forward the last valuation on market holidays. Returns use local prices without currency conversion.

## Exchange simulator

![Simulated NOVA order book, candlesticks, model signal, and strategy standings](docs/terminal.png)

Select **Simulator** to trade the fictional NOVA instrument. Orders match by price and then arrival time. Pause the market, inspect depth, submit manual market orders, or speed up the session to 20×. Reset replays the same seeded market.

The simulator trains on synthetic order flow and predicts short-term midpoint direction. Historical tests use daily price features because the price files contain no order-book snapshots.

## Data and limitations

The [Plotly sample](https://github.com/plotly/datasets/blob/master/stockdata.csv) covers January 2007 through March 2016. Its adjustment conventions are unverified. The optional [Yahoo Finance](https://finance.yahoo.com/) integration requests up to ten years of daily adjusted prices through an unofficial endpoint for personal use. Availability and coverage vary. If requests are rate limited, retry later or use the offline sample.

The historical model omits taxes, interest, and additional slippage. Results depend on the chosen stocks and dates. This is an educational simulator with no live order routing.

## Development

The HTML file contains the client, model code, and bundled data. Edit it directly without a build step. The Python bridge is in `quantforge.py`. To check order matching, fees, and a complete simulated session, run the optional smoke test with Node.js 18+ from the repository root.

```sh
node tests/exchange.cjs
```
