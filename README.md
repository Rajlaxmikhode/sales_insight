
# Sales Insight – Sales and Inventory Management System

## Project Overview
Sales Insight is a simple Sales and Inventory Management System designed to help small business owners manage products, customers, and sales records efficiently.

It tracks inventory, records customer purchases, automatically updates stock after each sale, and provides revenue insights across different time periods.

## Features

- **Sales Dashboard:** Displays daily, weekly, monthly, and yearly sales revenue.
- **Customer Management:** Add and maintain customer information.
- **Product Management:** Add new products with category, price, and opening stock.
- **Stock Management:** Update the available quantity of existing products.
- **Sales Recording:** Record customer purchases and automatically reduce product stock.
- **Sales History:** View previous transactions with customer and product details.
- **Stock Validation:** Prevents sales when the available quantity is insufficient.

## Technologies Used

- Python
- MySQL
- HTML
- CSS
- mysql-connector-python
- python-dotenv

## Project Structure

    sales_insight/
    │
    ├── app.py
    ├── index.html
    ├── style.css
    ├── .env
    └── README.md

## Installation and Setup

### 1. Clone the Repository

    git clone https://github.com/Rajlaxmikhode/sales_insight.git

### 2. Install Required Libraries

    pip install mysql-connector-python python-dotenv

### 3. Database Configuration

Create a MySQL database named `sales_insight` and configure the required customer, product, and sales tables.

### 4. Configure Environment Variables

Create a `.env` file in the project folder and add your database credentials.

    DB_HOST=localhost
    DB_USER=root
    DB_PASSWORD=your_mysql_password
    DB_NAME=sales_insight

Replace the password with your MySQL password.

### 5. Run the Application

    py app.py

Open your browser and visit:

    http://localhost:8000

## How It Works

1. Add customer details to maintain customer records.
2. Add products with their prices and opening stock.
3. Update stock when inventory quantities change.
4. Record sales by selecting a customer and product.
5. The system checks stock availability before recording a sale.
6. Available stock is automatically reduced after each successful sale.
7. The dashboard displays revenue insights and previous sales records.

## Learning Outcomes

- Gained practical experience in Python and MySQL integration.
- Learned database operations and data management.
- Understood HTTP GET and POST request handling.
- Practiced connecting frontend forms with backend logic.
- Implemented inventory management and sales calculations.
- Worked with relational databases and foreign keys.

## Future Enhancements

- Profit and expense tracking.
- Sales performance charts.
- Date-based sales reports.
- Product-wise sales analysis.
- Export sales reports.

## Author

**Rajlaxmi Khode**

