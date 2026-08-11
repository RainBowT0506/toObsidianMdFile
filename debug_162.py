import os
import re
from web_app import process_words

def debug_162():
    with open("test_payload_162.txt", "r", encoding="utf-8") as f:
        content = f.read()
        
    output_dir = "debug_162_output"
    if os.path.exists(output_dir):
        import shutil
        shutil.rmtree(output_dir)
    os.makedirs(output_dir)
        
    count, conflicts = process_words(content, output_dir)
    print(f"Generated: {count}")
    print(f"Conflicts: {len(conflicts)}")
    if conflicts:
        print(f"Conflict list: {conflicts}")
    
    # Let's count how many blocks are in the source
    # We can detect headers using the same logic as process_words but just count them
    lines = content.replace('\r\n', '\n').replace('\r', '\n').split('\n')
    
    pos_tags = r"(?:n|v|adj|adv|ph|prep|conj|pron|num|art|vi|vt|interj|aux|abbr)"
    pos_regex = rf"{pos_tags}(?:/{pos_tags})*"
    pattern = re.compile(rf"^([a-zA-Z\- \']+?)(?:\s+\[.+?\])?\s+({pos_regex})$")
    fallback_pattern = re.compile(r'^([a-zA-Z\- \']+?)\s+\[')
    
    detected_headers = []
    after_delimiter = True
    
    # Filter lines like in web_app
    cleaned_lines = []
    for line in lines:
        if line.strip().startswith('```'): continue
        cleaned_lines.append(line)

    for idx, line in enumerate(cleaned_lines):
        stripped = line.strip()
        if not stripped: continue
        is_delim = bool(re.match(r'^\s*[-_*]{3,}\s*$', stripped))
        
        is_header = False
        captured = ""
        
        if pattern.match(stripped):
            is_header = True
            captured = pattern.match(stripped).group(1)
        elif fallback_pattern.match(stripped):
            is_header = True
            captured = fallback_pattern.match(stripped).group(1)
        elif re.match(r'^[a-zA-Z][a-zA-Z\- \']*$', stripped) and len(stripped) <= 40:
            for next_line in cleaned_lines[idx+1:]:
                ns = next_line.strip()
                if ns:
                    if re.search(r'[\u4e00-\u9fa5]', ns):
                        is_header = True
                        captured = stripped
                    break
        elif after_delimiter and not is_delim:
            clean_hl = re.sub(r'^[\#\*\-\s]+|[\*\:\s]+$', '', stripped)
            if clean_hl not in ["字首（prefix）", "字根（root）", "字尾（suffix）", "相關詞", "同義詞", "反義詞", "同源詞"]:
                if re.match(r'^[a-zA-Z][a-zA-Z\- \']*$', stripped):
                    is_header = True
                    captured = stripped
        
        if is_header:
            clean_name = re.match(r'^([a-zA-Z\- \']+)', captured)
            if clean_name:
                detected_headers.append(clean_name.group(1).strip().lower())
        
        after_delimiter = is_delim

    print(f"Total detected headers: {len(detected_headers)}")
    
    # Detect items with '/' or other chars that might fail the regex
    print("\nScanning for items with special characters in expected header position...")
    for idx, line in enumerate(cleaned_lines):
        if idx == 0 or (idx > 0 and bool(re.match(r'^\s*[-_*]{3,}\s*$', cleaned_lines[idx-1].strip()))):
            s = line.strip()
            if s and s not in ["字首（prefix）", "字根（root）", "字尾（suffix）"]:
                # If it has '/' and looks like a header, it's a hit
                if '/' in s and any(tag in s for tag in ['n', 'v', 'adj', 'adv']):
                    print(f"Potential missed header (contains '/'): {s}")

if __name__ == "__main__":
    debug_162()
