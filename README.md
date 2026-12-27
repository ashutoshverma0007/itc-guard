# ITC Guard

Compares a purchase register with GSTR-2B, shows GST input tax credit (ITC) at risk,
and drafts supplier follow-ups that a person approves or rejects.

All sample data is synthetic. This is a learning project, not tax advice.

## Problem
When a business's purchase records do not agree with what suppliers reported,
tax credit can be delayed or lost. Checking invoice by invoice is slow.

## How it works
```
two CSV files -> validation -> matching (plain Python) -> exceptions
              -> AI agent or standard text -> person approves/rejects -> SQLite log
```

## Run it
```
pip install -r requirements.txt
streamlit run app.py
pytest
```
Click **Load sample data** to try it.

### AI explanations (optional)
Create a Gemini API key, then copy `.env.example` to `.env` and fill in `GEMINI_API_KEY`.
On Streamlit Community Cloud, add `GEMINI_API_KEY = "..."` under app Secrets.
`GEMINI_MODEL` can override the default model.

## Input format
`supplier_gstin, supplier_name, invoice_no, invoice_date, taxable_value, igst, cgst, sgst`

This is a simplified CSV, not the GST portal's own GSTR-2B download.

## ITC at risk
| Case | Counted as at risk |
|---|---|
| Missing in 2B | Full GST in books |
| Books claim more than 2B | The difference |
| Extra copy in books | GST on the extra copy |
| Everything else | Not counted; shown as "to review" where relevant |

## Limitations
- No credit notes, imports, reverse charge or IMS actions.
- No eligibility rules such as blocked credit, 180-day payment or time limits.
- Possible matches are suggestions for a person to check.
- The amount check on AI text covers only figures written with Rs, INR or the rupee sign.
  Read every draft before using it.
- With AI on, the selected invoice records are sent to the Gemini API. Do not upload real data.
- There is no login. On a hosted demo the decision log is separated by browser session
  and can be erased when the app restarts.
- The limit of 10 AI calls is per browser session and resets on refresh.
