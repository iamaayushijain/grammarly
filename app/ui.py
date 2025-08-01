import streamlit as st
import requests
import json
import time
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# API configuration
API_URL = "http://localhost:8000"

def check_api_status():
    try:
        response = requests.get(f"{API_URL}/status")
        if response.status_code == 200:
            return response.json()
        return None
    except Exception as e:
        logger.error(f"Error checking API status: {e}")
        return None

def correct_grammar(text):
    try:
        response = requests.post(
            f"{API_URL}/grammar/correct",
            json={"text": text}
        )
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        logger.error(f"Error calling grammar correction API: {e}")
        st.error(f"Error calling API: {e}")
        return None

def paraphrase_text(text, model_type="short", num_return_sequences=1):
    try:
        response = requests.post(
            f"{API_URL}/paraphrase",
            json={
                "text": text,
                "model_type": model_type,
                "num_return_sequences": num_return_sequences
            }
        )
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        logger.error(f"Error calling paraphrasing API: {e}")
        st.error(f"Error calling API: {e}")
        return None

def main():
    st.set_page_config(
        page_title="Grammar & Paraphrasing Tool",
        page_icon="✏️",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("Grammar & Paraphrasing Tool")
    st.write("An open-source alternative to Grammarly for grammar correction and text paraphrasing.")
    
    # Check API status
    status = check_api_status()
    if status:
        st.sidebar.success("API Connected")
        grammar_available = status.get("grammar_model") == "loaded"
        paraphraser_available = status.get("paraphraser_model") == "loaded"
        
        if not grammar_available:
            st.sidebar.warning("Grammar model not loaded")
        if not paraphraser_available:
            st.sidebar.warning("Paraphraser model not loaded")
    else:
        st.sidebar.error("API Not Available")
        st.error("The backend API is not running. Please start the API with 'uvicorn app.api:app --reload'")
        return
    
    # Sidebar
    st.sidebar.title("Options")
    task = st.sidebar.radio(
        "Select Task", 
        ["Grammar Correction", "Paraphrasing"]
    )
    
    # Text input
    st.write("### Input Text")
    input_text = st.text_area("Enter your text here:", height=200)
    
    if task == "Grammar Correction":
        if st.button("Correct Grammar", disabled=not grammar_available):
            if not input_text:
                st.warning("Please enter some text to correct.")
                return
            
            with st.spinner("Correcting grammar..."):
                result = correct_grammar(input_text)
                
            if result:
                st.write("### Original Text")
                st.write(result["original"])
                
                st.write("### Corrected Text")
                st.write(result["corrected"])
                
                st.info(f"Processing time: {result['processing_time']:.2f} seconds")
    
    else:  # Paraphrasing
        col1, col2 = st.sidebar.columns(2)
        with col1:
            model_type = st.selectbox("Model Type", ["short", "long"])
        with col2:
            num_sequences = st.slider("Number of Variations", 1, 5, 1)
            
        if st.button("Paraphrase Text", disabled=not paraphraser_available):
            if not input_text:
                st.warning("Please enter some text to paraphrase.")
                return
            
            with st.spinner("Paraphrasing text..."):
                result = paraphrase_text(
                    input_text, 
                    model_type=model_type,
                    num_return_sequences=num_sequences
                )
                
            if result:
                st.write("### Original Text")
                st.write(result["original"])
                
                st.write("### Paraphrased Text")
                for i, text in enumerate(result["paraphrased"], 1):
                    st.write(f"**Version {i}:**")
                    st.write(text)
                
                st.info(f"Processing time: {result['processing_time']:.2f} seconds")
    
    # Footer
    st.sidebar.markdown("---")
    st.sidebar.info("This tool uses open-source models for grammar correction and paraphrasing.")

if __name__ == "__main__":
    main() 