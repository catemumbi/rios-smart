-- ---------------------------
-- RIOSmart Database Setup
-- ---------------------------

-- Table: products
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name TEXT NOT NULL,
    category TEXT,
    unit_price NUMERIC(10,2),
    reorder_level INT
);

-- Table: inventory
CREATE TABLE IF NOT EXISTS inventory (
    id SERIAL PRIMARY KEY,
    product_id INT REFERENCES products(id) ON DELETE CASCADE,
    stock_quantity INT NOT NULL DEFAULT 0,
    expiry_date DATE NOT NULL,
    date_added DATE DEFAULT CURRENT_DATE
);

-- Table: market_prices
CREATE TABLE IF NOT EXISTS market_prices (
    id SERIAL PRIMARY KEY,
    product_id INT REFERENCES products(id) ON DELETE CASCADE,
    market_price NUMERIC(10,2) NOT NULL,
    date_recorded DATE DEFAULT CURRENT_DATE
);

-- Table: sales
CREATE TABLE IF NOT EXISTS sales (
    id SERIAL PRIMARY KEY,
    product_id INT REFERENCES products(id) ON DELETE CASCADE,
    quantity_sold INT NOT NULL,
    sale_date DATE DEFAULT CURRENT_DATE
);