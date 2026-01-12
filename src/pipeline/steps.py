import re
import json
import os
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from . import llm_utils, compiler, config

def step_1_diversity_injection(user_prompt: str) -> str:
    """Invents a unique scenario context."""
    print("--- Step 1: Diversity Injection (Scenario Inventor) ---")
    llm = llm_utils.get_llm(temperature=0.8)
    
    template = """Invent a unique context (e.g., a radar scanner, a robotic arm, a smart door lock) for this task: '{user_prompt}'. Output ONLY the scenario description."""
    prompt = PromptTemplate.from_template(template)
    chain = prompt | llm | StrOutputParser()
    
    scenario_context = chain.invoke({"user_prompt": user_prompt})
    print(f"Scenario: {scenario_context}")
    return scenario_context

def step_2_code_generation(scenario_context: str) -> str:
    """Generates Arduino C++ code."""
    print("--- Step 2: Code Generation (Draft) ---")
    llm = llm_utils.get_llm(temperature=0.5)
    
    # Updated prompt: Minimal comments
    template = """Acting as an Embedded Expert, write Arduino C++ code for the scenario: '{scenario_context}'. 
    
    Requirements:
    1. ENSURE the code is strictly inside ```cpp tags.
    2. Write CLEAN code with MINIMAL comments. Only add comments for very complex logic.
    3. Do NOT add header comments, author names, or file descriptions.
    4. Variable names should still be descriptive.
    """
    prompt = PromptTemplate.from_template(template)
    chain = prompt | llm | StrOutputParser()
    
    response = chain.invoke({"scenario_context": scenario_context})
    
    # Extract code between ```cpp and ```
    match = re.search(r"```cpp\s*(.*?)\s*```", response, re.DOTALL)
    if match:
        return match.group(1)
    
    match = re.search(r"```\s*(.*?)\s*```", response, re.DOTALL)
    if match:
        return match.group(1)
        
    return response

def step_3_verification_loop(initial_code: str, run_id: str) -> str:
    """Verifies and fixes code."""
    print("--- Step 3: Verification & Self-Correction Loop ---")
    current_code = initial_code
    llm = llm_utils.get_llm(temperature=0.5)
    
    for attempt in range(1, 4):
        print(f"Attempt {attempt}/3...")
        # Pass run_id to persist build artifacts uniquely
        result = compiler.compile_arduino(current_code, run_id)
        
        if result["success"]:
            print(f"Compilation Successful! Sketch saved at: {result['sketch_path']}")
            return current_code, result['sketch_path'] # Return path too
        else:
            print(f"Compilation Failed. Error: {result['stderr'][:200]}...")
            
            if attempt == 3:
                print("Max retries reached.")
                raise Exception(f"Failed to compile after 3 attempts. Last error: {result['stderr']}")
            
            # Refine
            template = """Your code failed with this compiler error: {error_log}. Rewrite the code to fix this specific error.
            
            Original Code:
            {code}
            
            Output ONLY the fixed code inside ```cpp tags. Keep comments MINIMAL."""
            prompt = PromptTemplate.from_template(template)
            chain = prompt | llm | StrOutputParser()
            
            response = chain.invoke({"error_log": result["stderr"], "code": current_code})
            
            match = re.search(r"```cpp\s*(.*?)\s*```", response, re.DOTALL)
            if match:
                current_code = match.group(1)
            else:
                match = re.search(r"```\s*(.*?)\s*```", response, re.DOTALL)
                if match:
                    current_code = match.group(1)
                else:
                    current_code = response

    return current_code, ""

def step_4_wiring_guide(final_code: str) -> str:
    """Generates wiring guide."""
    print("--- Step 4: Wiring Guide Generation ---")
    llm = llm_utils.get_llm(temperature=0.5)
    
    template = """Based strictly on the pins defined in this code, write a step-by-step 'Wiring Guide' for the user. Format as a bulleted list.
    
    Code:
    {code}
    """
    prompt = PromptTemplate.from_template(template)
    chain = prompt | llm | StrOutputParser()
    
    guide = chain.invoke({"code": final_code})
    print("Wiring Guide Generated.")
    return guide

def step_5_logging(status: str, data: dict):
    """Logs to JSON files."""
    print("--- Step 5: Structured Logging ---")
    filename = config.DATASET_SUCCESS if status == "success" else config.DATASET_FAILED
    
    if os.path.exists(filename):
        try:
            with open(filename, "r") as f:
                dataset = json.load(f)
                if not isinstance(dataset, list):
                    dataset = []
        except json.JSONDecodeError:
            dataset = []
    else:
        dataset = []
        
    dataset.append(data)
    
    with open(filename, "w") as f:
        json.dump(dataset, f, indent=4)
        
    print(f"Result logged to {filename}")
