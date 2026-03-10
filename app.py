import pandas as pd
import streamlit as st
from pygments.lexers import q
from db_function import(
connect_to_db,
get_basic_info,
get_additional_tables,
get_categories,
get_supplier,
add_New_product_manual_ID,
get_all_products,
get_product_history,
place_reorder,
get_pending_orders,
mark_reorder_as_received
)

# SideBar
st.sidebar.title("Inventory Management Dashboard")
options=st.sidebar.radio("Select Options: ",["Basic Operations", "Operational Tasks"])


# MainBar
st.title("Inventory & Supply Chain Dashboard")
db=connect_to_db()
cursor=db.cursor(dictionary=True)

# ---------------------Basic Information Page -----------------------------------

if options== "Basic Operations":
    st.header("Basic Metrics")

#     Basic Information from DB
    basic_info=get_basic_info(cursor)

    cols= st.columns(3)
    keys=list(basic_info.keys())

    for i in range(3):
        cols[i].metric(label=keys[i],value=basic_info[keys[i]])

    cols= st.columns(3)
    for i in range(3,6):
        cols[i-3].metric(label=keys[i],value=basic_info[keys[i]])

    st.divider()

    # fetch and display detailed tables
    tables=get_additional_tables(cursor)
    for label, query in tables.items():
        st.header(label)
        df=pd.DataFrame(query)
        st.dataframe(df)
        st.divider()

elif options== "Operational Tasks":
    st.header("Operational Tasks")
    Selected_Task=st.selectbox("Choose the Task:",["Add New Product", "Product History", "Place Reorder","Recieve Orders"])
    if Selected_Task=="Add New Product":
        st.subheader("Add New Product")
        categories= get_categories(cursor)
        suppliers=get_supplier(cursor)

        with st.form("Product form:"):
            product_name=st.text_input("Enter Product Name:")
            product_category=st.selectbox("Select Product Categories",categories)
            product_price=st.number_input("Enter Product Price:")
            product_stock=st.number_input("Enter Product Stock:")
            product_reorder_level=st.number_input("Enter Product Reorder Level:")

            supplier_ids=[s["supplier_id"] for s in suppliers]
            supplier_names=[s['supplier_name'] for s in suppliers]

            supplier_id=st.selectbox(
                "Supplier",
                options=supplier_ids,
                format_func=lambda x: supplier_names[supplier_ids.index(x)]
            )
            submitted=st.form_submit_button("Add Product")
            if submitted:
                if not product_name:
                    st.error("Product Name is required")
                else:
                    try:
                        add_New_product_manual_ID(db,
                                                  cursor,
                                                  product_name,
                                                  product_category,
                                                  product_price,
                                                  product_stock,
                                                  product_reorder_level,
                                                  supplier_id,
                                                  )
                        st.success(f"Product{product_name} added successfully")
                    except Exception as e:
                            st.error(f"Error adding product: {e}")


    # ----------------------------- PRODUCT HISTORY ------------------------------------------------
    if Selected_Task=="Product History":
        st.header("Product Inventory History")
        products=get_all_products(cursor)
        product_names=[p["product_name"] for p in products]
        product_ids=[p["product_id"] for p in products]

        selected_product_name=st.selectbox("Select a Product:", options=product_names)
        if selected_product_name:
            selected_product_id=product_ids[product_names.index(selected_product_name)]
            history_data=get_product_history(cursor,selected_product_id)

            if history_data:
                pd.DataFrame(history_data)
                st.dataframe(history_data)
            else:
                st.info("No History data found for the Selected Product")


# ------------------------------------------- PLACE ORDER --------------------------------------------


    if Selected_Task=="Place Reorder":
        st.header("Place an Reorder")

        products=get_all_products(cursor)
        product_names=[s["product_name"] for s in products]
        product_ids=[p["product_id"] for p in products]
        selected_product_name=st.selectbox("Select a Product:", options=product_names)
        reorder_qty=st.number_input("Enter Reorder Qty:", min_value=1, step=1)

        if st.button("Place Reorder"):
            if not selected_product_name:
                st.error("Product Name is required")
            elif reorder_qty<=0:
                st.error("Reorder Qty is required")
            else:
                selected_product_id = product_ids[product_names.index(selected_product_name)]
                try:
                    place_reorder(cursor, db, selected_product_id, reorder_qty)
                    st.success(f"Product{selected_product_name} placed successfully")
                except Exception as e:
                    st.error(f"Error placing reorder: {e}")


# ------------------------------------- RECEIVING AN ORDER ------------------------------------
    if Selected_Task=="Recieve Orders":
        st.header("Mark Reorder as Received")
        pending_reorder=get_pending_orders(cursor)
        if not pending_reorder:
            st.info("No pending reorders found for the Selected Product")
        else:
            reorder_ids=[r["reorder_id"] for r in pending_reorder]
            reorder_labels=[f"ID {r['reorder_id']} - {r['product_name']}" for r in pending_reorder]

            selected_labels=st.selectbox("Select Reorder:", options=reorder_labels)
            if selected_labels:
                selected_reorder_id=reorder_ids[reorder_labels.index(selected_labels)]
                if st.button("Mark Reorder as Received"):
                    try:
                        mark_reorder_as_received(cursor, db, selected_reorder_id)
                        st.success(f"Product{selected_reorder_id} marked successfully")
                    except Exception as e:
                        st.error(f"Error marking reorder: {e}")

