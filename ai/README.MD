# OpenRouter Model Checker

A tool for checking the availability of free models on the OpenRouter API.

## Features

- Check API key status and limits
- Retrieve a full list of available models
- Asynchronously test all free models
- Cache working models to JSON files
- Beautiful CLI with colors and ASCII art

## Installation

```bash
# Clone the repository
git clone https://github.com/clashssd/openrouter-checker.git
cd openrouter-checker

# Create a virtual environment
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt
```
## Configuration
Create a .env file in the project root:
OPENROUTER_KEY=sk-or-v1-xxx
## Usage
# Check all free models
python main.py --check
# List cached working models
python main.py --list
# Test a specific model
python main.py --test nvidia/nemotron-3-ultra-550b-a55b:free
# Show API key status
python main.py --api-key
# List all available models
python main.py --models
# Show help
python main.py --help
## Options
Command	Description:
1. --check	Check all free models
2. --list	Show working models from cache
3. --test MODEL_ID	Test a specific model
4. --update	Update working models cache
5. --api-key	Show API key status
6. --models	List all available models
7. --workers N	Number of parallel threads (default: 5)
8. --help	Show help message
## Project structure
openrouter-checker/
├── core/
│   ├── __init__.py
│   ├── openrouter_checker.py   # Main logic
│   └── logging.conf            # Logging configuration
├── ai/                         # Your AI projects
├── .env                        # API key
├── .gitignore
├── main.py                     # CLI interface
├── requirements.txt
└── README.md
## Requirements
## Author
clashssd — https://github.com/clashssd
Made with ❤️ by clashssd