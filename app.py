from flask import Flask, render_template, session, redirect, url_for, request
from database import init_db, get_db
import random
import os
import uuid
from werkzeug.utils import secure_filename
app = Flask(__name__)
UPLOAD_FOLDER = os.path.join(app.static_folder, 'uploads', 'returns')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['MAX_CONTENT_LENGTH'] = 5 * 1024 * 1024

ALLOWED_IMAGE_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}
app.secret_key = os.environ.get('SECRET_KEY', 'soul-local-development-key')
# Initialize Database on Render
init_db()
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        contact = request.form.get('contact')

        if not contact:
            return "Please enter Email or Mobile Number."

        otp = str(random.randint(100000, 999999))

        session['otp'] = otp
        session['otp_contact'] = contact

        return render_template('verify_otp.html', otp=otp)

    return render_template('login.html')
@app.route('/verify-otp', methods=['POST'])
def verify_otp():
    entered_otp = request.form.get('otp')
    saved_otp = session.get('otp')
    contact = session.get('otp_contact')

    if not saved_otp or not contact or entered_otp != saved_otp:
        return "Invalid OTP. Please try again."

    session.pop('otp', None)

    conn = get_db()
    user = conn.execute(
        'SELECT * FROM otp_users WHERE contact = ?',
        (contact,)
    ).fetchone()
    conn.close()

    if user:
        session['user_id'] = user['id']
        session['user_name'] = user['name']
        session['is_admin'] = (user['is_admin'] == 1)
        session.pop('otp_contact', None)

        if user['is_admin'] == 1:
            return redirect(url_for('admin'))

        return redirect(url_for('home'))

    session['verified_contact'] = contact
    return render_template('complete_profile.html')

@app.route('/complete-profile', methods=['POST'])
def complete_profile():
    contact = session.get('verified_contact')
    name = request.form.get('name', '').strip()

    if not contact:
        return redirect('/login')

    if not name:
        return "Please enter your full name."

    conn = get_db()
    cur = conn.cursor()

    cur.execute(
        'INSERT INTO otp_users (name, contact) VALUES (?, ?)',
        (name, contact)
    )

    user_id = cur.lastrowid
    conn.commit()
    conn.close()

    session['user_id'] = user_id
    session['user_name'] = name
    session['is_admin'] = False
    session.pop('verified_contact', None)
    session.pop('otp_contact', None)

    return redirect('/')

@app.route('/account')
def account():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db()
    user = conn.execute(
        'SELECT name, contact, created_at FROM otp_users WHERE id = ?',
        (session['user_id'],)
    ).fetchone()
    conn.close()

    if user is None:
        return redirect(url_for('login'))

    return render_template('account.html', user=user)
@app.route('/edit_profile', methods=['GET', 'POST'])
def edit_profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db()

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        contact = request.form.get('contact', '').strip()

        if not name or not contact:
            conn.close()
            return "Please fill all details."

        conn.execute(
            'UPDATE otp_users SET name = ?, contact = ? WHERE id = ?',
            (name, contact, session['user_id'])
        )
        conn.commit()
        conn.close()

        return redirect(url_for('account'))

    user = conn.execute(
        'SELECT name, contact FROM otp_users WHERE id = ?',
        (session['user_id'],)
    ).fetchone()

    conn.close()

    return render_template('edit_profile.html', user=user)
@app.route('/')
def home():
    return render_template('index.html')


@app.route('/category/<name>')
def category(name):
    sort = request.args.get('sort', 'default')
    subcategory = request.args.get('subcategory', '')
    accessory_type = request.args.get('type', '')

    conn = get_db()

    query = "SELECT * FROM products WHERE LOWER(category) = LOWER(?)"
    params = [name]

    if subcategory == 'men':
        query += " AND LOWER(TRIM(gender)) = 'men'"

    elif subcategory == 'women':
        query += " AND LOWER(TRIM(gender)) = 'women'"

    if name.lower() == 'accessories' and accessory_type:
        query += " AND LOWER(subcategory) = LOWER(?)"
        params.append(accessory_type)

    if sort == 'low':
        query += " ORDER BY price ASC"
    elif sort == 'high':
        query += " ORDER BY price DESC"

    products = conn.execute(query, params).fetchall()
    conn.close()

    return render_template(
        'products.html',
        products=products,
        category=name,
        sort=sort,
        subcategory=subcategory,
        accessory_type=accessory_type
    )

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    conn = get_db()

    product = conn.execute(
        "SELECT * FROM products WHERE id = ?",
        (product_id,)
    ).fetchone()

    if product is None:
        conn.close()
        return "Product not found", 404

    if product['category'] == 'footwear':

        featured_products = conn.execute("""
            WITH ranked AS (
                SELECT *,
                    CASE
                        WHEN LOWER(name) LIKE '%sneaker%' THEN 'Sneakers'
                        WHEN LOWER(name) LIKE '%loafer%' THEN 'Loafers'
                        WHEN LOWER(name) LIKE '%sandal%' THEN 'Sandals'
                        WHEN LOWER(name) LIKE '%clog%'
                             OR LOWER(name) LIKE '%crocs%' THEN 'Clogs'
                        WHEN LOWER(name) LIKE '%sock%' THEN 'Socks'
                        ELSE 'Other'
                    END AS product_type,

                    ROW_NUMBER() OVER (
                        PARTITION BY
                            CASE
                                WHEN LOWER(name) LIKE '%sneaker%' THEN 'Sneakers'
                                WHEN LOWER(name) LIKE '%loafer%' THEN 'Loafers'
                                WHEN LOWER(name) LIKE '%sandal%' THEN 'Sandals'
                                WHEN LOWER(name) LIKE '%clog%'
                                     OR LOWER(name) LIKE '%crocs%' THEN 'Clogs'
                                WHEN LOWER(name) LIKE '%sock%' THEN 'Socks'
                                ELSE 'Other'
                            END
                        ORDER BY id DESC
                    ) AS rn

                FROM products
                WHERE category = 'footwear' AND id != ?
            )

            SELECT * FROM ranked
            WHERE rn = 1 AND product_type != 'Other'
            ORDER BY CASE product_type
                WHEN 'Sneakers' THEN 1
                WHEN 'Loafers' THEN 2
                WHEN 'Sandals' THEN 3
                WHEN 'Clogs' THEN 4
                WHEN 'Socks' THEN 5
            END
            LIMIT 4
        """, (product_id,)).fetchall()

    else:
        featured_products = conn.execute("""
            SELECT * FROM products
            WHERE category = ?
            AND gender = ?
            AND id != ?
            ORDER BY id DESC
            LIMIT 4
        """, (
            product['category'],
            product['gender'],
            product_id
        )).fetchall()

    conn.close()

    return render_template(
        'product_detail.html',
        product=product,
        featured_products=featured_products
    )

@app.route('/add_to_cart', methods=['POST'])
def add_to_cart():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    product_name = request.form.get('product_name')
    price = int(float(request.form.get('price')))
    image = request.form.get('image')
    size = request.form.get('size', '')
    quantity = int(request.form.get('quantity', 1))

    if quantity < 1:
        quantity = 1

    cart = session.get('cart', [])
    product_exists = False

    for item in cart:
        if item['name'] == product_name and item.get('size', '') == size:
            item['quantity'] += quantity
            product_exists = True
            break

    if not product_exists:
        cart.append({
            'name': product_name,
            'price': price,
            'image': image,
            'size': size,
            'quantity': quantity
        })

    session['cart'] = cart
    return redirect(url_for('cart'))


@app.route('/clear_cart')
def clear_cart():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    session['cart'] = []
    return redirect(url_for('home'))
@app.route('/remove_from_cart/<int:index>')
def remove_from_cart(index):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    cart = session.get('cart', [])

    if index < len(cart):
        cart.pop(index)

    session['cart'] = cart
    return redirect(url_for('cart'))


@app.route('/update_quantity/<int:index>/<action>')
def update_quantity(index, action):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    cart = session.get('cart', [])

    if index < len(cart):
        if action == 'increase':
            cart[index]['quantity'] += 1

        elif action == 'decrease':
            if cart[index]['quantity'] > 1:
                cart[index]['quantity'] -= 1

    session['cart'] = cart
    return redirect(url_for('cart'))
@app.route('/cart')
def cart():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    cart_items = session.get('cart', [])

    total_amount = sum(
        int(item['price']) * item['quantity']
        for item in cart_items
    )

    return render_template(
        'cart.html',
        cart_items=cart_items,
        total_amount=total_amount
    )



@app.route('/checkout', methods=['GET', 'POST'])
def checkout():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    cart = session.get('cart', [])

    if not cart:
        return redirect(url_for('cart'))

    total_amount = sum(
        float(item['price']) * item['quantity']
        for item in cart
    )

    if request.method == 'POST':
        name = request.form.get('name')
        phone = request.form.get('phone')
        address = request.form.get('address')
        city = request.form.get('city')
        pincode = request.form.get('pincode')
        payment = request.form.get('payment')

        if not all([name, phone, address, city, pincode, payment]):
            return "Please fill all delivery details and select a payment method."

        # Demo UPI Payment Validation
        if payment == 'UPI' and request.form.get('demo_payment') != 'success':
            return "Please complete Demo UPI Payment first."

        full_address = address + ", " + city + " - " + pincode

        conn = get_db()

        order_cursor = conn.execute(
            '''
            INSERT INTO orders (user_id, total, address, payment_method, status)
            VALUES (?, ?, ?, ?, ?)
            ''',
            (
                session['user_id'],
                total_amount,
                full_address,
                payment,
                'Order Confirmed'
            )
        )

        order_id = order_cursor.lastrowid

        for item in cart:
            conn.execute(
                '''
                INSERT INTO order_items
                (order_id, product_name, image, price, quantity)
                VALUES (?, ?, ?, ?, ?)
                ''',
                (
                    order_id,
                    item['name'],
                    item['image'],
                    item['price'],
                    item['quantity']
                )
            )

        conn.commit()
        conn.close()

        session['cart'] = []

        return render_template(
            'order_success.html',
            name=name,
            total_amount=total_amount,
            payment=payment
        )

    return render_template(
        'checkout.html',
        cart=cart,
        total_amount=total_amount
    )


@app.route('/my_orders')
def my_orders():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db()

    orders = conn.execute(
        'SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC',
        (session['user_id'],)
    ).fetchall()

    conn.close()

    return render_template('orders.html', orders=orders)



@app.route('/return-exchange/<int:order_id>/<int:item_id>', methods=['GET', 'POST'])
def return_exchange(order_id, item_id):

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db()

    order = conn.execute(
        '''
        SELECT * FROM orders
        WHERE id = ? AND user_id = ?
        ''',
        (order_id, session['user_id'])
    ).fetchone()

    if not order:
        conn.close()
        return "Order not found.", 404

    if order['status'] != 'Delivered':
        conn.close()
        return "Return or Exchange is available only for delivered orders."

    item = conn.execute(
        '''
        SELECT * FROM order_items
        WHERE id = ? AND order_id = ?
        ''',
        (item_id, order_id)
    ).fetchone()

    if not item:
        conn.close()
        return "Product not found.", 404

    if request.method == 'POST':
        print("RETURN REQUEST POST RECEIVED")
        print("FORM DATA:", request.form)

        request_type = request.form.get('request_type')
        reason = request.form.get('reason')
        description = request.form.get('description', '').strip()

        photo = request.files.get('image')
        image_name = None

        if request_type not in ['Return', 'Exchange', 'Damaged']:
            conn.close()
            return "Invalid request type."

        if not reason or not description:
            conn.close()
            return "Please fill all required details."

        if photo and photo.filename:

            original_name = secure_filename(photo.filename)
            extension = original_name.rsplit('.', 1)[-1].lower() if '.' in original_name else ''

            if extension not in ALLOWED_IMAGE_EXTENSIONS:
                conn.close()
                return "Only JPG, JPEG, PNG and WEBP images are allowed."

            image_name = uuid.uuid4().hex + '.' + extension
            photo.save(os.path.join(UPLOAD_FOLDER, image_name))

        conn.execute(
            '''
            INSERT INTO return_requests
            (order_id, order_item_id, user_id, request_type,
             reason, description, image)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            ''',
            (
                order_id,
                item_id,
                session['user_id'],
                request_type,
                reason,
                description,
                image_name
            )
        )

        conn.commit()
        conn.close()

        return redirect(url_for('orders'))

    conn.close()

    return render_template(
        'return_exchange.html',
        order=order,
        item=item,
        request_type=request.args.get('type', 'Return')
    )



@app.route('/orders')
def orders():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db()

    order_rows = conn.execute(
        '''
        SELECT *
        FROM orders
        WHERE user_id = ?
        ORDER BY created_at DESC
        ''',
        (session['user_id'],)
    ).fetchall()

    orders = []

    for order in order_rows:

        order_data = dict(order)

        items = conn.execute(
            '''
            SELECT id, product_name, image, price, quantity
            FROM order_items
            WHERE order_id = ?
            ''',
            (order['id'],)
        ).fetchall()

        order_items = []

        for item in items:

            item_data = dict(item)

            requests = conn.execute(
                '''
                SELECT *
                FROM return_requests
                WHERE order_id = ?
                AND order_item_id = ?
                AND user_id = ?
                ORDER BY created_at DESC
                ''',
                (
                    order['id'],
                    item['id'],
                    session['user_id']
                )
            ).fetchall()

            item_data['return_requests'] = requests

            order_items.append(item_data)

        order_data['items'] = order_items
        orders.append(order_data)

    conn.close()

    return render_template(
        'orders.html',
        orders=orders
    )

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))
@app.route('/admin')
def admin():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db()

    user = conn.execute(
        'SELECT is_admin FROM otp_users WHERE id = ?',
        (session['user_id'],)
    ).fetchone()

    if not user or user['is_admin'] != 1:
        conn.close()
        return redirect(url_for('home'))

    
    order_rows = conn.execute(
    '''
    SELECT orders.*, otp_users.name AS customer_name
    FROM orders
    LEFT JOIN otp_users ON orders.user_id = otp_users.id
    ORDER BY orders.created_at DESC
    '''
      ).fetchall()
    return_requests = conn.execute("""
    SELECT
        r.*,
        u.name AS customer_name,
        o.total AS order_total,
        oi.product_name,
        oi.image AS product_image,
        oi.price AS product_price,
        oi.quantity AS product_quantity
    FROM return_requests r
    LEFT JOIN otp_users u ON r.user_id = u.id
    LEFT JOIN orders o ON r.order_id = o.id
    LEFT JOIN order_items oi ON r.order_item_id = oi.id
    ORDER BY r.created_at DESC
""").fetchall()

    orders = []

    for order in order_rows:
      order_data = dict(order)

      order_data['items'] = conn.execute(
        '''
        SELECT product_name, image, price, quantity
        FROM order_items
        WHERE order_id = ?
        ''',
        (order['id'],)
            ).fetchall()

      orders.append(order_data)
      customers = conn.execute("""
        SELECT
            u.id,
            u.name,
            u.contact,
            u.created_at,
            COUNT(o.id) AS total_orders,
            COALESCE(SUM(CAST(o.total AS REAL)), 0) AS total_spent
        FROM otp_users u
        LEFT JOIN orders o ON o.user_id = u.id
        GROUP BY u.id, u.name, u.contact, u.created_at
        ORDER BY u.id DESC
    """).fetchall()

      total_orders = len(orders)

      pending_orders = sum(
         1 for order in orders
        if order['status'] in ['Order Confirmed', 'Packed']
     )

      shipped_orders = sum(
         1 for order in orders
        if order['status'] == 'Shipped'
     )

      delivered_orders = sum(
         1 for order in orders
        if order['status'] == 'Delivered'
     )

      total_sales = sum(float(order['total'] or 0) for order in orders)

    conn.close()

    return render_template(
    'admin.html',
    orders=orders,
    customers=customers,
    total_orders=total_orders,
    pending_orders=pending_orders,
    shipped_orders=shipped_orders,
    delivered_orders=delivered_orders,
    total_sales=total_sales,
    return_requests=return_requests,
)

@app.route('/update-order-status/<int:order_id>', methods=['POST'])
def update_order_status(order_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db()

    user = conn.execute(
        'SELECT is_admin FROM otp_users WHERE id = ?',
        (session['user_id'],)
    ).fetchone()

    if not user or user['is_admin'] != 1:
        conn.close()
        return redirect(url_for('home'))

    status = request.form.get('status')

    allowed_statuses = [
        'Order Confirmed',
        'Packed',
        'Shipped',
        'Delivered'
    ]

    if status not in allowed_statuses:
        conn.close()
        return redirect(url_for('admin'))

    conn.execute(
        'UPDATE orders SET status = ? WHERE id = ?',
        (status, order_id)
    )

    conn.commit()
    conn.close()

    return redirect(url_for('admin'))

@app.route('/admin/return-request/<int:request_id>', methods=['POST'])
def update_return_request(request_id):

    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db()

    user = conn.execute(
        'SELECT is_admin FROM otp_users WHERE id = ?',
        (session['user_id'],)
    ).fetchone()

    if not user or user['is_admin'] != 1:
        conn.close()
        return redirect(url_for('home'))

    status = request.form.get('status')
    admin_note = request.form.get('admin_note', '').strip()
    refund_amount = request.form.get('refund_amount', '0')

    allowed_statuses = [
        'Pending',
        'Under Review',
        'Approved',
        'Rejected',
        'Product Received',
        'Refund Processed',
        'Exchange Shipped'
    ]

    if status not in allowed_statuses:
        conn.close()
        return redirect(url_for('admin'))

    try:
        refund_amount = float(refund_amount)
        if refund_amount < 0:
            raise ValueError
    except ValueError:
        conn.close()
        return "Invalid refund amount."

    conn.execute("""
        UPDATE return_requests
        SET status = ?,
            admin_note = ?,
            refund_amount = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (status, admin_note, refund_amount, request_id))

    conn.commit()
    conn.close()

    return redirect(url_for('admin'))

@app.route('/search')
def search_products():
    query = request.args.get('q', '').strip()

    conn = get_db()

    products = conn.execute(
        "SELECT * FROM products WHERE name LIKE ? OR description LIKE ?",
        ('%' + query + '%', '%' + query + '%')
    ).fetchall()

    conn.close()

    return render_template(
        'products.html',
        products=products,
        category='Search Results'
    )

if __name__ == '__main__':
    app.run(debug=True)
