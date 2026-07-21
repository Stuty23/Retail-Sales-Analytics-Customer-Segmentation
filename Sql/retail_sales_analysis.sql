show databases;

use retail_analytics;

show tables;

select * from sales_data limit 10;

-- 1. Total Sales
SELECT Round(sum(sales),2) as total_sales from sales_data;

-- 2. Total profit
SELECT ROUND(sum(profit),2) as Total_profit from sales_data;

-- 3. Average Sales
SELECT ROUND(avg(sales),2) as Average_sales from sales_data;

-- 4. Top 10 Customers
SELECT customer_name, sales from sales_data 
order by sales desc
limit 10;          -- What are the biggest individual purchases?

select * from sales_data;

SELECT customer_name,
       ROUND(SUM(sales),2) AS total_sales
FROM sales_data
GROUP BY customer_name
ORDER BY total_sales DESC
LIMIT 10;            -- How much did this customer spend in total?

-- 5. Top Selling Cateogories
select category, round(sum(sales),2) as total_sales
from sales_data
group by category
order by total_sales desc;

-- 6. Most Profitable sub-categories
select sub_category, round(sum(profit),2) as total_profits
from sales_data
group by sub_category
order by total_profits desc;

-- 7. Loss-Making Products
SELECT product_name,
       ROUND(SUM(profit),2) AS total_profit
FROM sales_data
GROUP BY product_name
HAVING total_profit < 0
ORDER BY total_profit;

-- 8. Region-wise Sales & Profit
SELECT region,
       ROUND(SUM(sales),2) AS total_sales,
       ROUND(SUM(profit),2) AS total_profit
FROM sales_data
GROUP BY region;

-- 9. Segment Analysis
SELECT segment,
       ROUND(SUM(sales),2) AS total_sales,
       ROUND(SUM(profit),2) AS total_profit
FROM sales_data
GROUP BY segment;

-- 10. Average Delivery Time
SELECT ship_mode,
       ROUND(AVG(delivery_days),2) AS avg_delivery_days
FROM sales_data
GROUP BY ship_mode;

-- 11. 