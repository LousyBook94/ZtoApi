import os
import sys
import time
from openai import OpenAI

# Configuration
API_BASE = "http://localhost:9090/v1"
API_KEY = "sk-your-key"  # Default key from .env

def print_header(title):
    """Print a formatted header for test sections."""
    print("\n" + "="*60)
    print(f"🧪 {title}")
    print("="*60)

def print_success(message):
    """Print a success message."""
    print(f"✅ {message}")

def print_error(message):
    """Print an error message."""
    print(f"❌ {message}")

def print_info(message):
    """Print an info message."""
    print(f"ℹ️  {message}")

def test_list_models():
    """Test listing available models."""
    print_header("Testing Model Listing")
    
    try:
        # Initialize OpenAI client
        client = OpenAI(
            api_key=API_KEY,
            base_url=API_BASE
        )
        
        print_info("Fetching available models...")
        
        # List models
        models = client.models.list()
        
        print_success(f"Successfully retrieved {len(models.data)} models:")
        
        for model in models.data:
            print(f"  - ID: {model.id}")
            print(f"    Object: {model.object}")
            print(f"    Created: {model.created}")
            print(f"    Owned by: {model.owned_by}")
            print()
        
        return True
        
    except Exception as e:
        print_error(f"Failed to list models: {str(e)}")
        return False

def test_non_streaming_completion():
    """Test non-streaming chat completion."""
    print_header("Testing Non-Streaming Completion")
    
    try:
        # Initialize OpenAI client
        client = OpenAI(
            api_key=API_KEY,
            base_url=API_BASE
        )
        
        print_info("Sending non-streaming completion request...")
        
        # Create a non-streaming completion
        response = client.chat.completions.create(
            model="GLM-4.5",  # Using the default model
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Hello! Please introduce yourself briefly in 2-3 sentences."}
            ],
            stream=False,
            temperature=0.7,
            max_tokens=100
        )
        
        print_success("Non-streaming completion successful!")
        print_info(f"Response ID: {response.id}")
        print_info(f"Model: {response.model}")
        print_info(f"Object: {response.object}")
        print_info(f"Created: {response.created}")
        print_info(f"Finish Reason: {response.choices[0].finish_reason}")
        print_info(f"Message Role: {response.choices[0].message.role}")
        print_info("Message Content:")
        print(f"  \"{response.choices[0].message.content}\"")
        
        if response.usage:
            print_info("Token Usage:")
            print(f"  - Prompt tokens: {response.usage.prompt_tokens}")
            print(f"  - Completion tokens: {response.usage.completion_tokens}")
            print(f"  - Total tokens: {response.usage.total_tokens}")
        
        return True
        
    except Exception as e:
        print_error(f"Non-streaming completion failed: {str(e)}")
        return False

def test_streaming_completion():
    """Test streaming chat completion."""
    print_header("Testing Streaming Completion")
    
    try:
        # Initialize OpenAI client
        client = OpenAI(
            api_key=API_KEY,
            base_url=API_BASE
        )
        
        print_info("Sending streaming completion request...")
        print_info("Response content will appear as it's generated:")
        print("-" * 40)
        
        # Create a streaming completion
        stream = client.chat.completions.create(
            model="GLM-4.5",  # Using the default model
            messages=[
                {"role": "system", "content": "You are a helpful assistant."},
                {"role": "user", "content": "Write a 500 word essay on who you are"}
            ],
            stream=True,
            temperature=0.7
        )
        
        collected_content = []
        for chunk in stream:
            if chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                collected_content.append(content)
                print(content, end='', flush=True)
            
            # Check if this is the final chunk
            if chunk.choices[0].finish_reason:
                print(f"\n\n[Stream finished with reason: {chunk.choices[0].finish_reason}]")
        
        print("-" * 40)
        print_success("Streaming completion successful!")
        print_info(f"Total content received: {len(''.join(collected_content))} characters")
        
        return True
        
    except Exception as e:
        print_error(f"Streaming completion failed: {str(e)}")
        return False

def main():
    """Main test runner function."""
    print_header("ZtoApi OpenAI Client Test Suite")
    print_info(f"API Base URL: {API_BASE}")
    print_info(f"API Key: {API_KEY[:10]}...")
    
    # Track test results
    results = {
        "list_models": False,
        "non_streaming": False,
        "streaming": False
    }
    
    # Run tests
    print("\n🚀 Starting tests...\n")
    
    # Test 1: List models
    results["list_models"] = test_list_models()
    time.sleep(1)  # Small delay between tests
    
    # Test 2: Non-streaming completion
    results["non_streaming"] = test_non_streaming_completion()
    time.sleep(1)  # Small delay between tests
    
    # Test 3: Streaming completion
    results["streaming"] = test_streaming_completion()
    
    # Print summary
    print_header("Test Results Summary")
    
    passed = sum(results.values())
    total = len(results)
    
    print(f"Tests passed: {passed}/{total}")
    print()
    
    for test_name, passed_test in results.items():
        status = "✅ PASSED" if passed_test else "❌ FAILED"
        print(f"{test_name.replace('_', ' ').title()}: {status}")
    
    print()
    if passed == total:
        print_success("🎉 All tests passed! Your API is working correctly.")
    else:
        print_error(f"⚠️  {total - passed} test(s) failed. Please check your API configuration.")
    
    return passed == total

if __name__ == "__main__":
    # Check if server is running
    try:
        import requests
        print_info("Checking if API server is running...")
        response = requests.get(f"{API_BASE}/models", headers={"Authorization": f"Bearer {API_KEY}"}, timeout=5)
        if response.status_code == 200:
            print_success("API server is running!")
        else:
            print_error(f"API server returned status code: {response.status_code}")
            print_info("Please make sure the API server is running on http://localhost:9090")
            sys.exit(1)
    except ImportError:
        print_info("Requests library not available, skipping server check")
    except Exception as e:
        print_error(f"Could not connect to API server: {str(e)}")
        print_info("Please make sure the API server is running on http://localhost:9090")
        sys.exit(1)
    
    # Run tests
    success = main()
    sys.exit(0 if success else 1)