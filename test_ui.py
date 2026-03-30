import streamlit as st
import requests
import pandas as pd
from fpdf import FPDF
import os

# --- SETTINGS ---
st.set_page_config(page_title="Normal New Inc: Practice Lab", layout="wide")
st.title("🧪 Normal New Inc: API Practice Lab")
st.info("This lab uses a 'Mock' API to test your UI and PDF features before we go live.")

SAVED_FILE = "practice_leads.csv"

# --- PDF GENERATOR ---
def create_pdf(df):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt="Normal New Inc: Practice Report", ln=True, align='C')
    pdf.set_font("Arial", size=10)
    for index, row in df.iterrows():
        pdf.ln(10)
        pdf.multi_cell(0, 10, txt=f"Project: {row['Title']}")
        pdf.cell(0, 10, txt=f"Source ID: {row['ID']}", ln=True)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    return pdf.output(dest='S').encode('latin-1')

# --- TABS ---
tab1, tab2 = st.tabs(["🔎 Mock Search", "📁 Saved Items"])

with tab1:
    st.subheader("Simulated Business Opportunities")
    if st.button("Fetch Mock Data"):
        # We are using a public 'Post' API to simulate contract listings
        response = requests.get("https://jsonplaceholder.typicode.com/posts?_limit=10")
        
        if response.status_code == 200:
            data = response.json()
            for item in data:
                # We rename 'title' and 'body' to look like 'Contract' and 'Agency'
                title = item['title'].upper()
                summary = item['body']
                item_id = item['id']
                
                col1, col2 = st.columns([4, 1])
                with col1:
                    st.markdown(f"### 📍 {title}")
                    st.write(summary)
                with col2:
                    if st.button("Save Item", key=f"btn_{item_id}"):
                        new_row = pd.DataFrame([[title, item_id, summary]], columns=["Title", "ID", "Summary"])
                        new_row.to_csv(SAVED_FILE, mode='a', header=not os.path.exists(SAVED_FILE), index=False)
                        st.toast(f"Saved Project #{item_id}!")
        else:
            st.error("Mock API is down.")

with tab2:
    if os.path.exists(SAVED_FILE):
        df = pd.read_csv(SAVED_FILE).drop_duplicates()
        st.table(df) # Clean list view
        
        # PDF Export
        pdf_bytes = create_pdf(df)
        st.download_button("📥 Export Practice PDF", data=pdf_bytes, file_name="Practice_Leads.pdf")
        
        if st.button("🗑️ Reset Practice Lab"):
            os.remove(SAVED_FILE)
            st.rerun()
    else:
        st.write("No items saved yet. Go to the Search tab!")
