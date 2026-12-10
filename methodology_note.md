# Task 6: Methodology Note

**Data collection.** Because real Shoprite data is confidential, a Python generator produced synthetic records from four sources: till (POS) transactions in CSV, online delivery orders in JSON, Xtra Savings loyalty customers in Excel, and distribution-centre dispatch logs in CSV. Realistic South African products, branches and rand prices were used, and common quality problems were injected deliberately.

**Exploration.** Using pandas, each file was loaded with pathlib relative paths. I inspected head and tail rows, shapes, data types and summary statistics, then counted missing values, duplicate rows and duplicate transaction IDs, and listed inconsistent store, payment and date formats.

**Cleaning.** Exact duplicates and repeated IDs were removed. Dates in five formats were parsed with a custom function. Store names were rebuilt from Store_ID, categories and payment methods were standardised, missing prices were filled with the product median, and rows with missing or invalid quantities were dropped. Impossible prices were treated as missing.

**Transformation.** Online orders were renamed to the POS schema and stacked with in-store sales, then joined to loyalty data. Total_Sales was calculated as Quantity multiplied by Unit_Price, and a Month column was added.

**Validation.** Assertions confirmed unique transaction IDs, valid dates, positive numbers, six standard store names and correct Total_Sales. A cleaning log records every step, and the final dataset was exported to CSV.

**Word count: 214** (including the bold section labels) (requirement: 150-250)
