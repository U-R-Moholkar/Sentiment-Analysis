from langchain_openai import AzureChatOpenAI
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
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
