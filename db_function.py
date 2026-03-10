import mysql.connector
import pandas as pd

def connect_to_db():
    return mysql.connector.connect(
    host='localhost',
    user='root',
    password='Beniwal28',
    database='Inventory')

def get_basic_info(cursor):
    queries={
        "Total Suppliers":
        "Select count(supplier_id) as Total_Suppliers from suppliers;",
        "Total Products":
        "Select count(product_id) as Total_Products from products;",
        "Total Categories":
        "Select count(Distinct category) as Total_Categories from products;",
        "Total Sales of last 12 months":
        """select round(sum(abs(se.change_quantity)*p.price),2) as Total_Sales_of_12_Months
        from products p
        join stock_entries se on p.product_id=se.product_id where change_type="Sale"
        and se.entry_date>=(Select date_sub(Max(entry_date),interval 12 Month) from stock_entries);
        """,
        "Total Restock of last 12 months":
        """select round(sum(abs(se.change_quantity)*p.price),2) as Total_Restock_value_of_12_Months
        from products p
        join stock_entries se on p.product_id=se.product_id where change_type="Restock"
        and se.entry_date>=(Select date_sub(Max(entry_date),interval 12 Month) from stock_entries);
        """,
        "below reorder & No Pending status":
        '''select count(*) from products p where p.stock_quantity<p.reorder_level and product_id Not in
        (
        Select distinct product_id from reorders where status='Pending'
        );'''
        }
    result={}
    for label, query in queries.items():
        cursor.execute(query)
        row=cursor.fetchone()
        result[label]=list(row.values())[0]
    return result


def get_additional_tables(cursor):
    queries={
        "Suppliers and their Contact Details":
        """Select
        supplier_name, contact_name, email, phone
        from suppliers;""",

        "products with their supplier and current Stock":
        """Select p.product_id, p.product_name, s.supplier_name, p.stock_quantity
        from products p
        join suppliers s on p.supplier_id=s.supplier_id
        order by product_name ASC;""",

        "Product needs to be Reorder":
        """Select product_id, product_name, stock_quantity, reorder_level
        from products
        where stock_quantity < reorder_level;"""
    }
    tables={}
    for label,data in queries.items():
        cursor.execute(data)
        tables[label]=list(cursor.fetchall())
    return tables

def add_New_product_manual_ID(db,cursor, p_name, p_category, p_price, p_stock, p_reorder_level,p_supplier):
    proce_call="call AddNewProductManualID(%s,%s,%s,%s,%s,%s)"
    params=(p_name, p_category, p_price, p_stock, p_reorder_level, p_supplier)
    cursor.execute(proce_call,params)
    db.commit()

def get_categories(cursor):
    cursor.execute("Select distinct category from products order by category ASC")
    rows=cursor.fetchall()
    return [row["category"] for row in rows]

def get_supplier(cursor):
    cursor.execute("Select distinct supplier_id, supplier_name from suppliers order by supplier_name ASC")
    return cursor.fetchall()

def get_all_products(cursor):
    cursor.execute("select product_id, product_name from products order by product_name ASC")
    return cursor.fetchall()

def get_product_history(cursor, product_id):
    query="Select * from Product_Inventory_History where product_id= %s order by Record_date"
    cursor.execute(query, (product_id,))
    return cursor.fetchall()

def place_reorder(cursor,db ,product_id, reorder_quantity):
    query="""
        insert into reorders(reorder_id, product_id, reorder_quantity, reorder_date, status)
        select max(reorder_id)+1, 
        %s,
        %s, 
        curdate(), 
        "Received" 
        from reorders;   
    """
    cursor.execute(query,(product_id, reorder_quantity))
    db.commit()

def get_pending_orders(cursor):
    cursor.execute("""
    Select r.reorder_id, p.product_name
    from reorders r
    join products p on p.product_id=r.product_id
    """)
    return cursor.fetchall()

def mark_reorder_as_received(cursor, db, reorder_id):
    cursor.callproc("Mark_Reorder_As_Received",[reorder_id])
    db.commit()