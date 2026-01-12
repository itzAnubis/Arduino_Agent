# Arduino LLM

Arduino LLM is a powerful Python-based framework for generating, verifying, and documenting Arduino projects using Large Language Models (LLMs). It automates the process of creating Arduino code, compiling it for verification, and generating wiring diagrams from simple natural language prompts.

This project includes two main functionalities:
1.  **A Data Generation Pipeline**: A robust system for creating a synthetic dataset of Arduino projects. It takes a base prompt, generates diverse scenarios, creates code, verifies it, and logs the results.
2.  **A ReAct Agent**: An interactive agent built with `dspy` that uses the Reason-and-Act (ReAct) framework to intelligently perform tasks like writing code, saving it, compiling it, and generating wiring diagrams in a conversational manner.

## Features

-   **End-to-End Code Generation**: From a text prompt to verified, ready-to-use Arduino code.
-   **Code Verification**: Automatically compiles generated code with `arduino-cli` to ensure its validity.
-   **Wiring Diagram Generation**: Creates clear `wireviz` wiring diagrams for successfully compiled projects.
-   **LLM-powered Diversity**: Injects diversity into prompts to generate a wide range of scenarios and code.
-   **Extensible**: Easily configurable to use different LLMs, including OpenAI, Ollama, and Google Gemini models.
-   **Data Logging**: Captures successful and failed generation attempts into structured JSON datasets for analysis and model fine-tuning.

## Project Structure

The project is organized to separate the two main functionalities: the batch pipeline and the interactive agent.

```
/media/ahmedsherifhamdy/New Volume/projects/popos/Arduino_llm/
├── src/
│   ├── agent/               # Source for the interactive ReAct agent
│   │   ├── run.py           # Main script to run the dspy-based agent
│   │   ├── circuit.yaml     # Example circuit file
│   │   └── main.ipynb       # Notebook for agent development
│   └── pipeline/            # Source for the data generation pipeline
│       ├── compiler.py      # Handles arduino-cli setup and compilation
│       ├── llm_utils.py     # Utilities for interacting with LLMs
│       ├── manager.py       # Main loop and orchestration for the pipeline
│       ├── steps.py         # The 5 steps of the generation pipeline
│       └── ...
├── .dataset/                # Output directory for generated datasets
│   ├── dataset_success.json # Log of successful generation runs
│   └── dataset_failed.json  # Log of failed generation runs
├── workspace/               # Output directory for generated artifacts
│   ├── diagrams/            # Generated .png wiring diagrams
│   └── sketches/            # Generated .ino Arduino source code files
├── run_pipeline.py          # Entry point to run the data generation pipeline
├── pyproject.toml           # Project metadata and dependencies
├── README.md                # This file
└── .gitignore
```

## Installation

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd Arduino_llm
    ```

2.  **Set up the Python environment:**
    This project uses `uv` for package management. Make sure you have it installed. Create the virtual environment and install the required dependencies from `pyproject.toml`:
    ```bash
    uv venv
    uv pip install .
    ```

3.  **Install Arduino CLI:**
    The code verification and compilation steps depend on `arduino-cli`. Follow the official instructions to [install arduino-cli](https://arduino.github.io/arduino-cli/latest/installation/) and make sure it's in your system's PATH.

4.  **Set up Board Support:**
    You also need to have the necessary board support installed for the Arduino CLI. To compile for the Arduino Uno, run:
    ```bash
    arduino-cli core update-index
    arduino-cli core install arduino:avr
    ```

5.  **Environment Variables:**
    The project uses a `.env` file to manage API keys and other secrets for different LLM providers. Create a `.env` file in the root of the project:
    ```
    OPENAI_API_KEY="your-openai-api-key"
    GOOGLE_API_KEY="your-google-api-key"
    # Other keys as needed
    ```

## Usage

### 1. Data Generation Pipeline

The pipeline is the primary way to generate a large dataset of Arduino projects.

To run the pipeline, use the `run_pipeline.py` script. You need to provide a base prompt and the number of iterations (`-n`).

**Example:**
```bash
python run_pipeline.py --prompt "Create a project that blinks an LED" -n 10
```
This command will run 10 iterations, each time generating a new scenario based on the prompt, writing code, verifying it, and saving the output to the `.dataset` and `workspace` directories.

### 2. Interactive ReAct Agent

The `dspy`-based ReAct agent provides an interactive way to generate a single Arduino project. It's a great tool for testing and development.

Before running the agent, make sure you have a local Ollama server running with the `ministral-3:3b` model.

To run the agent, execute the `run.py` script in the `src/agent` directory:
```bash
python src/agent/run.py
```
This will run the agent with the hardcoded prompt in the script and attempt to generate, compile, and document the Arduino project.

## How It Works

### The Pipeline
The data generation pipeline (`src/pipeline`) operates in a 5-step loop:
1.  **Diversity Injection**: The initial prompt is sent to an LLM to generate a more specific and creative "scenario." This ensures the dataset has variety.
2.  **Code Generation**: The scenario is used to prompt an LLM to write the Arduino C++ code.
3.  **Verification Loop**: The generated code is saved to a `.ino` file and then compiled using `arduino-cli`. If compilation fails, the error is passed back to the LLM to fix the code. This loop continues until the code compiles successfully or a retry limit is reached.
4.  **Wiring Guide**: Once the code is verified, it's passed to an LLM with instructions to generate a `wireviz` YAML definition for the circuit.
5.  **Logging**: The final results, including the scenario, code, and wiring guide, are saved to either `dataset_success.json` or `dataset_failed.json`.

### The Agent
The interactive agent (`src/agent`) uses the `dspy` library to create a more autonomous agent. It follows a `ReAct` (Reason-Act) model:
-   **Thought**: The agent thinks about what it needs to do based on the prompt.
-   **Action**: The agent chooses a tool to use (e.g., `save_arduino_code`, `compile_arduino_code`, `generate_wiring_diagram`).
-   **Observation**: The agent observes the output of the tool.
This cycle repeats until the agent has fulfilled the user's request. This approach is more flexible and powerful for complex, multi-step tasks.

## Contributing

Contributions are welcome! Please feel free to submit a pull request or open an issue if you have ideas for improvements.

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.
