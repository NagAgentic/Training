CREATE DATABASE IF NOT EXISTS reliance_digital
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;

USE reliance_digital;

CREATE TABLE IF NOT EXISTS products (
    id INT PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    category VARCHAR(100) NOT NULL,
    price DECIMAL(10, 2) NOT NULL,
    stock_quantity INT NOT NULL,
    active BOOLEAN NOT NULL DEFAULT TRUE,
    CONSTRAINT chk_products_price_positive CHECK (price > 0),
    CONSTRAINT chk_products_stock_nonnegative CHECK (stock_quantity >= 0)
);

INSERT IGNORE INTO products (id, name, category, price, stock_quantity, active)
VALUES
    (101, '4K Smart Television', 'Televisions', 42999.00, 12, TRUE),
    (102, 'Wireless Headphones', 'Audio', 2499.00, 4, TRUE),
    (103, 'Front Load Washing Machine', 'Appliances', 31990.00, 0, TRUE),
    (104, 'Android Smartphone', 'Mobiles', 18999.00, 25, TRUE);
