import asyncio
import os

from dotenv import load_dotenv
load_dotenv()

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from azure.ai.agentserver.responses import (
    CreateResponse,
    ResponseContext,
    ResponsesAgentServerHost,
    TextResponse,
)  

PROJECT_ENDPOINT = os.getenv("FOUNDRY_PROJECT_ENDPOINT") or os.getenv("PROJECT_ENDPOINT")
MODEL_NAME = os.getenv("AZURE_AI_MODEL_DEPLOYMENT_NAME", "gpt-5.4-mini")

SYSTEM_PROMPT = "You are a helpful assistant. Reply briefly and clearly."

project = AIProjectClient(endpoint=PROJECT_ENDPOINT, credential=DefaultAzureCredential())
openai_client = project.get_openai_client()

app = ResponsesAgentServerHost()


def ask_llm(user_input: str) -> str:
    response = openai_client.responses.create(
        model=MODEL_NAME,
        instructions=SYSTEM_PROMPT,
        input=user_input,
    )
    return response.output_text


@app.response_handler
async def handler(
    request: CreateResponse,
    context: ResponseContext,
    _cancellation_signal: asyncio.Event,
):
    user_input = await context.get_input_text() or ""

    try:
        reply = await asyncio.to_thread(ask_llm, user_input)
    except Exception as e:
        reply = f"Error: {type(e).__name__}: {e}"

    return TextResponse(context, request, text=reply)


app.run()