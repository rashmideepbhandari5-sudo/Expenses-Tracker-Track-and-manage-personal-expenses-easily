import sqlite3


def connect_db(db_name="shop.db"):
    return sqlite3.connect(db_name)


def create_items_table():
    con = connect_db()
    cur = con.cursor()

    try:
        cur.execute(
            """
            CREATE TABLE items (
                item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                price REAL NOT NULL,
                discount REAL DEFAULT 0,
                quantity INTEGER NOT NULL,
                description TEXT
            )
        """
        )
        con.commit()
        print("Items table created successfully.")
    except sqlite3.OperationalError:
        print("Items table already exists.")
    finally:
        con.close()


def create_users_table():
    try:
        with connect_db() as con:
            cur = con.cursor()
            cur.execute(
                """
                CREATE TABLE users (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fullname TEXT NOT NULL,
                    password TEXT NOT NULL,
                    email TEXT NOT NULL UNIQUE
                )
            """
            )
            print("Users table created successfully.")
    except sqlite3.OperationalError:
        print("Users table already exists.")


def create_sales_table():
    con = connect_db()
    cur = con.cursor()

    try:
        cur.execute(
            """
            CREATE TABLE sales (
                sale_id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_id INTEGER NOT NULL,
                quantity_sold INTEGER NOT NULL,
                total_price REAL NOT NULL,
                sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (item_id) REFERENCES items(item_id)
            )
        """
        )
        con.commit()
        print("Sales table created successfully.")
    except sqlite3.OperationalError:
        print("Sales table already exists.")
    finally:
        con.close()


def insert_into_db(table, data):
    try:
        columns = ", ".join(data.keys())
        placeholders = ", ".join(["?"] * len(data))
        query = f"INSERT INTO {table} ({columns}) VALUES ({placeholders})"

        with connect_db() as con:
            cur = con.cursor()
            cur.execute(query, tuple(data.values()))
            return {"status": "success", "message": "Data inserted successfully"}

    except sqlite3.Error as e:
        return {"status": "error", "message": str(e)}


def check_user_exists(email):
    try:
        with connect_db() as con:
            cur = con.cursor()
            cur.execute("SELECT * FROM users WHERE email = ?", (email,))
            user = cur.fetchone()
            if user:
                return True
            return False
    except sqlite3.Error as e:
        return {"status": "error", "message": str(e)}


def is_user_not_exists(email):
    try:
        with connect_db() as con:
            cur = con.cursor()
            cur.execute("SELECT * FROM users WHERE email = ?", (email,))
            user = cur.fetchone()
            if user:
                return False
            return True
    except sqlite3.Error as e:
        return {"status": "error", "message": str(e)}


def get_user_password(email):
    try:
        with connect_db() as con:
            cur = con.cursor()
            cur.execute("SELECT password FROM users WHERE email = ?", (email,))
            result = cur.fetchone()
            if result:
                return result[0]
            return None
    except sqlite3.Error as e:
        return {"status": "error", "message": str(e)}


def insert_item(formdata):
    try:
        with connect_db() as con:
            cur = con.cursor()
            cur.execute(
                """INSERT INTO items (name, category, price, discount, quantity, description)
                              VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    formdata["name"],
                    formdata["category"],
                    formdata["price"],
                    formdata.get("discount", 0),
                    formdata["quantity"],
                    formdata.get("description", ""),
                ),
            )
            con.commit()
            return {"status": "success", "message": "Product inserted successfully"}
    except sqlite3.Error as e:
        return {"status": "error", "message": str(e)}


def read_item():
    try:
        with connect_db() as con:
            cur = con.cursor()
            cur.execute("""SELECT * FROM items""")
            rows = cur.fetchall()
            return {"status": "success", "data": rows}
    except sqlite3.Error as e:
        return {"status": "error", "message": str(e)}


def check_item_exist(item_name):
    """Check if an item with the given name already exists"""
    try:
        with connect_db() as con:
            cur = con.cursor()
            cur.execute("SELECT * FROM items WHERE name = ?", (item_name,))
            item = cur.fetchone()
            if item:
                return True
            return False
    except sqlite3.Error as e:
        print(f"Error: {e}")
        return False


def delete_item(itemid):
    try:
        with connect_db() as con:
            cur = con.cursor()
            cur.execute("DELETE FROM items WHERE item_id = ?", (itemid,))
            con.commit()
            return True
    except sqlite3.Error as e:
        print(f"Error: {e}")
        return False


def update_item(item_id, discount, quantity=None):
    try:
        with connect_db() as con:
            cur = con.cursor()
            if quantity is not None:
                cur.execute(
                    "UPDATE items SET discount=?, quantity=? WHERE item_id=?",
                    (float(discount), int(quantity), int(item_id)),
                )
            else:
                cur.execute(
                    "UPDATE items SET discount=? WHERE item_id=?",
                    (float(discount), int(item_id)),
                )
            con.commit()
            return True
    except sqlite3.Error as e:
        print(f"Error: {e}")
        return False


def sell_item(item_id, quantity_sold, total_price):
    """Reduce item stock and record the sale in the sales table."""
    try:
        with connect_db() as con:
            cur = con.cursor()
            # Update the item quantity
            cur.execute(
                "UPDATE items SET quantity = quantity - ? WHERE item_id = ? AND quantity >= ?",
                (quantity_sold, item_id, quantity_sold),
            )
            if cur.rowcount == 0:
                return {"status": "error", "message": "Not enough stock available"}

            # Insert sale record
            cur.execute(
                "INSERT INTO sales (item_id, quantity_sold, total_price) VALUES (?, ?, ?)",
                (item_id, quantity_sold, total_price),
            )
            con.commit()
            return {"status": "success", "message": "Sale recorded successfully"}
    except sqlite3.Error as e:
        print(f"Error: {e}")
        return {"status": "error", "message": str(e)}


def get_monthly_sales_stats():
    """Return total sales revenue and total items sold for the current month."""
    try:
        with connect_db() as con:
            cur = con.cursor()
            cur.execute(
                """
                SELECT
                    COALESCE(SUM(total_price), 0) as total_revenue,
                    COALESCE(SUM(quantity_sold), 0) as items_sold
                FROM sales
                WHERE strftime('%Y-%m', sale_date) = strftime('%Y-%m', 'now')
                """
            )
            row = cur.fetchone()
            return {"total_revenue": row[0], "items_sold": row[1]}
    except sqlite3.Error as e:
        print(f"Error: {e}")
        return {"total_revenue": 0, "items_sold": 0}


def get_inventory_status():
    """Return counts of items by stock status (In Stock vs Low Stock vs Out of Stock)."""
    try:
        with connect_db() as con:
            cur = con.cursor()
            cur.execute(
                """
                SELECT
                    SUM(CASE WHEN quantity > 5 THEN 1 ELSE 0 END) as in_stock,
                    SUM(CASE WHEN quantity BETWEEN 1 AND 5 THEN 1 ELSE 0 END) as low_stock,
                    SUM(CASE WHEN quantity = 0 THEN 1 ELSE 0 END) as out_of_stock
                FROM items
                """
            )
            row = cur.fetchone()
            statuses = []
            counts = []
            if row[0] and row[0] > 0:
                statuses.append("In Stock")
                counts.append(row[0])
            if row[1] and row[1] > 0:
                statuses.append("Low Stock")
                counts.append(row[1])
            if row[2] and row[2] > 0:
                statuses.append("Out of Stock")
                counts.append(row[2])
            if not statuses:
                statuses = ["No Items"]
                counts = [1]
            return {"statuses": statuses, "counts": counts}
    except sqlite3.Error as e:
        print(f"Error: {e}")
        return {"statuses": ["No Items"], "counts": [1]}


def get_item_quantities():
    """Return item names and their current quantities for bar chart."""
    try:
        with connect_db() as con:
            cur = con.cursor()
            cur.execute("SELECT name, quantity FROM items ORDER BY quantity DESC")
            rows = cur.fetchall()
            names = [row[0] for row in rows] if rows else []
            quantities = [row[1] for row in rows] if rows else []
            return {"names": names, "quantities": quantities}
    except sqlite3.Error as e:
        print(f"Error: {e}")
        return {"names": [], "quantities": []}


def get_monthly_sales_details():
    """Return detailed list of all sales for the current month with item names."""
    try:
        with connect_db() as con:
            cur = con.cursor()
            cur.execute(
                """
                SELECT s.sale_id, i.name, i.category, s.quantity_sold,
                       i.price, i.discount, s.total_price, s.sale_date
                FROM sales s
                JOIN items i ON s.item_id = i.item_id
                WHERE strftime('%Y-%m', s.sale_date) = strftime('%Y-%m', 'now')
                ORDER BY s.sale_date DESC
                """
            )
            rows = cur.fetchall()
            return {"status": "success", "data": rows}
    except sqlite3.Error as e:
        print(f"Error: {e}")
        return {"status": "error", "data": []}


# database initialization
connect_db()
# table creation
create_items_table()
create_users_table()
create_sales_table()
