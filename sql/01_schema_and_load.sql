-- Olist Brazilian E-Commerce (real data). SQLite syntax; portable with minor type changes.
DROP TABLE IF EXISTS customers; DROP TABLE IF EXISTS orders; DROP TABLE IF EXISTS order_items;
DROP TABLE IF EXISTS payments;  DROP TABLE IF EXISTS reviews; DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS sellers;   DROP TABLE IF EXISTS category_translation;
CREATE TABLE customers (customer_id TEXT PRIMARY KEY, customer_unique_id TEXT, customer_zip_code_prefix TEXT, customer_city TEXT, customer_state TEXT);
CREATE TABLE orders (order_id TEXT PRIMARY KEY, customer_id TEXT, order_status TEXT, order_purchase_timestamp TEXT, order_approved_at TEXT,
                     order_delivered_carrier_date TEXT, order_delivered_customer_date TEXT, order_estimated_delivery_date TEXT);
CREATE TABLE order_items (order_id TEXT, order_item_id INT, product_id TEXT, seller_id TEXT, shipping_limit_date TEXT, price REAL, freight_value REAL);
CREATE TABLE payments (order_id TEXT, payment_sequential INT, payment_type TEXT, payment_installments INT, payment_value REAL);
CREATE TABLE reviews (review_id TEXT, order_id TEXT, review_score INT, review_comment_title TEXT, review_comment_message TEXT, review_creation_date TEXT, review_answer_timestamp TEXT);
CREATE TABLE products (product_id TEXT PRIMARY KEY, product_category_name TEXT, product_name_lenght INT, product_description_lenght INT, product_photos_qty INT,
                       product_weight_g REAL, product_length_cm REAL, product_height_cm REAL, product_width_cm REAL);
CREATE TABLE sellers (seller_id TEXT PRIMARY KEY, seller_zip_code_prefix TEXT, seller_city TEXT, seller_state TEXT);
CREATE TABLE category_translation (product_category_name TEXT PRIMARY KEY, product_category_name_english TEXT);
-- Load (sqlite3 CLI): .mode csv  /  .import --skip 1 data/raw/olist_orders_dataset.csv orders  (repeat per table)

-- Indexes (essential for join/aggregation speed on 100K+ rows)
CREATE INDEX ix_items_order ON order_items(order_id); CREATE INDEX ix_items_prod ON order_items(product_id);
CREATE INDEX ix_pay_order ON payments(order_id);      CREATE INDEX ix_rev_order ON reviews(order_id);
CREATE INDEX ix_ord_cust ON orders(customer_id);
