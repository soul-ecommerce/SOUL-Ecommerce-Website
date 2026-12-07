import sqlite3
import os
DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "soul.db")

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    cur = conn.cursor()

    # Users Table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            is_admin INTEGER DEFAULT 0
        )
    ''')

    # Products Table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            image TEXT,
            description TEXT
        )
    ''')
          # Add Gender Column
    cur.execute("PRAGMA table_info(products)")
    columns = [column[1] for column in cur.fetchall()]

    if 'gender' not in columns:
        cur.execute("ALTER TABLE products ADD COLUMN gender TEXT")

    # Add Subcategory Column
    cur.execute("PRAGMA table_info(products)")
    columns = [column[1] for column in cur.fetchall()]

    if 'subcategory' not in columns:
        cur.execute("ALTER TABLE products ADD COLUMN subcategory TEXT")

    # Orders Table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            total REAL NOT NULL,
            address TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    # Add Order Details Columns
    cur.execute("PRAGMA table_info(orders)")
    columns = [column[1] for column in cur.fetchall()]

    if 'payment_method' not in columns:
     cur.execute("ALTER TABLE orders ADD COLUMN payment_method TEXT DEFAULT 'Cash on Delivery'")

    if 'status' not in columns:
     cur.execute("ALTER TABLE orders ADD COLUMN status TEXT DEFAULT 'Order Confirmed'")

     # Add Order Status Column
    cur.execute("PRAGMA table_info(orders)")
    columns = [column[1] for column in cur.fetchall()]

    if 'status' not in columns:
     cur.execute("""
        ALTER TABLE orders
        ADD COLUMN status TEXT DEFAULT 'Order Confirmed'
    """)
    # Order Items Table
    cur.execute('''
    CREATE TABLE IF NOT EXISTS order_items (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        order_id INTEGER NOT NULL,
        product_name TEXT NOT NULL,
        image TEXT,
        price REAL NOT NULL,
        quantity INTEGER NOT NULL,
        FOREIGN KEY (order_id) REFERENCES orders(id)
       )
    ''')


    # Return and Exchange Requests Table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS return_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER NOT NULL,
            order_item_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            request_type TEXT NOT NULL,
            reason TEXT NOT NULL,
            description TEXT,
            image TEXT,
            status TEXT DEFAULT 'Pending',
            refund_amount REAL DEFAULT 0,
            admin_note TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (order_id) REFERENCES orders(id),
            FOREIGN KEY (order_item_id) REFERENCES order_items(id),
            FOREIGN KEY (user_id) REFERENCES otp_users(id)
        )
    ''')

    # Insert Products
    cur.execute('SELECT COUNT(*) FROM products')

    if cur.fetchone()[0] == 0:

        products = [
            ('Linen Shirt', 'men', 1299, 'trending-shirt.jpg',
             'Soft and premium linen shirt'),

            ('Classic Sneakers', 'footwear', 2199, 'trending-shoes.jpg',
             'Comfortable everyday sneakers'),

            ('Classic Watch', 'accessories', 1599, 'trending-watch.jpg',
             'Elegant classic watch'),

            ('Co-ord Set', 'women', 2499, 'trending-coord.jpg',
             'Stylish premium co-ord set')
        ]

        cur.executemany('''
            INSERT INTO products
            (name, category, price, image, description)
            VALUES (?, ?, ?, ?, ?)
        ''', products)

      # Update Existing Products Gender
    cur.execute("""
    UPDATE products
    SET gender = 'Men'
    WHERE category = 'men'
""")
    # Set Correct Gender for All Footwear Products
    cur.execute("""
    UPDATE products
    SET gender = CASE
        WHEN image LIKE 'womens_footwear_%' THEN 'Women'
        ELSE 'Men'
    END
    WHERE category = 'footwear'
""") 
    
    # Add Men's Fashion Products
    mens_products = [
        ('Boxy Fit Shirt', 'men', 999, 'boxy shirt1.jpg', 'Stylish boxy fit casual shirt'),

        ('Denim Shirt', 'men', 1199, 'denim shirt1.jpg', 'Classic blue denim shirt'),
        ('Light Blue Denim Shirt', 'men', 1299, 'denim2.jpg', 'Light blue casual denim shirt'),
        ('Dark Blue Denim Shirt', 'men', 1299, 'denim3.jpg', 'Premium dark blue denim shirt'),

        ('Half Sleeve Shirt Boxy Fit', 'men', 799, 'half shirt1.jpg', 'Smart black half sleeve shirt'),
        ('Half Sleeve Shirt Boxy Fit', 'men', 799, 'half shirt2.jpg', 'Classic white half sleeve shirt'),
        ('Half Sleeve Shirt Boxy Fit', 'men', 799, 'half shirt3.jpg', 'Light blue half sleeve shirt'),
        ('Striped Half Sleeve Shirt', 'men', 899, 'half shirt4.jpg', 'Casual striped half sleeve shirt'),

        ('Brown Casual Jacket', 'men', 1799, 'jacket1.jpg', 'Premium brown casual jacket'),
        ('Cream Casual Jacket', 'men', 1699, 'jacket2.jpg', 'Elegant cream jacket'),
        ('Navy Blue Jacket', 'men', 1799, 'jacket3.jpg', 'Classic navy blue jacket'),
        ('Dark Casual Jacket', 'men', 1799, 'jacket4.jpg', 'Modern casual jacket'),
        ('Light Casual Jacket', 'men', 1699, 'jacket5.jpg', 'Minimal light coloured jacket'),

        ('Linen Pant Straight Fit', 'men', 1199, 'linen pant1.jpg', 'Comfortable cream linen pant'),
        ('Linen Pant Relaxfit ', 'men', 1199, 'linen pant2.jpg', 'Smart brown linen pant'),
        ('Linen Pant Straight Fit', 'men', 1199, 'linen pant3.jpg', 'Classic black linen pant'),

        ('Linen Shirt Slim Fit', 'men', 1299, 'linen shirt1.jpg', 'Premium cream linen shirt'),
        ('Linen Shirt Loose Fit', 'men', 1299, 'linen shirt2.jpg', 'Elegant white linen shirt'),
        ('Linen Shirt Slim Fit', 'men', 1299, 'linen shirt3.jpg', 'Light blue linen shirt'),

        ('Loose Fit Sweatshirt', 'men', 1499, 'sweatshirt1.jpg', 'Comfortable navy sweatshirt'),

        ('Regular Fit Trouser', 'men', 1099, 'trouser1.jpg', 'Classic cream trouser'),
        ('Relaxfit Trouser', 'men', 1099, 'trouser2.jpg', 'Smart brown trouser'),
        ('Straight Fit Trouser', 'men', 1099, 'trouser3.jpg', 'Regular fit black trouser')
    ]

    for product in mens_products:
        exists = cur.execute(
            'SELECT id FROM products WHERE name = ? AND category = ?',
            (product[0], product[1])
        ).fetchone()

        if not exists:
            cur.execute(
    '''INSERT INTO products
    (name, category, price, image, description, gender)
    VALUES (?, ?, ?, ?, ?, ?)''',
    (*product, 'Men')
)
         # Add Men's Footwear Products
    footwear_products = [

        # Sneakers
        ('Grey New Balance 574 Sneakers', 'footwear', 6499,
         'grey-new-balance-574-sneakers.jpg', 'Classic New Balance 574 sneakers', 'Men'),

        ('White Green New Balance 480 Sneakers', 'footwear', 6799,
         'white-green-new-balance-480-sneakers.jpg', 'Premium New Balance sneakers', 'Men'),

        ('Cream Brown New Balance Running Sneakers', 'footwear', 6499,
         'cream-brown-new-balance-running-sneakers.jpg', 'Comfortable running sneakers', 'Men'),

        ('Cream Green Canvas Sneakers', 'footwear', 2999,
         'cream-green-canvas-sneakers.jpg', 'Classic canvas sneakers', 'Men'),

        ('Burgundy Adidas Samba Sneakers', 'footwear', 6499,
         'burgundy-adidas-samba-sneakers.jpg', 'Adidas Samba style sneakers', 'Men'),

        ('Navy Adidas Spezial Sneakers', 'footwear', 6999,
         'navy-adidas-spezial-sneakers.jpg', 'Premium Adidas sneakers', 'Men'),

        ('Brown Adidas Broomfield Sneakers', 'footwear', 5999,
         'brown-adidas-broomfield-sneakers.jpg', 'Classic Adidas sneakers', 'Men'),

        ('Cream Black Adidas Sneakers', 'footwear', 5499,
         'cream-black-adidas-sneakers.jpg', 'Casual Adidas sneakers', 'Men'),

        ('Brown Puma Retro Sneakers', 'footwear', 4499,
         'brown-puma-retro-sneakers.jpg', 'Retro style Puma sneakers', 'Men'),

        ('Red Puma Suede Sneakers', 'footwear', 4999,
         'red-puma-suede-sneakers.jpg', 'Puma suede sneakers', 'Men'),

        ('Grey Reebok Classic Sneakers', 'footwear', 4499,
         'grey-reebok-classic-sneakers.jpg', 'Classic Reebok sneakers', 'Men'),

        ('Black ASICS White Stripe Sneakers', 'footwear', 5499,
         'black-asics-white-stripe-sneakers.jpg', 'Sporty ASICS sneakers', 'Men'),

        ('White Chunky Running Sneakers', 'footwear', 2999,
         'white-chunky-running-sneakers.jpg', 'Chunky running sneakers', 'Men'),

        ('White Low Top Sneakers', 'footwear', 2999,
         'white-low-top-sneakers.jpg', 'Minimal white sneakers', 'Men'),

        ('Black White High Top Sneakers', 'footwear', 3499,
         'black-white-high-top-sneakers.jpg', 'High top casual sneakers', 'Men'),

        ('Blue Denim Star Low Top Sneakers', 'footwear', 2999,
         'blue-denim-star-low-top-sneakers.jpg', 'Denim style low top sneakers', 'Men'),

        # Loafers
        ('Brown Suede Penny Loafers', 'footwear', 3499,
         'brown-suede-penny-loafers.jpg', 'Premium brown suede loafers', 'Men'),

        ('Taupe Suede Penny Loafers', 'footwear', 3499,
         'taupe-suede-penny-loafers.jpg', 'Elegant taupe suede loafers', 'Men'),

        # Sandals
        ('Mocha Suede Arizona Sandals', 'footwear', 3999,
         'mocha-suede-arizona-sandals.jpg', 'Mocha suede sandals', 'Men'),

        ('Black Suede Arizona Sandals', 'footwear', 3999,
         'black-suede-arizona-sandals.jpg', 'Black suede sandals', 'Men'),

        ('Taupe Suede Arizona Sandals', 'footwear', 3999,
         'taupe-suede-arizona-sandals.jpg', 'Taupe suede sandals', 'Men'),

        ('Olive Double Strap Sandals', 'footwear', 2499,
         'olive-double-strap-sandals.jpg', 'Olive double strap sandals', 'Men'),

        # Clogs
        ('Navy Suede Boston Clogs', 'footwear', 4499,
         'navy-suede-boston-clogs.jpg', 'Navy suede clogs', 'Men'),

        ('Taupe Suede Boston Clogs', 'footwear', 4499,
         'taupe-suede-boston-clogs.jpg', 'Taupe suede clogs', 'Men'),

        ('Black Suede Boston Clogs', 'footwear', 4499,
         'black-suede-boston-clogs.jpg', 'Black suede clogs', 'Men'),

        ('Light Blue Crocs Clogs', 'footwear', 3499,
         'light-blue-crocs-clogs.jpg', 'Light blue casual clogs', 'Men'),

        ('White Crocs Clogs', 'footwear', 3499,
         'white-crocs-clogs.jpg', 'White casual clogs', 'Men'),

        ('Black Crocs Clogs', 'footwear', 3499,
         'black-crocs-clogs.jpg', 'Black casual clogs', 'Men'),

        ('Taupe Crocs Clogs', 'footwear', 3499,
         'taupe-crocs-clogs.jpg', 'Taupe casual clogs', 'Men'),

        # Socks
        ('White Crew Socks', 'footwear', 399,
         'white-crew-socks.jpg', 'White crew socks', 'Men'),

        ('White Crew Socks Pair', 'footwear', 499,
         'white-crew-socks-pair.jpg', 'White crew socks pair', 'Men'),

        ('Black Crew Socks', 'footwear', 399,
         'black-crew-socks.jpg', 'Black crew socks', 'Men')
    ]

    for product in footwear_products:
        exists = cur.execute(
            '''SELECT id FROM products
               WHERE name = ? AND category = ? AND image = ?''',
            (product[0], product[1], product[3])
        ).fetchone()

        if not exists:
            cur.execute(
                '''INSERT INTO products
                   (name, category, price, image, description, gender)
                   VALUES (?, ?, ?, ?, ?, ?)''',
                product
            )

         # Add Women's Footwear Products
    womens_footwear = [

        ('Brown Slingback Sandals', 'footwear', 1499, 'womens_footwear_01.jpg', 'Elegant brown slingback sandals', 'Women'),
        ('Blush Pink Strap Sandals', 'footwear', 1299, 'womens_footwear_02.jpg', 'Blush pink stylish strap sandals', 'Women'),
        ('Pink Minimal Sandals', 'footwear', 1199, 'womens_footwear_03.jpg', 'Minimal pink casual sandals', 'Women'),
        ('Beige Double Strap Slides', 'footwear', 999, 'womens_footwear_04.jpg', 'Comfortable beige double strap slides', 'Women'),
        ('White Embellished Heels', 'footwear', 1799, 'womens_footwear_05.jpg', 'Elegant white embellished heels', 'Women'),
        ('White Flat Sandals', 'footwear', 1199, 'womens_footwear_06.jpg', 'Classic white flat sandals', 'Women'),
        ('Brown Ankle Boots', 'footwear', 2499, 'womens_footwear_07.jpg', 'Stylish brown ankle boots', 'Women'),
        ('Tan Casual Slides', 'footwear', 999, 'womens_footwear_08.jpg', 'Minimal tan casual slides', 'Women'),
        ('Tan Buckle Slides', 'footwear', 1099, 'womens_footwear_09.jpg', 'Tan buckle detail slides', 'Women'),
        ('Black Platform Slides', 'footwear', 1299, 'womens_footwear_10.jpg', 'Black platform casual slides', 'Women'),
        ('Burgundy Loafers', 'footwear', 1699, 'womens_footwear_11.jpg', 'Classic burgundy loafers', 'Women'),
        ('Cream Casual Sneakers', 'footwear', 1999, 'womens_footwear_12.jpg', 'Cream everyday casual sneakers', 'Women'),
        ('Rose Pink Casual Sneakers', 'footwear', 1899, 'womens_footwear_13.jpg', 'Rose pink casual sneakers', 'Women'),
        ('White Minimal Slides', 'footwear', 999, 'womens_footwear_14.jpg', 'Minimal white slides', 'Women'),
        ('White Ankle Strap Heels', 'footwear', 1799, 'womens_footwear_15.jpg', 'Elegant white ankle strap heels', 'Women'),
        ('White Strap Sandals', 'footwear', 1299, 'womens_footwear_16.jpg', 'White stylish strap sandals', 'Women'),
        ('Navy Buckle Mules', 'footwear', 1499, 'womens_footwear_17.jpg', 'Navy blue buckle mules', 'Women'),
        ('Black Mary Jane Flats', 'footwear', 1599, 'womens_footwear_18.jpg', 'Classic black Mary Jane flats', 'Women'),
        ('Pink Casual Clogs', 'footwear', 1299, 'womens_footwear_19.jpg', 'Pink casual clogs', 'Women'),
        ('White Minimal Sandals', 'footwear', 1199, 'womens_footwear_20.jpg', 'White minimal everyday sandals', 'Women'),
        ('Brown Open Toe Sandals', 'footwear', 1399, 'womens_footwear_21.jpg', 'Brown open toe sandals', 'Women'),
        ('White Casual Slides', 'footwear', 999, 'womens_footwear_22.jpg', 'White comfortable casual slides', 'Women'),
        ('Cream Casual Sneakers', 'footwear', 1999, 'womens_footwear_23.jpg', 'Cream everyday sneakers', 'Women'),
        ('Beige Flat Slides', 'footwear', 1099, 'womens_footwear_24.jpg', 'Beige minimal flat slides', 'Women'),
        ('Black Bow Mules', 'footwear', 1499, 'womens_footwear_25.jpg', 'Black bow detail mules', 'Women'),
        ('Cream Chunky Sneakers', 'footwear', 2299, 'womens_footwear_26.jpg', 'Cream chunky sneakers', 'Women'),
        ('White Casual Sneakers', 'footwear', 1999, 'womens_footwear_27.jpg', 'White everyday casual sneakers', 'Women'),
        ('Blue Strap Sandals', 'footwear', 1299, 'womens_footwear_28.jpg', 'Blue stylish strap sandals', 'Women'),
        ('Peach Casual Slides', 'footwear', 1099, 'womens_footwear_29.jpg', 'Peach casual slides', 'Women'),
        ('Brown Casual Sneakers', 'footwear', 1999, 'womens_footwear_30.jpg', 'Brown casual sneakers', 'Women'),
        ('Blue White Sandals', 'footwear', 1299, 'womens_footwear_31.jpg', 'Blue and white stylish sandals', 'Women')
    ]

    for product in womens_footwear:
        exists = cur.execute(
            """SELECT id FROM products
               WHERE image = ? AND category = ?""",
            (product[3], product[1])
        ).fetchone()

        if not exists:
            cur.execute(
                """INSERT INTO products
                   (name, category, price, image, description, gender)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                product
            ) 

         # Add Women's Fashion Products
    womens_products = [
        ('Brown Sleeveless Midi Dress', 'women', 1499, 'womens_fashion_01.jpg', 'Elegant brown sleeveless midi dress', 'Women'),
        ('Floral Cardigan', 'women', 1299, 'womens_fashion_02.jpg', 'Cream floral cardigan', 'Women'),
        ('Navy Cropped Jacket', 'women', 1799, 'womens_fashion_03.jpg', 'Stylish navy cropped jacket', 'Women'),
        ('Floral Shrug', 'women', 1399, 'womens_fashion_04.jpg', 'Elegant floral printed shrug', 'Women'),
        ('Pink Striped Shirt Dress', 'women', 1499, 'womens_fashion_05.jpg', 'Pink striped short sleeve dress', 'Women'),
        ('Brown Long Dress', 'women', 1699, 'womens_fashion_06.jpg', 'Classic brown long sleeve dress', 'Women'),
        ('Burgundy Blouse', 'women', 1199, 'womens_fashion_07.jpg', 'Elegant burgundy blouse', 'Women'),
        ('Mint Green Blouse', 'women', 1199, 'womens_fashion_08.jpg', 'Soft mint green blouse', 'Women'),
        ('Mauve Co-ord Set', 'women', 1999, 'womens_fashion_09.jpg', 'Stylish mauve matching co-ord set', 'Women'),
        ('Sage Green Maxi Dress', 'women', 1799, 'womens_fashion_10.jpg', 'Elegant sage green maxi dress', 'Women'),
        ('Floral Maxi Dress', 'women', 1899, 'womens_fashion_11.jpg', 'Beautiful floral printed maxi dress', 'Women'),
        ('Striped Sweater', 'women', 1499, 'womens_fashion_12.jpg', 'Black and white striped sweater', 'Women'),
        ('Pink Floral Cardigan', 'women', 1399, 'womens_fashion_13.jpg', 'Pink floral design cardigan', 'Women'),
        ('Pink Printed Sweatshirt', 'women', 1299, 'womens_fashion_14.jpg', 'White and pink printed sweatshirt', 'Women'),
        ('Brown Formal Blazer', 'women', 1999, 'womens_fashion_15.jpg', 'Elegant brown formal blazer', 'Women'),
        ('Blush Pink Blazer', 'women', 1999, 'womens_fashion_16.jpg', 'Elegant blush pink blazer', 'Women'),
        ('Grey Tweed Blazer', 'women', 2199, 'womens_fashion_17.jpg', 'Premium grey tweed blazer', 'Women')
    ]

    for product in womens_products:
        exists = cur.execute(
            'SELECT id FROM products WHERE image = ? AND category = ?',
            (product[3], product[1])
        ).fetchone()

        if not exists:
            cur.execute(
                '''INSERT INTO products
                (name, category, price, image, description, gender)
                VALUES (?, ?, ?, ?, ?, ?)''',
                product
            )      

         # Add Women's Accessories
    womens_accessories = [

        # Women's Watches
        ('Gold Dial Watch', 'accessories', 1499, 'womens_watch_01.jpg', 'Elegant gold dial wrist watch', 'Women', 'watches'),
        ('White Strap Watch', 'accessories', 1299, 'womens_watch_02.jpg', 'Minimal white strap wrist watch', 'Women', 'watches'),
        ('Grey Dial Watch', 'accessories', 1399, 'womens_watch_03.jpg', 'Classic grey dial wrist watch', 'Women', 'watches'),
        ('Brown Leather Watch', 'accessories', 1499, 'womens_watch_04.jpg', 'Brown leather strap watch', 'Women', 'watches'),
        ('Classic Brown Watch', 'accessories', 1299, 'womens_watch_05.jpg', 'Elegant brown strap watch', 'Women', 'watches'),
        ('Pink Dial Metal Watch', 'accessories', 1599, 'womens_watch_06.jpg', 'Pink dial metal strap watch', 'Women', 'watches'),
        ('Leather Strap Watch', 'accessories', 1399, 'womens_watch_07.jpg', 'Classic leather strap wrist watch', 'Women', 'watches'),
        ('Rectangle Dial Watch', 'accessories', 1699, 'womens_watch_08.jpg', 'Elegant rectangular dial watch', 'Women', 'watches'),
        ('Silver Metal Watch', 'accessories', 1799, 'womens_watch_09.jpg', 'Stylish silver metal watch', 'Women', 'watches'),
        ('Rose Gold Watch', 'accessories', 1699, 'womens_watch_10.jpg', 'Rose gold wrist watch', 'Women', 'watches'),
        ('Rose Gold Bracelet Watch', 'accessories', 1899, 'womens_watch_11.jpg', 'Premium rose gold bracelet watch', 'Women', 'watches'),

        # Women's Sunglasses
        ('Classic Black Sunglasses', 'accessories', 799, 'Women_Sunglasses_01.jpg', 'Classic black sunglasses', 'Women', 'sunglasses'),
        ('Gold Frame Sunglasses', 'accessories', 899, 'Women_Sunglasses_02.jpg', 'Gold frame stylish sunglasses', 'Women', 'sunglasses'),
        ('Brown Oval Sunglasses', 'accessories', 799, 'Women_Sunglasses_03.jpg', 'Brown oval frame sunglasses', 'Women', 'sunglasses'),
        ('Black Cat Eye Sunglasses', 'accessories', 999, 'Women_Sunglasses_04.jpg', 'Black cat eye sunglasses', 'Women', 'sunglasses'),
        ('Golden Frame Sunglasses', 'accessories', 899, 'Women_Sunglasses_05.jpg', 'Elegant golden frame sunglasses', 'Women', 'sunglasses'),
        ('Slim Frame Sunglasses', 'accessories', 799, 'Women_Sunglasses_06.jpg', 'Slim stylish frame sunglasses', 'Women', 'sunglasses'),
        ('Brown Frame Sunglasses', 'accessories', 899, 'Women_Sunglasses_07.jpg', 'Brown frame sunglasses', 'Women', 'sunglasses'),
        ('Premium Black Sunglasses', 'accessories', 1199, 'Women_Sunglasses_08.jpg', 'Premium black designer style sunglasses', 'Women', 'sunglasses'),
        ('Black Rectangle Sunglasses', 'accessories', 899, 'Women_Sunglasses_09.jpg', 'Black rectangle frame sunglasses', 'Women', 'sunglasses'),
        ('Black Wayfarer Sunglasses', 'accessories', 999, 'Women_Sunglasses_10.jpg', 'Black wayfarer sunglasses', 'Women', 'sunglasses'),
        ('Red Frame Sunglasses', 'accessories', 899, 'Women_Sunglasses_11.jpg', 'Stylish red frame sunglasses', 'Women', 'sunglasses'),
        ('Gold Detail Sunglasses', 'accessories', 1099, 'Women_Sunglasses_12.jpg', 'Black sunglasses with gold details', 'Women', 'sunglasses'),
        ('Minimal Black Sunglasses', 'accessories', 799, 'Women_Sunglasses_13.jpg', 'Minimal black frame sunglasses', 'Women', 'sunglasses'),
        ('Black Cat Eye Frame', 'accessories', 999, 'Women_Sunglasses_14.jpg', 'Bold black cat eye sunglasses', 'Women', 'sunglasses'),
        ('Classic Black Frame', 'accessories', 899, 'Women_Sunglasses_15.jpg', 'Classic black frame sunglasses', 'Women', 'sunglasses')
    ]

    for product in womens_accessories:
        exists = cur.execute(
            "SELECT id FROM products WHERE image = ?",
            (product[3],)
        ).fetchone()

        if not exists:
            cur.execute("""
                INSERT INTO products
                (name, category, price, image, description, gender, subcategory)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, product)
     
    # Men's Accessories - Sunglasses and Watches

    mens_accessories = [
        # Sunglasses
        ('Classic Black Sunglasses', 'accessories', 999, 'Mens_Sunglasses_01.jpg', 'Classic black frame sunglasses', 'Men', 'Sunglasses'),
        ('Premium Black Sunglasses', 'accessories', 1199, 'Mens_Sunglasses_02.jpg', 'Premium everyday black sunglasses', 'Men', 'Sunglasses'),
        ('Vintage Brown Sunglasses', 'accessories', 1099, 'Mens_Sunglasses_03.jpg', 'Vintage style brown sunglasses', 'Men', 'Sunglasses'),
        ('Classic Metal Sunglasses', 'accessories', 1299, 'Mens_Sunglasses_04.jpg', 'Minimal metal frame sunglasses', 'Men', 'Sunglasses'),
        ('Modern Grey Sunglasses', 'accessories', 1199, 'Mens_Sunglasses_05.jpg', 'Modern grey lens sunglasses', 'Men', 'Sunglasses'),
        ('Aviator Sunglasses', 'accessories', 1499, 'Mens_Sunglasses_06.jpg', 'Classic aviator style sunglasses', 'Men', 'Sunglasses'),
        ('Blue Frame Sunglasses', 'accessories', 1299, 'Mens_Sunglasses_07.jpg', 'Stylish blue frame sunglasses', 'Men', 'Sunglasses'),
        ('Green Lens Sunglasses', 'accessories', 1199, 'Mens_Sunglasses_08.jpg', 'Smart green lens sunglasses', 'Men', 'Sunglasses'),
        ('Slim Green Sunglasses', 'accessories', 999, 'Mens_Sunglasses_09.jpg', 'Slim frame green sunglasses', 'Men', 'Sunglasses'),
        ('Black Square Sunglasses', 'accessories', 1399, 'Mens_Sunglasses_10.jpg', 'Bold black square sunglasses', 'Men', 'Sunglasses'),
        ('Premium Blue Sunglasses', 'accessories', 1599, 'Mens_Sunglasses_11.jpg', 'Premium blue frame sunglasses', 'Men', 'Sunglasses'),
        ('Brown Retro Sunglasses', 'accessories', 1299, 'Mens_Sunglasses_12.jpg', 'Retro brown lens sunglasses', 'Men', 'Sunglasses'),
        ('Luxury Black Sunglasses', 'accessories', 1799, 'Mens_Sunglasses_13.jpg', 'Premium luxury style sunglasses', 'Men', 'Sunglasses'),

        # Watches
        ('Casio Roman Watch', 'accessories', 3499, 'Watch_01_Casio_Roman.jpg', 'Classic Roman dial Casio watch', 'Men', 'Watches'),
        ('Timex Blue Dial Watch', 'accessories', 3999, 'Watch_02_Timex_Blue.jpg', 'Elegant blue dial Timex watch', 'Men', 'Watches'),
        ('Casio Black Watch', 'accessories', 2999, 'Watch_03_Casio_Black.jpg', 'Classic black metal strap watch', 'Men', 'Watches'),
        ('Fossil Chronograph Watch', 'accessories', 5999, 'Watch_04_Fossil_Chrono.jpg', 'Premium Fossil chronograph watch', 'Men', 'Watches'),
        ('Sekonda Silver Watch', 'accessories', 3499, 'Watch_05_Sekonda_Silver.jpg', 'Elegant silver dial watch', 'Men', 'Watches'),
        ('Timex Chronograph Watch', 'accessories', 4999, 'Watch_06_Timex_Chrono.jpg', 'Classic Timex chronograph watch', 'Men', 'Watches'),
        ('Casio Gold Leather Watch', 'accessories', 3299, 'Watch_07_Casio_Gold.jpg', 'Gold dial with leather strap', 'Men', 'Watches'),
        ('Casio World Time Watch', 'accessories', 2799, 'Watch_08_Casio_World.jpg', 'Casio digital world time watch', 'Men', 'Watches'),
        ('Casio Digital Watch', 'accessories', 2499, 'Watch_09_Casio_Digital.jpg', 'Classic Casio digital watch', 'Men', 'Watches'),
        ('Casio Black Dial Watch', 'accessories', 3299, 'Watch_10_Casio_BlackDial.jpg', 'Elegant black dial metal watch', 'Men', 'Watches'),
        ('Casio Digital Silver Watch', 'accessories', 2799, 'Watch_11_Casio_Digital.jpg', 'Silver digital Casio watch', 'Men', 'Watches')
    ]

    for product in mens_accessories:
        exists = cur.execute(
            "SELECT id FROM products WHERE image = ? AND category = ?",
            (product[3], product[1])
        ).fetchone()

        if not exists:
            cur.execute("""
                INSERT INTO products
                (name, category, price, image, description, gender, subcategory)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, product)
                     

    # OTP Users Table
    cur.execute('''
        CREATE TABLE IF NOT EXISTS otp_users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        contact TEXT UNIQUE NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
         )
        ''')
    # Add Admin Column
    cur.execute("PRAGMA table_info(otp_users)")
    columns = [column[1] for column in cur.fetchall()]

    if 'is_admin' not in columns:
     cur.execute(
            "ALTER TABLE otp_users ADD COLUMN is_admin INTEGER DEFAULT 0"
        )
    conn.commit()
    conn.close()