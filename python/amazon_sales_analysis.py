# -*- coding: utf-8 -*-
"""
amazon_sales_analysis.py
Amazon 电商销售数据分析 —— Pandas 分析代码（整理修正版）

基础版本：项目原有脚本 python/amazon_analysis.py
原始对照：amazon_sales_analysis_original.py（代码正文逐行保留，未改动）
统计口径：全部订单状态（Delivered / Shipped / Pending / Returned / Cancelled）的
          TotalAmount 汇总；该金额不等于实际收入或实际回款。

一、修订清单（逐条对应原脚本，均未改变分析口径）
  1.【可移植性】数据路径由绝对路径 D:\\frj\\pandas_study\\Amazon.csv 改为项目相对路径
     data/Amazon.csv（以脚本所在目录为基准），换机器可直接运行。
  2.【可运行性】修正 Discount_right 列名错误：join 后折扣列实际名为 Discount（左表没有
     同名列，lsuffix/rsuffix 不生效）。原代码按 Discount_right 排序会抛 KeyError，
     现按实际列名 Discount 排序。
  3.【可运行性】原代码 drop(columns=['Discount_left', 'Discount']) 会删掉唯一的折扣列，
     属于列名错误带来的连带问题；现取消该删除操作，直接把 Discount 重命名为“平均折扣”。
  4.【口径标注】相关系数按原脚本口径计算，但明确标注其样本为“平均折扣最高的 10 个商品”，
     并在打印信息中写清范围，避免被误读为全样本结果；全样本与记录级系数见第 11 节。
  5.【清理】删除重复的月度汇总计算（原脚本第 138—153 行把 groupby 做了两遍），改为计算一次后复用。
  6.【清理】删除 print(df)（会输出全部 100,000 行）等调试输出，保留有分析意义的打印。
  7.【健壮性】散点图调用补上 matplotlib 导入与异常保护：未安装 matplotlib 时跳过绘图，
     不影响分析结果；项目最终 8 张图表由 charts 目录提供，脚本不重绘。
  8.【新增】第 11 节“补充校验”：全样本 / 记录级相关系数、月度相关系数、品类映射、
     城市—国家对应、金额公式一致性，供报告核对使用（新增内容，不影响前面的原逻辑）。

二、运行方式
  python amazon_sales_analysis.py
  依赖：pandas（本版本在 pandas 3.0.1 / Python 3.12 下运行通过）

三、输出
  控制台输出各维度统计结果；脚本末尾自检关键数值是否与报告一致。
"""
import os

import pandas as pd

# 【修订 1】绝对路径改为项目相对路径，保证可移植
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "Amazon.csv")

print("=" * 70)
print("Amazon 电商销售数据分析 —— Pandas 分析（整理修正版）")
print("=" * 70)

# ---------------------------------------------------------------- 读取数据
df = pd.read_csv(DATA_PATH)
print("\n数据文件：", DATA_PATH)

# 查看前5行
print(df.head())

# 查看数据行数和列数
print(df.shape)

# 查看所有字段名称
print(df.columns)

# 查看数据类型和非空数量
print(df.info())

# ---------------------------------------------------------------- 订单状态
print("\n" + "=" * 70)
print("一、订单状态分析（全部状态口径）")
print("=" * 70)

status_count = df["OrderStatus"].value_counts()
print(status_count)

status_amount = df.groupby("OrderStatus").agg(
    订单数量=("OrderID", "count"),
    订单金额=("TotalAmount", "sum"),
)
print(status_amount)

status_amount["金额占比"] = status_amount["订单金额"] / df["TotalAmount"].sum()
print(status_amount)

df["OrderID"].nunique()

status_amount["数量占比"] = status_amount["订单数量"] / df["OrderID"].count()
print(status_amount)

delivered_df = df[df["OrderStatus"] == "Delivered"]
total_quantity = delivered_df["Quantity"].sum()
print(total_quantity)

average_quantity = total_quantity / delivered_df["OrderID"].count()
print(average_quantity)

status_amount["平均订单金额"] = status_amount["订单金额"] / status_amount["订单数量"]
print(status_amount)

status_quantity = df.groupby("OrderStatus").agg(
    订单数量=("OrderID", "count"),
    商品总销量=("Quantity", "sum"),
    平均商品件数=("Quantity", "mean"),
)
print(status_quantity)

# ---------------------------------------------------------------- 商品
print("\n" + "=" * 70)
print("二、商品销量与销售额")
print("=" * 70)

product_sales = df.groupby("ProductName")["Quantity"].sum()
print(product_sales)

product_sales = product_sales.sort_values(ascending=False)
print(product_sales.head(10))

product_analysis = df.groupby("ProductName").agg(
    商品销量=("Quantity", "sum"),
    销售额=("TotalAmount", "sum"),
)
print(product_analysis.sort_values(by="销售额", ascending=False).head(10))

product_analysis["平均每件商品金额"] = product_analysis["销售额"] / product_analysis["商品销量"]
print(product_analysis["平均每件商品金额"])

print(product_analysis.sort_values(by="平均每件商品金额", ascending=False).head(10))

product_analysis["销售额占比"] = product_analysis["销售额"] / product_analysis["销售额"].sum()
print(product_analysis)

print(product_analysis.sort_values(by="销售额占比", ascending=False).head(10))

# ---------------------------------------------------------------- 折扣与销量
print("\n" + "=" * 70)
print("三、折扣与销量的关系")
print("=" * 70)

product_discount = df.groupby("ProductName")["Discount"].mean()
print(product_discount)

product_analysis = product_analysis.join(product_discount, lsuffix="_left", rsuffix="_right")
print(product_analysis.head())

# 【修订 2】join 后列名实际为 Discount（左表无同名列，后缀不生效）；
# 原脚本按 Discount_right 排序会抛 KeyError，这里按实际列名排序。
product_analysis = product_analysis.sort_values(by="Discount", ascending=False).head(10)
print(product_analysis)

# 【修订 3】原脚本 drop(['Discount_left', 'Discount']) 会删掉唯一的折扣列，
# 取消删除，直接把 Discount 重命名为“平均折扣”。
product_analysis = product_analysis.rename(columns={"Discount": "平均折扣"})
product_analysis = product_analysis.sort_values(by="平均折扣", ascending=False)
print(product_analysis.head(10))

# 【修订 4】明确标注：此处为“平均折扣最高的 10 个商品”子样本的相关系数，
# 不是全部 50 个商品，也不是订单记录级结果（后两者见第 11 节）。
correlation = product_analysis["平均折扣"].corr(product_analysis["商品销量"])
print("\n[子样本] 平均折扣最高的 10 个商品内，平均折扣与商品销量的相关系数：")
print(correlation)

# 重新按全部商品构建商品分析表，用于后面的高/低折扣分组比较
product_analysis = df.groupby("ProductName").agg(
    商品销量=("Quantity", "sum"),
    销售额=("TotalAmount", "sum"),
)

product_discount = df.groupby("ProductName")["Discount"].mean()
product_analysis["平均折扣"] = product_discount

print(product_analysis.shape)

# 【修订 7】散点图：原脚本调用前未导入 matplotlib，这里加异常保护；
# 未安装 matplotlib 时跳过，不影响任何统计结果。
try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun"]
    plt.rcParams["axes.unicode_minus"] = False
    ax = product_analysis.plot(
        kind="scatter",
        x="平均折扣",
        y="商品销量",
        title="平均折扣与商品销量关系",
    )
    fig = ax.get_figure()
    out_dir = os.path.join(BASE_DIR, "output")
    os.makedirs(out_dir, exist_ok=True)
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "scatter_discount_quantity.png"), dpi=150)
    plt.close(fig)
    print("\n散点图已保存：output/scatter_discount_quantity.png")
except Exception as exc:
    print("\n[提示] 跳过散点图绘制（未安装 matplotlib 或不支持中文字体）：%s" % exc)

high_discount = product_analysis.sort_values(by="平均折扣", ascending=False).head(10)
print(high_discount[["平均折扣", "商品销量"]])

low_discount = product_analysis.sort_values(by="平均折扣", ascending=True).head(10)
print(low_discount[["平均折扣", "商品销量"]])

print("\n高折扣组（平均折扣最高 10 个商品）平均销量：", high_discount["商品销量"].mean())
print("低折扣组（平均折扣最低 10 个商品）平均销量：", low_discount["商品销量"].mean())

# ---------------------------------------------------------------- 品类
print("\n" + "=" * 70)
print("四、品类分析（结果受商品—品类映射异常影响，仅作数据展示）")
print("=" * 70)

category_analysis = df.groupby("Category").agg(
    商品销量=("Quantity", "sum"),
    销售额=("TotalAmount", "sum"),
    订单数量=("OrderID", "count"),
)
print(category_analysis)

category_analysis["销售额占比"] = category_analysis["销售额"] / category_analysis["销售额"].sum()
print(category_analysis)

category_analysis["平均订单金额"] = category_analysis["销售额"] / category_analysis["订单数量"]
print(category_analysis)

category_analysis["平均每单商品件数"] = category_analysis["商品销量"] / category_analysis["订单数量"]
print(category_analysis)

category_discount = df.groupby("Category")["Discount"].mean()
category_analysis = category_analysis.join(category_discount.rename("平均折扣"))
print(category_analysis)

category_status = df.groupby(["Category", "OrderStatus"]).agg(
    订单数量=("OrderID", "count"),
)
print(category_status)

category_status_table = category_status.unstack()

print(category_status_table)
print(category_status_table.columns)

category_status_table["退货率"] = (
    category_status_table[("订单数量", "Returned")] / category_analysis["订单数量"]
)
category_status_table["取消率"] = (
    category_status_table[("订单数量", "Cancelled")] / category_analysis["订单数量"]
)
print(category_status_table)

# ---------------------------------------------------------------- 映射异常
print("\n" + "=" * 70)
print("五、商品与品类映射异常检查")
print("=" * 70)

product_category = df.groupby("ProductName")["Category"].nunique()
print(product_category)

product_id_category = df.groupby("ProductID")["Category"].nunique()
print(product_id_category.value_counts())

product_category_mapping = df[["ProductID", "Category"]].drop_duplicates()
print(product_category_mapping)

category_product_count = df.groupby("Category").agg(商品数量=("ProductID", "nunique"))
print(category_product_count)

# ---------------------------------------------------------------- 月度
print("\n" + "=" * 70)
print("六、月度趋势分析")
print("=" * 70)

df["OrderDate"] = pd.to_datetime(df["OrderDate"])
print(df["OrderDate"].dtype)

df["OrderYear"] = df["OrderDate"].dt.year
df["OrderMonth"] = df["OrderDate"].dt.month
print(df[["OrderDate", "OrderYear", "OrderMonth"]].head())

df["YearMonth"] = df["OrderDate"].dt.strftime("%Y-%m")
print(df[["OrderDate", "YearMonth"]].head())

# 【修订 5】月度汇总只计算一次（原脚本重复计算了两遍），后续复用
monthly_analysis = df.groupby("YearMonth").agg(
    销售额=("TotalAmount", "sum"),
    订单数量=("OrderID", "count"),
)
print("\n销售额最高的月份：")
print(monthly_analysis.sort_values(by="销售额", ascending=False).head(1))

monthly_analysis["平均订单金额"] = monthly_analysis["销售额"] / monthly_analysis["订单数量"]
print(monthly_analysis)

print("\n平均订单金额最高的 3 个月：")
print(monthly_analysis.sort_values(by="平均订单金额", ascending=False).head(3))

# ---------------------------------------------------------------- 月度对比
print("\n" + "=" * 70)
print("七、月度对比：2021-06 与 2024-05")
print("=" * 70)

june_2021_data = df[df["YearMonth"] == "2021-06"]
june_2021_analysis = june_2021_data.agg({"Quantity": "sum", "OrderID": "count"})
june_2021_analysis["平均每单商品件数"] = june_2021_analysis["Quantity"] / june_2021_analysis["OrderID"]
print(june_2021_analysis)

may_2024_data = df[df["YearMonth"] == "2024-05"]
may_2024_analysis = may_2024_data.agg({"Quantity": "sum", "OrderID": "count"})
may_2024_analysis["平均每单商品件数"] = may_2024_analysis["Quantity"] / may_2024_analysis["OrderID"]
print(may_2024_analysis)

average_price_june = june_2021_data["UnitPrice"].mean()
print(average_price_june)

average_price_may = may_2024_data["UnitPrice"].mean()
print(average_price_may)

june_tax = june_2021_data["Tax"].mean()
june_shipping = june_2021_data["ShippingCost"].mean()

may_tax = may_2024_data["Tax"].mean()
may_shipping = may_2024_data["ShippingCost"].mean()

print("2021年6月平均税费:", june_tax)
print("2021年6月平均运费:", june_shipping)
print("2024年5月平均税费:", may_tax)
print("2024年5月平均运费:", may_shipping)

june_discount = june_2021_data["Discount"].mean()
may_discount = may_2024_data["Discount"].mean()
print("2021年6月平均折扣:", june_discount)
print("2024年5月平均折扣:", may_discount)

df["ProductAmount"] = df["Quantity"] * df["UnitPrice"] * (1 - df["Discount"])
print(df[["Quantity", "UnitPrice", "Discount", "ProductAmount"]].head())

# 新增 ProductAmount 后重新筛选，确保取到带该字段的数据
june_2021_data = df[df["YearMonth"] == "2021-06"]
may_2024_data = df[df["YearMonth"] == "2024-05"]

june_product_amount = june_2021_data["ProductAmount"].mean()
may_product_amount = may_2024_data["ProductAmount"].mean()
print("2021年6月平均商品折后金额:", june_product_amount)
print("2024年5月平均商品折后金额:", may_product_amount)

june_total_product_amount = june_2021_data["ProductAmount"].sum()
may_total_product_amount = may_2024_data["ProductAmount"].sum()
print("2021年6月平均商品折后金额总和", june_total_product_amount)
print("2024年5月平均金额折后金额总和", may_total_product_amount)

june_avg_product_price = june_total_product_amount / june_2021_data["Quantity"].sum()
may_avg_product_price = may_total_product_amount / may_2024_data["Quantity"].sum()
print("2021年6月平均每件商品折后金额", june_avg_product_price)
print("2024年5月平均每件商品折后金额", may_avg_product_price)

product_amount_diff = june_product_amount - may_product_amount
tax_diff = june_2021_data["Tax"].mean() - may_2024_data["Tax"].mean()
shipping_diff = june_2021_data["ShippingCost"].mean() - may_2024_data["ShippingCost"].mean()
print(product_amount_diff)
print(tax_diff)
print(shipping_diff)

# ---------------------------------------------------------------- 城市
print("\n" + "=" * 70)
print("八、城市分析")
print("=" * 70)

city_sales = df.groupby("City").agg(城市销售额=("TotalAmount", "sum"))
print(city_sales)

city_sales = city_sales.sort_values(by="城市销售额", ascending=False)
print(city_sales)

city_order_count = df.groupby("City").agg(每个城市订单数量=("OrderID", "count"))
print(city_order_count)

city_analysis = city_order_count.join(city_sales)
city_analysis["平均订单金额"] = city_analysis["城市销售额"] / city_analysis["每个城市订单数量"]
print(city_analysis)

city_avg_top5 = city_analysis.sort_values(by="平均订单金额", ascending=False).head(5)
print(city_avg_top5)

# ---------------------------------------------------------------- 总量核对
print("\n" + "=" * 70)
print("九、总量核对（对应 SQL 交叉验证的三项指标）")
print("=" * 70)

total_orders = df["OrderID"].nunique()
print(total_orders)

total_amount = df["TotalAmount"].sum()
print(total_amount)

city_sales_check = df.groupby("City")["TotalAmount"].sum()
print(city_sales_check.sort_index())

# ---------------------------------------------------------------- 补充校验
print("\n" + "=" * 70)
print("十、补充校验（新增，不影响前面的原逻辑）")
print("=" * 70)

# 【新增】全样本（50 个商品）相关系数，用于与子样本结果对照
corr_all_products = product_analysis["平均折扣"].corr(product_analysis["商品销量"])
print("[全样本] 50 个商品内，平均折扣与商品销量的相关系数：")
print(corr_all_products)

# 【新增】记录级相关系数（100,000 条订单）
corr_record_level = df["Discount"].corr(df["Quantity"])
print("[记录级] 100,000 条订单的 Discount 与 Quantity 相关系数：")
print(corr_record_level)

# 【新增】月度销售额与订单数量的相关系数
corr_monthly = monthly_analysis["销售额"].corr(monthly_analysis["订单数量"])
print("[月度] 销售额与订单数量的相关系数：")
print(corr_monthly)

# 【新增】品类映射关系检查
print("\n品类数：", df["Category"].nunique(),
      "商品名数：", df["ProductName"].nunique(),
      "ProductID 数：", df["ProductID"].nunique())
print("每商品对应品类数（唯一值）：", sorted(df.groupby("ProductName")["Category"].nunique().unique()))
print("每 ProductID 对应品类数（唯一值）：", sorted(df.groupby("ProductID")["Category"].nunique().unique()))
print("每品类包含 ProductID 数（唯一值）：", sorted(df.groupby("Category")["ProductID"].nunique().unique()))
print("ProductID–Category 唯一组合数：", len(df[["ProductID", "Category"]].drop_duplicates()),
      "；商品数 × 品类数 =", df["ProductID"].nunique() * df["Category"].nunique())

# 【新增】城市—国家对应检查
print("\n每城市对应国家数（唯一值）：", sorted(df.groupby("City")["Country"].nunique().unique()))
print("客户数（CustomerID）：", df["CustomerID"].nunique(),
      "；客户名数（CustomerName）：", df["CustomerName"].nunique())

# 【新增】金额公式一致性
calc = df["Quantity"] * df["UnitPrice"] * (1 - df["Discount"]) + df["Tax"] + df["ShippingCost"]
formula_diff = (calc - df["TotalAmount"]).abs()
print("金额公式最大绝对偏差：", formula_diff.max(),
      "；平均绝对偏差：", formula_diff.mean(),
      "；超过 0.005 元的记录数：", int((formula_diff > 0.005 + 1e-9).sum()))

# ---------------------------------------------------------------- 结果自检
print("\n" + "=" * 70)
print("十一、结果自检（与报告数值核对）")
print("=" * 70)

assert total_orders == 100000, total_orders
assert round(total_amount, 2) == 91825647.92, total_amount
assert round(delivered_df["TotalAmount"].sum(), 2) == 68372677.10
assert len(df) == 100000
assert df["City"].nunique() == 20
assert round(float(city_sales_check["Charlotte"]), 2) == 4747701.73
assert round(float(city_sales["城市销售额"].max()), 2) == 4747701.73
assert abs(correlation - (-0.4642383070272265)) < 1e-9
assert round(float(corr_all_products), 4) == 0.0072
assert abs(float(corr_record_level)) < 0.001
assert abs(float(corr_monthly) - 0.9111284610930824) < 1e-9
assert round(product_amount_diff, 2) == 16.77
assert round(tax_diff, 2) == 1.27
assert round(shipping_diff, 2) == 0.21

print("全部自检通过：")
print(f"  总订单数 {total_orders:,}；全部状态订单金额 {total_amount:,.2f} 元；"
      f"已送达 {delivered_df['TotalAmount'].sum():,.2f} 元")
print(f"  子样本相关系数 {correlation:.16f}；全样本 {corr_all_products:+.4f}；"
      f"记录级 {corr_record_level:.4f}")
print(f"  城市数 {df['City'].nunique()}；Charlotte 销售额 {city_sales_check['Charlotte']:,.2f} 元")
print("\n提示：全部状态订单金额不等于实际成交收入或实际回款，报告口径见第二章 2.6 节。")
