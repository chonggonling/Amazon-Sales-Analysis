-- =============================================================================
-- 项目：Amazon 电商销售数据分析（Amazon_Sales_Analysis）
-- 文件：analysis.sql —— 项目完整 SQL 源码
-- 环境：MySQL，数据库 first_db，数据表 amazon_sales
--       数据表由 data/Amazon.csv 导入，100,000 行 × 20 个字段
--
-- 使用说明
--   1. 本文件共 7 条查询：4 条分析查询 + 3 条交叉验证查询。
--   2. 语句来自项目原有 analysis.sql，分析逻辑、聚合方式与筛选条件均未改动；
--      本次只做了三件事：补充分节注释、补全语句换行与分号、
--      将 3 条验证查询的表名统一为 first_db.amazon_sales
--      （原文件中这 3 条只写了 amazon_sales，未带库名）。
--   3. 统计口径：全部订单状态的订单金额汇总，Delivered / Shipped / Pending /
--      Returned / Cancelled 五种状态全部计入 SUM(TotalAmount)。
--      该金额不等于实际成交收入、实际回款或企业最终收入。
--   4. 本文件不附执行结果，避免与运行记录混淆。已确认的运行结果见
--      sql/SQL运行结果与验证材料.docx。
--   5. 第 3 条品类查询为 LIMIT 3，但验证材料只记录了前两名（Electronics、
--      Home & Kitchen）的结果，第三名未记录；本文件不推测、不补造第三名数值。
-- =============================================================================


-- -----------------------------------------------------------------------------
-- 1. 整体经营数据：总订单量与总销售额
--    口径：全部订单状态；一条记录对应一笔订单，因此 COUNT(OrderId) 即订单数
-- -----------------------------------------------------------------------------
select count(OrderId) as 总订单量, sum(TotalAmount) as 总销售额
from first_db.amazon_sales;


-- -----------------------------------------------------------------------------
-- 2. 月度销售趋势
--    按订单日期提取年月分组，输出每个月的销售额，用于观察 60 个月的走势
-- -----------------------------------------------------------------------------
select sum(TotalAmount) as 总销售额, date_format(OrderDate, '%Y-%m') as 月份
from first_db.amazon_sales
group by date_format(OrderDate, '%Y-%m')
order by 月份;


-- -----------------------------------------------------------------------------
-- 3. 品类销售额排名（LIMIT 3）
--    注意：验证材料仅记录前两名结果，第三名未记录，不得推测。
--    该结果受“商品—品类映射异常”影响，仅作数据展示，不作为经营结论。
-- -----------------------------------------------------------------------------
select Category as 商品品类, sum(TotalAmount) as 总销售额
from first_db.amazon_sales
group by Category
order by 总销售额 desc
limit 3;


-- -----------------------------------------------------------------------------
-- 4. 城市客单价排名（LIMIT 5）
--    客单价 = SUM(TotalAmount) / COUNT(OrderId)，即报告中的“平均订单金额”
-- -----------------------------------------------------------------------------
select City as 城市, sum(TotalAmount)/count(OrderId) as 客单价
from first_db.amazon_sales
group by City
order by 客单价 desc
limit 5;


-- =============================================================================
-- 交叉验证查询（与 Pandas 结果逐项比对）
-- =============================================================================

-- 5. 总订单量验证
select count(DISTINCT OrderID) AS total_orders
FROM first_db.amazon_sales;


-- 6. 总金额验证
select sum(TotalAmount) AS total_amount
FROM first_db.amazon_sales;


-- 7. 各城市销售额验证
--    输出 20 个城市的销售额，按城市名排序，便于与 Pandas groupby('City') 结果逐行比对
select City, sum(TotalAmount) AS city_sales
FROM first_db.amazon_sales
GROUP BY City
ORDER BY City;
