# BasketIQ Customer Dashboard

An interactive dashboard for the managers of a UK online gift retailer. It shows how sales are going, who the customers are, and which customers to contact before they stop buying.

**Open the dashboard:** https://basketiq-dashboard.streamlit.app/

## Pages

| Page | What it answers |
|---|---|
| Overview | How is the shop doing? |
| Customer segments | Who are our customers? |
| Customers at risk | Who should we contact now? |
| Products and orders | What sells, and when? |

Every page can be filtered by country. The list of customers at risk can also be filtered by segment and downloaded.

## Files

| File | What it is |
|---|---|
| `app.py` | The Streamlit app |
| `requirements.txt` | The Python packages it needs |
| `data/` | Four summary tables made in the analysis notebook |
| `.streamlit/config.toml` | The colours |

## Run it on your own computer

```
pip install -r requirements.txt
streamlit run app.py
```

## Read the predictions with care

- In testing, the model found 8 in 10 of the customers who left, but more than 4 in 10 of its warnings were false alarms.
- It learnt from the run-up to Christmas, so it may understate the risk in quieter months.
- Expected spend is a guide for ranking customers and not a sales budget.

## Data

[Online Retail](https://doi.org/10.24432/C5BW33) by Daqing Chen, UCI Machine Learning Repository, 1 December 2010 to 9 December 2011. Customers appear only as ID numbers.
