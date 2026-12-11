-- Telco Customer Churn — SQL analysis (SQLite, table: customers)
-- Run:  sqlite3 data/churn.db < analysis.sql

-- 1. Overall churn rate
SELECT COUNT(*) AS total_customers,
       SUM(Churn) AS churned,
       ROUND(100.0 * SUM(Churn) / COUNT(*), 2) AS churn_rate_pct
FROM customers;

-- 2. Churn rate by contract type
SELECT Contract,
       COUNT(*) AS customers,
       SUM(Churn) AS churned,
       ROUND(100.0 * SUM(Churn) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY Contract
ORDER BY churn_rate_pct DESC;

-- 3. Churn rate by internet service
SELECT InternetService,
       COUNT(*) AS customers,
       ROUND(100.0 * SUM(Churn) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY InternetService
ORDER BY churn_rate_pct DESC;

-- 4. Churn rate by tenure bucket
SELECT CASE
         WHEN tenure <= 12 THEN '0-12 months'
         WHEN tenure <= 24 THEN '13-24 months'
         WHEN tenure <= 48 THEN '25-48 months'
         ELSE '49+ months'
       END AS tenure_bucket,
       COUNT(*) AS customers,
       ROUND(100.0 * SUM(Churn) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY tenure_bucket
ORDER BY churn_rate_pct DESC;

-- 5. Average monthly charges: churned vs retained
SELECT Churn,
       COUNT(*) AS customers,
       ROUND(AVG(MonthlyCharges), 2) AS avg_monthly_charges,
       ROUND(AVG(TotalCharges), 2) AS avg_total_charges
FROM customers
GROUP BY Churn;

-- 6. Churn rate by payment method
SELECT PaymentMethod,
       COUNT(*) AS customers,
       ROUND(100.0 * SUM(Churn) / COUNT(*), 2) AS churn_rate_pct
FROM customers
GROUP BY PaymentMethod
ORDER BY churn_rate_pct DESC;

-- 7. Churn among customers with no tech support, by contract
SELECT Contract,
       COUNT(*) AS customers,
       ROUND(100.0 * SUM(Churn) / COUNT(*), 2) AS churn_rate_pct
FROM customers
WHERE TechSupport = 'No'
GROUP BY Contract
ORDER BY churn_rate_pct DESC;
