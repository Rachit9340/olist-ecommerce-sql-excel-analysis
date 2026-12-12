import sqlite3,pandas as pd,os
if os.path.exists('olist.db'): os.remove('olist.db')
con=sqlite3.connect('olist.db'); con.executescript(open('sql/01_schema_and_load.sql').read())
m={'customers':'olist_customers_dataset','orders':'olist_orders_dataset','order_items':'olist_order_items_dataset','payments':'olist_order_payments_dataset',
'reviews':'olist_order_reviews_dataset','products':'olist_products_dataset','sellers':'olist_sellers_dataset','category_translation':'product_category_name_translation'}
for t,f in m.items():
    pd.read_csv(f'data/raw/{f}.csv',dtype=str).to_sql(t,con,if_exists='append',index=False)
for t,cols in {'order_items':['order_item_id','price','freight_value'],'payments':['payment_sequential','payment_installments','payment_value'],'reviews':['review_score']}.items():
    for c in cols: con.execute(f'UPDATE {t} SET {c}=CAST({c} AS REAL) WHERE {c} IS NOT NULL')
con.execute("UPDATE products SET product_category_name=NULL WHERE product_category_name=''")
con.executescript('''CREATE INDEX ix_items_order ON order_items(order_id); CREATE INDEX ix_items_prod ON order_items(product_id);
CREATE INDEX ix_pay_order ON payments(order_id); CREATE INDEX ix_rev_order ON reviews(order_id); CREATE INDEX ix_ord_cust ON orders(customer_id);''')
con.commit(); print('loaded')
