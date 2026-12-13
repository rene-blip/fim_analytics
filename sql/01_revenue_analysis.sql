
/*
Flowers In Mind — Revenue & Profitability Pipeline

Purpose:
- Combine handwritten sales with Shopify revenue.
- Include Shopify years available in manual sales.
- Classify Shopify as Retail & Gifts.
- Calculate estimated profit using owner assumptions.
- Update analytical results when source tables change.

Note:
Revenue and profit figures are provisional.
*/

CREATE OR REPLACE VIEW analytics.revenue_analysis AS

WITH combined_sales AS (

    -- 1. Handwritten sales
    SELECT
        year,
        segment_provisional AS segment,
        recorded_amount_sgd AS revenue_sgd
    FROM raw.manual_sales

    UNION ALL

    -- 2. Shopify sales
    SELECT
        EXTRACT(
            YEAR FROM created_at::timestamptz
            AT TIME ZONE 'Asia/Singapore'
        )::int AS year,

        'Retail & Gifts'::text AS segment,

        GREATEST(
            order_total_sgd - COALESCE(refunded_sgd, 0),
            0
        ) AS revenue_sgd

    FROM raw.shopify_orders

    WHERE LOWER(TRIM(financial_status)) = 'paid'
      AND order_total_sgd IS NOT NULL

      -- Automatically match available manual-sales years
      AND EXTRACT(
          YEAR FROM created_at::timestamptz
          AT TIME ZONE 'Asia/Singapore'
      )::int IN (
          SELECT DISTINCT year
          FROM raw.manual_sales
      )
),

revenue_by_segment AS (
    SELECT
        year,
        segment,
        SUM(revenue_sgd) AS revenue_sgd
    FROM combined_sales
    GROUP BY year, segment
)

SELECT
    year,
    segment,
    ROUND(revenue_sgd, 2) AS revenue_sgd,

    -- Owner-estimated cost assumptions
    CASE
        WHEN segment IN ('Retail & Gifts', 'Corporate')
            THEN ROUND(revenue_sgd * 0.30, 2)
        WHEN segment IN ('Events & Installations', 'Landscaping')
            THEN ROUND(revenue_sgd * 0.20, 2)
    END AS estimated_cost_sgd,

    CASE
        WHEN segment IN ('Retail & Gifts', 'Corporate')
            THEN ROUND(revenue_sgd * 0.70, 2)
        WHEN segment IN ('Events & Installations', 'Landscaping')
            THEN ROUND(revenue_sgd * 0.80, 2)
    END AS estimated_profit_sgd

FROM revenue_by_segment;
