import json
import sys

import streamlit as st

import run

# Lets "python app.py" start the web app
if __name__ == "__main__" and not st.runtime.exists():
    from streamlit.web import cli
    sys.argv = ["streamlit", "run", __file__, "--server.address=localhost"]
    sys.exit(cli.main())

st.set_page_config(page_title="Listing Writer", page_icon="🛍️")
st.title("🛍️ Listing Writer")
st.caption("A few facts in, a ready-to-check product listing out.")

LIMITS = {"Etsy": 140, "eBay": 80, "Allegro": 75, "Own shop": 100}

model = st.selectbox("AI model", list(run.PROVIDERS), format_func=run.PROVIDERS.get)

with st.form("product"):
    name = st.text_input("Product name", max_chars=100)
    features = st.text_area("Key features", max_chars=1000,
                            placeholder="handmade, 300 ml, blue glaze")
    buyer = st.text_input("Target buyer (optional)", max_chars=100)
    left, mid, right = st.columns(3)
    platform = left.selectbox("Platform", list(LIMITS))
    tone = mid.selectbox("Tone", ["friendly", "professional", "playful"])
    language = right.selectbox("Language", ["English", "Polish", "German"])
    submitted = st.form_submit_button("✨ Write listing", type="primary")

if submitted:
    st.session_state.pop("result", None)
    if not name.strip() or not features.strip():
        st.warning("Add a product name and at least one feature.")
    else:
        details = json.dumps({
            "name": name, "features": features, "buyer": buyer,
            "platform": platform, "tone": tone, "language": language,
            "max_title_length": LIMITS[platform]}, ensure_ascii=False, indent=2)
        try:
            with st.spinner("Writing and checking..."):
                st.session_state.result = run.generate(details, model)
        except SystemExit as error:  # run.py reports API errors this way
            st.error(str(error))
        except Exception as error:
            st.error(f"Something went wrong: {error}")

if "result" in st.session_state:
    listing, problems = st.session_state.result
    if problems:
        st.warning("Check by hand:\n\n" + "\n".join(f"- {p}" for p in problems))
    preview, copy = st.tabs(["Preview", "Copy text"])
    preview.markdown(listing)
    copy.code(listing, language=None, wrap_lines=True)
    st.download_button("Download", listing, file_name="listing.md")
