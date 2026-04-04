import os
import re
from web_app import process_words

def debug_wig():
    with open("test_payload.txt", "r", encoding="utf-8") as f:
        content = f.read()
        
    output_dir = "debug_wig_output"
    if os.path.exists(output_dir):
        import shutil
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)
        
    count, conflicts = process_words(content, output_dir)
    print(f"Generated: {count}")
    
    wig_path = os.path.join(output_dir, "wig.md")
    if os.path.exists(wig_path):
        with open(wig_path, "r", encoding="utf-8") as f:
            wig_content = f.read()
            print("--- wig.md content preview ---")
            print(wig_content[:500])
            print("--- end preview ---")
            
            # Check if 'lip gloss' is in wig.md
            if "lip gloss" in wig_content.lower():
                print("BUG FOUND: 'lip gloss' found in wig.md!")
            else:
                print("No bug found in wig.md (lip gloss is absent).")
    else:
        print("wig.md not found!")

if __name__ == "__main__":
    debug_wig()
