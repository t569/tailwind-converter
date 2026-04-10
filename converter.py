import subprocess
import os
import sys
import shutil
from pathlib import Path

def run_pipeline_for_file(input_file, out_file, base_css, config_path, tailwind_cli, npx_path):
    """Runs the 2-stage pipeline for a single file silently."""
    temp_css = out_file.with_name(f"temp_{out_file.name}")

    try:
        # --- STAGE 1: V3 Extraction ---
        tailwind_command = [
            tailwind_cli,
            "-c", str(config_path),     # <--- ADDED: Points to your custom config
            "-i", str(base_css),        # <--- Points to your custom CSS input
            "-o", str(temp_css),
            "--content", str(input_file)
        ]
        subprocess.run(tailwind_command, check=True, capture_output=True, text=True)

        # --- STAGE 2: Legacy Lowering ---
        lightning_command = [
            npx_path,
            "--yes",
            "lightningcss-cli",
            str(temp_css),
            "--browserslist",   
            "-o", str(out_file)
        ]
        
        use_shell = sys.platform == "win32"
        subprocess.run(lightning_command, check=True, capture_output=True, text=True, shell=use_shell)

    except subprocess.CalledProcessError as e:
        print(f"\n[!] Error processing {input_file.name}")
        print(f"Details: {e.stderr}")
        sys.exit(1)
    finally:
        # --- STAGE 3: Cleanup ---
        if temp_css.exists():
            temp_css.unlink()
def build_mirrored_directory(src_folder, dest_folder, extensions, tailwind_cli, base_css="base.css"):
    # tailwind_cli = "./tailwindcss-v3.exe" # Pointing to the renamed v3 binary
    
    # --- PRE-FLIGHT CHECKS ---
    if not os.path.exists(tailwind_cli):
        print(f"Error: Required Tailwind binary missing at {tailwind_cli}")
        sys.exit(1)

    npx_path = shutil.which("npx")
    if not npx_path:
        print("[!] Error: Node.js (npx) is not installed or not in system PATH.")
        sys.exit(1)

    src_path = Path(src_folder)
    dest_path = Path(dest_folder)

    if not src_path.exists():
        print(f"[!] Error: Source folder '{src_folder}' does not exist.")
        sys.exit(1)

    print(f"=== Starting 1:1 Mirrored Legacy CSS Compilation ===")
    print(f"Scanning '{src_folder}' for {', '.join(extensions)} files...\n")

    processed_count = 0
    for ext in extensions:
        for input_file in src_path.rglob(f"*{ext}"):
            
            relative_path = input_file.relative_to(src_path)
            out_file = dest_path / relative_path.with_suffix('.css')
            
            out_file.parent.mkdir(parents=True, exist_ok=True)
            
            run_pipeline_for_file(input_file, out_file, base_css, tailwind_cli, npx_path)
            
            print(f"[+] Compiled: {relative_path} -> {out_file.relative_to(dest_path)}")
            processed_count += 1

    print(f"\n=== Pipeline Complete! Processed {processed_count} files. ===")

if __name__ == "__main__":
    # --- CONFIGURATION ---
    SOURCE_DIRECTORY = "./src" 
    OUTPUT_DIRECTORY = "./dist_styles" 
    FILE_TYPES = [".html", ".jsx", ".tsx", ".js"] 
    
    # Define your custom paths here:
    CUSTOM_CONFIG_PATH = "./tailwind.config.js" 
    CUSTOM_BASE_CSS = "./base.css" # Or whatever you named your CSS file
    
    # We update the function call to pass these new paths
    build_mirrored_directory(
        src_folder=SOURCE_DIRECTORY, 
        dest_folder=OUTPUT_DIRECTORY, 
        extensions=FILE_TYPES,
        base_css=CUSTOM_BASE_CSS,         # Passing the CSS
        config_path=CUSTOM_CONFIG_PATH    # Passing the Config
    )