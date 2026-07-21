show databases;

use retail_analytics;

show tables;

select * from rfm_table;

SELECT COUNT(*)
FROM rfm_table;

-- Customer segments count
SELECT customer_segment,
       COUNT(*) AS Customers
FROM rfm_table
GROUP BY customer_segment;

-- Top Spending customers
SELECT customer_id, monetary
FROM rfm_table
order by monetary desc
limit 10;

-- Highest Frequency customers
SELECT customer_id, frequency
from rfm_table
ORDER BY frequency desc
limit 10;

-- Recently Active customers
SELECT customer_id, recency
from rfm_table
order by recency desc
LIMIT 10;