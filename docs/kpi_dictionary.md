# Task 5: Business KPI Dictionary

| KPI | Description | Calculation |
|---|---|---|
| Total Revenue | Total sales generated, in South African Rand (ZAR) | `Sum of Total_Sales` where `Total_Sales = Quantity x Unit_Price` |
| Total Transactions | Number of distinct sales transactions (till and online) | `Count of unique Transaction_ID` |
| Total Customers | Number of distinct identified Xtra Savings customers (anonymous `GUEST` shoppers excluded) | `Count of unique Customer_ID` where `Customer_ID != "GUEST"` |
| Average Transaction Value | Average revenue earned per transaction | `Total Revenue / Total Transactions` |
| Units Sold | Total number of products sold | `Sum of Quantity` |

## Results from the cleaned dataset (698 rows)

| KPI | Value |
|---|---|
| Total Revenue | R96,717.92 |
| Total Transactions | 698 |
| Total Customers | 183 |
| Average Transaction Value | R138.56 |
| Units Sold | 2,141 |

*Each row in the cleaned file is one transaction line (one product per transaction), so Total Transactions equals the row count.*
