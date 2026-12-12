
import streamlit as st
import pandas as pd
import os

# -----------------------------
# PAGE CONFIGURATION
# -----------------------------

st.set_page_config(
    page_title="Home Food Inventory",
    page_icon="🥬",
    layout="wide"
)

st.title("🥬 Home Food Inventory")
st.write("Keep track of the food and ingredients available at home.")

# -----------------------------
# DATA STORAGE
# -----------------------------

FILE = "inventory.csv"

CATEGORIES = [
    "Grains & Rice",
    "Meat & Seafood",
    "Vegetables",
    "Fruits",
    "Dairy & Eggs",
    "Canned Goods",
    "Condiments & Sauces",
    "Baking Ingredients",
    "Snacks & Beverages",
    "Others"
]

def load_data():
    if os.path.exists(FILE):
        return pd.read_csv(FILE)

    return pd.DataFrame(
        columns=["Food Name", "Category", "Quantity"]
    )

def save_data(data):
    data.to_csv(FILE, index=False)

if "inventory" not in st.session_state:
    st.session_state.inventory = load_data()

inventory = st.session_state.inventory

# -----------------------------
# DASHBOARD
# -----------------------------

total_items = len(inventory)
in_stock = (
    pd.to_numeric(inventory["Quantity"], errors="coerce").fillna(0) > 0
).sum()
out_of_stock = total_items - in_stock

col1, col2, col3 = st.columns(3)

col1.metric("Total Food Items", total_items)
col2.metric("In Stock", int(in_stock))
col3.metric("Out of Stock", int(out_of_stock))

st.divider()

# -----------------------------
# SEARCH ENGINE
# -----------------------------

st.subheader("🔎 Search Food Inventory")

search = st.text_input(
    "Search for a food or ingredient",
    placeholder="e.g. Rice, Flour, Eggs..."
)

if search:
    results = inventory[
        inventory["Food Name"].str.contains(
            search, case=False, na=False
        )
    ]

    if results.empty:
        st.warning("This item is not listed in your inventory.")
    else:
        for _, item in results.iterrows():
            quantity = float(item["Quantity"])

            if quantity > 0:
                st.success(
                    f'{item["Food Name"]}: AVAILABLE '
                    f'(Quantity: {quantity:g})'
                )
            else:
                st.error(
                    f'{item["Food Name"]}: OUT OF STOCK'
                )

st.divider()

# -----------------------------
# INVENTORY LIST
# -----------------------------

st.subheader("📦 Food Stocks")

selected_category = st.selectbox(
    "Filter by category",
    ["All Categories"] + CATEGORIES
)

filtered = inventory.copy()

if selected_category != "All Categories":
    filtered = filtered[
        filtered["Category"] == selected_category
    ]

if not filtered.empty:
    display = filtered.copy()

    display["Status"] = display["Quantity"].apply(
        lambda q: "In Stock" if q > 0 else "Out of Stock"
    )

    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No food items found.")

st.divider()

# -----------------------------
# ADD FOOD ITEM
# -----------------------------

st.subheader("➕ Add Food Item")

with st.form("add_form", clear_on_submit=True):
    name = st.text_input("Food Name")
    category = st.selectbox("Category", CATEGORIES)
    quantity = st.number_input(
        "Quantity",
        min_value=0,
        step=1
    )

    add_button = st.form_submit_button("Add Item")

    if add_button:
        if not name.strip():
            st.error("Please enter a food name.")
        elif name.strip().casefold() in inventory["Food Name"].str.strip().str.casefold().values:
            st.error("This food item already exists.")
        else:
            new_item = pd.DataFrame([{
                "Food Name": name.strip(),
                "Category": category,
                "Quantity": quantity
            }])

            st.session_state.inventory = pd.concat(
                [inventory, new_item],
                ignore_index=True
            )

            save_data(st.session_state.inventory)
            st.success(f"{name} added successfully!")
            st.rerun()

st.divider()

# -----------------------------
# EDIT FOOD ITEM
# -----------------------------

st.subheader("✏️ Edit Food Item")

if not inventory.empty:
    selected_item = st.selectbox(
        "Select item to edit",
        inventory["Food Name"].tolist(),
        key="edit_item"
    )

    item_index = inventory.index[
        inventory["Food Name"] == selected_item
    ][0]

    current = inventory.loc[item_index]

    with st.form("edit_form"):
        edited_name = st.text_input(
            "Food Name",
            value=current["Food Name"]
        )

        edited_category = st.selectbox(
            "Category",
            CATEGORIES,
            index=CATEGORIES.index(current["Category"])
        )

        edited_quantity = st.number_input(
            "Quantity",
            min_value=0,
            step=1,
            value=int(current["Quantity"])
        )

        edit_button = st.form_submit_button("Save Changes")

        if edit_button:
            if not edited_name.strip():
                st.error("Food name cannot be empty.")
            else:
                duplicate = (
                    inventory["Food Name"].str.strip().str.casefold()
                    == edited_name.strip().casefold()
                ) & (inventory.index != item_index)

                if duplicate.any():
                    st.error("Another item already has that name.")
                else:
                    st.session_state.inventory.loc[item_index] = [
                        edited_name.strip(),
                        edited_category,
                        edited_quantity
                    ]

                    save_data(st.session_state.inventory)
                    st.success("Item updated!")
                    st.rerun()

    # -----------------------------
    # DELETE FOOD ITEM
    # -----------------------------

    st.subheader("🗑️ Delete Food Item")

    if st.button("Delete Selected Item", type="secondary"):
        st.session_state.inventory = (
            inventory.drop(index=item_index).reset_index(drop=True)
        )

        save_data(st.session_state.inventory)
        st.success("Item deleted!")
        st.rerun()

else:
    st.info("Add your first food item to get started.")

