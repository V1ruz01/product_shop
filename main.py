import sqlite3
import datetime

class Store:
    def __init__(self):
        self.conn = sqlite3.connect('store.db')
        self.cursor = self.conn.cursor()
    
    def create_table(self):
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            category TEXT,
            PRICE REAL
            );
        """)
    
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            surname TEXT,
            email TEXT UNIQUE
            );
        """)
        
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id INTEGER,
            product_id INTEGER,
            quantity INTEGER,
            order_date TEXT,
            FOREIGN KEY (customer_id) REFERENCES customer(id),
            FOREIGN KEY (product_id) REFERENCES product(id)
            );
        """)

    def insert_simple_data(self):
        self.cursor.execute(
            "INSERT INTO products (name, category, price) VALUES (?, ?, ?)",
            ("Apple (0,8kg)", "Fruits", 1.5),
        )
    
        self.cursor.execute(
            "SELECT id FROM customers WHERE email = ?", ("ktototam@gmail.com",)
        )
        if not self.cursor.fetchall():
            self.cursor.execute(
                "INSERT INTO customers (name, surname, email) VALUES (?, ?, ?)",
                ('Ktoto', "Tam", "ktototam@gmail.com"),
            )
        
        self.cursor.execute(
            "INSERT INTO orders (customer_id, product_id, quantity, order_date) VALUES (?, ?, ?, ?)",
            (1, 1, 2, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )

        self.conn.execute(
            "INSERT INTO products (name, category, price) VALUES (?, ?, ?)",
            ("Banana (1kg)", "Vegetables", 3)
        )

        self.cursor.execute(
            "SELECT id FROM customers WHERE email = ?", ("chelovek11@gmail.com",)
        )
        if not self.cursor.fetchall():
            self.cursor.execute(
                "INSERT INTO customers (name, surname, email) VALUES (?, ?, ?)",
                ('Chelovek', "Humanov", "chelovek11@gmail.com"),
            )

        self.cursor.execute(
            "INSERT INTO orders (customer_id, product_id, quantity, order_date) VALUES (?, ?, ?, ?)",
            (1, 1, 2, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
        )
    
    def total_sales(self):
        result = self.cursor.execute(
            """
            SELECT SUM(p.price * o.quantity)
            FROM orders o
            JOIN products p ON o.product_id = p.id
            """
        ).fetchall()

        print(f'You need to pay ${result[0][0]}')
    
    def most_popular_category(self):
        result = self.cursor.execute("""
            SELECT p.category, COUNT(*) AS count
            FROM orders o
            JOIN products p ON o.product_id = p.id
            GROUP BY p.category
            ORDER BY count DESC
            LIMIT 1
                            
        """).fetchall()
        
        print(f'The Most Popular Category is {result[0][0]}')
    
    def insert_order(self, customer_id, order_id, quantity):
        order_date = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor.execute(
            "INSERT INTO orders (customer_id, order_id, quantity, order_date) VALUES (?, ?, ?, ?)",
        (customer_id, order_id, quantity, order_date)
            )
    
    def order_per_customer(self):
        result = self.cursor.execute(
            """
            SELECT c.name || ' ' || c.surname AS customer, COUNT(o.id) AS total_orders
            FROM customers c
            LEFT JOIN orders o ON c.id = o.customer_id
            GROUP BY c.id
            """
        ).fetchall()
        for row in result:
            print(f'{row[0]} - {row[1]} of orders')
    
    def average_order_value(self):
        result = self.cursor.execute(
            """
            SELECT AVG(p.price * o.quantity)
            FROM orders o
            JOIN products p ON o.product_id = p.id
            """
        ).fetchone()
        print(f'Average price: ${result[0]:.2f}')

    def products_per_category(self):
        result = self.cursor.execute(
            """
            SELECT category, COUNT(*) FROM products GROUP BY category
            """
        ).fetchall()
        for category, count in result:
            print(f'Category: {category} - {count} products in sale')
    
    
    def update_fruits_prices(self):
        self.cursor.execute(
            """
            UPDATE products SET price = price * 1.10 WHERE category = 'fruits'
            """
        )
        print("Fruit's prices became higher by 10%! :0")

    def run_client(self):
        while True:
            print("\n📋 --- MENU ---")
            print("1. ➕ Add a product")
            print("2. 👤 Add client")
            print("3. 🛒 Make an order")
            print("4. 💰 Show total price")
            print("5. 📦 Amount of orders by customer")
            print("6. 💸 Average total price")
            print("7. 🏆 The Most Popular category")
            print("8. 📊 Amount of products by category")
            print("9. 📈 Make prices higher by 10%")
            print("10. 💾 Save changes")
            print("0. 🚪 Leave")
        
            choice = input('Input number of an option: ')

            if choice == '1':
                name = input('Product name: ')
                category = input('Category (Fruits/Vegetables/Cinnamons): ').lower()
                price = float(input('Price (Input here a Valid price, please): '))

                self.cursor.execute(
                    "INSERT INTO products (name, category, price) VALUES (?, ?, ?)",
                (name, category, price)
                )

                print("Your product has been loaded to the order successfully!")
            
            elif choice == '2':
                first = input('Your Name: ')
                last = input('Your Surname: ')
                email = input('Your E-Mail: ')
                try:
                    self.cursor.execute(
                        "INSERT INTO customers (name, surname, email) VALUES (?, ?, ?)",
                        (first, last, email)
                    )

                    print('You has been added to the shop successfully')
                except sqlite3.IntegrityError:
                    print('This E-Mail already exist!')

            elif choice == '3':
                try:
                    cid = int(input('Client ID: '))
                    pid = int(input('Product ID: '))
                    qty = int(input('Quantity: '))

                    print('Order has been created successfully!')
                except Exception as e:
                    print('Your move causes this error:', e)
            
            elif choice == '4':
                self.total_sales()
            
            elif choice == '5':
                self.order_per_customer()
            
            elif choice == '6':
                self.average_order_value()
            
            elif choice == '7':
                self.most_popular_category()
            
            elif choice == '8':
                self.products_per_category() #how

            elif choice == '9':
                self.update_fruits_prices()
            
            elif choice == '10':
                self.conn.commit()
                print('Changes were saved!')
            
            elif choice == '0':
                print('You left.')
                break
            else:
                print("There's no command like this!")

if __name__ == '__main__':
    store = Store()
    store.create_table()
    store.insert_simple_data()
    store.run_client()

