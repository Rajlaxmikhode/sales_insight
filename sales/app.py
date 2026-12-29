
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs
from html import escape
import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()


# Connect to MySQL
def connect_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "sales_insight")
    )


# Convert database rows into HTML table rows
def make_table(rows):
    result = ""

    for row in rows:
        result += "<tr>"
        for value in row:
            result += "<td>" + escape(str(value)) + "</td>"
        result += "</tr>"

    return result


# Create dropdown options
def make_options(rows):
    result = ""

    for row in rows:
        result += f'<option value="{row[0]}">{escape(str(row[1]))}</option>'

    return result


class App(BaseHTTPRequestHandler):

    # Display the dashboard
    def do_GET(self):

        if self.path == "/style.css":
            with open("style.css", "rb") as file:
                self.send_response(200)
                self.end_headers()
                self.wfile.write(file.read())
            return

        db = connect_db()
        cur = db.cursor()

        # Get customers
        cur.execute("SELECT id, name, phone, city FROM customers")
        customers = cur.fetchall()

        # Get products
        cur.execute("SELECT id, name, category, price, stock FROM products")
        products = cur.fetchall()

        # Get sales history
        cur.execute("""
            SELECT c.name, p.name, s.quantity,
                   s.quantity * p.price, s.sale_date
            FROM sales s
            JOIN customers c ON s.customer_id = c.id
            JOIN products p ON s.product_id = p.id
            ORDER BY s.sale_date DESC
        """)
        sales = cur.fetchall()

        # Calculate revenue
        cur.execute("""
            SELECT
            COALESCE(SUM(CASE WHEN DATE(s.sale_date) = CURDATE()
                THEN s.quantity * p.price ELSE 0 END), 0),

            COALESCE(SUM(CASE WHEN YEARWEEK(s.sale_date, 1) =
                YEARWEEK(CURDATE(), 1)
                THEN s.quantity * p.price ELSE 0 END), 0),

            COALESCE(SUM(CASE WHEN MONTH(s.sale_date) = MONTH(CURDATE())
                AND YEAR(s.sale_date) = YEAR(CURDATE())
                THEN s.quantity * p.price ELSE 0 END), 0),

            COALESCE(SUM(CASE WHEN YEAR(s.sale_date) = YEAR(CURDATE())
                THEN s.quantity * p.price ELSE 0 END), 0)

            FROM sales s
            JOIN products p ON s.product_id = p.id
        """)

        daily, weekly, monthly, yearly = cur.fetchone()

        # Count orders and customers
        cur.execute("SELECT COUNT(*) FROM sales")
        orders = cur.fetchone()[0]

        cur.execute("SELECT COUNT(*) FROM customers")
        total_customers = cur.fetchone()[0]

        # Create dropdowns
        product_options = make_options(products)
        customer_options = make_options(
            [(row[0], row[1]) for row in customers]
        )

        db.close()

        # Open HTML file
        with open("index.html", "r", encoding="utf-8") as file:
            page = file.read()

        # Replace HTML placeholders
        values = {
            "{{DAILY}}": f"₹{daily:.2f}",
            "{{WEEKLY}}": f"₹{weekly:.2f}",
            "{{MONTHLY}}": f"₹{monthly:.2f}",
            "{{YEARLY}}": f"₹{yearly:.2f}",
            "{{ORDERS}}": str(orders),
            "{{CUSTOMER_COUNT}}": str(total_customers),
            "{{PRODUCT_OPTIONS}}": product_options,
            "{{CUSTOMER_OPTIONS}}": customer_options,
            "{{CUSTOMER_ROWS}}": make_table(customers),
            "{{PRODUCT_ROWS}}": make_table(products),
            "{{SALES_ROWS}}": make_table(sales)
        }

        for key, value in values.items():
            page = page.replace(key, value)

        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(page.encode("utf-8"))

    # Handle form submissions
    def do_POST(self):

        db = connect_db()
        cur = db.cursor()

        try:
            length = int(self.headers["Content-Length"])
            form = parse_qs(self.rfile.read(length).decode())

            action = form["action"][0]

            # Add customer
            if action == "add_customer":

                name = form["name"][0].strip()
                phone = form["phone"][0].strip()
                city = form["city"][0].strip()

                if not name or not phone.isdigit() or len(phone) != 10:
                    raise ValueError("Enter valid customer details.")

                cur.execute("""
                    INSERT INTO customers(name, phone, city)
                    VALUES(%s, %s, %s)
                """, (name, phone, city))

            # Add new product
            elif action == "add_product":

                name = form["product_name"][0].strip()
                category = form["category"][0].strip()
                price = float(form["price"][0])
                stock = int(form["stock"][0])

                if not name or not category or price <= 0 or stock <= 0:
                    raise ValueError("Enter valid product details.")

                cur.execute(
                    "SELECT id FROM products WHERE LOWER(name)=LOWER(%s)",
                    (name,)
                )

                if cur.fetchone():
                    raise ValueError("Product already exists.")

                cur.execute("""
                    INSERT INTO products(name, category, price, stock)
                    VALUES(%s, %s, %s, %s)
                """, (name, category, price, stock))

            # Update stock
            elif action == "update_stock":

                product_id = int(form["product_id"][0])
                stock = int(form["new_stock"][0])

                if stock < 0:
                    raise ValueError("Stock cannot be negative.")

                cur.execute(
                    "SELECT id FROM products WHERE id=%s",
                    (product_id,)
                )

                if not cur.fetchone():
                    raise ValueError("Product not found.")

                cur.execute(
                    "UPDATE products SET stock=%s WHERE id=%s",
                    (stock, product_id)
                )

            # Record a sale
            elif action == "add_sale":

                customer_id = int(form["customer_id"][0])
                product_id = int(form["product_id"][0])
                quantity = int(form["quantity"][0])

                if quantity <= 0:
                    raise ValueError("Enter a valid quantity.")

                cur.execute(
                    "SELECT stock FROM products WHERE id=%s",
                    (product_id,)
                )

                product = cur.fetchone()

                if not product or product[0] < quantity:
                    raise ValueError("Insufficient stock.")

                cur.execute("""
                    INSERT INTO sales(customer_id, product_id, quantity, sale_date)
                    VALUES(%s, %s, %s, NOW())
                """, (customer_id, product_id, quantity))

                cur.execute(
                    "UPDATE products SET stock=stock-%s WHERE id=%s",
                    (quantity, product_id)
                )

            db.commit()

            self.send_response(303)
            self.send_header("Location", "/")
            self.end_headers()

        except Exception as error:
            db.rollback()
            self.send_error(400, str(error))

        finally:
            db.close()


print("Sales Insight running at http://localhost:8000")
HTTPServer(("localhost", 8000), App).serve_forever()
