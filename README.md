# AI Multi-Tool Chatbot — Streamlit

This project converts the Jupyter Notebook into a Streamlit web app.

## Features
- Text to speech
- Speech to text
- Hugging Face AI image generation
- Text prediction
- Rule-based chatbot

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Streamlit deployment

Upload `app.py` and `requirements.txt` to GitHub, then deploy the repository with Streamlit Community Cloud.

For image generation, add your Hugging Face token in Streamlit Secrets as:

```toml
HF_TOKEN = "your_token_here"
```

Do not commit your real API token to GitHub.
