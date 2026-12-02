# Weekly Food Budget Planner 🛒

A simple web app that helps households plan their weekly grocery shopping based on a fixed budget. Enter your budget and household size, choose the items you actually need, and the app tells you what you can afford and how to adjust when money is tight.

## Features

- **Custom needs:** select or deselect items and set the weekly quantity per person.
- **Priority levels:** mark each item as Essential, Important, or Optional.
- **Smart substitutions:** automatically swaps expensive items for cheaper alternatives (e.g., chicken → lentils, rice → pasta) when the budget is exceeded.
- **Priority-based reduction:** if the budget is still not enough, quantities of lower-priority items are reduced first.
- **Budget coverage:** shows what percentage of your needs the budget can cover.
- **Spending breakdown:** a chart showing where the money goes.
- **Shopping list export:** download the final list as a CSV file.

## Tech Stack

- Python
- Pandas
- Streamlit

## Getting Started

### Prerequisites

- Python 3.9 or later

### Installation

```bash
git clone https://github.com/USERNAME/food-budget-planner.git
cd food-budget-planner
pip install -r requirements.txt
```

### Run the app

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

## Project Structure

```
food-budget-planner/
├── app.py              # Streamlit app and budgeting logic
├── food_prices.csv     # Product prices (columns: product, price)
├── requirements.txt    # Python dependencies
└── README.md
```

## Data

Prices are read from `food_prices.csv`, which must contain two columns: `product` and `price`. Update the prices in this file to match your local market.

## Notes

The app interface is currently in Arabic.

## Future Improvements

- English / Arabic language toggle
- Editable substitution rules
- Saving and loading shopping plans