
import os
import pandas as pd
import streamlit as st

# -----------------------------
# PAGE CONFIGURATION
# -----------------------------
st.set_page_config(
    page_title="Home Food Inventory",
    page_icon="🥬",
    layout="wide",
)

FILE = "inventory.csv"

CATEGORIES = [
    "Seasonings & Spices",
    "Baking Ingredients & Sweeteners",
    "Noodles, Pasta & Sauces",
    "Canned Goods",
    "Condiments & Cooking Ingredients",
    "Baking Mixes & Other Ingredients",
    "Coffee & Beverages",
]

COLUMNS = ["Food Name", "Category", "Quantity", "Expiration Date"]


# -----------------------------
# CUSTOM STYLING
# -----------------------------
st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,800;9..144,900&family=Space+Mono:wght@400;700&display=swap');

        :root {
            --bg-cream: #FFF2E1;
            --cobalt: #2A48A8;
            --periwinkle: #9598FF;
            --mint-card: #D8E7E7;
            --ink: #111111;
        }

        .stApp,
        [data-testid="stAppViewContainer"] {
            background-color: var(--bg-cream);
            color: var(--ink);
            font-family: 'Space Mono', monospace;
        }

        .block-container {
            max-width: 980px;
            padding-top: 2.2rem;
            padding-bottom: 4rem;
        }

        .hero-wrap {
            text-align: center;
            margin-bottom: 1.8rem;
        }

        .hero-title {
            font-family: 'Fraunces', Georgia, serif;
            font-weight: 900;
            font-size: clamp(2.4rem, 5.2vw, 4.1rem);
            line-height: 1.05;
            color: var(--cobalt);
            margin-bottom: 0.45rem;
        }

        .hero-subtitle {
            font-family: 'Space Mono', monospace;
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.14em;
            color: var(--ink);
        }

        .category-heading {
            font-family: 'Fraunces', Georgia, serif;
            font-weight: 800;
            font-size: clamp(1.55rem, 2.8vw, 2.1rem);
            color: var(--cobalt);
            margin: 1.6rem 0 0.65rem 0.15rem;
        }

        .inventory-card {
            background-color: var(--mint-card);
            border-radius: 22px;
            padding: 1rem 1.2rem;
            margin-bottom: 0.5rem;
        }

        .table-header {
            font-family: 'Space Mono', monospace;
            font-weight: 700;
            font-size: 0.72rem;
            text-align: center;
            border-bottom: 2px solid #222;
            padding-bottom: 0.65rem;
        }

        .inventory-row {
            font-family: 'Space Mono', monospace;
            font-size: 0.75rem;
            padding-top: 0.7rem;
            padding-bottom: 0.7rem;
            border-bottom: 1px solid rgba(0,0,0,0.2);
        }

        div[data-testid="stTextInput"] input {
            font-family: 'Space Mono', monospace;
        }

        div[data-testid="stButton"] > button {
            background: transparent;
            border: none;
            box-shadow: none;
            color: var(--ink);
            font-family: 'Space Mono', monospace;
            font-size: 0.75rem;
            font-weight: 700;
            letter-spacing: 0.04em;
        }

        div[data-testid="stButton"] > button:hover {
            color: var(--cobalt);
            background: transparent;
        }

        div[data-testid="stFormSubmitButton"] > button {
            background-color: var(--cobalt);
            color: white;
            border: none;
            border-radius: 10px;
            font-family: 'Space Mono', monospace;
            font-weight: 700;
        }

        .no-match-box {
            background-color: var(--mint-card);
            border-radius: 22px;
            padding: 1.4rem 1.6rem;
            margin-top: 1.5rem;
            font-size: 0.85rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------
# DATA STORAGE
# -----------------------------
def load_data():
    if os.path.exists(FILE):
        df = pd.read_csv(FILE)

        for col in COLUMNS:
            if col not in df.columns:
                df[col] = (
                    "ADD EXPIRATION"
                    if col == "Expiration Date"
                    else ""
                )

        df["Quantity"] = (
            pd.to_numeric(df["Quantity"], errors="coerce")
            .fillna(0)
            .astype(int)
        )

        df["Expiration Date"] = (
            df["Expiration Date"]
            .fillna("ADD EXPIRATION")
            .astype(str)
            .replace("", "ADD EXPIRATION")
        )

        return df[COLUMNS]

    return pd.DataFrame(columns=COLUMNS)


def save_data(data):
    data[COLUMNS].to_csv(FILE, index=False)


if "inventory" not in st.session_state:
    st.session_state.inventory = load_data()

if "active_add_category" not in st.session_state:
    st.session_state.active_add_category = None

if "selected_item" not in st.session_state:
    st.session_state.selected_item = None

inventory = st.session_state.inventory


# -----------------------------
# HEADER
# -----------------------------
st.markdown(
    """
    <div class="hero-wrap">
        <h1 class="hero-title">Home Food Inventory</h1>
        <p class="hero-subtitle">
            Check what ingredient is available and out of stock
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# -----------------------------
# SEARCH BAR
# -----------------------------
_, search_col, _ = st.columns([0.12, 0.76, 0.12])

with search_col:
    search_query = st.text_input(
        "Search food or category",
        placeholder="SEARCH FOOD/CATEGORY",
        label_visibility="collapsed",
    )

query = search_query.strip().casefold()


# -----------------------------
# CATEGORY SECTIONS
# -----------------------------
any_rendered = False

for category in CATEGORIES:

    category_items = inventory[
        inventory["Category"] == category
    ]

    # Search by category or food name
    if query:
        if query in category.casefold():
            display_items = category_items
        else:
            display_items = category_items[
                category_items["Food Name"]
                .astype(str)
                .str.casefold()
                .str.contains(query, na=False)
            ]

        if display_items.empty:
            continue
    else:
        display_items = category_items

    any_rendered = True

    st.markdown(
        f'<div class="category-heading">{category}</div>',
        unsafe_allow_html=True,
    )

    st.markdown('<div class="inventory-card">', unsafe_allow_html=True)

    # Table headings
    headers = st.columns([2.5, 0.8, 1.5, 1.3, 1.3])

    header_names = [
        "NAME",
        "QUANTITY",
        "EXPIRATION DATE",
        "STATUS",
        "MANAGE ITEM",
    ]

    for col, heading in zip(headers, header_names):
        col.markdown(
            f'<div class="table-header">{heading}</div>',
            unsafe_allow_html=True,
        )

    # Inventory rows
    for idx, row in display_items.iterrows():

        qty = int(row["Quantity"])

        expiration = str(row["Expiration Date"]).strip()
        if not expiration or expiration.lower() == "nan":
            expiration = "ADD EXPIRATION"

        status = "IN STOCK" if qty > 0 else "OUT OF STOCK"

        cols = st.columns([2.5, 0.8, 1.5, 1.3, 1.3])

        cols[0].write(row["Food Name"])
        cols[1].write(qty)
        cols[2].write(expiration)
        cols[3].write(status)

        if cols[4].button("MANAGE", key=f"manage_{idx}"):
            st.session_state.selected_item = row["Food Name"]
            st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

    # Add item button
    if st.button("⊕ ADD ITEM", key=f"add_{category}"):

        if st.session_state.active_add_category == category:
            st.session_state.active_add_category = None
        else:
            st.session_state.active_add_category = category

    # Add item form
    if st.session_state.active_add_category == category:

        with st.form(f"add_form_{category}"):

            st.subheader(f"Add to {category}")

            c1, c2 = st.columns(2)

            new_name = c1.text_input("Food Name")
            new_qty = c2.number_input(
                "Quantity",
                min_value=0,
                step=1,
                value=1,
            )

            new_exp = st.text_input(
                "Expiration Date",
                placeholder="MM/DD/YYYY or ADD EXPIRATION",
            )

            submitted = st.form_submit_button("Save Item")

            if submitted:

                clean_name = new_name.strip()

                if not clean_name:
                    st.error("Please enter a food name.")

                elif clean_name.casefold() in (
                    inventory["Food Name"]
                    .astype(str)
                    .str.strip()
                    .str.casefold()
                    .values
                ):
                    st.error("This food item already exists.")

                else:
                    clean_exp = (
                        new_exp.strip()
                        if new_exp.strip()
                        else "ADD EXPIRATION"
                    )

                    new_row = pd.DataFrame([{
                        "Food Name": clean_name,
                        "Category": category,
                        "Quantity": int(new_qty),
                        "Expiration Date": clean_exp,
                    }])

                    st.session_state.inventory = pd.concat(
                        [st.session_state.inventory, new_row],
                        ignore_index=True,
                    )

                    save_data(st.session_state.inventory)

                    st.session_state.active_add_category = None
                    st.success("Item added!")
                    st.rerun()


# No search results
if query and not any_rendered:
    st.markdown(
        '<div class="no-match-box">'
        'No matching food item or category found.'
        '</div>',
        unsafe_allow_html=True,
    )


# -----------------------------
# MANAGE SELECTED ITEM
# -----------------------------
selected_name = st.session_state.selected_item

if selected_name is not None:

    selected_rows = inventory[
        inventory["Food Name"] == selected_name
    ]

    if not selected_rows.empty:

        current_idx = selected_rows.index[0]
        current = inventory.loc[current_idx]

        st.markdown(
            '<div class="category-heading">Manage Item</div>',
            unsafe_allow_html=True,
        )

        with st.container(border=True):

            st.subheader(current["Food Name"])

            st.caption("Edit the item details or delete this item.")

            with st.form("edit_item_form"):

                c1, c2 = st.columns(2)

                edited_name = c1.text_input(
                    "Food Name",
                    value=str(current["Food Name"]),
                )

                current_category = current["Category"]

                category_index = (
                    CATEGORIES.index(current_category)
                    if current_category in CATEGORIES
                    else 0
                )

                edited_category = c2.selectbox(
                    "Category",
                    CATEGORIES,
                    index=category_index,
                )

                c3, c4 = st.columns(2)

                edited_quantity = c3.number_input(
                    "Quantity",
                    min_value=0,
                    step=1,
                    value=int(current["Quantity"]),
                )

                edited_expiration = c4.text_input(
                    "Expiration Date",
                    value=str(current["Expiration Date"]),
                    placeholder="MM/DD/YYYY or ADD EXPIRATION",
                )

                save_changes = st.form_submit_button(
                    "Save Changes"
                )

                if save_changes:

                    clean_name = edited_name.strip()

                    if not clean_name:
                        st.error("Food name cannot be empty.")

                    else:
                        duplicate = (
                            inventory["Food Name"]
                            .astype(str)
                            .str.strip()
                            .str.casefold()
                            == clean_name.casefold()
                        ) & (inventory.index != current_idx)

                        if duplicate.any():
                            st.error(
                                "Another item already has that name."
                            )

                        else:
                            st.session_state.inventory.loc[
                                current_idx
                            ] = [
                                clean_name,
                                edited_category,
                                int(edited_quantity),
                                edited_expiration.strip()
                                or "ADD EXPIRATION",
                            ]

                            save_data(st.session_state.inventory)

                            st.session_state.selected_item = clean_name

                            st.success("Item updated!")
                            st.rerun()

            st.divider()

            confirm_delete = st.checkbox(
                "I confirm that I want to delete this item."
            )

            d1, d2 = st.columns(2)

            with d1:
                if st.button(
                    "DELETE ITEM",
                    disabled=not confirm_delete,
                ):

                    st.session_state.inventory = (
                        st.session_state.inventory
                        .drop(index=current_idx)
                        .reset_index(drop=True)
                    )

                    save_data(st.session_state.inventory)

                    st.session_state.selected_item = None

                    st.success("Item deleted!")
                    st.rerun()

            with d2:
                if st.button("CLOSE"):
                    st.session_state.selected_item = None
                    st.rerun()

    else:
        st.session_state.selected_item = None

