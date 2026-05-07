import streamlit as st
import pandas as pd
import requests
N8N_WEBHOOK_URL = "https://pjayakrishnareddy.app.n8n.cloud/webhook/fc8db2b7-e360-4804-b99f-621a921b32c0"

st.set_page_config(page_title="DataBeat: Discrepancy Engine", layout="wide")
st.title("DataBeat: Agentic Discrepancy Resolution Engine")
st.markdown("Automated Root-Cause Analysis for Ad Server vs. SSP Impression Drops.")

# --- NEW USER INPUT SECTION ---
st.write("### Upload AdTech Logs")
uploaded_file = st.file_uploader("Upload your merged Ad Server and SSP logs (CSV or JSON)", type=["csv", "json"])

# Only show the rest of the app if a file has been uploaded
if uploaded_file is not None:
    
    # 1. Read the uploaded file into a Pandas DataFrame
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        elif uploaded_file.name.endswith('.json'):
            df = pd.read_json(uploaded_file)
            
        # Display a preview of the data so the user knows it loaded correctly
        st.write("### Data Preview")
        st.dataframe(df.head())
        
        # 2. Convert the DataFrame into the JSON format expected by your n8n Webhook
        # orient='records' turns rows into a list of dictionaries, exactly like our dummy payload
        log_data = df.to_dict(orient='records')
        user_payload = {"logs": log_data}

    except Exception as e:
        st.error(f"Error reading the file: {e}")
        st.stop() # Stops execution if the file is corrupted

    # 3. The Trigger Button (Now using 'user_payload')
    if st.button("Run AI Discrepancy Analysis"):
        with st.spinner("Sending data to n8n and waiting for AI response..."):
            try:
                # Sending the POST request with the dynamically generated payload
                response = requests.post(N8N_WEBHOOK_URL, json=user_payload)
                
                if response.status_code == 200:
                    st.success("Analysis Complete!")
                    st.markdown("### AI Agent Diagnosis:")
                    
                    try:
                        st.json(response.json())
                    except ValueError:
                        st.info(response.text)
                else:
                    st.error(f"Failed to connect. Status code: {response.status_code}")
                    st.write("Response Details:", response.text)
                    
            except Exception as e:
                st.error(f"A connection error occurred: {e}")
else:
    st.info("Please upload a CSV or JSON file to begin the analysis.")