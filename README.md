# DebugMentor - AI-Powered Code Debugging Tool

An intelligent debugging assistant that uses AI to help developers identify, analyze, and fix bugs in their code across multiple programming languages.

## Features

- **Multi-language Support**: Python, Java, C++, and C
- **AI-Powered Analysis**: Uses advanced language models to understand and debug code
- **Web Interface**: User-friendly React frontend for easy interaction
- **REST API**: Backend API for programmatic access
- **Demo Examples**: Pre-loaded debugging scenarios for learning

## Project Structure

```
DebuggingProject/
├── backend/agent/          # Python backend API and debugging engine
│   ├── api.py             # FastAPI server
│   ├── cli.py             # Command-line interface
│   ├── demos/             # Sample debugging scenarios
│   └── docker/            # Docker configurations
├── frontend/              # React web application
│   ├── src/              # React components
│   └── public/           # Static assets
├── start_all.sh          # Linux/macOS startup script
├── run_debugger.sh       # Demo runner script
└── stop_all.sh           # Stop services script
```

## Quick Start

### Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd DebuggingProject
   ```

2. **Backend Setup**
   ```bash
   cd backend/agent
   pip install -r requirements.txt
   pip install fastapi uvicorn  # Additional dependencies
   ```

3. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   ```

### Running the Application

1. **Start the Backend API Server**
   ```bash
   cd backend/agent
   python api.py
   ```
   The API will be available at `http://localhost:8000`

2. **Start the Frontend Development Server**
   ```bash
   cd frontend
   npm run dev
   ```
   The web interface will be available at `http://localhost:5173`

### Running Demo Examples

The project includes several debugging demos:

```bash
cd backend/agent
python cli.py --question demos/python/demo2/question.txt --code demos/python/demo2/buggycode.py --tests demos/python/demo2/testcases.json --verbose
```

Available demos:
- **Demo2**: Valid Parentheses (Boolean return bug)
- **Demo3**: Maximum Subarray (Return variable bug)
- **Demo4**: Binary Search (Infinite loop bug)

## API Endpoints

- `GET /` - API health check
- `POST /debug` - Submit code for debugging
- `GET /health` - Health status

## Configuration

The backend supports various AI providers:
- Groq (primary)
- Gemini (fallback)

Configure API keys in environment variables or `.env` file.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions, please open an issue on the GitHub repository.
