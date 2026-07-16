import hashlib
import os
import shutil
import subprocess
import argparse
from color_constants import RED,GREEN,YELLOW,PURPLE,RESET

def calculate_hash(filepath):
    """Calculates the SHA-256 hash of a file in memory-safe chunks."""
    hasher = hashlib.sha256()
    try:
        with open(filepath, 'rb') as f:
            while chunk := f.read(65536):
                hasher.update(chunk)
        return hasher.hexdigest()
    except FileNotFoundError:
        return None

def run_xdelta(old_file, new_file, patch_file):
    """Executes xdelta3 to generate a delta patch."""
    try:
        # -e: encode/create patch, -s: source file
        cmd = ["xdelta3", "-e", "-s", old_file, new_file, patch_file]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return True
    except subprocess.CalledProcessError as e:
        print(f"{RED}xdelta3 failed for {os.path.basename(new_file)} | {e.stderr.decode().strip()}{RESET}")
        return False
    except FileNotFoundError:
        print(f"{RED}Error: 'xdelta3' executable not found in PATH. Please install it or put it in this folder.{RESET}")
        exit(1)

def generate_patches(old_dir, new_dir, patch_output_dir):
    """Compares directories and generates patches for mismatches."""
    os.makedirs(patch_output_dir, exist_ok=True)
    
    print(f"{YELLOW}Comparing:{RESET}")
    print(f"  Old Folder (Friends' version): {old_dir}")
    print(f"  New Folder (Your version):     {new_dir}")
    print(f"  Patch Output Directory:        {patch_output_dir}\n")

    # Keep track of actions taken
    patched_files = []
    copied_files = []

    # Walk through the NEW directory to see what needs to be delivered
    for root, _, files in os.walk(new_dir):
        for file in files:
            new_file_path = os.path.join(root, file)
            rel_path = os.path.relpath(new_file_path, new_dir)
            
            old_file_path = os.path.join(old_dir, rel_path)
            
            # 1. If the file doesn't exist in the old folder, it's brand new.
            if not os.path.exists(old_file_path):
                print(f"{PURPLE}NEW FILE DETECTED:{RESET} {rel_path}")
                dest_path = os.path.join(patch_output_dir, rel_path)
                os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                shutil.copy2(new_file_path, dest_path)
                copied_files.append(rel_path)
                continue

            # 2. Compare hashes
            print(f"{YELLOW}Checking:{RESET} {rel_path}...", end="", flush=True)
            old_hash = calculate_hash(old_file_path)
            new_hash = calculate_hash(new_file_path)

            if old_hash == new_hash:
                print(f"{GREEN} MATCH (Skipping){RESET}")
            else:
                print(f"{RED}MISMATCH (Generating Patch){RESET}")
                # Generate matching output path with '.xd3' appended
                patch_file_path = os.path.join(patch_output_dir, rel_path + ".xd3")
                os.makedirs(os.path.dirname(patch_file_path), exist_ok=True)
                
                success = run_xdelta(old_file_path, new_file_path, patch_file_path)
                if success:
                    patched_files.append(rel_path)
            
    # 3. Check for deleted files
    deleted_files = []
    print(f"\n{YELLOW}Checking for deleted files...{RESET}")
    for root, _, files in os.walk(old_dir):
        for file in files:
            old_file_path = os.path.join(root, file)
            rel_path = os.path.relpath(old_file_path, old_dir)
            new_file_path = os.path.join(new_dir, rel_path)
            
            if not os.path.exists(new_file_path):
                print(f"{PURPLE}DELETED FILE DETECTED:{RESET} {rel_path}")
                deleted_files.append(rel_path)
                
    # Save the deleted files list to the patch directory
    if deleted_files:
        manifest_path = os.path.join(patch_output_dir, "deleted_files.txt")
        with open(manifest_path, 'w') as f:
            for df in deleted_files:
                f.write(f"{df}\n")
    else:
        print(f"{GREEN}No deleted files found.{RESET}")

    # Summary
    
    print(f"\n{YELLOW}PATCH GENERATION SUMMARY{RESET}")
    
    print(f"\n{YELLOW}Delta Patches Created:{RESET} {len(patched_files)}")
    for p in patched_files:
        print(f"  - {p}.xd3")
    print(f"{YELLOW}Brand New Files Copied:{RESET} {len(copied_files)}")
    for c in copied_files:
        print(f"  - {c}")
    
    print(f"\n{GREEN}Patch ready at: '{patch_output_dir}' {RESET}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Auto-generate xdelta3 patches for modified files in a directory structure.")
    parser.add_argument("old_dir", help="Path to the older directory (representing your friends' current files).")
    parser.add_argument("new_dir", help="Path to the newer directory (representing your updated files).")
    parser.add_argument("patch_out", help="Path to the folder where patches and new files will be saved.")
    
    args = parser.parse_args()
    generate_patches(args.old_dir, args.new_dir, args.patch_out)