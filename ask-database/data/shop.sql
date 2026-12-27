-- Shop database for the workshop (SQLite). Run: uv run python scripts/init_db.py

DROP TABLE IF EXISTS order_items; DROP TABLE IF EXISTS orders; DROP TABLE IF EXISTS products; DROP TABLE IF EXISTS customers;

CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT NOT NULL, city TEXT, joined_at DATE);
CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT NOT NULL, category TEXT, price REAL NOT NULL, description TEXT);
CREATE TABLE orders (id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id),
    status TEXT NOT NULL CHECK (status IN ('pending','shipped','delivered','cancelled','returned')),
    total REAL NOT NULL, created_at TIMESTAMP NOT NULL, expected_date DATE);
CREATE TABLE order_items (order_id INTEGER NOT NULL REFERENCES orders(id), product_id INTEGER NOT NULL REFERENCES products(id),
    quantity INTEGER NOT NULL, unit_price REAL NOT NULL, PRIMARY KEY (order_id, product_id));

INSERT INTO customers VALUES (1, 'Mona Hassan', 'Cairo', '2023-02-11');
INSERT INTO customers VALUES (2, 'Omar Khaled', 'Alexandria', '2023-05-03');
INSERT INTO customers VALUES (3, 'Sara Ali', 'Giza', '2023-07-19');
INSERT INTO customers VALUES (4, 'Youssef Adel', 'Mansoura', '2023-09-01');
INSERT INTO customers VALUES (5, 'Nour Ibrahim', 'Tanta', '2024-01-14');
INSERT INTO customers VALUES (6, 'Hana Mostafa', 'Cairo', '2024-03-08');
INSERT INTO customers VALUES (7, 'Karim Said', 'Aswan', '2024-04-22');
INSERT INTO customers VALUES (8, 'Laila Fathy', 'Alexandria', '2024-06-30');
INSERT INTO customers VALUES (9, 'Tarek Nabil', 'Cairo', '2024-09-12');
INSERT INTO customers VALUES (10, 'Dina Samir', 'Giza', '2025-01-05');

INSERT INTO products VALUES (1, 'Office Backpack Pro', 'Bags', 1250.0, 'Water resistant office backpack with a padded laptop compartment that fits laptops up to 16 inches. Comfortable straps and a hidden anti theft pocket.');
INSERT INTO products VALUES (2, 'Slim Laptop Sleeve 15', 'Bags', 420.0, 'Soft neoprene sleeve that protects a 15 inch laptop from scratches and small bumps. Fits inside any bag.');
INSERT INTO products VALUES (3, 'Leather Handbag Classic', 'Bags', 1890.0, 'Genuine leather handbag with two compartments and a zip pocket. Designed for daily fashion use, not for laptops.');
INSERT INTO products VALUES (4, 'UltraBook 14', 'Laptops', 31500.0, 'Light 14 inch laptop with 16 GB memory and a 512 GB SSD. Battery lasts about 12 hours.');
INSERT INTO products VALUES (5, 'Gaming Laptop X17', 'Laptops', 58900.0, '17 inch gaming laptop with a dedicated graphics card and a fast 144 Hz screen.');
INSERT INTO products VALUES (6, 'Wireless Mouse M2', 'Accessories', 320.0, 'Quiet wireless mouse with a rechargeable battery and a comfortable shape for long work days.');
INSERT INTO products VALUES (7, 'Mechanical Keyboard K8', 'Accessories', 1450.0, 'Compact mechanical keyboard with tactile switches and a USB C cable.');
INSERT INTO products VALUES (8, 'USB C Hub 7 in 1', 'Accessories', 780.0, 'Adds HDMI, three USB ports, an SD card reader and a charging port to a thin laptop.');
INSERT INTO products VALUES (9, 'Laptop Stand Aluminium', 'Accessories', 540.0, 'Foldable aluminium stand that lifts the laptop screen to eye level and improves airflow.');
INSERT INTO products VALUES (10, '27 inch 4K Monitor', 'Monitors', 12400.0, '27 inch 4K monitor with accurate colours and a height adjustable stand.');
INSERT INTO products VALUES (11, '24 inch Full HD Monitor', 'Monitors', 5200.0, 'Simple 24 inch monitor for office work with a thin frame and HDMI input.');
INSERT INTO products VALUES (12, 'Noise Cancelling Headphones', 'Audio', 4300.0, 'Over ear wireless headphones with active noise cancelling and 30 hours of battery.');
INSERT INTO products VALUES (13, 'Bluetooth Speaker Mini', 'Audio', 890.0, 'Small waterproof speaker with clear sound, good for travel.');
INSERT INTO products VALUES (14, 'Webcam HD 1080p', 'Accessories', 960.0, 'Full HD webcam with a built in microphone for video meetings.');
INSERT INTO products VALUES (15, 'Phone Case Shockproof', 'Accessories', 150.0, 'Shockproof silicone case that protects the phone when it is dropped.');
INSERT INTO products VALUES (16, 'Portable SSD 1TB', 'Accessories', 3100.0, 'Fast pocket size external drive with 1 TB storage and a USB C connection.');

INSERT INTO orders VALUES (5520, 6, 'delivered', 890.0, '2026-11-30 10:44:00', '2026-12-03');
INSERT INTO orders VALUES (5521, 2, 'delivered', 1110.0, '2026-10-24 10:36:00', '2026-10-30');
INSERT INTO orders VALUES (5522, 2, 'delivered', 960.0, '2026-10-16 10:17:00', '2026-10-23');
INSERT INTO orders VALUES (5523, 4, 'shipped', 13390.0, '2026-11-10 10:45:00', '2026-11-13');
INSERT INTO orders VALUES (5524, 3, 'shipped', 59980.0, '2026-10-19 10:53:00', '2026-10-26');
INSERT INTO orders VALUES (5525, 3, 'pending', 2190.0, '2026-10-07 10:53:00', '2026-10-13');
INSERT INTO orders VALUES (5526, 9, 'cancelled', 25100.0, '2026-10-28 10:25:00', '2026-11-02');
INSERT INTO orders VALUES (5527, 3, 'returned', 3780.0, '2026-11-14 10:41:00', '2026-11-21');
INSERT INTO orders VALUES (5528, 6, 'delivered', 15500.0, '2026-11-16 10:36:00', '2026-11-23');
INSERT INTO orders VALUES (5529, 3, 'shipped', 118100.0, '2026-11-18 10:52:00', '2026-11-21');
INSERT INTO orders VALUES (5530, 2, 'delivered', 19640.0, '2026-11-18 10:15:00', '2026-11-21');
INSERT INTO orders VALUES (5531, 5, 'shipped', 14880.0, '2026-10-31 10:52:00', '2026-11-06');
INSERT INTO orders VALUES (5532, 6, 'delivered', 8080.0, '2026-10-02 10:23:00', '2026-10-05');
INSERT INTO orders VALUES (5533, 5, 'shipped', 3160.0, '2026-10-09 10:35:00', '2026-10-15');
INSERT INTO orders VALUES (5534, 9, 'shipped', 1920.0, '2026-10-18 10:32:00', '2026-10-24');
INSERT INTO orders VALUES (5535, 7, 'pending', 1890.0, '2026-10-15 10:24:00', '2026-10-19');
INSERT INTO orders VALUES (5536, 4, 'cancelled', 59540.0, '2026-10-01 10:36:00', '2026-10-05');
INSERT INTO orders VALUES (5537, 9, 'returned', 17580.0, '2026-10-24 10:35:00', '2026-10-30');
INSERT INTO orders VALUES (5538, 7, 'delivered', 2140.0, '2026-10-07 10:38:00', '2026-10-11');
INSERT INTO orders VALUES (5539, 3, 'shipped', 3520.0, '2026-10-08 10:16:00', '2026-10-15');

INSERT INTO order_items VALUES (5520, 13, 1, 890.0);
INSERT INTO order_items VALUES (5521, 2, 1, 420.0);
INSERT INTO order_items VALUES (5521, 15, 1, 150.0);
INSERT INTO order_items VALUES (5521, 9, 1, 540.0);
INSERT INTO order_items VALUES (5522, 14, 1, 960.0);
INSERT INTO order_items VALUES (5523, 2, 2, 420.0);
INSERT INTO order_items VALUES (5523, 10, 1, 12400.0);
INSERT INTO order_items VALUES (5523, 15, 1, 150.0);
INSERT INTO order_items VALUES (5524, 5, 1, 58900.0);
INSERT INTO order_items VALUES (5524, 9, 2, 540.0);
INSERT INTO order_items VALUES (5525, 7, 1, 1450.0);
INSERT INTO order_items VALUES (5525, 6, 1, 320.0);
INSERT INTO order_items VALUES (5525, 2, 1, 420.0);
INSERT INTO order_items VALUES (5526, 15, 2, 150.0);
INSERT INTO order_items VALUES (5526, 10, 2, 12400.0);
INSERT INTO order_items VALUES (5527, 3, 2, 1890.0);
INSERT INTO order_items VALUES (5528, 10, 1, 12400.0);
INSERT INTO order_items VALUES (5528, 16, 1, 3100.0);
INSERT INTO order_items VALUES (5529, 5, 2, 58900.0);
INSERT INTO order_items VALUES (5529, 15, 2, 150.0);
INSERT INTO order_items VALUES (5530, 11, 2, 5200.0);
INSERT INTO order_items VALUES (5530, 6, 2, 320.0);
INSERT INTO order_items VALUES (5530, 12, 2, 4300.0);
INSERT INTO order_items VALUES (5531, 3, 2, 1890.0);
INSERT INTO order_items VALUES (5531, 1, 2, 1250.0);
INSERT INTO order_items VALUES (5531, 12, 2, 4300.0);
INSERT INTO order_items VALUES (5532, 12, 1, 4300.0);
INSERT INTO order_items VALUES (5532, 3, 2, 1890.0);
INSERT INTO order_items VALUES (5533, 8, 2, 780.0);
INSERT INTO order_items VALUES (5533, 7, 1, 1450.0);
INSERT INTO order_items VALUES (5533, 15, 1, 150.0);
INSERT INTO order_items VALUES (5534, 14, 2, 960.0);
INSERT INTO order_items VALUES (5535, 3, 1, 1890.0);
INSERT INTO order_items VALUES (5536, 6, 2, 320.0);
INSERT INTO order_items VALUES (5536, 5, 1, 58900.0);
INSERT INTO order_items VALUES (5537, 11, 1, 5200.0);
INSERT INTO order_items VALUES (5537, 3, 2, 1890.0);
INSERT INTO order_items VALUES (5537, 12, 2, 4300.0);
INSERT INTO order_items VALUES (5538, 13, 1, 890.0);
INSERT INTO order_items VALUES (5538, 1, 1, 1250.0);
INSERT INTO order_items VALUES (5539, 2, 1, 420.0);
INSERT INTO order_items VALUES (5539, 16, 1, 3100.0);
