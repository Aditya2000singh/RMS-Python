-- ============================================================
-- Restaurant App - Full Schema + Seed Data
-- Compatible with MySQL 5.7+ / MariaDB
-- ============================================================

CREATE DATABASE IF NOT EXISTS restaurant_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE restaurant_db;

-- -------------------------------------------------------
-- MENUS
-- -------------------------------------------------------
CREATE TABLE menus (
    id        TINYINT UNSIGNED NOT NULL AUTO_INCREMENT,
    name      VARCHAR(50)      NOT NULL,
    PRIMARY KEY (id)
) ENGINE=InnoDB;

INSERT INTO menus (id, name) VALUES (1,'Food'), (2,'Drinks');

-- -------------------------------------------------------
-- CATEGORIES
-- -------------------------------------------------------
CREATE TABLE categories (
    id       TINYINT UNSIGNED NOT NULL AUTO_INCREMENT,
    name     VARCHAR(50)      NOT NULL,
    menu_id  TINYINT UNSIGNED NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_cat_menu FOREIGN KEY (menu_id) REFERENCES menus(id)
) ENGINE=InnoDB;

INSERT INTO categories (id, name, menu_id) VALUES
    (1,'Starters',   1),
    (2,'Soft Drinks',2),
    (3,'Mains',      1),
    (4,'Desserts',   2),
    (5,'Hot Drinks', 2);

-- -------------------------------------------------------
-- MENU ITEMS
-- -------------------------------------------------------
CREATE TABLE menu_items (
    id          SMALLINT UNSIGNED   NOT NULL AUTO_INCREMENT,
    name        VARCHAR(100)        NOT NULL,
    category_id TINYINT UNSIGNED    NOT NULL,
    menu_id     TINYINT UNSIGNED    NOT NULL,
    has_sizes   TINYINT(1)          NOT NULL DEFAULT 0,
    PRIMARY KEY (id),
    CONSTRAINT fk_item_cat  FOREIGN KEY (category_id) REFERENCES categories(id),
    CONSTRAINT fk_item_menu FOREIGN KEY (menu_id)     REFERENCES menus(id)
) ENGINE=InnoDB;

-- -------------------------------------------------------
-- ITEM SIZE PRICES  (one row per size variant)
-- -------------------------------------------------------
CREATE TABLE item_prices (
    id       INT UNSIGNED        NOT NULL AUTO_INCREMENT,
    item_id  SMALLINT UNSIGNED   NOT NULL,
    size     VARCHAR(20)         NULL COMMENT 'NULL = no size variant',
    price    DECIMAL(10,4)       NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_price_item FOREIGN KEY (item_id) REFERENCES menu_items(id)
) ENGINE=InnoDB;

-- Seed menu_items
INSERT INTO menu_items (id, name, category_id, menu_id, has_sizes) VALUES
    (1,  'Item1',  1, 1, 1),
    (2,  'Item2',  1, 1, 0),
    (3,  'Item3',  2, 2, 0),
    (4,  'Item4',  2, 2, 0),
    (5,  'Item5',  2, 1, 0),
    (6,  'Item6',  3, 1, 1),
    (7,  'Item7',  3, 1, 0),
    (8,  'Item8',  4, 2, 1),
    (9,  'Item9',  4, 2, 0),
    (10, 'Item10', 5, 2, 0);

-- Seed item_prices
INSERT INTO item_prices (item_id, size, price) VALUES
    (1,  'Small', 1.50),
    (1,  'Large', 2.50),
    (2,  NULL,    3.00),
    (3,  NULL,    2.50),
    (4,  NULL,    1.50),
    (5,  NULL,    1.00),
    (6,  'Small', 2.50),
    (6,  'Large', 3.60),
    (7,  NULL,    2.50),
    (8,  'Small', 3.75),
    (8,  'Large', 6.50),
    (9,  NULL,    1.50),
    (10, NULL,    2.00);

-- -------------------------------------------------------
-- ORDERS
-- -------------------------------------------------------
CREATE TABLE orders (
    id           INT UNSIGNED  NOT NULL AUTO_INCREMENT,
    order_id     INT UNSIGNED  NOT NULL COMMENT 'business order number',
    item_id      SMALLINT UNSIGNED NOT NULL,
    size         VARCHAR(20)   NULL,
    price        DECIMAL(10,4) NOT NULL,
    qty          SMALLINT      NOT NULL DEFAULT 1,
    order_status VARCHAR(20)   NOT NULL DEFAULT 'Pending',
    total        DECIMAL(10,4) NOT NULL,
    order_date   DATE          NOT NULL,
    created_at   TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at   TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    INDEX idx_order_id (order_id),
    INDEX idx_order_date (order_date),
    CONSTRAINT fk_order_item FOREIGN KEY (item_id) REFERENCES menu_items(id)
) ENGINE=InnoDB;

INSERT INTO orders (id, order_date, order_id, item_id, size, price, qty, order_status, total) VALUES
(1,'2025-10-01',10,2,NULL,2.5,1,'Completed',2.5),
(2,'2025-10-01',10,3,NULL,1.5,2,'Completed',3),
(3,'2025-10-01',10,1,'Small',3.75,1,'Completed',3.75),
(4,'2025-10-01',11,5,NULL,2.75,1,'Completed',2.75),
(5,'2025-10-01',11,6,NULL,1.75,2,'Completed',3.5),
(6,'2025-10-01',11,2,NULL,2.5,1,'Completed',2.5),
(7,'2025-10-01',11,3,NULL,3.5,1,'Completed',3.5),
(8,'2025-10-01',11,4,NULL,3.75,2,'Completed',7.5),
(9,'2025-10-01',11,5,NULL,1.5,1,'Completed',1.5),
(10,'2025-10-01',12,6,'Large',5.5,2,'Completed',11),
(11,'2025-10-01',12,7,NULL,2.5,1,'Completed',2.5),
(12,'2025-10-01',12,1,'Large',3.5,1,'Completed',3.5),
(13,'2025-10-01',13,1,'Small',2.75,2,'Completed',5.5),
(14,'2025-10-01',13,6,'Small',1.5,1,'Completed',1.5),
(15,'2025-10-01',13,8,'Small',3.5,1,'Completed',3.5),
(16,'2025-10-01',13,1,'Small',2.5,2,'Completed',5),
(17,'2025-10-01',14,6,'Large',2.75,1,'Completed',2.75),
(18,'2025-10-01',14,1,'Large',2.75655,2,'Completed',5.5131),
(19,'2025-10-01',14,8,'Large',2.75,2,'Completed',5.5),
(20,'2025-10-01',14,1,'Large',2.7556,2,'Completed',5.5112),
(21,'2025-10-01',14,4,NULL,5.5,1,'Completed',5.5),
(22,'2025-10-01',14,3,NULL,2.75,2,'Completed',5.5),
(23,'2025-10-01',14,2,NULL,3.5,1,'Completed',3.5),
(24,'2025-10-01',14,6,'Large',3.015,3,'Completed',9.045),
(25,'2025-10-02',15,2,NULL,2.568,2,'Completed',5.136),
(26,'2025-10-03',16,6,'Large',6.586,3,'Completed',19.758),
(27,'2025-10-01',17,10,NULL,2.5,1,'Completed',2.5),
(28,'2025-10-01',17,9,NULL,2.75636,1,'Completed',2.75636),
(29,'2025-10-01',17,7,NULL,5.63982,1,'Completed',5.63982),
(30,'2025-10-05',18,1,'Small',2.5698,2,'Completed',5.1396),
(31,'2025-10-05',18,6,'Small',5.36245,2,'Completed',10.7249),
(32,'2025-10-05',18,8,'Small',5.23569,2,'Completed',10.47138);

-- -------------------------------------------------------
-- PAYMENTS
-- -------------------------------------------------------
CREATE TABLE payments (
    id             INT UNSIGNED   NOT NULL AUTO_INCREMENT,
    payment_id     INT UNSIGNED   NOT NULL,
    order_id       INT UNSIGNED   NOT NULL,
    amount_due     DECIMAL(10,4)  NOT NULL,
    tips           DECIMAL(10,4)  NOT NULL DEFAULT 0,
    discount       DECIMAL(10,4)  NOT NULL DEFAULT 0,
    total_paid     DECIMAL(10,4)  NOT NULL,
    payment_type   VARCHAR(20)    NOT NULL,
    payment_status VARCHAR(20)    NOT NULL DEFAULT 'Pending',
    payment_date   DATE           NOT NULL,
    created_at     TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uk_payment_id (payment_id),
    INDEX idx_order_id (order_id)
) ENGINE=InnoDB;

INSERT INTO payments (id, payment_date, payment_id, order_id, amount_due, tips, discount, total_paid, payment_type, payment_status) VALUES
(1,'2025-10-01',100,10,9.25,0,0,9.25,'Card','Completed'),
(2,'2025-10-01',101,11,21.25,0,0,10,'Cash','Completed'),
(3,'2025-10-01',102,11,21.25,0,0,11.25,'Card','Completed'),
(4,'2025-10-02',103,12,17,3,4,16,'Card','Completed'),
(5,'2025-10-03',104,13,15.5,0,2,13.5,'Card','Completed'),
(6,'2025-10-01',105,14,42.8193,0,0,20,'Cash','Completed'),
(7,'2025-10-01',106,14,42.8193,0,0,22.82,'Card','Completed'),
(8,'2025-10-02',107,15,5.136,0,0,5.14,'Card','Refunded'),
(9,'2025-10-03',108,16,19.758,0,0,10,'Cash','Completed'),
(10,'2025-10-03',109,16,19.758,0,0,9.76,'Card','Completed'),
(11,'2025-10-01',110,17,10.8918,0,0,10.9,'Card','Completed'),
(12,'2025-10-05',111,18,26.33588,2,0,25,'Cash','Completed'),
(13,'2025-10-05',115,18,26.33588,0,0,3.34,'Card','Completed');
