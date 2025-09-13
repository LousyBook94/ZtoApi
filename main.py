# Debug Response flag - ONLY FOR TESTING
# \/\/\/\/\/\/\/\/\/\/\/\/\/
Debug_Response = False  # Set as True for testing, will print response content
# ^^^^^^^^^^^^^^^^^^^^^^^^^
import os
import json
import time
import asyncio
import logging
import re  # Added missing import
from datetime import datetime
from typing import Dict, List, Optional, Any, Union
from dataclasses import dataclass, field
from collections import deque
import httpx
from fastapi import FastAPI, Request, Response, HTTPException, Depends
from fastapi.responses import HTMLResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
# Load environment variables from .env file
from dotenv import load_dotenv
load_dotenv()

# Configuration
DEBUG_MODE = os.getenv("DEBUG_MODE", "true").lower() != "false"
DEFAULT_STREAM = os.getenv("DEFAULT_STREAM", "true").lower() != "false"
DASHBOARD_ENABLED = os.getenv("DASHBOARD_ENABLED", "true").lower() != "false"
UPSTREAM_URL = os.getenv("UPSTREAM_URL", "https://chat.z.ai/api/chat/completions")
DEFAULT_KEY = os.getenv("DEFAULT_KEY", "sk-your-key")
ZAI_TOKEN = os.getenv("ZAI_TOKEN", "")
PORT = int(os.getenv("PORT", "9090"))
# Browser headers for upstream requests
X_FE_VERSION = "prod-fe-1.0.70"
BROWSER_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36 Edg/139.0.0.0"
SEC_CH_UA = "\"Not;A=Brand\";v=\"99\", \"Microsoft Edge\";v=\"139\", \"Chromium\";v=\"139\""
SEC_CH_UA_MOB = "?0"
SEC_CH_UA_PLAT = "\"Windows\""
ORIGIN_BASE = "https://chat.z.ai"
ANON_TOKEN_ENABLED = os.getenv("ANON_TOKEN_ENABLED", "true").lower() != "false"

# Set up logging
logging.basicConfig(level=logging.INFO if DEBUG_MODE else logging.WARNING)
logger = logging.getLogger(__name__)

# Data Models
@dataclass
class RequestStats:
    total_requests: int = 0
    successful_requests: int = 0
    failed_requests: int = 0
    last_request_time: datetime = field(default_factory=datetime.now)
    average_response_time: float = 0.0

@dataclass
class LiveRequest:
    id: str
    timestamp: datetime
    method: str
    path: str
    status: int
    duration: int
    user_agent: str
    model: Optional[str] = None

class MessageContent(BaseModel):
    type: str
    text: Optional[str] = None
    image_url: Optional[Dict[str, str]] = None
    video_url: Optional[Dict[str, str]] = None
    document_url: Optional[Dict[str, str]] = None
    audio_url: Optional[Dict[str, str]] = None

class Message(BaseModel):
    role: str
    content: Union[str, List[MessageContent]]

class OpenAIRequest(BaseModel):
    model: str
    messages: List[Message]
    stream: Optional[bool] = DEFAULT_STREAM
    temperature: Optional[float] = None
    max_tokens: Optional[int] = None

class Choice(BaseModel):
    index: int
    message: Optional[Message] = None
    delta: Optional[Dict[str, str]] = None
    finish_reason: Optional[str] = None

class PromptTokensDetails(BaseModel):
    cached_tokens: int = 0

class Usage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    prompt_tokens_details: Optional[PromptTokensDetails] = None
    words: Optional[int] = None

class OpenAIResponse(BaseModel):
    id: str
    object: str
    created: int
    model: str
    choices: List[Choice]
    usage: Optional[Usage] = None

class ModelInfo(BaseModel):
    id: str
    object: str = "model"
    created: int = Field(default_factory=lambda: int(time.time()))
    owned_by: str = "z.ai"

class ModelsResponse(BaseModel):
    object: str = "list"
    data: List[ModelInfo]

# Model configurations
@dataclass
class ModelConfig:
    id: str
    name: str
    upstream_id: str
    capabilities: Dict[str, bool]
    default_params: Dict[str, Any]

SUPPORTED_MODELS = [
    {
        "id": "0727-360B-API",
        "name": "GLM-4.5",
        "upstream_id": "0727-360B-API",
        "capabilities": {
            "vision": False,
            "mcp": True,
            "thinking": True
        },
        "default_params": {
            "top_p": 0.95,
            "temperature": 0.6,
            "max_tokens": 80000
        }
    },
    {
        "id": "glm-4.5v",
        "name": "GLM-4.5V",
        "upstream_id": "glm-4.5v",
        "capabilities": {
            "vision": True,
            "mcp": False,
            "thinking": True
        },
        "default_params": {
            "top_p": 0.6,
            "temperature": 0.8
        }
    }
]

# Convert to ModelConfig objects
SUPPORTED_MODELS = [ModelConfig(**model) for model in SUPPORTED_MODELS]
DEFAULT_MODEL = SUPPORTED_MODELS[0]

# Global state
stats = RequestStats()
live_requests = deque(maxlen=100)  # Store last 100 requests

# FastAPI app
# Move Swagger UI off "/docs" so we can serve our custom docs page there.
# Users can still access the OpenAPI Swagger UI at "/api-docs".
app = FastAPI(
    title="ZtoApi",
    description="OpenAI-compatible API proxy for Z.ai GLM-4.5",
    docs_url="/api-docs",
    redoc_url=None
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add middleware to track all requests
@app.middleware("http")
async def track_all_requests(request: Request, call_next):
    """Middleware to track all requests to the server."""
    start_time = time.time()
    
    # Get request information
    method = request.method
    path = request.url.path
    user_agent = request.headers.get("User-Agent", "")
    
    # Process the request
    response = await call_next(request)
    
    # Calculate duration in milliseconds
    duration = int((time.time() - start_time) * 1000)
    
    # Record the request (exclude dashboard endpoints to avoid infinite loop)
    if not path.startswith("/dashboard"):
        add_live_request(method, path, response.status_code, duration, user_agent)
    
    return response

# Mount static files for UI
import os
from pathlib import Path

# Get the absolute path to the ui directory
ui_dir = os.path.join(Path(__file__).parent.absolute(), "ui")

# Mount static files with proper path resolution
app.mount("/css", StaticFiles(directory=os.path.join(ui_dir, "css"), html=True), name="css")
app.mount("/js", StaticFiles(directory=os.path.join(ui_dir, "js"), html=True), name="js")
app.mount("/html", StaticFiles(directory=os.path.join(ui_dir, "html"), html=True), name="html")

# Utility functions
def debug_log(message: str, *args):
    if DEBUG_MODE:
        logger.info(f"[DEBUG] {message}", *args)

def normalize_model_id(model_id: str) -> str:
    """Normalize model ID to handle case differences."""
    normalized = model_id.lower().strip()
    
    model_mappings = {
        'glm-4.5v': 'glm-4.5v',
        'glm4.5v': 'glm-4.5v',
        'glm_4.5v': 'glm-4.5v',
        'gpt-4-vision-preview': 'glm-4.5v',
        '0727-360b-api': '0727-360B-API',
        'glm-4.5': '0727-360B-API',
        'glm4.5': '0727-360B-API',
        'glm_4.5': '0727-360B-API',
        'gpt-4': '0727-360B-API'
    }
    
    mapped = model_mappings.get(normalized)
    if mapped:
        debug_log(f"Model ID mapping: {model_id} → {mapped}")
        return mapped
    
    return normalized

def get_model_config(model_id: str) -> ModelConfig:
    """Get model configuration by ID."""
    normalized_model_id = normalize_model_id(model_id)
    found = next((m for m in SUPPORTED_MODELS if m.id == normalized_model_id), None)
    
    if not found:
        debug_log(f"Model config not found: {model_id} (normalized: {normalized_model_id}), using default: {DEFAULT_MODEL.name}")
    
    return found or DEFAULT_MODEL

def process_messages(messages: List[Message], model_config: ModelConfig) -> List[Message]:
    """Process and validate multimodal messages."""
    processed_messages = []
    
    for message in messages:
        processed_message = message.model_copy()
        
        # Check if it's a multimodal message
        if isinstance(message.content, list):
            debug_log(f"Multimodal message detected, content blocks: {len(message.content)}")
            
            # Check if model supports multimodal
            if not model_config.capabilities.get("vision", False):
                debug_log(f"Warning: Model {model_config.name} doesn't support multimodal, but received multimodal message")
                # Only keep text content
                text_content = "\n".join(
                    block.text for block in message.content 
                    if block.type == "text" and block.text
                )
                processed_message.content = text_content
            else:
                # Process all content types
                media_stats = {
                    "text": 0,
                    "images": 0,
                    "videos": 0,
                    "documents": 0,
                    "audios": 0
                }
                
                for block in message.content:
                    if block.type == "text" and block.text:
                        media_stats["text"] += 1
                        debug_log(f"Text content, length: {len(block.text)}")
                    elif block.type == "image_url" and block.image_url:
                        media_stats["images"] += 1
                        url = block.image_url.get("url", "")
                        if url.startswith("data:image/"):
                            debug_log(f"Image data: length {len(url)} chars")
                        else:
                            debug_log(f"Image URL: {url}")
                    elif block.type == "video_url" and block.video_url:
                        media_stats["videos"] += 1
                        url = block.video_url.get("url", "")
                        if url.startswith("data:video/"):
                            debug_log(f"Video data: length {len(url)} chars")
                        else:
                            debug_log(f"Video URL: {url}")
                    elif block.type == "document_url" and block.document_url:
                        media_stats["documents"] += 1
                        url = block.document_url.get("url", "")
                        if url.startswith("data:application/"):
                            debug_log(f"Document data: length {len(url)} chars")
                        else:
                            debug_log(f"Document URL: {url}")
                    elif block.type == "audio_url" and block.audio_url:
                        media_stats["audios"] += 1
                        url = block.audio_url.get("url", "")
                        if url.startswith("data:audio/"):
                            debug_log(f"Audio data: length {len(url)} chars")
                        else:
                            debug_log(f"Audio URL: {url}")
                
                total_media = sum(media_stats.values()) - media_stats["text"]
                if total_media > 0:
                    debug_log(f"Multimodal content stats: Text({media_stats['text']}) Images({media_stats['images']}) Videos({media_stats['videos']}) Documents({media_stats['documents']}) Audio({media_stats['audios']})")
        elif isinstance(message.content, str):
            debug_log(f"Text-only message, length: {len(message.content)}")
        
        processed_messages.append(processed_message)
    
    return processed_messages

def record_request_stats(start_time: float, path: str, status: int):
    """Record request statistics."""
    duration = time.time() - start_time
    
    stats.total_requests += 1
    stats.last_request_time = datetime.now()
    
    if 200 <= status < 300:
        stats.successful_requests += 1
    else:
        stats.failed_requests += 1
    
    # Update average response time
    if stats.total_requests > 0:
        total_duration = stats.average_response_time * (stats.total_requests - 1) + duration
        stats.average_response_time = total_duration / stats.total_requests
    else:
        stats.average_response_time = duration

def add_live_request(method: str, path: str, status: int, duration: int, user_agent: str, model: Optional[str] = None):
    """Add a live request to the tracking queue."""
    request = LiveRequest(
        id=str(int(time.time() * 1000)),
        timestamp=datetime.now(),
        method=method,
        path=path,
        status=status,
        duration=duration,
        user_agent=user_agent,
        model=model
    )
    
    live_requests.append(request)

def validate_api_key(auth_header: Optional[str]) -> bool:
    """Validate API key from Authorization header."""
    if not auth_header or not auth_header.startswith("Bearer "):
        return False
    
    api_key = auth_header[7:]  # Remove "Bearer " prefix
    return api_key == DEFAULT_KEY

async def get_anonymous_token() -> str:
    """Get anonymous token from Z.ai."""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{ORIGIN_BASE}/api/v1/auths/",
                headers={
                    "User-Agent": BROWSER_UA,
                    "Accept": "*/*",
                    "Accept-Language": "en-US,en;q=0.9",
                    "X-FE-Version": X_FE_VERSION,
                    "sec-ch-ua": SEC_CH_UA,
                    "sec-ch-ua-mobile": SEC_CH_UA_MOB,
                    "sec-ch-ua-platform": SEC_CH_UA_PLAT,
                    "Origin": ORIGIN_BASE,
                    "Referer": f"{ORIGIN_BASE}/"
                }
            )
            
            if response.status_code != 200:
                raise Exception(f"Anonymous token request failed with status {response.status_code}")
            
            data = response.json()
            if not data.get("token"):
                raise Exception("Anonymous token is empty")
            
            return data["token"]
    except Exception as error:
        debug_log(f"Failed to get anonymous token: {error}")
        raise error

def transform_thinking(content: str) -> str:
    """Transform thinking content."""
    # Remove <summary>...</summary>
    result = re.sub(r"<summary>.*?</summary>", "", content, flags=re.DOTALL)
    # Clean up remaining custom tags
    result = result.replace("</thinking>", "")
    result = result.replace("<Full>", "")
    result = result.replace("</Full>", "")
    result = result.strip()
    
    # Handle thinking tags based on mode
    THINK_TAGS_MODE = "strip"  # Default mode
    if THINK_TAGS_MODE == "think":
        result = re.sub(r"<details[^>]*>", "<thinking>", result, flags=re.DOTALL)
        result = result.replace("</details>", "</thinking>")
    elif THINK_TAGS_MODE == "strip":
        result = re.sub(r"<details[^>]*>", "", result, flags=re.DOTALL)
        result = result.replace("</details>", "")
    
    # Handle line prefixes
    result = re.sub(r"^> ", "", result, flags=re.MULTILINE)
    result = result.replace("\n> ", "\n")
    return result.strip()

async def call_upstream(upstream_req: Dict[str, Any], chat_id: str, auth_token: str) -> httpx.Response:
    """Call upstream API with proper headers."""
    debug_log(f"Calling upstream API: {UPSTREAM_URL}")
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            UPSTREAM_URL,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
                "User-Agent": BROWSER_UA,
                "Authorization": f"Bearer {auth_token}",
                "Accept-Language": "en-US",
                "sec-ch-ua": SEC_CH_UA,
                "sec-ch-ua-mobile": SEC_CH_UA_MOB,
                "sec-ch-ua-platform": SEC_CH_UA_PLAT,
                "X-FE-Version": X_FE_VERSION,
                "Origin": ORIGIN_BASE,
                "Referer": f"{ORIGIN_BASE}/c/{chat_id}"
            },
            json=upstream_req,
            timeout=60.0
        )
        
        debug_log(f"Upstream response status: {response.status_code}")
        return response

# API Endpoints
@app.get("/", response_class=HTMLResponse)
async def handle_index():
    """Handle index page."""
    with open('ui/html/index.html', 'r', encoding='utf-8') as f:
        return HTMLResponse(f.read())

@app.get("/v1/models", response_model=ModelsResponse)
async def handle_models():
    """Handle models endpoint."""
    models = [
        ModelInfo(id=model.name, name=model.name)
        for model in SUPPORTED_MODELS
    ]
    
    return ModelsResponse(data=models)

@app.post("/v1/chat/completions")
async def handle_chat_completions(request: Request):
    """Handle chat completions endpoint."""
    start_time = time.time()
    user_agent = request.headers.get("User-Agent", "")
    
    debug_log("Received chat completions request")
    debug_log(f"User-Agent: {user_agent}")
    
    # Check for Cherry Studio
    is_cherry_studio = "cherry" in user_agent.lower() or "studio" in user_agent.lower()
    if is_cherry_studio:
        debug_log(f"Detected Cherry Studio client: {user_agent}")
    
    # Validate API Key
    auth_header = request.headers.get("Authorization")
    if not validate_api_key(auth_header):
        debug_log("Missing or invalid Authorization header")
        duration = int((time.time() - start_time) * 1000)  # Convert to milliseconds
        record_request_stats(start_time, "/v1/chat/completions", 401)
        add_live_request("POST", "/v1/chat/completions", 401, duration, user_agent)
        raise HTTPException(status_code=401, detail="Missing or invalid Authorization header")
    
    debug_log("API key validation successful")
    
    # Parse request body
    try:
        body = await request.json()
        debug_log(f"Received request body: {len(str(body))} chars")
    except Exception as error:
        debug_log(f"Failed to read request body: {error}")
        duration = int((time.time() - start_time) * 1000)  # Convert to milliseconds
        record_request_stats(start_time, "/v1/chat/completions", 400)
        add_live_request("POST", "/v1/chat/completions", 400, duration, user_agent)
        raise HTTPException(status_code=400, detail="Failed to read request body")
    
    # Parse OpenAI request
    try:
        req = OpenAIRequest(**body)
        debug_log("JSON parsing successful")
    except Exception as error:
        debug_log(f"JSON parsing failed: {error}")
        duration = int((time.time() - start_time) * 1000)  # Convert to milliseconds
        record_request_stats(start_time, "/v1/chat/completions", 400)
        add_live_request("POST", "/v1/chat/completions", 400, duration, user_agent)
        raise HTTPException(status_code=400, detail="Invalid JSON")
    
    # Get model configuration
    model_config = get_model_config(req.model)
    debug_log(f"Request parsed successfully - Model: {req.model} ({model_config.name}), Stream: {req.stream}, Messages: {len(req.messages)}")
    
    # Process messages
    processed_messages = process_messages(req.messages, model_config)
    debug_log(f"Message processing completed, processed messages: {len(processed_messages)}")
    
    # Generate session IDs
    chat_id = f"{int(time.time())}-{int(time.time())}"
    msg_id = str(int(time.time() * 1000))
    
    # Build upstream request
    upstream_req = {
        "stream": True,  # Always use streaming from upstream
        "chat_id": chat_id,
        "id": msg_id,
        "model": model_config.upstream_id,
        "messages": [msg.model_dump() for msg in processed_messages],
        "params": model_config.default_params,
        "features": {
            "enable_thinking": model_config.capabilities.get("thinking", False),
            "image_generation": False,
            "web_search": False,
            "auto_web_search": False,
            "preview_mode": model_config.capabilities.get("vision", False)
        },
        "background_tasks": {
            "title_generation": False,
            "tags_generation": False
        },
        "mcp_servers": [] if model_config.capabilities.get("mcp", False) else None,
        "model_item": {
            "id": model_config.upstream_id,
            "name": model_config.name,
            "owned_by": "openai",
            "openai": {
                "id": model_config.upstream_id,
                "name": model_config.upstream_id,
                "owned_by": "openai",
                "openai": {
                    "id": model_config.upstream_id
                },
                "urlIdx": 1
            },
            "urlIdx": 1,
            "info": {
                "id": model_config.upstream_id,
                "user_id": "api-user",
                "base_model_id": None,
                "name": model_config.name,
                "params": model_config.default_params,
                "meta": {
                    "profile_image_url": "/static/favicon.png",
                    "description": "Advanced visual understanding and analysis" if model_config.capabilities.get("vision", False) else "Most advanced model, proficient in coding and tool use",
                    "capabilities": {
                        "vision": model_config.capabilities.get("vision", False),
                        "citations": False,
                        "preview_mode": model_config.capabilities.get("vision", False),
                        "web_search": False,
                        "language_detection": False,
                        "restore_n_source": False,
                        "mcp": model_config.capabilities.get("mcp", False),
                        "file_qa": model_config.capabilities.get("mcp", False),
                        "returnFc": True,
                        "returnThink": model_config.capabilities.get("thinking", False),
                        "think": model_config.capabilities.get("thinking", False)
                    }
                }
            }
        },
        "tool_servers": [],
        "variables": {
            "{{USER_NAME}}": f"Guest-{int(time.time())}",
            "{{USER_LOCATION}}": "Unknown",
            "{{CURRENT_DATETIME}}": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "{{CURRENT_DATE}}": datetime.now().strftime('%Y-%m-%d'),
            "{{CURRENT_TIME}}": datetime.now().strftime('%H:%M:%S'),
            "{{CURRENT_WEEKDAY}}": datetime.now().strftime('%A'),
            "{{CURRENT_TIMEZONE}}": "Asia/Shanghai",
            "{{USER_LANGUAGE}}": "en-US"
        }
    }
    
    # Select token for this conversation
    auth_token = ZAI_TOKEN
    if ANON_TOKEN_ENABLED and not ZAI_TOKEN:
        try:
            anon_token = await get_anonymous_token()
            auth_token = anon_token
            debug_log(f"Anonymous token obtained: {anon_token[:10]}...")
        except Exception as error:
            debug_log(f"Failed to get anonymous token, falling back to fixed token: {error}")
    
    # Call upstream API
    try:
        # Only force non-streaming response if Debug_Response is enabled (for testing)
        if Debug_Response:
            debug_log("Debug_Response is enabled, forcing non-streaming response")
            return await handle_non_stream_response(upstream_req, chat_id, auth_token, start_time, user_agent, req, model_config)
        elif req.stream:
            return await handle_stream_response(upstream_req, chat_id, auth_token, start_time, user_agent, req, model_config)
        else:
            return await handle_non_stream_response(upstream_req, chat_id, auth_token, start_time, user_agent, req, model_config)
    except Exception as error:
        debug_log(f"Failed to call upstream: {error}")
        duration = int((time.time() - start_time) * 1000)  # Convert to milliseconds
        record_request_stats(start_time, "/v1/chat/completions", 502)
        add_live_request("POST", "/v1/chat/completions", 502, duration, user_agent)
        raise HTTPException(status_code=502, detail="Failed to call upstream")

async def handle_stream_response(
    upstream_req: Dict[str, Any],
    chat_id: str,
    auth_token: str,
    start_time: float,
    user_agent: str,
    req: OpenAIRequest,
    model_config: ModelConfig
):
    """Handle streaming response."""
    debug_log(f"Starting to handle streaming response (chat_id={chat_id})")
    
    try:
        response = await call_upstream(upstream_req, chat_id, auth_token)
        
        if response.status_code != 200:
            debug_log(f"Upstream returned error status: {response.status_code}")
            duration = int((time.time() - start_time) * 1000)  # Convert to milliseconds
            record_request_stats(start_time, "/v1/chat/completions", 502)
            add_live_request("POST", "/v1/chat/completions", 502, duration, user_agent)
            raise HTTPException(status_code=502, detail="Upstream error")
        
        async def generate():
            # Send first chunk (role)
            first_chunk = {
                "id": f"chatcmpl-{int(time.time() * 1000)}",
                "object": "chat.completion.chunk",
                "created": int(time.time()),
                "model": req.model,
                "choices": [
                    {
                        "index": 0,
                        "delta": {"role": "assistant"}
                    }
                ]
            }
            
            yield f"data: {json.dumps(first_chunk)}\n\n"
            
            # Process upstream stream
            buffer = ""
            usage_data = None
            async for chunk in response.aiter_bytes():
                chunk_str = chunk.decode('utf-8', errors='replace')
                buffer += chunk_str
                lines = buffer.split('\n')
                buffer = lines.pop() or ""  # Keep last incomplete line
                
                for line in lines:
                    if line.startswith("data: "):
                        data_str = line[6:]  # Remove "data: " prefix
                        if not data_str:
                            continue
                        
                        debug_log(f"Received SSE data: {data_str}")
                        
                        try:
                            upstream_data = json.loads(data_str)
                            
                            # Error detection
                            if (upstream_data.get("error") or
                                upstream_data.get("data", {}).get("error") or
                                upstream_data.get("data", {}).get("inner", {}).get("error")):
                                err_obj = (upstream_data.get("error") or
                                          upstream_data.get("data", {}).get("error") or
                                          upstream_data.get("data", {}).get("inner", {}).get("error"))
                                debug_log(f"Upstream error: code={err_obj.get('code')}, detail={err_obj.get('detail')}")
                                
                                # Send end chunk
                                end_chunk = {
                                    "id": f"chatcmpl-{int(time.time() * 1000)}",
                                    "object": "chat.completion.chunk",
                                    "created": int(time.time()),
                                    "model": req.model,
                                    "choices": [
                                        {
                                            "index": 0,
                                            "delta": {},
                                            "finish_reason": "stop"
                                        }
                                    ]
                                }
                                
                                yield f"data: {json.dumps(end_chunk)}\n\n"
                                yield "data: [DONE]\n\n"
                                return
                            
                            debug_log(f"Parsed successfully - Type: {upstream_data.get('type')}, Phase: {upstream_data.get('data', {}).get('phase')}, Content length: {len(upstream_data.get('data', {}).get('delta_content', ''))}, Done: {upstream_data.get('data', {}).get('done')}")
                            
                            # Extract usage data when available
                            if upstream_data.get("data", {}).get("usage"):
                                usage_data = upstream_data.get("data", {}).get("usage")
                                debug_log(f"Extracted usage data from stream: {usage_data}")
                            
                            # Process content
                            delta_content = upstream_data.get("data", {}).get("delta_content", "")
                            if delta_content:
                                content = delta_content
                                if upstream_data.get("data", {}).get("phase") == "thinking":
                                    content = transform_thinking(content)
                                
                                if content:
                                    debug_log(f"Sending content ({upstream_data.get('data', {}).get('phase')}): {content}")
                                    
                                    chunk = {
                                        "id": f"chatcmpl-{int(time.time() * 1000)}",
                                        "object": "chat.completion.chunk",
                                        "created": int(time.time()),
                                        "model": req.model,
                                        "choices": [
                                            {
                                                "index": 0,
                                                "delta": {"content": content}
                                            }
                                        ]
                                    }
                                    
                                    yield f"data: {json.dumps(chunk)}\n\n"
                            
                            # Check if done
                            if upstream_data.get("data", {}).get("done") or upstream_data.get("data", {}).get("phase") == "done":
                                debug_log("Detected stream end signal")
                                
                                # Build usage object
                                usage = Usage()
                                if usage_data:
                                    usage.prompt_tokens = usage_data.get("prompt_tokens", 0)
                                    usage.completion_tokens = usage_data.get("completion_tokens", 0)
                                    usage.total_tokens = usage_data.get("total_tokens", 0)
                                    usage.words = usage_data.get("words")
                                    
                                    # Handle prompt_tokens_details
                                    if usage_data.get("prompt_tokens_details"):
                                        usage.prompt_tokens_details = PromptTokensDetails(
                                            cached_tokens=usage_data["prompt_tokens_details"].get("cached_tokens", 0)
                                        )
                                
                                # Send final chunk with usage data
                                final_chunk = {
                                    "id": f"chatcmpl-{int(time.time() * 1000)}",
                                    "object": "chat.completion.chunk",
                                    "created": int(time.time()),
                                    "model": req.model,
                                    "choices": [
                                        {
                                            "index": 0,
                                            "delta": {},
                                            "finish_reason": "stop"
                                        }
                                    ],
                                    "usage": usage.model_dump() if usage_data else None
                                }
                                
                                yield f"data: {json.dumps(final_chunk)}\n\n"
                                yield "data: [DONE]\n\n"
                                return
                        except json.JSONDecodeError as e:
                            debug_log(f"JSON decode error: {e} - Data: {data_str}")
                            continue
                        except Exception as e:
                            debug_log(f"Error processing SSE data: {e}")
                            continue
            
            # Record successful request stats
            duration = int((time.time() - start_time) * 1000)  # Convert to milliseconds
            record_request_stats(start_time, "/v1/chat/completions", 200)
            add_live_request("POST", "/v1/chat/completions", 200, duration, user_agent, model_config.name)
        
        return StreamingResponse(
            generate(),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type, Authorization",
                "Access-Control-Allow-Credentials": "true"
            }
        )
    except Exception as error:
        debug_log(f"Error handling streaming response: {error}")
        duration = int((time.time() - start_time) * 1000)  # Convert to milliseconds
        record_request_stats(start_time, "/v1/chat/completions", 502)
        add_live_request("POST", "/v1/chat/completions", 502, duration, user_agent)
        raise HTTPException(status_code=502, detail="Failed to process stream response")

async def handle_non_stream_response(
    upstream_req: Dict[str, Any],
    chat_id: str,
    auth_token: str,
    start_time: float,
    user_agent: str,
    req: OpenAIRequest,
    model_config: ModelConfig
):
    """Handle non-streaming response."""
    debug_log(f"Starting to handle non-streaming response (chat_id={chat_id})")
    
    try:
        response = await call_upstream(upstream_req, chat_id, auth_token)
        
        if response.status_code != 200:
            debug_log(f"Upstream returned error status: {response.status_code}")
            duration = int((time.time() - start_time) * 1000)  # Convert to milliseconds
            record_request_stats(start_time, "/v1/chat/completions", 502)
            add_live_request("POST", "/v1/chat/completions", 502, duration, user_agent)
            raise HTTPException(status_code=502, detail="Upstream error")
        
        # Collect full response and usage data
        full_content = ""
        buffer = ""
        raw_response_data = []
        usage_data = None
        
        async for chunk in response.aiter_bytes():
            chunk_str = chunk.decode('utf-8', errors='replace')
            buffer += chunk_str
            lines = buffer.split('\n')
            buffer = lines.pop() or ""  # Keep last incomplete line
            
            # Store raw chunk data if Debug_Response is enabled
            if Debug_Response:
                raw_response_data.append(chunk_str)
            
            for line in lines:
                if line.startswith("data: "):
                    data_str = line[6:]  # Remove "data: " prefix
                    if not data_str:
                        continue
                    
                    try:
                        upstream_data = json.loads(data_str)
                        
                        # Extract content
                        delta_content = upstream_data.get("data", {}).get("delta_content", "")
                        if delta_content:
                            content = delta_content
                            if upstream_data.get("data", {}).get("phase") == "thinking":
                                content = transform_thinking(content)
                            
                            if content:
                                full_content += content
                        
                        # Extract usage data
                        if upstream_data.get("data", {}).get("usage"):
                            usage_data = upstream_data.get("data", {}).get("usage")
                            debug_log(f"Extracted usage data: {usage_data}")
                        
                        # Check if done
                        if upstream_data.get("data", {}).get("done") or upstream_data.get("data", {}).get("phase") == "done":
                            debug_log("Detected completion signal, stopping collection")
                            break
                    except json.JSONDecodeError as e:
                        debug_log(f"JSON decode error: {e} - Data: {data_str}")
                        continue
                    except Exception as e:
                        debug_log(f"Error processing upstream data: {e}")
                        continue
        
        debug_log(f"Content collection completed, final length: {len(full_content)}")
        
        # Build usage object
        usage = Usage()
        if usage_data:
            usage.prompt_tokens = usage_data.get("prompt_tokens", 0)
            usage.completion_tokens = usage_data.get("completion_tokens", 0)
            usage.total_tokens = usage_data.get("total_tokens", 0)
            usage.words = usage_data.get("words")
            
            # Handle prompt_tokens_details
            if usage_data.get("prompt_tokens_details"):
                usage.prompt_tokens_details = PromptTokensDetails(
                    cached_tokens=usage_data["prompt_tokens_details"].get("cached_tokens", 0)
                )
        
        # Build complete response
        openai_response = OpenAIResponse(
            id=f"chatcmpl-{int(time.time() * 1000)}",
            object="chat.completion",
            created=int(time.time()),
            model=req.model,
            choices=[
                {
                    "index": 0,
                    "message": {
                        "role": "assistant",
                        "content": full_content
                    },
                    "finish_reason": "stop"
                }
            ],
            usage=usage
        )
        
        # Write response to debug.log if Debug_Response is enabled
        if Debug_Response:
            with open("debug.log", "a", encoding="utf-8") as debug_file:
                debug_file.write("\n=== DEBUG RESPONSE ===\n")
                debug_file.write(f"Timestamp: {datetime.now().isoformat()}\n")
                debug_file.write(f"Response ID: {openai_response.id}\n")
                debug_file.write(f"Model: {openai_response.model}\n")
                debug_file.write(f"Processed Content: {full_content}\n")
                debug_file.write("\n--- RAW UPSTREAM RESPONSE DATA ---\n")
                debug_file.write("".join(raw_response_data))
                debug_file.write("\n--- END RAW DATA ---\n")
                debug_file.write("=====================\n")
        
        # Record successful request stats
        duration = int((time.time() - start_time) * 1000)  # Convert to milliseconds
        record_request_stats(start_time, "/v1/chat/completions", 200)
        add_live_request("POST", "/v1/chat/completions", 200, duration, user_agent, model_config.name)
        
        return JSONResponse(
            content=openai_response.model_dump(),
            status_code=200,
            headers={
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
                "Access-Control-Allow-Headers": "Content-Type, Authorization",
                "Access-Control-Allow-Credentials": "true"
            }
        )
    except Exception as error:
        debug_log(f"Error handling non-streaming response: {error}")
        duration = int((time.time() - start_time) * 1000)  # Convert to milliseconds
        record_request_stats(start_time, "/v1/chat/completions", 502)
        add_live_request("POST", "/v1/chat/completions", 502, duration, user_agent)
        raise HTTPException(status_code=502, detail="Failed to process non-stream response")

@app.get("/dashboard", response_class=HTMLResponse)
async def handle_dashboard():
    """Handle dashboard page."""
    if not DASHBOARD_ENABLED:
        raise HTTPException(status_code=404, detail="Dashboard is disabled")
    
    with open('ui/html/dashboard.html', 'r', encoding='utf-8') as f:
        return HTMLResponse(f.read())

@app.get("/dashboard/stats")
async def handle_dashboard_stats():
    """Handle dashboard stats endpoint."""
    if not DASHBOARD_ENABLED:
        raise HTTPException(status_code=404, detail="Dashboard is disabled")
    
    return {
        "totalRequests": stats.total_requests,
        "successfulRequests": stats.successful_requests,
        "failedRequests": stats.failed_requests,
        "averageResponseTime": stats.average_response_time
    }

@app.get("/dashboard/requests")
async def handle_dashboard_requests():
    """Handle dashboard requests endpoint."""
    if not DASHBOARD_ENABLED:
        raise HTTPException(status_code=404, detail="Dashboard is disabled")
    
    # Convert LiveRequest objects to dictionaries for JSON serialization
    requests_data = [
        {
            "id": req.id,
            "timestamp": req.timestamp.isoformat(),
            "method": req.method,
            "path": req.path,
            "status": req.status,
            "duration": req.duration,
            "user_agent": req.user_agent,
            "model": req.model
        }
        for req in live_requests
    ]
    
    return requests_data

@app.get("/docs", response_class=HTMLResponse)
async def handle_docs():
    """Handle documentation page."""
    try:
        # Get the absolute path to the docs.html file
        docs_path = os.path.join(Path(__file__).parent.absolute(), "ui", "html", "docs.html")
        
        # Read the file content
        with open(docs_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Create response with proper headers
        response = HTMLResponse(content=content)
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
        
        return response
    except Exception as e:
        logger.error(f"Error serving docs page: {str(e)}")
        return HTMLResponse(content=f"Error loading documentation: {str(e)}", status_code=500)

# Main entry point
if __name__ == "__main__":
    import uvicorn
    
    print(f"Starting OpenAI-compatible API server")
    print(f"Supported models: {', '.join(f'{m.id} ({m.name})' for m in SUPPORTED_MODELS)}")
    print(f"Upstream: {UPSTREAM_URL}")
    print(f"Debug mode: {DEBUG_MODE}")
    print(f"Default streaming: {DEFAULT_STREAM}")
    print(f"Dashboard enabled: {DASHBOARD_ENABLED}")
    print(f"Running on port: {PORT}")
    
    if DASHBOARD_ENABLED:
        print(f"Dashboard enabled, access at: http://localhost:{PORT}/dashboard")
    
    uvicorn.run(app, host="localhost", port=PORT)