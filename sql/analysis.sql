-- Zippto Night Owl: SQL evidence for the competition
-- SQL engine: DuckDB
-- Run from the repository root.
--
-- Input files already included in this repository:
--   dashboard/dashboard_data.csv
--   dashboard/experiment_user_metrics.csv
--
-- Note: dashboard_data.csv is an analysis-ready order-level extract.
-- Raw-data cleaning checks that require the original source file should
-- be run against the raw orders table in the notebook.

-- ============================================================
-- 0. LOAD THE PROJECT DATA
-- ============================================================

CREATE OR REPLACE VIEW orders AS
SELECT *
FROM read_csv_auto('dashboard/dashboard_data.csv', header = true);

CREATE OR REPLACE VIEW experiment_users AS
SELECT *
FROM read_csv_auto('dashboard/experiment_user_metrics.csv', header = true);


-- ============================================================
-- 1. DATA QUALITY CHECKS
-- ============================================================

-- 1A. Check missing values in important order fields.
SELECT
    COUNT(*) AS total_rows,
    COUNT(*) FILTER (WHERE order_id IS NULL) AS missing_order_id,
    COUNT(*) FILTER (WHERE customer_id IS NULL) AS missing_customer_id,
    COUNT(*) FILTER (WHERE city IS NULL OR TRIM(city) = '') AS missing_city,
    COUNT(*) FILTER (WHERE hour_band IS NULL OR TRIM(hour_band) = '') AS missing_hour_band
FROM orders;

-- 1B. Check duplicate order IDs in the analysis-ready extract.
SELECT
    COUNT(*) AS duplicate_order_id_groups,
    SUM(row_count - 1) AS extra_duplicate_rows
FROM (
    SELECT order_id, COUNT(*) AS row_count
    FROM orders
    GROUP BY order_id
    HAVING COUNT(*) > 1
);

-- 1C. Check unexpected hour-band values.
SELECT hour_band, COUNT(*) AS order_count
FROM orders
GROUP BY hour_band
ORDER BY order_count DESC;


-- ============================================================
-- 2. DAY VS NIGHT BUSINESS PERFORMANCE
-- ============================================================

SELECT
    hour_band,
    COUNT(DISTINCT order_id) AS orders,
    ROUND(SUM(gmv), 2) AS total_gmv_inr,
    ROUND(AVG(gmv), 2) AS average_order_value_inr,
    ROUND(SUM(profit_before_store_cost), 2) AS contribution_before_store_cost_inr,
    ROUND(AVG(profit_before_store_cost), 2) AS contribution_per_order_inr,
    ROUND(100.0 * AVG(CASE WHEN on_time THEN 1 ELSE 0 END), 2) AS on_time_rate_pct
FROM orders
GROUP BY hour_band
ORDER BY hour_band;


-- ============================================================
-- 3. CITY-WISE NIGHT CONTRIBUTION
-- ============================================================

SELECT
    city,
    COUNT(DISTINCT order_id) AS night_orders,
    ROUND(SUM(gmv), 2) AS night_gmv_inr,
    ROUND(SUM(profit_before_store_cost), 2) AS contribution_before_store_cost_inr,
    ROUND(AVG(profit_before_store_cost), 2) AS contribution_per_night_order_inr,
    MAX(night_enabled_stores) AS night_enabled_stores
FROM orders
WHERE hour_band = 'Night'
GROUP BY city
ORDER BY contribution_per_night_order_inr ASC;


-- ============================================================
-- 4. WEEKLY NIGHT ORDER TREND
-- ============================================================

SELECT
    week,
    COUNT(DISTINCT order_id) FILTER (WHERE hour_band = 'Night') AS night_orders,
    COUNT(DISTINCT order_id) FILTER (WHERE hour_band = 'Day') AS day_orders,
    ROUND(
        100.0 * COUNT(DISTINCT order_id) FILTER (WHERE hour_band = 'Night')
        / NULLIF(COUNT(DISTINCT order_id), 0),
        2
    ) AS night_order_share_pct
FROM orders
GROUP BY week
ORDER BY week;


-- ============================================================
-- 5. CUSTOMER REPEAT RATE BY HOUR BAND
-- ============================================================

WITH customer_frequency AS (
    SELECT
        hour_band,
        customer_id,
        COUNT(DISTINCT order_id) AS customer_orders
    FROM orders
    GROUP BY hour_band, customer_id
)
SELECT
    hour_band,
    COUNT(*) AS customers,
    COUNT(*) FILTER (WHERE customer_orders >= 2) AS repeat_customers,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE customer_orders >= 2)
        / NULLIF(COUNT(*), 0),
        2
    ) AS repeat_customer_rate_pct
FROM customer_frequency
GROUP BY hour_band
ORDER BY hour_band;


-- ============================================================
-- 6. REFUND / NEGATIVE CONTRIBUTION REVIEW
-- ============================================================

SELECT
    hour_band,
    COUNT(*) AS orders,
    COUNT(*) FILTER (WHERE profit_before_store_cost < 0) AS negative_contribution_orders,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE profit_before_store_cost < 0)
        / NULLIF(COUNT(*), 0),
        2
    ) AS negative_contribution_order_pct,
    ROUND(SUM(profit_before_store_cost), 2) AS total_contribution_inr
FROM orders
GROUP BY hour_band
ORDER BY hour_band;


-- ============================================================
-- 7. EXPERIMENT: FREE DELIVERY VS CONTROL
-- ============================================================

-- Customer-level metrics include users who placed zero orders.
SELECT
    experiment_group,
    COUNT(DISTINCT customer_id) AS assigned_users,
    COUNT(*) FILTER (WHERE placed_orders > 0) AS converted_users,
    ROUND(
        100.0 * COUNT(*) FILTER (WHERE placed_orders > 0)
        / NULLIF(COUNT(*), 0),
        2
    ) AS conversion_rate_pct,
    ROUND(AVG(placed_orders), 3) AS placed_orders_per_user,
    ROUND(AVG(contribution), 2) AS contribution_per_user_inr,
    ROUND(AVG(night_contribution), 2) AS night_contribution_per_user_inr,
    ROUND(AVG(day_contribution), 2) AS day_contribution_per_user_inr,
    ROUND(AVG(delivered_gmv), 2) AS delivered_gmv_per_user_inr
FROM experiment_users
GROUP BY experiment_group
ORDER BY experiment_group;


-- ============================================================
-- 8. EXPERIMENT: TREATMENT UPLIFT OVER CONTROL
-- ============================================================

WITH group_metrics AS (
    SELECT
        experiment_group,
        AVG(placed_orders) AS orders_per_user,
        AVG(contribution) AS contribution_per_user,
        AVG(night_contribution) AS night_contribution_per_user
    FROM experiment_users
    GROUP BY experiment_group
)
SELECT
    ROUND(
        MAX(orders_per_user) FILTER (WHERE experiment_group = 'free_delivery')
        - MAX(orders_per_user) FILTER (WHERE experiment_group = 'control'),
        4
    ) AS order_uplift_per_user,
    ROUND(
        MAX(contribution_per_user) FILTER (WHERE experiment_group = 'free_delivery')
        - MAX(contribution_per_user) FILTER (WHERE experiment_group = 'control'),
        2
    ) AS contribution_change_per_user_inr,
    ROUND(
        MAX(night_contribution_per_user) FILTER (WHERE experiment_group = 'free_delivery')
        - MAX(night_contribution_per_user) FILTER (WHERE experiment_group = 'control'),
        2
    ) AS night_contribution_change_per_user_inr
FROM group_metrics;


-- ============================================================
-- 9. EXPERIMENT ASSIGNMENT BALANCE
-- ============================================================

SELECT
    experiment_group,
    COUNT(*) AS assigned_users,
    COUNT(DISTINCT customer_id) AS unique_customers
FROM experiment_users
GROUP BY experiment_group
ORDER BY experiment_group;


-- ============================================================
-- 10. NIGHT STORE COST ASSUMPTION
-- ============================================================

-- Cost-sheet assumption: INR 2,300 per night-enabled store per night.
-- This query shows the number of night-enabled stores represented per city.
-- Multiply each city's store count by 2,300 and the number of operating nights
-- to calculate the allocated fixed night-store cost.
SELECT
    city,
    MAX(night_enabled_stores) AS night_enabled_stores,
    MAX(night_enabled_stores) * 2300 AS fixed_cost_per_night_inr
FROM orders
GROUP BY city
ORDER BY city;
