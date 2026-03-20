# AZURE_OPENAI_API_KEY=<AZURE_OPENAI_API_KEY>
# AZURE_OPENAI_ENDPOINT=<AZURE_OPENAI_ENDPOINT>
# AZURE_OPENAI_API_VERSION=<AZURE_OPENAI_API_VERSION>
# AZURE_OPENAI_DEPLOYMENT_NAME=<AZURE_OPENAI_DEPLOYMENT_NAME>
# AZURE_OPENAI_MODEL_NAME=<AZURE_OPENAI_MODEL_NAME>
 
from langchain_openai import AzureChatOpenAI
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from dotenv import load_dotenv
import os
 
# Load environment variables from .env file
load_dotenv()

llm = AzureChatOpenAI(
   deployment_name=os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME"),
   model_name=os.getenv("AZURE_OPENAI_MODEL_NAME"),
   azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
   openai_api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
   openai_api_key=os.getenv("AZURE_OPENAI_API_KEY"),
   temperature=1.0,
)

# Define the FastAPI app
app = FastAPI()

# Define a request model
class ChatRequest(BaseModel):
    message: str

# Define a response model
class ChatResponse(BaseModel):
    response: str

# Create a FastAPI endpoint for the chat functionality
@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    try:
        # Use the AzureChatOpenAI instance to generate a response
        ai_response = llm.invoke(request.message)
        # Extract the string content from the AIMessage object
        response_content = ai_response.content if hasattr(ai_response, 'content') else str(ai_response)
        return ChatResponse(response=response_content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Define a request model for the summary and sentiment translator
class SummaryRequest(BaseModel):
    text: str  # The input text (two pages of information)

# Define a response model for the summary and sentiment translator
class SummaryResponse(BaseModel):
    summary: str  # The four-line summary
    sentiment: str  # The sentiment detail (positive/neutral/negative)
    highlights: List[str]  # Highlight sentences with emojis

# Create a FastAPI endpoint for the summary and sentiment translator
@app.post("/summarize", response_model=SummaryResponse)
async def summarize_endpoint(request: SummaryRequest):
    try:
        # Use the AzureChatOpenAI instance to generate a response
        input_text = request.text
        prompt = (
            "Analyze the following text and provide: "
            "1. A four-line summary of the text. "
            "2. The overall sentiment (positive, neutral, or negative). "
            "3. Highlighted sentences with emojis that justify the sentiment.\n\n"
            f"Text: {input_text}"
        )
        ai_response = llm.invoke(prompt)

        # Parse the AI response (assuming a structured response is returned)
        response_lines = ai_response.content.split("\n")
        summary = response_lines[0] if len(response_lines) > 0 else ""
        sentiment = response_lines[1] if len(response_lines) > 1 else "neutral"
        highlights = response_lines[2:] if len(response_lines) > 2 else []

        return SummaryResponse(summary=summary, sentiment=sentiment, highlights=highlights)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
