
import io
import os
import uuid
from datetime import datetime
from pathlib import Path

import streamlit as st
from PIL import Image
from dotenv import load_dotenv

from modules.image_generator import (
    generate_redesign,
    build_design_prompt
)
from modules.image_processor import (
    prepare_image,
    image_to_bytes,
    image_dimensions
)
from modules.recommendations import get_recommendations


# =========================================================
# CONFIGURATION
# =========================================================

load_dotenv()

ROOT = Path(__file__).parent
GENERATED_DIR = ROOT / "generated"
GENERATED_DIR.mkdir(exist_ok=True)

CLOUDFLARE_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")
CLOUDFLARE_ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")

CLOUDFLARE_MODEL = os.getenv(
    "CLOUDFLARE_MODEL",
    "@cf/black-forest-labs/flux-2-klein-4b"
)

API_READY = bool(
    CLOUDFLARE_TOKEN and CLOUDFLARE_ACCOUNT_ID
)


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Atelier AI | Interior Design Stager",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""

<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

/* =====================================================
   1. GLOBAL THEME
   ===================================================== */

:root {
    --ink: #26382e;
    --heading: #203629;
    --sage: #536b58;
    --sage-dark: #405744;
    --muted: #59675c;
    --cream: #f6f4ee;
    --card: #fffefa;
    --border: #dfe3d9;
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif !important;
    color: var(--ink) !important;
}

.stApp {
    background: linear-gradient(
        135deg,
        #f8f7f2 0%,
        #f0f1e9 100%
    );
}

/* Main content spacing */

.block-container {
    padding-top: 1.6rem;
    padding-bottom: 3rem;
    max-width: 1440px;
}


/* =====================================================
   2. HEADINGS - DARK AND CLEAR
   ===================================================== */

h1, h2, h3, h4, h5, h6 {
    font-family: 'Playfair Display', serif !important;
    color: var(--heading) !important;
    opacity: 1 !important;
    font-weight: 700 !important;
}

[data-testid="stHeading"] h1,
[data-testid="stHeading"] h2,
[data-testid="stHeading"] h3 {
    color: var(--heading) !important;
    opacity: 1 !important;
}

h1 {
    font-size: 2.5rem !important;
}

h2 {
    font-size: 1.8rem !important;
}

h3 {
    font-size: 1.35rem !important;
}

h4 {
    font-size: 1.15rem !important;
}


/* =====================================================
   3. NORMAL TEXT
   ===================================================== */

p, li, label, span {
    color: var(--ink);
}

.stMarkdown p,
.stMarkdown li {
    color: #354238 !important;
}

.stMarkdown strong,
.stMarkdown b {
    color: #26382e !important;
    font-weight: 700 !important;
}


/* =====================================================
   4. CAPTIONS AND MUTED TEXT
   ===================================================== */

.stCaption,
[data-testid="stCaptionContainer"] p,
.small-muted {
    color: #59675c !important;
    opacity: 1 !important;
}

[data-testid="stCaptionContainer"] {
    color: #59675c !important;
}


/* =====================================================
   5. SIDEBAR
   ===================================================== */

section[data-testid="stSidebar"] {
    background: #eeefe7 !important;
    border-right: 1px solid #dfe3d9;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #26382e !important;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label {
    color: #354238 !important;
}

section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
    color: #59675c !important;
}


/* =====================================================
   6. CARDS AND PANELS
   ===================================================== */

.panel {
    background: #fffefa !important;
    border: 1px solid #dfe3d9 !important;
    padding: 1.2rem;
    border-radius: 16px;
    box-shadow: 0 3px 12px rgba(38, 56, 46, 0.04);
}

.panel b,
.panel strong {
    color: #26382e !important;
}

.panel .small-muted {
    color: #59675c !important;
}

.metric {
    background: #fffefa !important;
    border: 1px solid #dfe3d9 !important;
    border-radius: 14px;
    padding: 1.1rem;
    box-shadow: 0 3px 12px rgba(38, 56, 46, 0.04);
}

.metric b {
    color: #26382e !important;
    font-size: 1rem;
}

.metric .small-muted {
    color: #59675c !important;
}


/* =====================================================
   7. FORM LABELS
   ===================================================== */

.stSelectbox label,
.stTextArea label,
.stFileUploader label,
.stCheckbox label,
.stSlider label,
.stToggle label,
.stRadio label,
[data-testid="stWidgetLabel"] p {
    color: #293b30 !important;
    font-weight: 600 !important;
    opacity: 1 !important;
}

/* Input fields */

.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    color: #26382e !important;
    background: #fffefa !important;
    border: 1px solid #cbd4c8 !important;
    border-radius: 9px !important;
}

/* Input placeholders */

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #7a857b !important;
    opacity: 1 !important;
}

/* Select box */

.stSelectbox div[data-baseweb="select"] {
    background: #fffefa !important;
    color: #26382e !important;
}

.stSelectbox div[data-baseweb="select"] * {
    color: #26382e !important;
}


/* =====================================================
   8. FILE UPLOADER
   ===================================================== */

div[data-testid="stFileUploader"] {
    background: #fffefa !important;
    border: 1px dashed #9cab98 !important;
    border-radius: 14px !important;
    padding: 0.8rem;
}

div[data-testid="stFileUploader"] p,
div[data-testid="stFileUploader"] span {
    color: #354238 !important;
}

div[data-testid="stFileUploader"] button {
    color: #405744 !important;
    border: 1px solid #9cab98 !important;
}


/* =====================================================
   9. BUTTONS
   ===================================================== */

div.stButton > button {
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease;
}

div.stButton > button[kind="primary"] {
    background: #536b58 !important;
    color: #ffffff !important;
    border: none !important;
    min-height: 2.8rem;
}

div.stButton > button[kind="primary"]:hover {
    background: #405744 !important;
    color: #ffffff !important;
    border: none !important;
    transform: translateY(-1px);
}

div.stButton > button[kind="secondary"] {
    background: #fffefa !important;
    color: #405744 !important;
    border: 1px solid #9cab98 !important;
}

div.stButton > button[kind="secondary"]:hover {
    background: #edf1e9 !important;
    color: #26382e !important;
}


/* =====================================================
   10. DOWNLOAD BUTTON
   ===================================================== */

.stDownloadButton button {
    background: #405744 !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
}

.stDownloadButton button:hover {
    background: #26382e !important;
    color: #ffffff !important;
}


/* =====================================================
   11. ALERTS AND NOTIFICATIONS
   ===================================================== */

[data-testid="stAlert"] p {
    color: #26382e !important;
    opacity: 1 !important;
}

[data-testid="stAlert"] {
    border-radius: 10px !important;
}


/* =====================================================
   12. EXPANDERS
   ===================================================== */

[data-testid="stExpander"] {
    background: #fffefa !important;
    border: 1px solid #dfe3d9 !important;
    border-radius: 12px !important;
}

[data-testid="stExpander"] summary {
    color: #26382e !important;
    font-weight: 600 !important;
}

[data-testid="stExpander"] summary p {
    color: #26382e !important;
}


/* =====================================================
   13. RESULT SECTION
   ===================================================== */

[data-testid="stImage"] {
    border-radius: 12px;
    overflow: hidden;
}

[data-testid="stMarkdownContainer"] strong {
    color: #26382e !important;
    font-weight: 700 !important;
}


/* =====================================================
   14. SLIDERS AND TOGGLES
   ===================================================== */

.stSlider [data-testid="stTickBar"] {
    color: #405744 !important;
}

.stToggle label {
    color: #293b30 !important;
}


/* =====================================================
   15. DIVIDERS AND FOOTER
   ===================================================== */

hr {
    border-color: #dfe3d9 !important;
}

footer {
    visibility: hidden;
}


/* =====================================================
   16. RESPONSIVE SPACING
   ===================================================== */

@media (max-width: 768px) {

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }

    h1 {
        font-size: 2rem !important;
    }

    h2 {
        font-size: 1.5rem !important;
    }

}

</style>

""", unsafe_allow_html=True)


# =========================================================
# SESSION STATE
# =========================================================

if "results" not in st.session_state:
    st.session_state.results = []

if "original_bytes" not in st.session_state:
    st.session_state.original_bytes = None


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown("## 🏡 Atelier AI")

    st.caption("Virtual Interior Design Studio")

    st.divider()

    st.markdown("### Design workflow")

    st.markdown("""
    1. Upload a room photo
    2. Choose a room and style
    3. Describe your vision
    4. Generate and compare
    """)

    st.divider()

    st.markdown("### AI engine")

    if API_READY:
        st.success("Cloudflare API connected")
    else:
        st.error("Cloudflare credentials missing")

        st.markdown(
            "[Open Cloudflare Dashboard](https://dash.cloudflare.com/)"
        )

    st.caption(f"Model: {CLOUDFLARE_MODEL}")

    st.caption(
        "Your uploaded image is sent to the AI provider "
        "when you request a redesign."
    )


# =========================================================
# HERO HEADER
# Use st.html() to render the HTML directly.
# =========================================================

st.html("""
<div style="
    background: linear-gradient(115deg, #26382e, #536b58);
    padding: 35px 38px;
    border-radius: 22px;
    color: white;
    margin-bottom: 22px;
">

    <div style="
        color: #d4dfd0;
        letter-spacing: 3px;
        font-size: 12px;
        font-weight: 700;
        margin-bottom: 12px;
        text-transform: uppercase;
    ">
        AI-POWERED SPACE TRANSFORMATION
    </div>

    <h1 style="
        color: #ffffff;
        font-size: 42px;
        margin: 0;
        font-family: Georgia, serif;
        font-weight: 700;
    ">
        Design a space that feels like you.
    </h1>

    <p style="
        color: #e5e9df;
        font-size: 16px;
        margin-top: 12px;
        margin-bottom: 0;
    ">
        Upload a room photo, choose your aesthetic,
        and explore an AI-generated interior concept.
    </p>

</div>
""")


# =========================================================
# WORKFLOW METRICS
# =========================================================

top1, top2, top3 = st.columns(3)

with top1:
    st.markdown("""
    <div class="metric">
        <b>01 · Upload</b>
        <div class="small-muted">
            Start with your actual room
        </div>
    </div>
    """, unsafe_allow_html=True)

with top2:
    st.markdown("""
    <div class="metric">
        <b>02 · Personalize</b>
        <div class="small-muted">
            Set style, palette and details
        </div>
    </div>
    """, unsafe_allow_html=True)

with top3:
    st.markdown("""
    <div class="metric">
        <b>03 · Visualize</b>
        <div class="small-muted">
            Generate and compare concepts
        </div>
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# MAIN DESIGN AREA
# =========================================================

st.write("")

left, right = st.columns(
    [0.92, 1.08],
    gap="large"
)


# =========================================================
# LEFT COLUMN - IMAGE UPLOAD
# =========================================================

with left:

    st.subheader("01  Your room")

    uploaded = st.file_uploader(
        "Upload a clear room photograph",
        type=["jpg", "jpeg", "png"],
        help=(
            "For best results, use a well-lit photo "
            "showing as much of the room as possible."
        )
    )

    if uploaded:

        try:

            raw = uploaded.getvalue()

            prepared = prepare_image(
                Image.open(io.BytesIO(raw))
            )

            st.session_state.original_bytes = (
                image_to_bytes(prepared)
            )

            st.image(
                prepared,
                caption=(
                    f"Original room · "
                    f"{image_dimensions(prepared)}"
                ),
                use_container_width=True
            )

        except Exception as exc:

            st.error(
                f"Could not read this image: {exc}"
            )

            st.session_state.original_bytes = None

    else:

        st.session_state.original_bytes = None

        st.info(
            "Your uploaded room photo will appear here."
        )


# =========================================================
# RIGHT COLUMN - DESIGN PREFERENCES
# =========================================================

with right:

    st.subheader("02  Your design direction")

    room_type = st.selectbox(
        "Room type",
        [
            "Living room",
            "Bedroom",
            "Kitchen",
            "Home office",
            "Dining room",
            "Studio apartment",
            "Bathroom"
        ]
    )

    style = st.selectbox(
        "Interior style",
        [
            "Modern minimalist",
            "Scandinavian",
            "Luxury contemporary",
            "Bohemian",
            "Industrial",
            "Japandi",
            "Traditional Indian",
            "Mid-century modern"
        ]
    )

    palette = st.selectbox(
        "Colour palette",
        [
            "Warm neutrals · ivory, beige, oak",
            "Earthy · terracotta, olive, sand",
            "Cool calm · white, grey, muted blue",
            "Monochrome · black, white, charcoal",
            "Jewel tones · emerald, navy, brass",
            "Let AI choose a balanced palette"
        ]
    )

    budget = st.selectbox(
        "Design budget preference",
        [
            "Budget-friendly",
            "Mid-range",
            "Premium look"
        ]
    )

    preserve = st.toggle(
        "Preserve existing room layout and architecture",
        value=True
    )

    instructions = st.text_area(
        "Your custom instructions (optional)",
        placeholder=(
            "Example: Add a compact L-shaped sofa, "
            "warm ambient lighting, indoor plants "
            "and hidden storage."
        ),
        height=105
    )

    variation = st.select_slider(
        "Variation",
        options=[
            "1 · Balanced",
            "2 · Creative",
            "3 · Bold"
        ],
        value="1 · Balanced"
    )


# =========================================================
# GENERATE BUTTON
# =========================================================

st.write("")

generate_col, note_col = st.columns([1, 2])

with generate_col:

    generate = st.button(
        "✨  Generate my room redesign",
        type="primary",
        use_container_width=True
    )

with note_col:

    st.caption(
        "AI generation can take a little time. "
        "Results depend on the image, prompt and model availability."
    )


# =========================================================
# IMAGE GENERATION
# =========================================================

if generate:

    if not st.session_state.original_bytes:

        st.error(
            "Please upload a room image first."
        )

    elif not API_READY:

        st.error(
            "Cloudflare credentials are missing. "
            "Add CLOUDFLARE_API_TOKEN and "
            "CLOUDFLARE_ACCOUNT_ID to your .env file."
        )

    else:

        source = Image.open(
            io.BytesIO(
                st.session_state.original_bytes
            )
        ).convert("RGB")

        prompt = build_design_prompt(
            room_type,
            style,
            palette,
            budget,
            preserve,
            instructions,
            variation
        )

        with st.spinner(
            "The AI design studio is reimagining your space..."
        ):

            try:

                result, explanation = generate_redesign(
                    source,
                    prompt
                )

                stamp = datetime.now().strftime(
                    "%Y%m%d_%H%M%S"
                )

                filename = (
                    f"redesign_{stamp}_"
                    f"{uuid.uuid4().hex[:6]}.png"
                )

                out_path = GENERATED_DIR / filename

                result.save(
                    out_path,
                    format="PNG"
                )

                # Save both original and generated images
                # with each result for accurate comparison.

                st.session_state.results.insert(
                    0,
                    {
                        "image": image_to_bytes(result),

                        "original_image": (
                            st.session_state.original_bytes
                        ),

                        "style": style,
                        "room": room_type,
                        "palette": palette,
                        "prompt": prompt,
                        "explanation": explanation,
                        "path": str(out_path)
                    }
                )

                st.success(
                    "Your design concept is ready!"
                )

            except Exception as exc:

                st.error(
                    f"Image generation failed: {exc}"
                )

                st.info(
                    "Check your Cloudflare credentials, "
                    "internet connection, model availability "
                    "and account quota. No placeholder image "
                    "has been presented as an AI result."
                )


# =========================================================
# DESIGN RESULTS
# =========================================================

if st.session_state.results:

    st.divider()

    st.subheader("03  Your design result")

    latest = st.session_state.results[0]

    before, after = st.columns(
        2,
        gap="large"
    )

    # BEFORE IMAGE

    with before:

        st.markdown(
            "**BEFORE · Original room**"
        )

        st.image(
            latest["original_image"],
            use_container_width=True
        )

    # AFTER IMAGE

    with after:

        st.markdown(
            "**AFTER · AI redesign**"
        )

        st.image(
            latest["image"],
            use_container_width=True
        )

        st.download_button(
            "⬇ Download redesigned image",
            data=latest["image"],
            file_name="ai_interior_redesign.png",
            mime="image/png",
            use_container_width=True
        )

    st.markdown(
        f"**Design concept:** "
        f"{latest['room']} · {latest['style']}"
    )

    if latest["explanation"]:

        st.info(
            latest["explanation"]
        )


    # =====================================================
    # FURNITURE RECOMMENDATIONS
    # =====================================================

    st.markdown(
        "### Suggested furniture & finishing touches"
    )

    recs = get_recommendations(
        latest["room"],
        latest["style"],
        latest["palette"]
    )

    cols = st.columns(3)

    for i, item in enumerate(recs):

        with cols[i % 3]:

            st.markdown(
                f"""
                <div class="panel">
                    <b>{item[0]}</b>
                    <div class="small-muted">
                        {item[1]}
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )


    # =====================================================
    # PREVIOUS DESIGN VARIATIONS
    # =====================================================

    if len(st.session_state.results) > 1:

        st.markdown(
            "### Previous design variations"
        )

        previous_results = st.session_state.results[1:4]

        cols = st.columns(
            min(3, len(previous_results))
        )

        for i, item in enumerate(previous_results):

            with cols[i]:

                st.image(
                    item["image"],
                    use_container_width=True
                )

                st.caption(
                    f"{item['room']} · {item['style']}"
                )


else:

    st.divider()

    st.subheader("03  Your design result")

    with st.container(border=True):

        st.markdown(
            "**Your redesigned room will appear here.**"
        )

        st.caption(
            "Upload a photo, customize the design "
            "and select Generate to create a real "
            "AI-edited image."
        )



# =========================================================
# ABOUT PROJECT
# =========================================================

with st.expander("About this prototype"):

    st.write(
        "This prototype uses Cloudflare Workers AI "
        "for image-to-image generation. It edits the "
        "uploaded room photograph according to the "
        "selected design brief."
    )

    st.write(
        "It is intended for visualization and ideation, "
        "not for construction drawings, exact measurements, "
        "structural planning or guaranteed product matching."
    )

    st.caption(
        "AI-generated designs may alter small architectural "
        "details. Always verify dimensions, safety and "
        "feasibility before implementing a design."
    )
