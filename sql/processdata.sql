DESCRIBE transactions

SELECT * FROM transactions LIMIT 10;

/* Data Profiling -- Phân bố giao dịch & gian lận theo loại*/
SELECT
        type,
        COUNT(*)                                            AS n_txn,
        SUM(isFraud)                                         AS n_fraud,
        ROUND(100.0 * SUM(isFraud) / COUNT(*), 4)            AS fraud_rate_pct,
        ROUND(AVG(amount), 2)                                AS avg_amount,
        ROUND(MAX(amount), 2)                                AS max_amount
    FROM transactions
    GROUP BY type
    ORDER BY n_fraud DESC;

/* Evaluating the effectiveness of the old rule (`isFlaggedFraud`) against actual fraud.*/
SELECT
    SUM(isFraud) AS Total_Fraud,
    SUM(CASE WHEN isFraud = 1 AND isFlaggedFraud = 1 THEN 1 ELSE 0 END) AS True_OLD_Rule,
    SUM(CASE WHEN isFraud = 1 AND isFlaggedFraud = 0 THEN 1 ELSE 0 END) AS False_OLD_Rule,
    ROUND(100.0 * SUM(CASE WHEN isFraud = 1 AND isFlaggedFraud = 1 THEN 1 ELSE 0 END) / SUM(isFraud), 4) AS True_OLD_Rule_Pct,
    ROUND(100.0 * SUM(CASE WHEN isFraud = 1 AND isFlaggedFraud = 0 THEN 1 ELSE 0 END) / SUM(isFraud), 4) AS False_OLD_Rule_Pct
FROM transactions;

/* Balance Error Analysis -- Phát hiện giao dịch "lệch số dư" */
SELECT
    nameOrig, type, amount, oldbalanceOrg, newbalanceOrig,
    ROUND(oldbalanceOrg - newbalanceOrig, 2) AS balance_error_orig,
    isFraud
FROM transactions
WHERE type IN ('TRANSFER', 'CASH_OUT')
    AND ABS(oldbalanceOrg - amount - newbalanceOrig) > 0.01
ORDER BY ABS(oldbalanceOrg - amount - newbalanceOrig) DESC;

-- Đếm tổng số giao dịch bị lệch số dư theo type
SELECT
    type,
    COUNT(*) AS n_balance_error
FROM transactions
WHERE type IN ('TRANSFER', 'CASH_OUT')
  AND ABS(oldbalanceOrg - amount - newbalanceOrig) > 0.01
GROUP BY type;

/* Phân tích gian lận theo khung giờ trong ngày */
SELECT
    CAST(step AS INTEGER) % 24 AS hour_of_day,
    COUNT(*)                   AS n_txn,
    SUM(isFraud)                AS n_fraud
FROM transactions
GROUP BY hour_of_day
ORDER BY n_fraud DESC, hour_of_day;

/* Check duplicate transactions */
SELECT step, type, amount, nameOrig, nameDest, COUNT(*) AS n_dup
FROM transactions
GROUP BY step, type, amount, nameOrig, nameDest
HAVING COUNT(*) > 1;

/* LÀM SẠCH & XỬ LÝ DỮ LIỆU — tạo bảng transactions_clean*/
DROP TABLE IF EXISTS transactions_clean;
 
CREATE TABLE transactions_clean AS
SELECT
    step,
    CAST(step AS INTEGER) % 24                                          AS hour_of_day,
    type,
    amount,
    nameOrig,
    oldbalanceOrg,
    newbalanceOrig,
    ROUND(oldbalanceOrg - amount - newbalanceOrig, 2)                    AS errorBalanceOrig,
    nameDest,
    oldbalanceDest,
    newbalanceDest,
    ROUND(oldbalanceDest + amount - newbalanceDest, 2)                   AS errorBalanceDest,
    CASE WHEN oldbalanceOrg = 0 AND newbalanceOrig = 0 THEN 1 ELSE 0 END AS is_zero_balance_orig,
    isFraud,
    isFlaggedFraud
FROM transactions
WHERE type IN ('TRANSFER', 'CASH_OUT');

SELECT COUNT(*) AS n_rows_clean FROM transactions_clean;
SELECT * FROM transactions_clean LIMIT 10;

COPY transactions_clean TO '../data/transactions_clean.csv' (HEADER, DELIMITER ',');