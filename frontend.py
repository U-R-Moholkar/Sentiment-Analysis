import streamlit as st
import requests

# Set up the Streamlit app
st.title("AI Summary and Sentiment/Emoji Translator")
st.write("Paste your text below, and the app will generate a summary, sentiment analysis, and highlights with emojis.")

# Input text box
input_text = st.text_area("Enter your text (up to two pages):", height=300)

# Button to trigger the API call
if st.button("Generate Summary and Sentiment"):
    if input_text.strip():
        try:
            # Call the FastAPI backend
            response = requests.post("http://127.0.0.1:8000/summarize", json={"text": input_text})
            if response.status_code == 200:
                result = response.json()

                # Display the results
                st.subheader("Summary")
                st.write(result["summary"])

                st.subheader("Sentiment")
                st.write(result["sentiment"].capitalize())

                st.subheader("Highlights")
                for highlight in result["highlights"]:
                    st.write(highlight)
            else:
                st.error(f"Error: {response.status_code} - {response.text}")
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
    else:
        st.warning("Please enter some text before generating the summary.")