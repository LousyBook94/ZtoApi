# ZtoApi - OpenAI-Compatible API Proxy Server

![Python](https://img.shields.io/badge/python-3.8+-blue.svg)
![FastAPI](https://img.shields.io/badge/fastapi-latest-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

**Forked from:** [roseforyou/ZtoApi](https://github.com/roseforyou/ZtoApi)

**ZtoApi** is a high-performance OpenAI-compatible API proxy server designed for Z.ai's GLM-4.5 and GLM-4.5V models. This version has been converted from TypeScript to Python and includes enhanced token handling. Built with Python and FastAPI, it supports complete streaming and non-streaming responses, provides a real-time monitoring Dashboard, and allows you to seamlessly integrate Z.ai's powerful AI capabilities into existing OpenAI client applications.

## 🌟 Key Features

- **🔄 Full OpenAI Compatibility**: Supports standard OpenAI API format, no client code modifications needed
- **🌊 Intelligent Streaming**: Supports Server-Sent Events (SSE) for real-time streaming responses
- **🧠 Thinking Process Handling**: Intelligently parses and displays GLM-4.5's reasoning process
- **📊 Real-time Monitoring Dashboard**: Built-in Web Dashboard for real-time API call statistics and performance metrics
- **🔐 Secure Authentication**: Supports API key validation and automatic anonymous Token retrieval
- **⚡ High-Performance Architecture**: Based on FastAPI with async support for high-concurrency request handling
- **🛠️ Flexible Configuration**: Comprehensive configuration management through environment variables
- **🎯 Multimodal Support**: Full support for GLM-4.5V with image, video, document, and audio understanding

## 🤖 Supported Models

ZtoApi supports multiple advanced AI models from Z.ai:

| Model ID | Model Name | Features |
|---------|----------|------|
| 0727-360B-API | GLM-4.5 | General conversation, code generation, tool calling |
| glm-4.5v | GLM-4.5V | 🎯 Comprehensive multimodal understanding: images, videos, documents, audio |

### Model Feature Comparison

**GLM-4.5** (`0727-360B-API`)
- ✅ Thinking process display
- ✅ MCP tool calling
- ✅ Code generation and analysis
- ❌ Multimodal understanding

**GLM-4.5V** (`glm-4.5v`) - Comprehensive Multimodal Understanding
- ✅ Thinking process display
- ✅ Image understanding and analysis
- ✅ Video content analysis
- ✅ Complex chart interpretation
- ✅ Long document processing
- ✅ Audio content understanding
- ❌ MCP tool calling

### 🎯 GLM-4.5V Supported Media Types

| Media Type | Supported Formats | Use Cases |
|---------|----------|----------|
| 📷 **Images** | JPEG, PNG, GIF, WebP | Image description, OCR, chart analysis |
| 🎥 **Videos** | MP4, AVI, MOV | Video summarization, action recognition, scene analysis |
| 📄 **Documents** | PDF, DOC, TXT | Document analysis, information extraction, summarization |
| 🎵 **Audio** | MP3, WAV, AAC | Speech-to-text, audio analysis, content understanding |

> ⚠️ **Important Note**: Multimodal features (images, videos, documents, audio) require a **formal Z.ai API Token**. Anonymous tokens do not support multimedia processing.

## 🔑 Getting a Z.ai API Token

To use the full multimodal features, you need to obtain a formal Z.ai API Token:

### Method 1: Through Z.ai Website
1. Visit [Z.ai Official Website](https://chat.z.ai)
2. Register an account and log in
3. Get your API Token in the developer settings
4. Set the Token as the `ZAI_TOKEN` environment variable

### Method 2: Browser Developer Tools (Temporary Solution)
1. Open [Z.ai Chat Interface](https://chat.z.ai)
2. Press F12 to open developer tools
3. Switch to the "Application" or "Storage" tab
4. Check the authentication token in Local Storage
5. Copy the token value and set it as an environment variable

> ⚠️ **Note**: The token obtained through Method 2 may have time limitations. It's recommended to use Method 1 for a long-term valid API Token.

## Quick Start

### 1. Prerequisites

- Python 3.8 or higher
- pip package manager

### 2. Installation

1. **Clone or download the project**
   ```bash
   # If you have git
   git clone https://github.com/notlousybook/ZtoApi.git
   cd ZtoApi
   
   # Or download and extract the files
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   # Copy the example environment file
   cp .env.example .env
   
   # Edit .env with your configuration
   # At minimum, set your ZAI_TOKEN for full functionality
   ```

4. **Run the server**
   ```bash
   python main.py
   ```

### 3. Configuration

Create a `.env` file based on `.env.example`:

```bash
# Debug mode (true/false)
DEBUG_MODE=true

# Default streaming mode (true/false)
DEFAULT_STREAM=true

# Enable dashboard (true/false)
DASHBOARD_ENABLED=true

# Upstream API URL
UPSTREAM_URL=https://chat.z.ai/api/chat/completions

# Default API key for clients
DEFAULT_KEY=sk-your-key

# Your Z.ai authentication token (required for API calls)
ZAI_TOKEN=your-zai-token-here

# Enable anonymous token generation (true/false)
# Set to false if you want to use only your ZAI_TOKEN
ANON_TOKEN_ENABLED=true

# Server port
PORT=9090
```

### 4. Access Points

Once the server is running, you can access the following endpoints:

| Feature | Local URL | Description |
|------|----------|------|
| 🏠 Home Page | `http://localhost:9090/` | Feature overview and navigation |
| 🤖 API Endpoint | `http://localhost:9090/v1/chat/completions` | Main chat interface |
| 📊 Dashboard | `http://localhost:9090/dashboard` | Real-time request statistics |
| 📚 API Documentation | `http://localhost:9090/docs` | Complete usage instructions |
| 📋 Model List | `http://localhost:9090/v1/models` | Available model information |

## 📝 API Usage Examples

### 🐍 Python Example

```python
import openai

# Configure client
client = openai.OpenAI(
    api_key="your-api-key",  # Corresponds to DEFAULT_KEY
    base_url="http://localhost:9090/v1"
)

# Use GLM-4.5 for text conversation
response = client.chat.completions.create(
    model="GLM-4.5",  # GLM-4.5
    messages=[{"role": "user", "content": "Hello, please introduce yourself"}]
)
print(response.choices[0].message.content)

# Use GLM-4.5V for comprehensive multimodal understanding

# 1. Image analysis
response = client.chat.completions.create(
    model="GLM-4.5V",
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "Analyze the content and emotion in this image"},
            {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64,..."}}
        ]
    }]
)

# 2. Video understanding
response = client.chat.completions.create(
    model="GLM-4.5V",
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "Summarize the main content of this video"},
            {"type": "video_url", "video_url": {"url": "data:video/mp4;base64,..."}}
        ]
    }]
)

# 3. Document analysis
response = client.chat.completions.create(
    model="GLM-4.5V",
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "Extract key information from this document"},
            {"type": "document_url", "document_url": {"url": "data:application/pdf;base64,..."}}
        ]
    }]
)

# 4. Audio understanding
response = client.chat.completions.create(
    model="GLM-4.5V",
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "Transcribe and analyze this audio content"},
            {"type": "audio_url", "audio_url": {"url": "data:audio/mp3;base64,..."}}
        ]
    }]
)

# 5. Multimedia combination analysis
response = client.chat.completions.create(
    model="GLM-4.5V",
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "Comprehensively analyze the correlation of these multimedia contents"},
            {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64,..."}},
            {"type": "document_url", "document_url": {"url": "data:application/pdf;base64,..."}},
            {"type": "audio_url", "audio_url": {"url": "data:audio/wav;base64,..."}}
        ]
    }]
)

print(response.choices[0].message.content)

# Streaming request example
response = client.chat.completions.create(
    model="GLM-4.5",
    messages=[{"role": "user", "content": "Please write a poem about spring"}],
    stream=True
)

for chunk in response:
    if chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
```

### 🌐 cURL Example

```bash
# Use GLM-4.5 for text conversation
curl -X POST http://localhost:9090/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-api-key" \
  -d '{
    "model": "GLM-4.5",
    "messages": [{"role": "user", "content": "Hello"}],
    "stream": false
  }'

# Use GLM-4.5V for comprehensive multimodal understanding

# Image analysis
curl -X POST http://localhost:9090/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-api-key" \
  -d '{
    "model": "GLM-4.5V",
    "messages": [{
      "role": "user",
      "content": [
        {"type": "text", "text": "Analyze this image"},
        {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64,..."}}
      ]
    }]
  }'

# Video understanding
curl -X POST http://localhost:9090/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-api-key" \
  -d '{
    "model": "GLM-4.5V",
    "messages": [{
      "role": "user",
      "content": [
        {"type": "text", "text": "Summarize this video content"},
        {"type": "video_url", "video_url": {"url": "data:video/mp4;base64,..."}}
      ]
    }]
  }'

# Document analysis
curl -X POST http://localhost:9090/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-api-key" \
  -d '{
    "model": "GLM-4.5V",
    "messages": [{
      "role": "user",
      "content": [
        {"type": "text", "text": "Analyze this document"},
        {"type": "document_url", "document_url": {"url": "data:application/pdf;base64,..."}}
      ]
    }]
  }'

# Multimedia combination analysis
curl -X POST http://localhost:9090/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-api-key" \
  -d '{
    "model": "GLM-4.5V",
    "messages": [{
      "role": "user",
      "content": [
        {"type": "text", "text": "Comprehensively analyze these contents"},
        {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64,..."}},
        {"type": "document_url", "document_url": {"url": "data:application/pdf;base64,..."}}
      ]
    }]
  }'

# Streaming request example
curl -X POST http://localhost:9090/v1/chat/completions \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer your-api-key" \
  -d '{
    "model": "GLM-4.5",
    "messages": [{"role": "user", "content": "Please write a poem"}],
    "stream": true
  }'
```

## 🔧 Environment Configuration

### 🟢 Basic Configuration (Ready to Use)

All configuration options have reasonable default values, so you can deploy directly.

| Variable | Description | Default Value | Example Value |
|----------|-------------|---------------|---------------|
| `DEFAULT_KEY` | Client API key (for authentication) | `sk-your-key` | `sk-my-secure-key-2024` |
| `MODEL_NAME` | Model name displayed externally | `GLM-4.5` | `GLM-4.5-Pro` |

### 🟡 Feature Toggle Configuration

| Variable | Description | Default Value | Available Options |
|----------|-------------|---------------|-------------------|
| `DEBUG_MODE` | Debug mode (detailed log output) | `true` | `true` / `false` |
| `DEFAULT_STREAM` | Default streaming response mode | `true` | `true` / `false` |
| `DASHBOARD_ENABLED` | Real-time monitoring Dashboard | `true` | `true` / `false` |

### 🔴 Advanced Configuration (Usually No Need to Modify)

| Variable | Description | Default Value | Example Value |
|----------|-------------|---------------|---------------|
| `UPSTREAM_URL` | Z.ai upstream API address | `https://chat.z.ai/api/chat/completions` | Custom proxy address |
| `ZAI_TOKEN` | Z.ai official access token | Empty (automatic anonymous mode) | `eyJhbGciOiJFUzI1NiIs...` |
| `PORT` | Server port (self-hosted only) | `9090` | `8080` |
| `ANON_TOKEN_ENABLED` | Enable anonymous token generation | `true` | `true` / `false` |

> **💡 Tips**: 
> - **Must set `ZAI_TOKEN`** to use multimodal features (images, videos, documents, audio)
> - Not setting `ZAI_TOKEN` will use anonymous token, supporting text-only conversations
> - Production environment recommends setting `DEBUG_MODE=false` for better performance
> - `DASHBOARD_ENABLED=false` can disable the monitoring panel to save resources

## 🎯 Technical Architecture Features

### 🔧 Core Technology Stack
- **Runtime**: Python 3.8+ (widely supported, rich ecosystem)
- **Framework**: FastAPI (modern, fast, async web framework)
- **HTTP Service**: FastAPI with Uvicorn (high-performance ASGI server)
- **Streaming**: Server-Sent Events (SSE) standard implementation
- **Client**: httpx (async HTTP client for upstream requests)
- **Configuration**: python-dotenv (environment variable management)

### 🚀 Performance Features
- **Async Processing**: Full async/await support for high concurrency
- **Memory Optimization**: Intelligent request caching and memory management
- **Concurrent Handling**: Supports high-concurrency requests and connection reuse
- **Efficient Streaming**: Real-time token-by-token output for smoother responses

### 🧠 AI Processing Features
- **Thinking Process Parsing**: Intelligent extraction and display of GLM-4.5 reasoning process
- **Multimodal Support**: Supports text and image input processing
- **Streaming Optimization**: Real-time逐token output, more responsive
- **Anonymous Sessions**: Each conversation has an independent token, protecting privacy

### 📊 Monitoring and Operations Features
- **Real-time Dashboard**: Web interface for real-time API usage monitoring
- **Performance Metrics**: Response time, success rate, error statistics
- **Request Tracking**: Detailed request logs and user agent analysis
- **SSE Monitoring**: Real-time data push, no page refresh needed

## 🌐 Service Endpoint Access

After deployment, you can access the following features through these endpoints:

| Endpoint | Function | Description |
|----------|----------|-------------|
| `/` | 🏠 Service Home | Feature overview and quick navigation |
| `/v1/models` | 📋 Model List | Get available AI model information |
| `/v1/chat/completions` | 🤖 Chat Completion | Main OpenAI-compatible API endpoint |
| `/dashboard` | 📊 Monitoring Panel | Real-time API usage statistics and performance monitoring |
| `/docs` | 📚 API Documentation | Complete API usage instructions and examples |
| `/api-docs` | 📖 Swagger UI | Interactive API documentation |

**Example URL**: `http://localhost:9090/v1/chat/completions`

## 🛠️ Troubleshooting Guide

### ❌ Common Issues and Solutions

#### 🚫 Deployment Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Python module import error | Missing dependencies | Run `pip install -r requirements.txt` |
| Port already in use | Another service using the same port | Change `PORT` in `.env` file |
| Environment variable not loaded | `.env` file missing or incorrectly formatted | Check `.env` file format and location |

#### 🔑 API Request Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| 401 Unauthorized | API key error | Check `Authorization: Bearer your-key` format |
| 502 Bad Gateway | Upstream service abnormal | Check Z.ai service status, wait for recovery |
| Timeout no response | Network connection issue | Check `UPSTREAM_URL` setting, test network connectivity |

#### 📊 Dashboard Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Page cannot be accessed | Dashboard not enabled | Set `DASHBOARD_ENABLED=true` |
| Data not updating | SSE connection interrupted | Refresh page, check browser console for errors |
| Style abnormalities | CDN resource loading failed | Check network connection, wait for CDN recovery |

#### 🌊 Streaming Response Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Streaming response interrupted | Network instability | Use non-streaming mode: `stream: false` |
| Response format error | Client doesn't support SSE | Ensure client supports `text/event-stream` |
| Content garbled | Encoding issue | Check client character encoding settings |

#### 🎯 Multimodal Content Issues

| Issue | Troubleshooting Steps | Solution |
|-------|------------------------|----------|
| GLM-4.5V cannot recognize multimedia | 1. Confirm model ID: `"GLM-4.5V"`<br>2. Enable debug mode to view logs<br>3. Check media format and size | Use correct multimodal message format |
| Multimedia data not sent to backend | Check debug logs for `🎯 Detected comprehensive multimodal request` | Verify message structure contains corresponding URL fields |
| Media format not supported | Check if it's Base64 or HTTP URL | Supports image/video/document/audio multiple formats |
| **Upstream returns "something went wrong"** | **Check if `ZAI_TOKEN` environment variable is set** | **Multimodal features require formal API Token, anonymous tokens not supported** |

> ⚠️ **Important**: If using anonymous token (without setting `ZAI_TOKEN`), multimedia requests will be rejected by the Z.ai server.

**Supported multimodal message format:**

```json
{
  "model": "GLM-4.5V",
  "messages": [{
    "role": "user", 
    "content": [
      {"type": "text", "text": "Analyze these multimedia contents"},
      {"type": "image_url", "image_url": {"url": "data:image/jpeg;base64,..."}},
      {"type": "video_url", "video_url": {"url": "data:video/mp4;base64,..."}},
      {"type": "document_url", "document_url": {"url": "data:application/pdf;base64,..."}},
      {"type": "audio_url", "audio_url": {"url": "data:audio/mp3;base64,..."}}
    ]
  }]
}
```

**Debug log keywords:**
- `🎯 Detected comprehensive multimodal request` - Confirmed receipt of multimedia content
- `🖼️ Message[X] Image[Y]` - Image data details
- `🎥 Message[X] Video[Y]` - Video data details  
- `📄 Message[X] Document[Y]` - Document data details
- `🎵 Message[X] Audio[Y]` - Audio data details
- `🎯 Multimodal content statistics` - Various media statistics
- `⚠️ Warning: Model does not support multimodal` - Incorrect model selection
- `⚠️ Important warning: Using anonymous token for multimodal request` - **Insufficient token permissions**
- `✅ Using formal API Token, supports complete multimodal features` - Correct token configuration

## ⚡ Performance Optimization Recommendations

### 🎯 Production Environment Optimization

| Optimization Item | Configuration | Effect | Applicable Scenario |
|-------------------|---------------|--------|-------------------|
| Disable debug logs | `DEBUG_MODE=false` | Reduce I/O overhead, improve 20-30% performance | Production environment |
| Disable Dashboard | `DASHBOARD_ENABLED=false` | Save memory and CPU resources | No monitoring needs |
| Streaming response optimization | `DEFAULT_STREAM=true` | Reduce first-byte latency | Real-time conversation scenarios |

### 📈 Concurrency Processing Optimization

```bash
# Recommended production environment configuration
export DEBUG_MODE=false
export DASHBOARD_ENABLED=true  # Keep monitoring function
export DEFAULT_STREAM=true     # Optimize response speed
```

### 🚀 Deployment Optimization

- **Self-hosted**: Consider using reverse proxy (Nginx/Apache) for load balancing
- **Container**: Use Docker for easy deployment and scaling
- **Monitoring**: Utilize built-in Dashboard to monitor key metrics

## 🔒 Security Protection Guide

### 🛡️ Authentication Security

| Security Measure | Configuration Method | Importance |
|------------------|---------------------|------------|
| Custom API key | `DEFAULT_KEY=your-secure-key` | ⭐⭐⭐⭐⭐ |
| Use complex keys | At least 32 random characters | ⭐⭐⭐⭐ |
| Regular key rotation | Recommended monthly change | ⭐⭐⭐ |

### 🌐 Network Security

```bash
# Recommended security configuration
export DEFAULT_KEY="sk-$(openssl rand -hex 32)"  # Generate random key
export DEBUG_MODE=false                           # Avoid sensitive information leakage
```

### 📊 Access Monitoring

- **Real-time monitoring**: Monitor abnormal request patterns through Dashboard
- **Log analysis**: Pay attention to frequently failing IP addresses
- **Traffic statistics**: Monitor API call frequency to prevent abuse

## 🤝 Contributing and Support

### 📋 Project Status

- ✅ **Stable Operation**: Verified in production environment
- 🔄 **Continuous Updates**: Following latest Python, FastAPI, and Z.ai features
- 🛡️ **Security Priority**: Regular security audits and updates
- 📈 **Performance Optimization**: Continuous performance tuning and monitoring

### 📞 Technical Support

| Support Channel | Description | Link |
|-----------------|-------------|------|
| 📚 Official Documentation | FastAPI Documentation | [fastapi.tiangolo.com](https://fastapi.tiangolo.com) |
| 🐛 Problem Reporting | GitHub Issues | [LousyBook94/ZtoApi Issues](https://github.com/notlousybook/ZtoApi/issues) |
| 💬 Discussion Exchange | GitHub Discussions | [LousyBook94/ZtoApi Discussions](https://github.com/notlousybook/ZtoApi/discussions) |

### 📄 License

This project is open source under the MIT License, see the [LICENSE](LICENSE) file for details.

---

**🎉 Enjoy the convenient experience brought by ZtoApi!**

*Made with ❤️ using Python & FastAPI by LousyBook94 and Roo*