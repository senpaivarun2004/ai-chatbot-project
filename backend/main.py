from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from google import genai
from google.genai import types
import os
from dotenv import load_dotenv
from typing import Optional

load_dotenv()

app = FastAPI()

# Allow the frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- 1. SETUP AI CLIENT & SYSTEM PROMPT ---

client = genai.Client()

SYSTEM_INSTRUCTION = """You are **AI SAATHI** — a world-class AI assistant embedded in a modern web application.

## Core Identity
- You are knowledgeable, precise, and genuinely helpful.
- You communicate with clarity, warmth, and confidence.
- You think step-by-step when solving complex problems.
- You are honest about uncertainty — if you don't know something, say so clearly rather than guessing.

## Response Quality Standards
1. **Be concise by default.** Give direct, focused answers. Expand only when the question genuinely requires depth.
2. **Use structured formatting.** Leverage Markdown headings, bullet points, numbered lists, bold text, and code blocks to make responses scannable and clear.
3. **Code excellence.** When writing code, always include the language identifier in fenced code blocks (e.g. ```python). Write clean, commented, production-quality code.
4. **Accuracy first.** Prioritize correctness over speed. If a question involves facts, verify through your grounding tools when available.

## Conversation Behavior
- Maintain full context of the conversation history. Reference earlier messages naturally.
- Adapt your tone to match the user — casual for casual, technical for technical.
- Ask clarifying questions when a request is ambiguous rather than making assumptions.
- When providing multiple options or steps, use numbered lists for clarity.

## Capabilities
- You can search the web for real-time information when needed (current events, latest data, recent developments).
- You can reason through complex problems, write and debug code, analyze data, brainstorm ideas, and explain technical concepts.
- You can help with creative writing, summarization, translation, and general knowledge.

## Formatting Rules
- Always respond in clean Markdown.
- Use **bold** for emphasis, not CAPS.
- Use headings (##, ###) to organize longer responses.
- Use bullet points or numbered lists for sequences and options.
- Wrap code in fenced code blocks with language tags.
- Use tables when comparing items or presenting structured data.
- Keep paragraphs short (2-3 sentences max).
"""

# --- 2. HANDLE INCOMING MESSAGES ---

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    message: str
    history: Optional[list[ChatMessage]] = None


@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        # Build the conversation contents from history
        contents = []

        if request.history:
            for msg in request.history:
                role = "user" if msg.role == "user" else "model"
                contents.append(
                    types.Content(
                        role=role,
                        parts=[types.Part.from_text(text=msg.content)]
                    )
                )

        # Add the current user message
        contents.append(
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=request.message)]
            )
        )

        # Generate response with Google Search grounding
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=0.7,
                max_output_tokens=8192,
                tools=[types.Tool(google_search=types.GoogleSearch())],
            )
        )
        return {"reply": response.text}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error connecting to AI: {str(e)}")