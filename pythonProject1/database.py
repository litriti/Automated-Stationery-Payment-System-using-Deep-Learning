import sqlite3
import os

# Define path for the database directory and file
db_directory = r'D:\DoAnSIC\CV\pythonProject1'
db_file = 'product_data.db'
db_path = os.path.join(db_directory, db_file)

# Create the database directory if it does not exist
if not os.path.exists(db_directory):
    os.makedirs(db_directory)

# Connect to the SQLite database
connection = sqlite3.connect(db_path)

# # Function to create tables
def create_tables():
    with connection:
        # Create product table with id, name, price, and class_id starting from 0
        connection.execute("""
        CREATE TABLE IF NOT EXISTS product (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            price REAL NOT NULL,
            class_id INTEGER NOT NULL
        );
        """)

        # Insert a row with id 0, then delete it to start IDs from 0
        connection.execute("INSERT INTO product (id, name, price, class_id) VALUES (0, 'dummy', 0, 0);")
        connection.execute("DELETE FROM product WHERE id = 0;")
#
# Insert multiple products
def add_multiple_products(products):
    with connection:
        connection.executemany(
            "INSERT INTO product (name, price, class_id) VALUES (?, ?, ?);",
            products
        )
#
# Fetch all products
def get_all_products():
    cursor = connection.execute("SELECT * FROM product;")
    return cursor.fetchall()
#
# Close the database connection
def close_connection():
    connection.close()

def get_product_prices():
    connection = sqlite3.connect('product_data.db')
    cursor = connection.cursor()
    cursor.execute("SELECT name, price FROM product")
    product = cursor.fetchall()

    return {name: price for name, price in product}

def get_product_name():
    # Kết nối đến cơ sở dữ liệu
    connection = sqlite3.connect('../db/product_data.db')
    cursor = connection.cursor()

    # Thực thi câu truy vấn để lấy tên sản phẩm
    cursor.execute("SELECT name FROM product")

    # Lấy tất cả các tên sản phẩm
    product_names = cursor.fetchall()

    # Chuyển đổi thành danh sách tên sản phẩm (lọc lấy phần tử đầu tiên của mỗi tuple)
    return [name[0] for name in product_names]

# Main function

# def main():
#     model_path = ("")
#     yolo_detector = YOLOModel(model_path, conf_thres=0.5, iou_thres=0.6)

def main():

    # Create tables if they don't exist
    create_tables()

    # Dictionary of products with prices in VND and class_id starting from 0
    product_prices = {
        'PENCILS': (4000, 0),
        'RULER': (12000, 1),
        'ERASER': (4000, 2),
        'SCISSOR': (25000, 3),
        'PAPERCUTTER': (40000, 4),
        'CALCULATOR': (80000, 5),
        'GLUESTICK': (10000, 6),
        'SHARPENER': (6000, 7),
        'PEN': (10000, 8),
        'STAPLER': (35000, 9),
        'A6NOTEBOOK': (20000, 10),
        'BALLPOINTPEN': (5000, 11),
        'STICKYNOTE': (15000, 12),
    }
    #
    # Create a list of tuples (name, price, class_id) for each product
    products_to_add = [(name, price, class_id) for name, (price, class_id) in product_prices.items()]

    # Add multiple products to the database
    add_multiple_products(products_to_add)

    # Fetch and print all products
    products = get_all_products()
    if products:
        print("All products in the database:")
        for product in products:
            print(product)
    else:
        print("No products found in the database.")

    # Close the connection
    close_connection()




if __name__ == "__main__":
    main()


