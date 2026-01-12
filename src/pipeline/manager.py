import argparse
import uuid
from . import steps, compiler
from tqdm import tqdm
import time
def run_single_iteration(prompt: str, iteration: int, total: int):
    """Runs a single iteration of the pipeline."""
    print(f"\n=== Iteration {iteration}/{total} ===")
    run_id = str(uuid.uuid4())
    print(f"Run ID: {run_id}")
    
    try:
        # Step 1
        scenario = steps.step_1_diversity_injection(prompt)
        
        # Step 2
        draft_code = steps.step_2_code_generation(scenario)
        
        # Step 3
        final_code, sketch_path = steps.step_3_verification_loop(draft_code, run_id)
        
        # Step 4
        wiring_guide = steps.step_4_wiring_guide(final_code)
        
        # Step 5 (Success)
        steps.step_5_logging("success", {
            "status": "success",
            "run_id": run_id,
            "iteration": iteration,
            "scenario": scenario,
            "user_prompt": prompt,
            "final_code": final_code,
            "sketch_path": sketch_path,
            "wiring_guide": wiring_guide
        })
        
    except Exception as e:
        print(f"Iteration {iteration} Failed: {e}")
        # Step 5 (Failed)
        steps.step_5_logging("failed", {
            "status": "failed",
            "run_id": run_id,
            "iteration": iteration,
            "user_prompt": prompt,
            "last_error_log": str(e)
        })

def main():
    parser = argparse.ArgumentParser(description="Arduino Code Gen Agent (Loop Mode)")
    parser.add_argument("--prompt", type=str, required=True, help="Base prompt")
    parser.add_argument("-n", "--count", type=int, default=1, help="Number of iterations")
    args = parser.parse_args()
    
    if not compiler.setup_arduino():
        return

    for i in tqdm(range(1, args.count + 1)):
        run_single_iteration(args.prompt, i, args.count)
        time.sleep(30)

if __name__ == "__main__":
    main()
