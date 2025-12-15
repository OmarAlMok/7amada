# 7amada AI - Conversational AI Assistant

An intelligent, English-speaking conversational AI built on Python with persistent self-learning capabilities and real-time internet retrieval. 7amada learns from your interactions, stores knowledge, and can search the web for information.

## Overview

7amada is a multi-component application featuring:
- **FastAPI Backend**: High-performance asynchronous API
- **Persistent Learning**: SQLite-based knowledge base that stores Q/A pairs
- **Web Search Integration**: Real-time internet retrieval with intelligent placeholder responses
- **Clean Web Interface**: Vanilla JavaScript chat interface with modern styling
- **Decision Tree Logic**: Smart response prioritization (KB → Web → Learning Mode)

## Features

### 1. **Intelligent Conversation**
   - Recognizes greetings and common queries
   - Provides contextual responses
   - Learns from user interactions

### 2. **Self-Learning Knowledge Base**
   - Stores question-answer pairs in SQLite
   - Searches using keyword matching
   - Prevents duplicate entries

### 3. **Web Search Capability**
   - Simulates real-time web searches
   - Provides topic-specific placeholder responses
   - Offers to save web results to knowledge base

### 4. **Responsive Chat Interface**
   - Real-time message updates
   - Source indicators (KB, Web, Internal, Fallback)
   - Mobile-friendly design

## Technology Stack

### Backend
- **Python 3.10+**: Core language
- **FastAPI**: Web framework for building the API
- **Uvicorn**: ASGI server
- **SQLite3**: Persistent knowledge storage
- **Pydantic**: Data validation and serialization
- **Requests**: HTTP client for web operations

### Frontend
- **HTML5**: Semantic markup
- **CSS3**: Modern, responsive styling
- **Vanilla JavaScript**: Zero dependencies for the UI

## Project Structure

```
/app (Root Directory)
├── main.py                    # FastAPI application & core AI logic
├── database.py                # SQLite knowledge base functions
├── knowledge_base.db          # SQLite database (created on first run)
├── frontend/
│   ├── index.html            # Chat interface
│   └── style.css             # Styling
└── README.md                  # This file
```

## Installation

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Step 1: Clone or Download

Navigate to your project directory and ensure the structure above exists.

### Step 2: Create a Virtual Environment (Recommended)

```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Required Dependencies

```bash
pip install fastapi uvicorn pydantic requests sqlite3
```

Or install from a requirements file (if provided):
```bash
pip install -r requirements.txt
```

**Note**: `sqlite3` is typically included with Python, so you may not need to install it separately.

## Running the Application

### Start the Server

```bash
# From the /app directory
uvicorn main:app --reload
```

**Output:**
```
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Application startup complete
```

### Access the Chat Interface

Open your web browser and navigate to:
```
http://127.0.0.1:8000/
```

You should see the 7amada chat interface.

## Usage Guide

### Basic Interaction

1. **Start a Conversation**: Type "hello" or ask any question
2. **Regular Questions**: 7amada will search its knowledge base first
3. **Web Search**: If the answer isn't found, it searches the web
4. **Save Knowledge**: When 7amada finds info on the web, you can save it by clicking the "💾 Save this answer" button
5. **Teaching Mode**: If all else fails, 7amada will ask you to teach it

### Example Commands

```
# Greetings
"hello"
"hi there"

# Status queries
"what is your name?"
"how are you?"

# Regular questions
"what is artificial intelligence?"
"tell me about climate change"
"who was Napoleon?"

# Teaching
Type any answer when 7amada asks "Would you like to teach me?"
```

### Response Sources

- **⚙️ Internal**: Built-in greetings and commands
- **📚 Knowledge Base**: Answer from learned Q/A pairs
- **🌐 Web Search**: Information retrieved from web
- **❓ Learning Mode**: 7amada needs to be taught

## API Endpoints

### Chat Endpoint
**POST** `/api/chat`

Request body:
```json
{
  "message": "What is machine learning?"
}
```

Response:
```json
{
  "response": "Machine learning is a subset of AI...",
  "source": "KB",
  "status": "success"
}
```

### Learning Endpoint
**POST** `/api/learn`

Request body:
```json
{
  "query": "What is machine learning?",
  "answer": "Machine learning is a subset of AI that enables systems to learn and improve from experience."
}
```

Response:
```json
{
  "success": true,
  "message": "Knowledge saved successfully",
  "status": "success"
}
```

### Knowledge Retrieval (Debug)
**GET** `/api/knowledge`

Returns all stored Q/A pairs:
```json
{
  "count": 5,
  "knowledge": [
    {"query": "What is AI?", "answer": "Artificial Intelligence..."},
    ...
  ]
}
```

### Health Check
**GET** `/api/health`

Returns:
```json
{
  "status": "ok",
  "app": "7amada AI",
  "version": "1.0.0"
}
```

## Database Management

### Knowledge Base Location
The SQLite database is automatically created at:
```
/app/knowledge_base.db
```

### View Stored Knowledge

To check what 7amada has learned, make a request to:
```
http://127.0.0.1:8000/api/knowledge
```

This returns all stored Q/A pairs in JSON format.

### Reset Knowledge Base

To clear all learned knowledge:
1. Stop the server (CTRL+C)
2. Delete `knowledge_base.db`
3. Restart the server

The database will be recreated on next run.

## Deployment

### Production Deployment

For production use, replace the `--reload` flag:

```bash
# Production command (without auto-reload)
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Using Gunicorn (Recommended for Production)

```bash
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app
```

### Docker Deployment

Create a `Dockerfile`:
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .

RUN pip install --no-cache-dir fastapi uvicorn pydantic requests

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Build and run:
```bash
docker build -t 7amada-ai .
docker run -p 8000:8000 7amada-ai
```

## Troubleshooting

### Port Already in Use
If port 8000 is already in use:
```bash
uvicorn main:app --reload --port 8001
```

### Database Lock Error
If you see "database is locked":
1. Ensure only one server instance is running
2. Delete `knowledge_base.db` and restart

### Module Not Found Errors
Ensure all dependencies are installed:
```bash
pip install fastapi uvicorn pydantic requests
```

### Static Files Not Loading
Verify the `/frontend` directory exists and contains `index.html` and `style.css`

## Advanced Customization

### Adding New Greetings

Edit the `process_message()` function in `main.py`:

```python
if "your phrase" in user_input_lower:
    return ChatResponse(
        response="Your response here",
        source="Internal",
        status="success"
    )
```

### Integrating Real Web APIs

Replace the placeholder in `search_web()` function:

```python
# Example: Using SerpAPI
response = requests.get("https://serpapi.com/search", params={
    "q": query,
    "api_key": "your_api_key"
})
```

### Database Optimization

For large knowledge bases, consider indexing:

```sql
CREATE INDEX idx_query_text ON knowledge(query_text);
```

## Performance Notes

- **Response Time**: Typically 50-100ms for KB lookups
- **Web Search**: 500-2000ms (simulated placeholder)
- **Concurrent Users**: FastAPI handles hundreds concurrently
- **Database Size**: SQLite can handle thousands of Q/A pairs

## Security Considerations

⚠️ **For Development Only**: This setup is suitable for local/development use.

For production:
- Add authentication/authorization
- Implement rate limiting
- Use HTTPS
- Validate and sanitize all inputs
- Restrict database access
- Use environment variables for sensitive data

## Contributing & Extending

Feel free to extend 7amada with:
- Real API integrations (Wikipedia, DuckDuckGo, etc.)
- NLP improvements for better matching
- Multi-language support
- Voice input/output
- Persistent user profiles
- Analytics dashboard

## License

This project is provided as-is for educational and personal use.

## Support & Issues

For issues or questions:
1. Check the troubleshooting section
2. Review the API endpoint documentation
3. Inspect browser console for JavaScript errors
4. Check server logs for backend errors

## Future Enhancements

- [ ] Natural Language Processing for better query matching
- [ ] Multi-language support
- [ ] Voice input/output integration
- [ ] User authentication and profiles
- [ ] Knowledge base export/import
- [ ] Advanced analytics dashboard
- [ ] Real API integrations (Wikipedia, DuckDuckGo, etc.)
- [ ] Conversation memory/context preservation
- [ ] Sentiment analysis
- [ ] Conversation export to PDF/JSON

---

**Version**: 1.0.0  
**Last Updated**: December 2025  
**Developed With**: Python 3.10+, FastAPI, SQLite3

Enjoy chatting with 7amada! 🚀
