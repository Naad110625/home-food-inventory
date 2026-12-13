
import os
import base64
import html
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

COLUMNS = [
    "Food Name",
    "Category",
    "Quantity",
    "Expiration Date",
]


# -----------------------------
# OPTIONAL CUSTOM FONT FILES
# -----------------------------
def load_font(filename):
    path = os.path.join("assets", filename)

    if os.path.exists(path):
        with open(path, "rb") as font_file:
            encoded = base64.b64encode(font_file.read()).decode()
            return f"data:font/woff2;base64,{encoded}"

    return None


roca_font = load_font("RocaTwo.woff2")
concretica_font = load_font("SKConcretica.woff2")

font_css = ""

if roca_font:
    font_css += f"""
    @font-face {{
        font-family: 'Roca Two';
        src: url('{roca_font}') format('woff2');
        font-weight: normal;
    }}
    """

if concretica_font:
    font_css += f"""
    @font-face {{
        font-family: 'SK Concretica';
        src: url('{concretica_font}') format('woff2');
        font-weight: normal;
    }}
    """


# -----------------------------
# CUSTOM STYLING
# -----------------------------
st.markdown(
    f"""
    <style>
        {font_css}

        :root {{
            --cream: #fff3e3;
            --blue: #354eab;
            --periwinkle: #9598ff;
            --mint: #d8e7e7;
            --ink: #111111;
        }}

        .stApp,
        [data-testid="stAppViewContainer"] {{
            background-color: var(--cream) !important;
            color: var(--ink) !important;
            font-family: 'SK Concretica', Arial, sans-serif !important;
        }}

        .block-container {{
            max-width: 980px !important;
            padding-top: 1.5rem !important;
            padding-bottom: 4rem !important;
        }}

        /* MAIN TITLE */
        .hero-wrap {{
            border: 3px solid #a34be8;
            text-align: center;
            margin-bottom: 2rem;
            padding: 0 0.4rem;
        }}

        .hero-title {{
            font-family: 'Roca Two', Georgia, serif !important;
            font-size: clamp(2.5rem, 6vw, 4.4rem) !important;
            font-weight: 900 !important;
            line-height: 1.05 !important;
            color: var(--blue) !important;
            margin: 0 !important;
        }}

        .hero-subtitle {{
            font-family: 'SK Concretica', Arial, sans-serif !important;
            font-size: 0.8rem !important;
            letter-spacing: 0.1em !important;
            text-transform: uppercase !important;
            color: var(--ink) !important;
            margin: 0 !important;
        }}

        /* CATEGORY HEADINGS */
        .category-heading {{
            font-family: 'Roca Two', Georgia, serif !important;
            font-size: 2rem !important;
            font-weight: 800 !important;
            color: var(--blue) !important;
            margin: 1rem 0 0.5rem 0.4rem !important;
        }}

        /* SEARCH INPUT */
        div[data-testid="stTextInput"] input {{
            background-color: var(--periwinkle) !important;
            color: var(--ink) !important;
            border: none !important;
            border-radius: 999px !important;
            font-family: 'SK Concretica', Arial, sans-serif !important;
            font-size: 0.9rem !important;
            letter-spacing: 0.06em !important;
        }}

        div[data-testid="stTextInput"] input::placeholder {{
            color: #20204a !important;
            opacity: 0.9 !important;
        }}

        /* INVENTORY CARD */
        div[data-testid="stDataEditor"] {{
            background-color: var(--mint) !important;
            border-radius: 22px !important;
            padding: 0.5rem !important;
        }}

        div[data-testid="stDataEditor"] * {{
            font-family: 'SK Concretica', Arial, sans-serif !important;
            color: var(--ink) !important;
        }}

        /* BUTTONS */
        div[data-testid="stButton"] > button {{
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            color: var(--ink) !important;
            font-family: 'SK Concretica', Arial, sans-serif !important;
            font-weight: 700 !important;
            letter-spacing: 0.05em !important;
        }}

        div[data-testid="stButton"] > button:hover {{
            color: var(--blue) !important;
        }}

        .no-match-box {{
            background-color: var(--mint);
            border-radius: 22px;
            padding: 1.4rem;
            margin-top: 1rem;
            font-family: 'SK Concretica', Arial, sans-serif;
        }}

        /* BACK BUTTON */
        .back-label {{
            color: var(--blue);
            font-family: 'SK Concretica', Arial, sans-serif;
            font-weight: 700;
        }}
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

        df["Food Name"] = df["Food Name"].fillna("").astype(str)
        df["Category"] = df["Category"].fillna("").astype(str)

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

        return df[COLUMNS].reset_index(drop=True)

    return pd.DataFrame(columns=COLUMNS)


def save_data(data):
    # Do not save unfinished blank rows to the CSV.
    saved_data = data[
        data["Food Name"].astype(str).str.strip() != ""
    ].copy()

    saved_data[COLUMNS].to_csv(FILE, index=False)


if "inventory" not in st.session_state:
    st.session_state.inventory = load_data()

if "editor_version" not in st.session_state:
    st.session_state.editor_version = 0

if "search_query" not in st.session_state:
    st.session_state.search_query = ""

inventory = st.session_state.inventory


# -----------------------------
# HEADER
# -----------------------------
st.markdown(
    """
    <div class="hero-wrap">
        <h1 class="hero-title">Home Food Inventory</h1>
        <p class="hero-subtitle">
            CHECK WHAT INGREDIENT IS AVAILABLE AND OUT OF STOCK
        </p>
    </div>
    """,
    unsafe_allow_html=True,
)


# -----------------------------
# SEARCH BAR AND BACK BUTTON
# -----------------------------
if st.session_state.search_query.strip():

    if st.button("← BACK TO HOME", key="back_home"):
        st.session_state.search_query = ""
        st.rerun()

search_query = st.text_input(
    "Search food or category",
    placeholder="🔍  SEARCH FOOD/CATEGORY",
    label_visibility="collapsed",
    key="search_query",
)

query = search_query.strip().casefold()


# -----------------------------
# CATEGORY LIST
# -----------------------------
# Include any existing category not listed above
# so that no previously saved items are hidden.
all_categories = CATEGORIES.copy()

for category in inventory["Category"].dropna().unique():
    if category not in all_categories:
        all_categories.append(category)


# -----------------------------
# CATEGORY TABLES
# -----------------------------
any_rendered = False

for category in all_categories:

    category_items = inventory[
        inventory["Category"] == category
    ].copy()

    # SEARCH FILTER
    if query:

        if query in category.casefold():
            display_items = category_items.copy()

        else:
            display_items = category_items[
                category_items["Food Name"]
                .astype(str)
                .str.casefold()
                .str.contains(query, na=False)
            ].copy()

        if display_items.empty:
            continue

    else:
        display_items = category_items.copy()

    any_rendered = True

    safe_category = html.escape(category)

    st.markdown(
        f'<div class="category-heading">{safe_category}</div>',
        unsafe_allow_html=True,
    )

    # Create a calculated status column.
    display_items["Status"] = display_items["Quantity"].apply(
        lambda qty: "IN STOCK" if qty > 0 else "OUT OF STOCK"
    )

    editor_data = display_items[
        ["Food Name", "Quantity", "Expiration Date", "Status"]
    ].reset_index(drop=True)

    # EDITABLE INVENTORY TABLE
    edited_data = st.data_editor(
        editor_data,
        key=f"inventory_editor_{category}_{st.session_state.editor_version}",
        hide_index=True,
        use_container_width=True,
        num_rows="dynamic",
        column_order=[
            "Food Name",
            "Quantity",
            "Expiration Date",
            "Status",
        ],
        column_config={
            "Food Name": st.column_config.TextColumn(
                "NAME",
                required=False,
            ),
            "Quantity": st.column_config.NumberColumn(
                "QUANTITY",
                min_value=0,
                step=1,
                format="%d",
            ),
            "Expiration Date": st.column_config.TextColumn(
                "EXPIRATION DATE",
            ),
            "Status": st.column_config.TextColumn(
                "STATUS",
                disabled=True,
            ),
        },
    )

    # Convert edited table back into inventory records.
    updated_category = edited_data[
        ["Food Name", "Quantity", "Expiration Date"]
    ].copy()

    updated_category["Food Name"] = (
        updated_category["Food Name"].fillna("").astype(str)
    )

    updated_category["Category"] = category

    updated_category["Quantity"] = (
        pd.to_numeric(
            updated_category["Quantity"],
            errors="coerce",
        )
        .fillna(0)
        .astype(int)
    )

    updated_category["Expiration Date"] = (
        updated_category["Expiration Date"]
        .fillna("ADD EXPIRATION")
        .astype(str)
        .replace("", "ADD EXPIRATION")
    )

    updated_category = updated_category[COLUMNS]

    # Keep the other categories unchanged.
    other_categories = st.session_state.inventory[
        st.session_state.inventory["Category"] != category
    ].copy()

    st.session_state.inventory = pd.concat(
        [other_categories, updated_category],
        ignore_index=True,
    )

    # Save current changes.
    save_data(st.session_state.inventory)

    # ADD ITEM BUTTON
    if st.button("⊕ ADD ITEM", key=f"add_item_{category}"):

        new_row = pd.DataFrame([{
            "Food Name": "",
            "Category": category,
            "Quantity": 0,
            "Expiration Date": "ADD EXPIRATION",
        }])

        st.session_state.inventory = pd.concat(
            [st.session_state.inventory, new_row],
            ignore_index=True,
        )

        # Reset editor so the new row appears.
        st.session_state.editor_version += 1

        st.rerun()


# -----------------------------
# NO SEARCH RESULTS
# -----------------------------
if query and not any_rendered:
    st.markdown(
        """
        <div class="no-match-box">
            NO MATCHING FOOD ITEM OR CATEGORY FOUND.
        </div>
        """,
        unsafe_allow_html=True,
    )


# -----------------------------
# FOOTER
# -----------------------------
st.markdown(
    """
    <div style="
        text-align:center;
        margin-top:3rem;
        font-family:'SK Concretica', Arial, sans-serif;
        font-size:0.7rem;
        letter-spacing:0.08em;
        color:#354eab;
    ">
        HOME FOOD INVENTORY
    </div>
    """,
    unsafe_allow_html=True,
)

