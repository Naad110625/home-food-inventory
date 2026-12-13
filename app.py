
import os
import html
import base64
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
# CUSTOM FONTS
# -----------------------------
def load_font(filename):
    path = os.path.join("assets", filename)

    if os.path.exists(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()

    return None


roca_font = load_font("RocaTwo.woff2")
concretica_font = load_font("SKConcretica.woff2")

font_css = ""

if roca_font:
    font_css += f"""
    @font-face {{
        font-family: 'Roca Two';
        src: url(data:font/woff2;base64,{roca_font}) format('woff2');
    }}
    """

if concretica_font:
    font_css += f"""
    @font-face {{
        font-family: 'SK Concretica';
        src: url(data:font/woff2;base64,{concretica_font}) format('woff2');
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
            --bg-cream: #fff3e3;
            --cobalt: #354eab;
            --periwinkle: #9598ff;
            --mint-card: #d8e7e7;
            --ink: #111111;
        }}

        /* APP BACKGROUND */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stHeader"] {{
            background-color: var(--bg-cream) !important;
            color: var(--ink) !important;
            font-family: 'SK Concretica', Arial, sans-serif !important;
        }}

        .block-container {{
            max-width: 980px !important;
            padding-top: 1.5rem !important;
            padding-bottom: 4rem !important;
        }}

        /* HOMEPAGE TITLE - NO BORDER OR CARD */
        .hero-wrap {{
            text-align: center;
            margin-bottom: 2rem;
        }}

        .hero-title {{
            font-family: 'Roca Two', Georgia, serif !important;
            font-weight: 900 !important;
            font-size: clamp(2.5rem, 6vw, 4.2rem) !important;
            line-height: 1.05 !important;
            color: var(--cobalt) !important;
            margin: 0 0 0.2rem 0 !important;
        }}

        .hero-subtitle {{
            font-family: 'SK Concretica', Arial, sans-serif !important;
            font-size: 0.8rem !important;
            font-weight: 500 !important;
            letter-spacing: 0.1em !important;
            text-transform: uppercase !important;
            color: var(--ink) !important;
            margin: 0 !important;
        }}

        /* SEARCH BAR */
        div[data-testid="stTextInput"] > label {{
            display: none !important;
        }}

        .search-shell div[data-testid="stTextInput"] > div > div {{
            background-color: var(--periwinkle) !important;
            border: none !important;
            border-radius: 999px !important;
            padding: 0.25rem 1rem !important;
            box-shadow: none !important;
        }}

        .search-shell input {{
            background-color: transparent !important;
            color: var(--ink) !important;
            font-family: 'SK Concretica', Arial, sans-serif !important;
            font-size: 0.85rem !important;
            letter-spacing: 0.07em !important;
        }}

        .search-shell input::placeholder {{
            color: #20204a !important;
            opacity: 0.9 !important;
        }}

        .search-icon {{
            font-size: 1.3rem;
            display: flex;
            align-items: center;
            justify-content: center;
            height: 44px;
        }}

        /* CATEGORY HEADINGS */
        .category-heading {{
            font-family: 'Roca Two', Georgia, serif !important;
            font-weight: 800 !important;
            font-size: clamp(1.55rem, 2.8vw, 2.1rem) !important;
            color: var(--cobalt) !important;
            margin: 1.1rem 0 0.55rem 0.2rem !important;
            line-height: 1.15 !important;
        }}

        /* INVENTORY CARD */
        .inventory-card {{
            background-color: var(--mint-card);
            border-radius: 22px;
            padding: 1rem 1.25rem 1.25rem 1.25rem;
            margin-bottom: 0.35rem;
        }}

        .table-header {{
            font-family: 'SK Concretica', Arial, sans-serif;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.07em;
            text-align: center;
            color: var(--ink);
            border-bottom: 2px solid #222;
            padding: 0.15rem 0.1rem 0.5rem 0.1rem;
        }}

        /* INLINE EDIT FIELDS */
        .inventory-row div[data-testid="stTextInput"] input,
        .inventory-row div[data-testid="stNumberInput"] input {{
            background: transparent !important;
            border: none !important;
            border-radius: 0 !important;
            box-shadow: none !important;
            color: var(--ink) !important;
            font-family: 'SK Concretica', Arial, sans-serif !important;
            font-size: 0.78rem !important;
            text-align: center !important;
            padding: 0.35rem 0.1rem !important;
        }}

        .inventory-row div[data-testid="stTextInput"] > div > div,
        .inventory-row div[data-testid="stNumberInput"] > div > div {{
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
        }}

        .inventory-row {{
            border-bottom: 1px solid rgba(0,0,0,0.25);
            padding: 0.2rem 0;
        }}

        .status-text {{
            font-family: 'SK Concretica', Arial, sans-serif;
            font-size: 0.72rem;
            font-weight: 600;
            text-align: center;
            padding-top: 0.65rem;
            color: var(--ink);
        }}

        /* BUTTONS */
        div[data-testid="stButton"] > button {{
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            color: var(--ink) !important;
            font-family: 'SK Concretica', Arial, sans-serif !important;
            font-size: 0.8rem !important;
            font-weight: 700 !important;
            letter-spacing: 0.05em !important;
            padding: 0.25rem 0.35rem !important;
        }}

        div[data-testid="stButton"] > button:hover {{
            color: var(--cobalt) !important;
            background: transparent !important;
        }}

        .no-match-box {{
            background-color: var(--mint-card);
            border-radius: 22px;
            padding: 1.4rem 1.6rem;
            margin-top: 1.5rem;
            font-family: 'SK Concretica', Arial, sans-serif;
            font-size: 0.85rem;
        }}

        /* HIDE UNNECESSARY INPUT LABELS */
        .inventory-row label {{
            display: none !important;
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

    # Do not save unfinished blank rows.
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
# SEARCH BAR
# -----------------------------
if st.session_state.search_query.strip():

    if st.button("← BACK TO HOME", key="back_home"):

        st.session_state.search_query = ""
        st.rerun()


_, search_col, _ = st.columns([0.12, 0.76, 0.12])

with search_col:

    st.markdown(
        '<div class="search-shell">',
        unsafe_allow_html=True,
    )

    icon_col, input_col = st.columns([0.07, 0.93])

    with icon_col:
        st.markdown(
            '<div class="search-icon">🔍</div>',
            unsafe_allow_html=True,
        )

    with input_col:
        search_query = st.text_input(
            "Search food or category",
            placeholder="SEARCH FOOD/CATEGORY",
            label_visibility="collapsed",
            key="search_query",
        )

    st.markdown("</div>", unsafe_allow_html=True)


query = search_query.strip().casefold()


# -----------------------------
# CATEGORY LIST
# -----------------------------
# Include any categories already present in the CSV.
all_categories = CATEGORIES.copy()

for category in inventory["Category"].dropna().unique():

    if category and category not in all_categories:
        all_categories.append(category)


# -----------------------------
# CATEGORY TABLES
# -----------------------------
any_rendered = False

for category in all_categories:

    category_items = st.session_state.inventory[
        st.session_state.inventory["Category"] == category
    ].copy()

    # SEARCH FILTER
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

    safe_category = html.escape(category)

    st.markdown(
        f'<div class="category-heading">{safe_category}</div>',
        unsafe_allow_html=True,
    )

    # CARD START
    st.markdown(
        '<div class="inventory-card">',
        unsafe_allow_html=True,
    )

    # TABLE HEADERS
    headers = st.columns([2.5, 0.8, 1.6, 1.3, 0.25])

    headings = [
        "NAME",
        "QUANTITY",
        "EXPIRATION DATE",
        "STATUS",
        "",
    ]

    for col, heading in zip(headers, headings):

        col.markdown(
            f'<div class="table-header">{heading}</div>',
            unsafe_allow_html=True,
        )

    # TABLE ROWS
    for idx, row in display_items.iterrows():

        row_key = f"{st.session_state.editor_version}_{idx}"

        row_cols = st.columns([2.5, 0.8, 1.6, 1.3, 0.25])

        # FOOD NAME
        with row_cols[0]:

            with st.container():
                st.markdown(
                    '<div class="inventory-row">',
                    unsafe_allow_html=True,
                )

                new_name = st.text_input(
                    "Food Name",
                    value=str(row["Food Name"]),
                    key=f"name_{row_key}",
                    label_visibility="collapsed",
                )

        # QUANTITY
        with row_cols[1]:

            new_qty = st.number_input(
                "Quantity",
                min_value=0,
                step=1,
                value=int(row["Quantity"]),
                key=f"qty_{row_key}",
                label_visibility="collapsed",
            )

        # EXPIRATION DATE
        with row_cols[2]:

            new_exp = st.text_input(
                "Expiration Date",
                value=str(row["Expiration Date"]),
                key=f"exp_{row_key}",
                label_visibility="collapsed",
            )

        # STATUS
        with row_cols[3]:

            status = (
                "IN STOCK"
                if int(new_qty) > 0
                else "OUT OF STOCK"
            )

            st.markdown(
                f'<div class="status-text">{status}</div>',
                unsafe_allow_html=True,
            )

        # DELETE BUTTON
        with row_cols[4]:

            if st.button(
                "⊖",
                key=f"delete_{row_key}",
                help="Delete this item",
            ):

                st.session_state.inventory = (
                    st.session_state.inventory
                    .drop(index=idx)
                    .reset_index(drop=True)
                )

                st.session_state.editor_version += 1

                save_data(st.session_state.inventory)

                st.rerun()

        # SAVE EDITED VALUES TO SESSION DATA
        st.session_state.inventory.loc[idx, "Food Name"] = new_name.strip()
        st.session_state.inventory.loc[idx, "Quantity"] = int(new_qty)
        st.session_state.inventory.loc[idx, "Expiration Date"] = (
            new_exp.strip() or "ADD EXPIRATION"
        )

    # Save current changes to CSV.
    save_data(st.session_state.inventory)

    st.markdown(
        '</div>',
        unsafe_allow_html=True,
    )

    # -----------------------------
    # ADD ITEM
    # -----------------------------
    if st.button(
        "⊕ ADD ITEM",
        key=f"add_{category}",
    ):

        new_row = pd.DataFrame([{
            "Food Name": "",
            "Category": category,
            "Quantity": 1,
            "Expiration Date": "ADD EXPIRATION",
        }])

        st.session_state.inventory = pd.concat(
            [st.session_state.inventory, new_row],
            ignore_index=True,
        )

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

