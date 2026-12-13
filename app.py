
import os
import json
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
CATEGORY_FILE = "categories.json"

COLUMNS = [
    "Food Name",
    "Category",
    "Quantity",
    "Expiration Date",
]

DEFAULT_CATEGORIES = [
    "Seasonings & Spices",
    "Baking Ingredients & Sweeteners",
    "Noodles, Pasta & Sauces",
    "Canned Goods",
    "Condiments & Cooking Ingredients",
    "Baking Mixes & Other Ingredients",
    "Coffee & Beverages",
]


# -----------------------------
# FONT FILES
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
            --ink: #111111;
        }}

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

        /* HOMEPAGE TITLE */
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
            letter-spacing: 0.1em !important;
            text-transform: uppercase !important;
            color: var(--ink) !important;
            margin: 0 !important;
        }}

        /* SEARCH BAR */
div[data-testid="stTextInput"] > label {{
    display: none !important;
}}

.search-pill-wrap div[data-testid="stTextInput"] > div > div {{
    background-color: var(--periwinkle) !important;
    border: none !important;
    border-radius: 999px !important;
    padding: 0.25rem 1.2rem 0.25rem 2.75rem !important;
    box-shadow: none !important;
    position: relative;
}}

.search-pill-wrap div[data-testid="stTextInput"] > div > div::before {{
    content: "";
    position: absolute;
    left: 1.05rem;
    top: 50%;
    transform: translateY(-50%);
    width: 18px;
    height: 18px;
    background-repeat: no-repeat;
    background-position: center;
    background-size: contain;
    background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' fill='none' stroke='%23E8EAFF' stroke-width='2.6' stroke-linecap='round' stroke-linejoin='round' viewBox='0 0 24 24'%3E%3Ccircle cx='11' cy='11' r='7.5'/%3E%3Cline x1='21' y1='21' x2='16.65' y2='16.65'/%3E%3C/svg%3E");
    pointer-events: none;
}}

.search-pill-wrap input {{
    background: transparent !important;
    border: none !important;
    color: var(--ink) !important;
    font-family: 'SK Concretica', Arial, sans-serif !important;
    font-size: 0.85rem !important;
    letter-spacing: 0.07em !important;
}}

.search-pill-wrap input::placeholder {{
    color: #20204a !important;
    opacity: 0.9 !important;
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

        /* TABLE HEADINGS */
        .table-header {{
            font-family: 'SK Concretica', Arial, sans-serif;
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-align: center;
            color: var(--ink);
            border-bottom: 2px solid #222;
            padding: 0.2rem 0.1rem 0.55rem 0.1rem;
        }}

        /* EDITABLE ROW FIELDS */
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

        .inventory-row label {{
            display: none !important;
        }}

        .inventory-row {{
            border-bottom: 1px solid rgba(0,0,0,0.25);
            padding: 0.2rem 0;
        }}

        .status-text {{
            font-family: 'SK Concretica', Arial, sans-serif;
            font-size: 0.72rem;
            font-weight: 700;
            text-align: center;
            padding-top: 0.65rem;
            color: var(--ink);
        }}

        /* GENERAL BUTTONS */
        div[data-testid="stButton"] > button {{
            background: transparent !important;
            border: none !important;
            box-shadow: none !important;
            color: var(--ink) !important;
            font-family: 'SK Concretica', Arial, sans-serif !important;
            font-size: 0.8rem !important;
            font-weight: 700 !important;
            letter-spacing: 0.04em !important;
            padding: 0.25rem 0.35rem !important;
        }}

        div[data-testid="stButton"] > button:hover {{
            color: var(--cobalt) !important;
            background: transparent !important;
        }}

        /* DELETE BUTTON */
        .delete-button button {{
            border: 1px solid var(--ink) !important;
            border-radius: 6px !important;
            min-width: 30px !important;
            min-height: 30px !important;
            padding: 0 !important;
            font-size: 1rem !important;
        }}

        /* FORMS */
        div[data-testid="stFormSubmitButton"] > button {{
            background-color: var(--cobalt) !important;
            color: white !important;
            border: none !important;
            border-radius: 8px !important;
            font-family: 'SK Concretica', Arial, sans-serif !important;
        }}

        .no-match-box {{
            padding: 1.4rem;
            margin-top: 1.5rem;
            font-family: 'SK Concretica', Arial, sans-serif;
            font-size: 0.85rem;
        }}

    </style>
    """,
    unsafe_allow_html=True,
)


# -----------------------------
# DATA FUNCTIONS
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


def load_categories():

    categories = DEFAULT_CATEGORIES.copy()

    if os.path.exists(CATEGORY_FILE):
        try:
            with open(CATEGORY_FILE, "r") as f:
                saved_categories = json.load(f)

            for category in saved_categories:
                if category not in categories:
                    categories.append(category)

        except (json.JSONDecodeError, OSError):
            pass

    return categories


def save_categories(categories):

    with open(CATEGORY_FILE, "w") as f:
        json.dump(categories, f, indent=4)


# -----------------------------
# SESSION STATE
# -----------------------------
if "inventory" not in st.session_state:
    st.session_state.inventory = load_data()

if "categories" not in st.session_state:
    st.session_state.categories = load_categories()

if "editor_version" not in st.session_state:
    st.session_state.editor_version = 0

if "search_query" not in st.session_state:
    st.session_state.search_query = ""

if "show_add_category" not in st.session_state:
    st.session_state.show_add_category = False

if "pending_delete" not in st.session_state:
    st.session_state.pending_delete = None

inventory = st.session_state.inventory


# Include categories already present in the inventory.
for category in inventory["Category"].dropna().unique():

    if category and category not in st.session_state.categories:
        st.session_state.categories.append(category)

save_categories(st.session_state.categories)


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

    st.markdown('<div class="search-shell">', unsafe_allow_html=True)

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
# CATEGORY TABLES
# -----------------------------
any_rendered = False

for category in st.session_state.categories:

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

    # TABLE HEADINGS
    headers = st.columns([2.5, 0.8, 1.6, 1.3, 0.35])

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

    # INVENTORY ROWS
    for idx, row in display_items.iterrows():

        row_key = f"{st.session_state.editor_version}_{idx}"

        row_cols = st.columns([2.5, 0.8, 1.6, 1.3, 0.35])

        # FOOD NAME
        with row_cols[0]:
            st.markdown('<div class="inventory-row">', unsafe_allow_html=True)

            new_name = st.text_input(
                "Food Name",
                value=str(row["Food Name"]),
                key=f"name_{row_key}",
                label_visibility="collapsed",
            )

            st.markdown("</div>", unsafe_allow_html=True)

        # QUANTITY
        with row_cols[1]:
            st.markdown('<div class="inventory-row">', unsafe_allow_html=True)

            new_qty = st.number_input(
                "Quantity",
                min_value=0,
                step=1,
                value=int(row["Quantity"]),
                key=f"qty_{row_key}",
                label_visibility="collapsed",
            )

            st.markdown("</div>", unsafe_allow_html=True)

        # EXPIRATION DATE
        with row_cols[2]:
            st.markdown('<div class="inventory-row">', unsafe_allow_html=True)

            new_exp = st.text_input(
                "Expiration Date",
                value=str(row["Expiration Date"]),
                key=f"exp_{row_key}",
                label_visibility="collapsed",
            )

            st.markdown("</div>", unsafe_allow_html=True)

        # STATUS - AUTOMATIC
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

            st.markdown('<div class="delete-button">', unsafe_allow_html=True)

            if st.button(
                "⊖",
                key=f"delete_{row_key}",
                help="Delete this item",
            ):
                st.session_state.pending_delete = idx

            st.markdown("</div>", unsafe_allow_html=True)

        # SAVE EDITED VALUES
        st.session_state.inventory.loc[idx, "Food Name"] = new_name.strip()

        st.session_state.inventory.loc[idx, "Quantity"] = int(new_qty)

        st.session_state.inventory.loc[idx, "Expiration Date"] = (
            new_exp.strip() or "ADD EXPIRATION"
        )

    # SAVE CHANGES
    save_data(st.session_state.inventory)

    # DELETE CONFIRMATION
    pending = st.session_state.pending_delete

    if pending is not None and pending in st.session_state.inventory.index:

        pending_row = st.session_state.inventory.loc[pending]

        if pending_row["Category"] == category:

            st.warning(
                f"Are you sure you want to delete "
                f"'{pending_row['Food Name']}'?"
            )

            confirm_col, cancel_col = st.columns(2)

            with confirm_col:
                if st.button(
                    "YES, DELETE",
                    key=f"confirm_delete_{category}",
                ):

                    st.session_state.inventory = (
                        st.session_state.inventory
                        .drop(index=pending)
                        .reset_index(drop=True)
                    )

                    st.session_state.pending_delete = None
                    st.session_state.editor_version += 1

                    save_data(st.session_state.inventory)
                    st.rerun()

            with cancel_col:
                if st.button(
                    "CANCEL",
                    key=f"cancel_delete_{category}",
                ):
                    st.session_state.pending_delete = None
                    st.rerun()

    # ADD ITEM
    if st.button("⊕ ADD ITEM", key=f"add_{category}"):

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
        '<div class="no-match-box">'
        'NO MATCHING FOOD ITEM OR CATEGORY FOUND.'
        '</div>',
        unsafe_allow_html=True,
    )


# -----------------------------
# ADD CATEGORY
# -----------------------------
st.markdown("---")

if st.button("⊕ ADD CATEGORY", key="add_category_button"):

    st.session_state.show_add_category = (
        not st.session_state.show_add_category
    )

if st.session_state.show_add_category:

    with st.form("new_category_form"):

        new_category = st.text_input(
            "Category Name",
            placeholder="Enter new category name",
        )

        create_category = st.form_submit_button("Create Category")

        if create_category:

            clean_category = new_category.strip()

            existing_names = [
                c.casefold()
                for c in st.session_state.categories
            ]

            if not clean_category:
                st.error("Please enter a category name.")

            elif clean_category.casefold() in existing_names:
                st.error("This category already exists.")

            else:
                st.session_state.categories.append(clean_category)
                save_categories(st.session_state.categories)

                st.session_state.show_add_category = False
                st.success("Category added!")
                st.rerun()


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
