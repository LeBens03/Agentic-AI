# Quick Start Guide

Get up and running with the Agentic AI system in minutes.

## Prerequisites

- Python 3.9 or higher
- Anthropic API key ([get one here](https://console.anthropic.com/))

## Installation

### Option 1: Automated Setup (Recommended)

```bash
# Make setup script executable
chmod +x setup.sh

# Run setup
./setup.sh
```

### Option 2: Manual Setup

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
```

## Configuration

Edit `.env` and add your Anthropic API key:

```env
ANTHROPIC_API_KEY=sk-ant-your-key-here
ANTHROPIC_MODEL=claude-sonnet-4-5-20250929
```

## Usage

### Run a Simple Example

```bash
python examples/simple_workflow.py
```

This will:
1. Analyze requirements
2. Design architecture
3. Generate code
4. Create tests
5. Perform code review

Results are saved to `output/` directory.

### Interactive Mode

```bash
python src/main.py
```

Then type your objectives interactively:

```
Enter your objective: Create a Python function to calculate fibonacci numbers
```

### Custom Workflow

For more control, use individual agents:

```bash
python examples/custom_workflow.py
```

## Example Objectives

Try these objectives to see the system in action:

### Simple API Endpoint
```
Create a REST API endpoint for user login with email and password validation
```

### CLI Tool
```
Build a command-line tool to manage tasks (add, list, complete, delete)
```

### Data Processing
```
Implement a data processing pipeline that reads CSV files, validates data, and exports to JSON
```

### Web Feature
```
Design and implement a user profile page with edit functionality
```

## Understanding the Output

After running a workflow, check the `output/` directory:

- `specifications.md` - Structured requirements and acceptance criteria
- `architecture.md` - System design and component breakdown
- `implementation.md` - Generated code
- `tests.md` - Test suites (unit, integration, functional)
- `code_review.md` - Quality analysis and improvement suggestions

## Agent Workflow

Each workflow follows these steps:

```
User Objective
    ↓
1. Requirements Agent - Analyzes and structures requirements
    ↓
2. Design Agent - Proposes architecture and patterns
    ↓
3. Development Agent - Generates implementation code
    ↓
4. Tests Agent - Creates comprehensive test suite
    ↓
5. Quality Agent - Reviews and suggests improvements
    ↓
Complete!
```

## Troubleshooting

### "Module not found" errors
```bash
# Make sure you're in the virtual environment
source venv/bin/activate

# Reinstall dependencies
pip install -r requirements.txt
```

### API key issues
```bash
# Verify your .env file has the correct key
cat .env | grep ANTHROPIC_API_KEY

# Test the key
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print(os.getenv('ANTHROPIC_API_KEY'))"
```

### Import errors
```bash
# Make sure you're running from the project root
cd /path/to/Agentic AI
python examples/simple_workflow.py
```

## Next Steps

- Read [CLAUDE.md](CLAUDE.md) for detailed architecture
- Explore agent implementations in `src/agents/`
- Customize agents for your specific needs
- Add new tools in `src/tools/`
- Implement persistent memory with Redis or ChromaDB

## Advanced Usage

### Customize Agent Behavior

Edit agent system prompts in `src/agents/*.py` to change how they work.

### Add New Tools

Create new tools in `src/tools/` following the `BaseTool` interface.

### Modify Workflow

Edit `src/orchestrator.py` to change the workflow sequence or add new agents.

### Enable Memory Persistence

Uncomment Redis or ChromaDB in `requirements.txt` and update `src/config/settings.py`.

## Support

For issues or questions:
- Check existing code in `src/`
- Review agent implementations
- Consult the PDF specification
