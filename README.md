# 🌙 Zippto Night Owl
### Are Late-Night Orders Making or Losing Money?

An end-to-end GenAI-assisted data analytics project investigating late-night order profitability, customer behaviour, city performance and the impact of free delivery.

## 🚀 Live Project

- **Live Dashboard:** [Open Zippto Night Owl Dashboard](https://zippto-night-owl-me.streamlit.app/)
- **Analysis Notebook:** [Google Colab Analysis](https://colab.research.google.com/drive/11NlZrFKYLG-WKtOaF87KvHq7becsXOPw?usp=sharing)
- **CFO Decision Memo:** [Read CFO Memo](cfo_memo.md)

## ▶️ How to Start the Application

### Prerequisites

- Python 3
- `pip`

### Installation

From a terminal, clone the repository and enter the project directory:

```bash
git clone <repository-url>
cd zippto-night-owl
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

On Windows, activate the virtual environment with:

```powershell
.venv\Scripts\Activate.ps1
```

Install the required packages:

```bash
pip install -r requirements.txt
```

### Run the Dashboard

Start the Streamlit application from the repository root:

```bash
streamlit run dashboard/app.py
```

Open `http://localhost:8501` in a browser. Streamlit also prints the local dashboard URL in the terminal.

## 🎯 Business Problem

Zippto wants to understand whether its late-night operations (12 AM–4 AM IST) are financially sustainable.

The notebook answers all 12 supplied business questions, covering:

1. Cleaned delivered-order count across all 16 weeks.
2. Net GMV by city since launch, ranked.
3. Night share of orders since launch.
4. Day and Night average order value.
5. Day and Night on-time delivery percentage.
6. Contribution margin per order after rider, packaging and night-store costs.
7. City with the most negative Night contribution per order.
8. Night repeat rate.
9. Day and Night refund rate.
10. Duplicate order rows removed.
11. Raw rows with UTC-stamped timestamps.
12. Night orders per assigned experiment user and free-delivery lift.

Each question is paired with the calculation used to answer it in the analysis notebook.

## 📊 Key Business Findings

| Metric | Finding |
|---|---:|
| Total analysed orders | 173,726 |
| Night order share | 16.89% |
| Day average order value | ₹575.30 |
| Night average order value | ₹475.08 |
| Day on-time delivery | 66.58% |
| Night on-time delivery | 80.31% |
| Day profit per order | ₹94.88 |
| Day contribution margin per order | ₹94.88 |\n| Night contribution margin per order (after fixed store costs) | -₹24.36 |
| Total night operating loss | ₹7,14,893 |

### City-wise Night Profitability

| City | Profit per Night Order |
|---|---:|
| Bengaluru | -₹4.69 |
| Mumbai | -₹12.34 |
| Gurugram | -₹53.49 |
| Hyderabad | -₹54.67 |

### Free Delivery Experiment

The experiment compared 21,098 free-delivery users with 20,902 control users.

| Metric | Control | Free Delivery |
|---|---:|---:|
| Placed-order conversion rate | 89.82% | 89.83% |
| Placed orders per assigned user (delivered + cancelled) | 4.188 | 4.319 |
| Delivered-order contribution per assigned user (before fixed store costs) | ₹362.12 | ₹354.37 |
| Night contribution per assigned user (before fixed store costs) | ₹38.44 | ₹25.71 |

**Main finding:** Free delivery increased order frequency but reduced overall contribution by ₹7.75 per assigned customer and night contribution by ₹12.73 per assigned customer.

The night contribution difference was statistically significant (p < 0.001).

## 🧹 Data Quality and Preparation

The analysis included:

- Duplicate order detection and removal.
- City-name standardisation.
- UTC-to-IST timestamp normalisation.
- Test-order exclusion.
- Refund matching with original orders.
- Separation of Day and Night orders.
- Inclusion of customers with zero orders in experiment analysis.

## 💰 Unit Economics Methodology

Net revenue:

`22% × (GMV - Discount) + Delivery Fee - Refund Adjustment`

Contribution:

`Net Revenue - Rider Cost - Packaging Cost`

Night operating profit:

`Night Contribution Before Fixed Costs - Night Store Costs`

Cost assumptions:

- Gross margin on goods: 22%.
- Packaging: ₹7 per order.
- Rider cost: varies by hour.
- Night store cost: ₹2,300 per night-enabled store per night.
- Night operations: 12 AM–4 AM IST.

There are 16 night-enabled stores across four cities.

## 📈 Dashboard Features

The interactive Streamlit dashboard provides:

- City filters.
- Day/Night filters.
- Weekly filters.
- Experiment-group filters.
- KPI cards for orders, GMV, AOV and delivery performance.
- Night profitability after fixed store costs.
- City-wise night profitability.
- Weekly order trends.
- Free-delivery experiment comparison.
- Filtered order-level data.

## 🤖 AI Judgment: Assistance, Verification and One Mistake

### Where AI helped

AI was used as an assistant during the project to:

- Draft and explain Python/pandas code for cleaning, grouping and joining the datasets.
- Help reason through mixed timestamp formats and the UTC-to-IST conversion.
- Suggest ways to calculate customer-level experiment metrics, including users with zero orders.
- Help interpret confidence intervals, p-values and the difference between order growth and contribution.
- Support the Streamlit dashboard structure and the first draft of business recommendations.

AI did not make the final business decision. The analysis and recommendation were checked against the dataset and cost assumptions.

### What was verified by a human

The outputs were checked against the source data and notebook calculations, including:

- Duplicate order IDs and the 3,702 extra rows removed.
- City-name standardisation and timestamp conversion to IST.
- Refund matching to original delivered orders.
- The cost-sheet assumptions: 22% gross margin, ₹7 packaging per order and ₹2,300 per night-enabled store per night.
- Experiment assignment counts, zero-order users, pre-experiment balance, confidence intervals and p-values.
- Night contribution, fixed store costs and the final operating-loss calculation.

### One AI mistake and how it was corrected

An early profitability calculation did not correctly incorporate refund adjustments. If left uncorrected, this would overstate the contribution available to cover rider, packaging and night-store costs.

The calculation was checked against the supplied cost-sheet methodology and refund records, then corrected before the final profitability figures were used in the dashboard and CFO memo.

**Lesson:** AI-generated code and explanations can be useful starting points, but financial calculations must be reconciled to the source data and business definitions before they are trusted.

## 💡 Business Recommendation

Avoid unrestricted free delivery for late-night orders.

Instead:

- Test targeted promotions with minimum order values.
- Review night operations in Hyderabad and Gurugram.
- Improve store utilisation.
- Monitor contribution per assigned customer rather than order volume alone.
- Continue experiments before expanding night operations.

## 🛠️ Technology Stack

- Python
- Pandas
- NumPy
- SciPy
- Plotly
- Streamlit
- Google Colab
- GitHub

## 📁 Repository Structure

```text
zippto-night-owl/
│
├── README.md
├── cfo_memo.md
├── Zippto_Night_Owl_Analysis.ipynb
├── requirements.txt
│
├── sql/
│   └── analysis.sql
│
└── dashboard/
    ├── app.py
    ├── dashboard_data.csv
    └── experiment_user_metrics.csv
```

## 👨‍💻 Project Summary

Zippto Night Owl is a data analytics project that combines data cleaning, unit economics, customer experimentation, statistical testing and interactive visualisation to determine whether late-night delivery operations create sustainable business value.
