import os
import re
from web_app import process_words

def debug_76():
    with open("test_payload_76.txt", "r", encoding="utf-8") as f:
        content = f.read()
        
    output_dir = "debug_76_output"
    if os.path.exists(output_dir):
        import shutil
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)
        
    count, conflicts = process_words(content, output_dir)
    print(f"Generated: {count}")
    print(f"Conflicts: {len(conflicts)}")
    if conflicts:
        print(f"Conflict list: {conflicts}")
    
    files = sorted(os.listdir(output_dir))
    print(f"Total files in output: {len(files)}")
    
    # Let's count how many blocks are in the source
    blocks = content.count("---")
    print(f"Approx source blocks (by ---): {blocks}")

if __name__ == "__main__":
    debug_76()
