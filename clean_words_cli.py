import os
import sys
import re

def is_delimiter(line):
    return bool(re.match(r'^\s*[-_*]{3,}\s*$', line))

def get_headline(line):
    s = re.sub(r'^[\#\*\-\s]+|[\*\:\s]+$', '', line)
    if s in ["字首（prefix）", "字根（root）", "字尾（suffix）", "相關詞", "同義詞", "反義詞"]:
        return s
    return None

def clean_markdown_folder(target_dir):
    relations = {"相關詞": [], "同義詞": [], "反義詞": []}
    if not os.path.isdir(target_dir):
        return {"error": "指定的資料夾不存在，請確認路徑是否正確！", "processed": 0, "modified": 0, "relations": ""}
        
    processed_count = 0
    modified_count = 0
    
    for f in os.listdir(target_dir):
        if f.endswith('.md'):
            if "vocabulary_relations" in f or "總表" in f: continue
            
            filepath = os.path.join(target_dir, f)
            try:
                with open(filepath, 'r', encoding='utf-8') as file:
                    content = file.read()
            except:
                continue
                
            processed_count += 1
            lines = content.replace('\r\n', '\n').split('\n')
            cleaned_lines = []
            i = 0
            modified = False
            
            while i < len(lines):
                line = lines[i]
                hl = get_headline(line)
                
                if hl in ["字首（prefix）", "字根（root）", "字尾（suffix）"]:
                    j = i + 1
                    inner_lines = []
                    while j < len(lines):
                        if is_delimiter(lines[j]) or get_headline(lines[j]): break
                        s = lines[j].strip()
                        if s: inner_lines.append(s)
                        j += 1
                    if len(inner_lines) == 1 and inner_lines[0] == "無":
                        i = j
                        modified = True
                        continue
                
                elif hl in ["相關詞", "同義詞", "反義詞"]:
                    j = i + 1
                    inner_content = []
                    while j < len(lines):
                        if is_delimiter(lines[j]) or get_headline(lines[j]): break
                        inner_content.append(lines[j])
                        j += 1
                    rel_text = "\n".join(inner_content).strip()
                    if rel_text and rel_text not in relations[hl]:
                        relations[hl].append(rel_text)
                    i = j
                    modified = True
                    continue
                    
                cleaned_lines.append(line)
                i += 1
                
            if modified:
                modified_count += 1
            
            # Post-cleanup logic (remove double delimiters)
            temp_lines = []
            for line in cleaned_lines:
                is_delim = is_delimiter(line)
                is_empty = (line.strip() == "")
                
                if is_delim:
                    # Check if the last non-empty line was also a delimiter
                    prev_is_delim = False
                    for prev_line in reversed(temp_lines):
                        if prev_line.strip() != "":
                            if is_delimiter(prev_line):
                                prev_is_delim = True
                            break
                    
                    if not prev_is_delim:
                        temp_lines.append("---")
                else:
                    temp_lines.append(line)
                    
            # Remove leading delimiters or empty lines
            while temp_lines and (is_delimiter(temp_lines[0]) or temp_lines[0].strip() == ""):
                temp_lines.pop(0)
                
            # Remove ONLY trailing empty lines (preserve trailing delimiters if they exist)
            while temp_lines and temp_lines[-1].strip() == "":
                temp_lines.pop()
                
            # Compact multiple empty lines into a single empty line, and ensure delimiters have spacing
            final_lines = []
            for line in temp_lines:
                if is_delimiter(line):
                    if final_lines and final_lines[-1].strip() != "":
                        final_lines.append("")
                    final_lines.append("---")
                    final_lines.append("")
                else:
                    # Avoid adding empty line if the last line is already empty
                    if line.strip() == "":
                        if final_lines and final_lines[-1].strip() == "":
                            continue
                    final_lines.append(line)
                    
            # One more pass to clean up trailing empty lines that might have been added after ---
            while final_lines and final_lines[-1].strip() == "":
                final_lines.pop()
                
            new_content = "\n".join(final_lines) + "\n"
            if new_content != content:
                with open(filepath, 'w', encoding='utf-8') as f_out:
                    f_out.write(new_content)
                    
    # Generate relation text display
    rel_out = []
    for cat in ["相關詞", "同義詞", "反義詞"]:
        if relations[cat]:
            for item in relations[cat]:
                rel_out.append(item.strip())
    
    if not rel_out:
        return {"processed": processed_count, "modified": modified_count, "relations": "此資料夾中沒有提取到任何相關詞彙。"}
        
    return {
        "processed": processed_count,
        "modified": modified_count,
        "relations": "\n".join(rel_out).strip()
    }

def main():
    print("=" * 60)
    print("🧹 單字 Markdown 清理與萃取工具 (終端機完整獨立版)")
    print("=" * 60)
    print("請輸入要清理的子章節資料夾 (絕對路徑)，或輸入 'q' 退出程式。")
    
    while True:
        target_dir = input("\n👉 請輸入資料夾路徑: ").strip()
        
        if target_dir.lower() in ['q', 'quit', 'exit']:
            print("👋 程式結束。")
            break
            
        if not target_dir:
            continue
            
        # 移除路徑頭尾的引號 (有時拖曳資料夾進終端機會自帶引號)
        if target_dir.startswith("'") and target_dir.endswith("'"):
            target_dir = target_dir[1:-1]
        elif target_dir.startswith('"') and target_dir.endswith('"'):
            target_dir = target_dir[1:-1]
            
        if not os.path.exists(target_dir):
            print("❌ 錯誤: 該資料夾不存在，請確認路徑是否正確喔！")
            continue
            
        print("\n⏳ 掃描清理中...")
        try:
            res = clean_markdown_folder(target_dir)
            
            if "error" in res:
                print(f"❌ 發生錯誤: {res['error']}")
            else:
                print(f"✅ 清理完畢！")
                print(f"   -> 處理了 {res.get('processed', 0)} 個單字檔案")
                print(f"   -> 成功清理與提取了 {res.get('modified', 0)} 個檔案\n")
                
                rels = res.get('relations', '').strip()
                if rels and rels != "此資料夾中沒有提取到任何相關詞彙。":
                    print("📌 成功提取出的關聯詞彙如下：")
                    print("-" * 50)
                    print(rels)
                    print("-" * 50)
                else:
                    print("📌 此資料夾中沒有提取到任何相關詞彙。")
                    
        except Exception as e:
            print(f"❌ 程式執行時發生未知的錯誤: {str(e)}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n👋 強制結束程式。")
        sys.exit(0)
