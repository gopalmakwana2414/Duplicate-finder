import streamlit as st
import os
import tempfile
from core.hashing import find_exact_duplicates
from core.similarity import find_near_duplicates
from utils.storage import format_size

st.set_page_config(page_title="Smart Duplicate Finder", layout="wide")

st.title("Smart Duplicate File Finder (AI Powered)")
st.write("Detect exact and near-duplicate files using hashing and AI similarity.")

# SETTINGS PANEL

st.sidebar.header("⚙ Settings")

similarity_threshold = st.sidebar.slider(
    "Similarity Threshold",
    min_value=0.70,
    max_value=0.99,
    value=0.90,
    step=0.01
)
# INPUT METHOD

input_method = st.radio(
    "Choose Input Method:",
    ["Enter Folder Paths", "Upload Files (Drag & Drop)"]
)

folders = []

if input_method == "Enter Folder Paths":
    folders_input = st.text_area("Enter Folder Paths (one per line):")
    if folders_input.strip():
        folders = folders_input.split("\n")

else:
    uploaded_files = st.file_uploader(
        "Drag and Drop Files Here",
        accept_multiple_files=True
    )

    if uploaded_files:
        temp_dir = tempfile.mkdtemp()

        for uploaded_file in uploaded_files:
            file_path = os.path.join(temp_dir, uploaded_file.name)
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

        folders = [temp_dir]

# -------------------------------------------------
# SCAN
# -------------------------------------------------

if st.button("🔍 Start Scanning"):

    if folders:

        with st.spinner("Scanning for exact duplicates..."):
            exact_duplicates, saved_space, total_files = find_exact_duplicates(folders)

        with st.spinner("Scanning for near-duplicate images..."):
            near_duplicates = find_near_duplicates(folders)

        # Filter by threshold
        near_duplicates = [
            (img1, img2, score)
            for img1, img2, score in near_duplicates
            if score >= similarity_threshold
        ]

        st.success("Scan Completed!")

        # ---------------- METRICS ----------------
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Files Scanned", total_files)
        col2.metric("Exact Duplicate Groups", len(exact_duplicates))
        col3.metric("Near Duplicate Pairs", len(near_duplicates))

        # ---------------- EXACT DUPLICATES ----------------
        st.header("📂 Exact Duplicates")

        if exact_duplicates:
            for group in exact_duplicates.values():
                with st.expander("Duplicate Group"):
                    for file in group:
                        colA, colB = st.columns([4,1])
                        colA.write(file)

                        if colB.button("Delete", key=file):
                            try:
                                os.remove(file)
                                st.warning(f"Deleted: {file}")
                            except:
                                st.error("Could not delete file.")
        else:
            st.write("No exact duplicates found.")

        # ---------------- NEAR DUPLICATES ----------------
        st.header(" Near Duplicate Images")

        if near_duplicates:
            for img1, img2, score in near_duplicates:

                st.write(f"### Similarity: {score:.2f}")

                col1, col2 = st.columns(2)

                try:
                    col1.image(img1, caption=os.path.basename(img1), use_column_width=True)
                    col2.image(img2, caption=os.path.basename(img2), use_column_width=True)
                except:
                    col1.write(img1)
                    col2.write(img2)

                st.write("---")
        else:
            st.write("No near-duplicate images found.")

        # ---------------- STORAGE REPORT ----------------
        st.header("💾 Storage Saving Report")
        st.success(f"Estimated Space Saved: {format_size(saved_space)}")

        # ---------------- DOWNLOAD REPORT ----------------
        report_text = f"""
Smart Duplicate Finder Report

Total Files Scanned: {total_files}
Exact Duplicate Groups: {len(exact_duplicates)}
Near Duplicate Pairs: {len(near_duplicates)}
Estimated Space Saved: {format_size(saved_space)}
"""

        st.download_button(
            label="📥 Download Report",
            data=report_text,
            file_name="duplicate_report.txt",
            mime="text/plain"
        )

    else:
        st.warning("Please provide folder path or upload files first.")

# -------------------------------------------------
# FOOTER
# -------------------------------------------------

st.markdown("---")
st.markdown(
    "<center>© 2026 Gopal Makwana. All rights reserved.</center>",
    unsafe_allow_html=True
)
