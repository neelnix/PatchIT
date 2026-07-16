import os
import shutil
import subprocess
import argparse
from color_constants import RED,GREEN,YELLOW,PURPLE,RESET


def apply_xdelta(old_file, patch_file, new_file):
    """Executes xdelta3 to decode/apply a delta patch."""
    try:
        # -d: decode/apply patch, -s: source file
        cmd = ["xdelta3", "-d", "-s", old_file, patch_file, new_file]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return True
    except subprocess.CalledProcessError as e:
        print(f"{RED}xdelta3 failed for {os.path.basename(patch_file)} | {e.stderr.decode().strip()}{RESET}")
        return False
    except FileNotFoundError:
        print(f"{RED}Error: 'xdelta3' executable not found in PATH. Please install it or put it in this folder.{RESET}")
        exit(1)

def apply_patches(old_dir, patch_dir, output_dir):
    """Applies patches and copies new files to recreate the updated directory."""
    os.makedirs(output_dir, exist_ok=True)
    
    print(f"{YELLOW}Applying Updates:{RESET}")
    print(f"  Old Folder (Your current files): {old_dir}")
    print(f"  Patch Folder (Files from friend): {patch_dir}")
    print(f"  Output Directory (Where new files go): {output_dir}\n")

    patched_files = 0
    copied_files = 0

    # Walk through the PATCH directory
    for root, _, files in os.walk(patch_dir):
        for file in files:
            patch_file_path = os.path.join(root, file)
            rel_path = os.path.relpath(patch_file_path, patch_dir)
            
            # Check if it's a patch or a completely new file
            if file.endswith(".xd3"):
                # Strip the .xd3 extension to get the original file name
                original_rel_path = rel_path[:-4]
                
                old_file_path = os.path.join(old_dir, original_rel_path)
                new_file_path = os.path.join(output_dir, original_rel_path)
                
                if not os.path.exists(old_file_path):
                    print(f"{RED}ERROR: Missing base file for patch:{RESET} {original_rel_path}")
                    continue
                
                print(f"{YELLOW}Patching:{RESET} {original_rel_path}...", end="", flush=True)
                os.makedirs(os.path.dirname(new_file_path), exist_ok=True)
                
                if apply_xdelta(old_file_path, patch_file_path, new_file_path):
                    print(f"{GREEN} SUCCESS{RESET}")
                    patched_files += 1
            else:
                # It's a brand new file, just copy it over
                print(f"{PURPLE}Copying new file:{RESET} {rel_path}")
                new_file_path = os.path.join(output_dir, rel_path)
                os.makedirs(os.path.dirname(new_file_path), exist_ok=True)
                shutil.copy2(patch_file_path, new_file_path)
                copied_files += 1

    # In case there are files in the old directory that DIDN'T get a patch, 
    # we need to copy them to the output directory so the game isn't missing un-updated files.
    # The files not there in the new version are not copied.
    # Read the deletion manifest (if it exists)
    deleted_files = set()
    manifest_path = os.path.join(patch_dir, "deleted_files.txt")
    if os.path.exists(manifest_path):
        with open(manifest_path, 'r') as f:
            deleted_files = set(line.strip() for line in f)
        print(f"\n{YELLOW}Found {len(deleted_files)} files to delete/ignore.{RESET}")

    # Migrate untouched files
    print(f"\n{YELLOW}Migrating untouched files...{RESET}")
    untouched_files = 0
    ignored_files = 0
    
    for root, _, files in os.walk(old_dir):
        for file in files:
            old_file_path = os.path.join(root, file)
            rel_path = os.path.relpath(old_file_path, old_dir)
            new_file_path = os.path.join(output_dir, rel_path)
            
            # Skip if the file was marked as deleted by the creator
            if rel_path in deleted_files:
                ignored_files += 1
                continue
            
            # If it doesn't exist in the output directory yet, it wasn't patched or replaced
            if not os.path.exists(new_file_path):
                os.makedirs(os.path.dirname(new_file_path), exist_ok=True)
                shutil.copy2(old_file_path, new_file_path)
                untouched_files += 1

    # Summary
    
    print(f"\n{YELLOW}UPDATE APPLICATION SUMMARY{RESET}")
    print(f"{YELLOW}Successfully Patched:{RESET} {patched_files} files")
    print(f"{YELLOW}New Files Copied:{RESET}     {copied_files} files")
    print(f"{YELLOW}Untouched Files Kept:{RESET} {untouched_files} files")
    print(f"\n{GREEN}Patch is applied: '{output_dir}'.{RESET}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Apply xdelta3 patches to an old directory to create an updated build.")
    parser.add_argument("old_dir", help="Path to your current (outdated) game folder.")
    parser.add_argument("patch_dir", help="Path to the folder containing the patches you downloaded.")
    parser.add_argument("output_dir", help="Path where the brand new, updated game will be built.")
    
    args = parser.parse_args()
    apply_patches(args.old_dir, args.patch_dir, args.output_dir)