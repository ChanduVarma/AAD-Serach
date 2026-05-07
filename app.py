import streamlit as st
from streamlit_searchbox import st_searchbox
from agent import parse_aad, group_by_country
from database import (
    save_entry,
    search_entries,
    get_suggestions,
    check_duplicate,
    get_stats
)

# ─────────────────────────────────────────────
# Page Config
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="AAD Agent",
    page_icon="⚡",
    layout="centered"
)

# ─────────────────────────────────────────────
# Session State
# ─────────────────────────────────────────────
if "preview_done" not in st.session_state:
    st.session_state["preview_done"] = False

if "parsed_data" not in st.session_state:
    st.session_state["parsed_data"] = {}

if "parsed_country" not in st.session_state:
    st.session_state["parsed_country"] = ""

if "search_input" not in st.session_state:
    st.session_state["search_input"] = ""

# ─────────────────────────────────────────────
# CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>

.stApp {
    background-color: #F5F7FA;
}

.pp-header {
    background: linear-gradient(135deg, #001C64, #003087, #009CDE);
    padding: 20px 28px;
    border-radius: 12px;
    margin-bottom: 24px;
}

.pp-header h1 {
    color: white;
    margin: 0;
    font-size: 24px;
    font-weight: 800;
}

.section-label {
    font-size: 11px;
    font-weight: 700;
    color: #687173;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin-bottom: 16px;
}

.suggestion-btn button {
    border-radius: 20px !important;
}

</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Header
# ─────────────────────────────────────────────
st.markdown("""
<div class="pp-header">
    <h1>⚡ AAD Agent</h1>
</div>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# Stats
# ─────────────────────────────────────────────
stats = get_stats()

c1, c2, c3 = st.columns(3)

with c1:
    st.metric("Entries", stats["total_entries"])

with c2:
    st.metric("Countries", stats["total_countries"])

with c3:
    st.metric("AAD Keys", stats["total_keys"])
def search_keys(searchterm: str):

    if not searchterm:
        return []

    return get_suggestions(searchterm)
# ─────────────────────────────────────────────
# Tabs
# ─────────────────────────────────────────────
tab1, tab2 = st.tabs([
    "➕ Submit AAD",
    "🔍 Search AAD"
])

# ═════════════════════════════════════════════
# TAB 1 — SUBMIT
# ═════════════════════════════════════════════
with tab1:

    st.markdown(
        '<div class="section-label">New Entry</div>',
        unsafe_allow_html=True
    )

    country = st.text_input(
        "Country",
        placeholder="e.g. India, USA",
        key="country_input"
    )

    aad_raw = st.text_area(
        "AAD",
        placeholder="key=value, key=value",
        height=120,
        key="aad_input"
    )

    col1, col2 = st.columns([1, 4])

    with col1:
        preview_clicked = st.button("👁 Preview")

    with col2:
        clear_clicked = st.button("✕ Clear")

    # Clear
    if clear_clicked:
        st.session_state["preview_done"] = False
        st.session_state["parsed_data"] = {}
        st.session_state["parsed_country"] = ""
        st.session_state["country_input"] = ""
        st.session_state["aad_input"] = ""
        st.rerun()

    # Preview
    if preview_clicked:

        if not country.strip():
            st.warning("Please enter country")

        elif not aad_raw.strip():
            st.warning("Please enter AAD")

        else:

            result = parse_aad(aad_raw)

            if not result["ok"]:
                st.error(result["error"])

            else:
                st.success("AAD Parsed Successfully")
                st.json(result["data"])

                st.session_state["preview_done"] = True
                st.session_state["parsed_data"] = result["data"]
                st.session_state["parsed_country"] = country

    # Save
    if st.session_state["preview_done"]:

        is_duplicate = check_duplicate(
            st.session_state["parsed_country"],
            st.session_state["parsed_data"]
        )

        if is_duplicate:
            st.warning("Duplicate entry already exists")

        if st.button("✅ Confirm & Save"):

            save_entry(
                st.session_state["parsed_country"],
                st.session_state["parsed_data"]
            )

            st.success("Saved Successfully")
            st.balloons()

            st.session_state["preview_done"] = False

# ═════════════════════════════════════════════
# TAB 2 — SEARCH
# ═════════════════════════════════════════════
with tab2:

    st.markdown(
        '<div class="section-label">Search AAD</div>',
        unsafe_allow_html=True
    )

    # LIVE INPUT
    query = st_searchbox(
        search_function=search_keys,
        placeholder="Search AAD keys...",
        label="Search",
        key="aad_search"
    )

    if query is None:
        query = ""
    # ─────────────────────────────────────────
    # LIVE AUTO SUGGESTIONS
    # ─────────────────────────────────────────

    # ─────────────────────────────────────────
    # SEARCH RESULTS
    # ─────────────────────────────────────────
    if query:

        with st.spinner("Searching..."):

            entries = search_entries(query)

        if not entries:

            st.info("No results found")

        else:

            grouped = group_by_country(entries, query)

            total = sum(v["count"] for v in grouped.values())

            st.success(
                f"{total} matches found across {len(grouped)} countries"
            )

            for country_name, data in grouped.items():

                with st.expander(
                    f"🌍 {country_name} ({data['count']} entries)",
                    expanded=True
                ):

                    for idx, aad in enumerate(data["entries"]):

                        st.markdown(f"### Entry {idx + 1}")

                        for k, v in aad.items():

                            k_match = query.lower() in k.lower()
                            v_match = query.lower() in str(v).lower()

                            col1, col2 = st.columns([3, 5])

                            with col1:

                                if k_match:
                                    st.markdown(f"**:blue[{k}]**")

                                else:
                                    st.code(k)

                            with col2:

                                if v_match:
                                    st.markdown(f"**:orange[{v}]**")

                                else:
                                    st.write(v)

                        st.markdown("---")

    else:

        st.info("Start typing to search AAD")