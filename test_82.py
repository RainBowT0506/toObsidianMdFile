import os
import re
import json

from web_app import process_words

def run_test():
    with open("test_payload.txt", "r", encoding="utf-8") as f:
        content = f.read()
        
    output_dir = "test_output_82"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    for f in os.listdir(output_dir):
        os.remove(os.path.join(output_dir, f))
        
    count, conflicts = process_words(content, output_dir)
    print(f"Generated: {count} files")
    print(f"Conflicts: {len(conflicts)}")
    print(f"Total: {count + len(conflicts)}")
    
    files = sorted(os.listdir(output_dir))
    with open("test_results.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(files))
        
if __name__ == "__main__":
    run_test()
