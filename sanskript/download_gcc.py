import os
import sys
import urllib.request
import zipfile
import subprocess
import shutil

GCC_ZIP_URL = "https://github.com/skeeto/w64devkit/releases/download/v1.20.0/w64devkit-1.20.0.zip"
GCC_DIR_NAME = "w64devkit"
GCC_EXE_PATH = os.path.join(GCC_DIR_NAME, "bin", "gcc.exe")

def ensure_gcc():
    # 1. Check if gcc is already in PATH
    try:
        subprocess.run(["gcc", "--version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        return "gcc" # Found in PATH
    except (FileNotFoundError, subprocess.CalledProcessError):
        pass

    # 2. Check if we already downloaded it locally
    script_dir = os.path.dirname(os.path.abspath(__file__))
    local_gcc = os.path.join(script_dir, GCC_EXE_PATH)
    
    if os.path.exists(local_gcc):
        return local_gcc

    # 3. Download it
    print("\n[GCC Not Found]")
    print("SansSkript depends on GCC to compile C code into executables.")
    print("Downloading a portable GCC (w64devkit) automatically...\n")
    
    zip_path = os.path.join(script_dir, "gcc_temp.zip")
    
    try:
        def report_hook(count, block_size, total_size):
            downloaded = count * block_size
            percent = downloaded * 100 / total_size if total_size > 0 else 0
            sys.stdout.write(f"\rDownloading GCC: {min(100.0, percent):.1f}%")
            sys.stdout.flush()

        urllib.request.urlretrieve(GCC_ZIP_URL, zip_path, reporthook=report_hook)
        print("\nDownload complete. Extracting... (This may take a minute)")
        
        # Extract to a dedicated directory so we don't mess up the project root
        extract_dir = os.path.join(script_dir, GCC_DIR_NAME)
        if not os.path.exists(extract_dir):
            os.makedirs(extract_dir)
            
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            # Safely strip the 1st level folder ('w64devkit-1.20.0/') from members
            for member in zip_ref.namelist():
                parts = member.split('/')
                # Skip the root directory member itself
                if len(parts) <= 1 or (len(parts) == 2 and parts[1] == ''):
                    continue
                
                # Re-join the remaining parts logically
                rel_path = "/".join(parts[1:])
                target_path = os.path.join(extract_dir, os.path.normpath(rel_path))
                
                # If it's a directory, just create it
                if member.endswith('/'):
                    os.makedirs(target_path, exist_ok=True)
                else:
                    # It's a file. Ensure parent dir exists and extract contents
                    os.makedirs(os.path.dirname(target_path), exist_ok=True)
                    with zip_ref.open(member) as source, open(target_path, "wb") as target:
                        shutil.copyfileobj(source, target)
            
        # Clean up zip
        if os.path.exists(zip_path):
            os.remove(zip_path)
            
        print("GCC successfully installed locally!")
        
        if os.path.exists(local_gcc):
            return local_gcc
        else:
            raise Exception("GCC extraction failed or executable not found inside zip.")
    except Exception as e:
        print(f"\n[Error] Failed to download/extract GCC: {e}")
        print("You will have to install GCC manually (e.g. via MinGW) and add it to your PATH.")
        return None

if __name__ == "__main__":
    path = ensure_gcc()
    if path:
        print(f"GCC is ready at: {path}")
