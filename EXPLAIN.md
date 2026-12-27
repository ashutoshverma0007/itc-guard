# Interview notes

**What does it do?** Finds invoices where books and GSTR-2B disagree, shows the GST at risk,
and drafts a follow-up for a person to approve.

**Why not let the AI do the matching?** Money needs results that are the same every time and can
be tested. Matching is in `itcguard/matching.py`; the AI only explains.

**How do different invoice numbers match?** Uppercase, remove the financial year label, split into
letter and number groups, drop leading zeros. `INV/001/26-27` and `inv-1` both become `INV-1`.

**What is the matching key?** Supplier GSTIN + financial year + normalised number.

**Why Decimal?** Floating point numbers cannot hold paise exactly.

**What makes it an agent?** The model chooses which read-only tools to call, reads the results and
then answers (`run_agent`). It is a small agent: three tools, at most six turns, no actions.

**How do you stop wrong or malicious output?** Tools are read-only, record text is treated as data,
unknown rupee amounts are rejected, and a person approves. This lowers risk; it does not remove it.

**Why SQLite and Streamlit?** One developer, two days, a small demo. For real use: PostgreSQL,
login, and roles so the preparer cannot approve their own work.

**What would you build next?** IMS actions, real GSTR-2B JSON import, eligibility rules, and a
measured test of matching accuracy on data the rules were not written against.

**What did you use AI for in building it?** Answer honestly, and be ready to change a rule live.
