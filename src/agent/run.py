import dspy
import os
import uuid
import subprocess
import re
import warnings

# Suppress warnings
warnings.filterwarnings("ignore", category=UserWarning)

# Setup Model (Ministral is okay with the simplified prompt below)
lm = dspy.LM("ollama_chat/ministral-3:3b", api_base="http://localhost:11434", api_key="", temperature=0)
dspy.configure(lm=lm)

# ==========================================
# 1. SMART DIAGRAM TOOL
# ==========================================
def generate_wiring_diagram(yaml_content: str) -> str:
    """
    Generates a PNG diagram using WireViz (v0.x compatible).
    """
    clean_yaml = re.sub(r"```(yaml)?", "", yaml_content).replace("```", "").strip()

    unique_id = str(uuid.uuid4())[:8]
    base_dir = os.path.abspath("workspace/diagrams")
    os.makedirs(base_dir, exist_ok=True)

    yaml_filename = f"diagram_{unique_id}.yaml"
    png_filename = f"diagram_{unique_id}.png"

    yaml_path = os.path.join(base_dir, yaml_filename)
    png_path = os.path.join(base_dir, png_filename)

    with open(yaml_path, "w") as f:
        f.write(clean_yaml)

    print("[TOOL] Generating wiring diagram...")

    try:
        subprocess.run(
            ["wireviz", yaml_filename],
            cwd=base_dir,
            check=True,
            capture_output=True,
            text=True
        )

        if os.path.exists(png_path):
            return f"SUCCESS: Diagram generated at {png_path}"
        else:
            return "ERROR: WireViz ran but PNG file was not generated."

    except subprocess.CalledProcessError as e:
        return f"YAML ERROR:\n{e.stderr}"

# ==========================================
# 2. OTHER TOOLS
# ==========================================
def save_arduino_code(code: str) -> str:
    """Saves Arduino C++ code to a file."""
    unique_id = str(uuid.uuid4())[:8]
    base_dir = os.path.abspath("workspace/sketches/sketch_" + unique_id)
    os.makedirs(base_dir, exist_ok=True)
    file_path = os.path.join(base_dir, f"sketch_{unique_id}.ino")
    
    with open(file_path, "w") as f:
        f.write(code)
    print(f"\n[TOOL] Saved sketch to: {file_path}") 
    return file_path

def compile_arduino_code(sketch_path: str) -> str:
    """Compiles the sketch."""
    sketch_folder = os.path.dirname(sketch_path)
    print(f"[TOOL] Compiling sketch folder: {sketch_folder}")
    try:
        subprocess.run(["arduino-cli", "compile", "--fqbn", "arduino:avr:uno", sketch_folder], check=True, capture_output=True)
        return "SUCCESS: Compilation passed."
    except subprocess.CalledProcessError as e:
        return f"ERROR: Compilation failed."

# ==========================================
# 3. CONSTRAINED SIGNATURE
# ==========================================
class ArduinoEngineer(dspy.Signature):
    """
    You are an expert Arduino Engineer.

    TASK ORDER:
    1. Write Arduino code.
    2. Save it using the save tool.
    3. Compile it.
    4. ONLY IF compilation succeeds, generate a wiring diagram.

    WIRING DIAGRAM RULES (MANDATORY):
    - Output ONLY valid WireViz YAML
    - No markdown, no explanations
    - Use pinlabels (NOT pins)
    - Use top-level `connections`
    - Use numeric wire indices
    - No gauge, length, color, shield
    - Start output with `connectors:`

    VALID TEMPLATE (EXACT STRUCTURE):

    connectors:
      Uno:
        type: Arduino Uno
        pinlabels: [GND, D9]

      LED:
        type: LED
        pinlabels: [-, +]

    cables:
      W1:
        wirecount: 2

    connections:
      -
        - Uno: [GND, D9]
        - W1: [1, 2]
        - LED: [-, +]
    """
    question = dspy.InputField()
    answer = dspy.OutputField(desc="Final summary")

# ==========================================
# 4. RUN
# ==========================================
react = dspy.ReAct(ArduinoEngineer, tools=[save_arduino_code, compile_arduino_code, generate_wiring_diagram], max_iters=5)

print("🤖 Agent is working...")
try:
    pred = react(question="Write a blink code for Pin 9. Then generate a wiring diagram for it.")
    print("\n--- 🏁 Final Answer ---")
    print(pred.answer)
except Exception as e:
    print(f"Error: {e}")
    lm.inspect_history(n=1)