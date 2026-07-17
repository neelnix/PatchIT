import os
import shutil
import subprocess
import argparse
import colorama
from colorama import Fore

colorama.init(convert=True)


def apply_xdelta(old_file, patch_file, new_file):
    """Executes xdelta3 to decode/apply a delta patch."""
    try:
        # -d: decode/apply patch, -s: source file
        cmd = ["xdelta3", "-d", "-s", old_file, patch_file, new_file]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return True
    except subprocess.CalledProcessError as e:
        print(Fore.RED+f"xdelta3 failed for {os.path.basename(patch_file)} | {e.stderr.decode().strip()}"+Fore.RESET)
        return False
    except FileNotFoundError:
        print(Fore.RED+f"Error: 'xdelta3' executable not found in PATH. Please install it or put it in this folder."+Fore.RESET)
        exit(1)

def apply_patches(old_dir, patch_dir, output_dir):
    """Applies patches and copies new files to recreate the updated directory."""
    os.makedirs(output_dir, exist_ok=True)
    
    print(Fore.YELLOW+f"Applying Updates:"+Fore.RESET)
    print(f"  Old Dir: {old_dir}")
    print(f"  Patch Dir: {patch_dir}")
    print(f"  Output Dir (Where new files go): {output_dir}\n")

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
                    print(Fore.RED+"ERROR: Missing base file for patch:"+Fore.RESET+f" {original_rel_path}")
                    continue
                
                print(Fore.YELLOW+f"Patching:"+Fore.RESET+f" {original_rel_path}...", end="", flush=True)
                os.makedirs(os.path.dirname(new_file_path), exist_ok=True)
                
                if apply_xdelta(old_file_path, patch_file_path, new_file_path):
                    print(Fore.GREEN+f" SUCCESS"+Fore.RESET)
                    patched_files += 1
            else:
                # It's a brand new file, just copy it over
                print(Fore.CYAN+f"Copying new file:"+Fore.RESET+f" {rel_path}")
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
        print(Fore.YELLOW+f"\nFound {len(deleted_files)} files to delete/ignore."+Fore.RESET)

    # Migrate untouched files
    print(Fore.YELLOW+f"\nMigrating untouched files..."+Fore.RESET)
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
    
    print(Fore.YELLOW+f"\nUPDATE APPLICATION SUMMARY"+Fore.RESET)
    print(Fore.YELLOW+f"Successfully Patched:"+Fore.RESET+f" {patched_files} files")
    print(Fore.YELLOW+f"New Files Copied:"+Fore.RESET+f"     {copied_files} files")
    print(Fore.YELLOW+f"Untouched Files Kept:"+Fore.RESET+f" {untouched_files} files")
    print(Fore.GREEN+f"\nPatch is applied: '{output_dir}'."+Fore.RESET)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Apply xdelta3 patches to an old directory to create an updated build.")
    parser.add_argument("old_dir", help="Path to your current (outdated) directory.")
    parser.add_argument("patch_dir", help="Path to the folder containing the patches you downloaded.")
    parser.add_argument("output_dir", help="Path where the brand new, updated directory will be built.")
    
    args = parser.parse_args()
    apply_patches(args.old_dir, args.patch_dir, args.output_dir)