import os
import re
import argparse
import sys

def process_words(input_string, output_dir):
    pattern = re.compile(r'^([a-zA-Z\- \']+?)\s*(?:\[.+?\])?\s*(?:[A-Za-z/]*(?:n|v|adj|adv|ph|prep|conj|pron|num|art|vi|vt)[A-Za-z/]*)$')
    fallback_pattern = re.compile(r'^([a-zA-Z\- ]+?)\s+\[')
    
    lines = input_string.split('\n')
    cleaned_lines = []
    # 支援直接貼上包含 Markdown ``` 代碼區塊的寫法，自動過濾掉雜訊
    for line in lines:
        if line.strip().startswith('```'):
            continue
        cleaned_lines.append(line)
        
    current_word = None
    current_block = []
    count = 0
    conflict_count = 0
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    def save_current_block():
        nonlocal count, conflict_count
        if not current_word or not current_block:
            return
            
        while current_block and current_block[-1].strip() == "":
            current_block.pop()
            
        content = '\n'.join(current_block) + '\n'
        clean_word = current_word.strip().lower()
        filename = f"{clean_word}.md"
        filepath = os.path.join(output_dir, filename)
        
        if os.path.exists(filepath):
            conflict_count += 1
            
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
            
        count += 1

    for line in cleaned_lines:
        stripped = line.strip()
        if not stripped and current_word is None:
            continue
            
        match = pattern.match(stripped)
        fallback_match = fallback_pattern.match(stripped)
        
        is_header = False
        captured_word = ""
        
        if match:
            is_header = True
            captured_word = match.group(1)
        elif fallback_match:
            is_header = True
            captured_word = fallback_match.group(1)
            
        if is_header:
            save_current_block()
            current_word = captured_word
            current_block = [line]
        else:
            if current_word is not None:
                current_block.append(line)
                
    save_current_block()
    return count, conflict_count

def main():
    parser = argparse.ArgumentParser(description="將多個單字資料拆分成獨立的 Markdown 檔案")
    parser.add_argument("input_file", nargs="?", help="包含單字資料的純文字檔路徑 (如不提供將進入互動填寫模式)")
    parser.add_argument("-o", "--output", default="/Users/linchengyi/Documents/GitHub/English/20000單字，搞定英檢、新多益、托福、GRE/Chapter 1 - 個人 Individual/身體動作", help="輸出的資料夾路徑")
    
    args = parser.parse_args()
    
    if args.input_file:
        if not os.path.exists(args.input_file):
            print(f"❌ 找不到輸入檔案: {args.input_file}")
            return
        with open(args.input_file, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"開始處理檔案: {args.input_file} ...\n")
    else:
        print("=" * 60)
        print("🚀 進入終端機「互動貼上模式」！")
        print("請在下方直接貼上你要處理的那些單字 (包含 ``` 標記也會自動過濾)。")
        print("🔥 貼上完成後，在鍵盤按下 【 Ctrl + D 】 即可瞬間完成拆解！")
        print("=" * 60)
        content = sys.stdin.read()
        print("\n收到輸入！正在立即為您拆解...")
        
    count, conflicts = process_words(content, args.output)
    print(f"\n✅ 轉換完成！成功處理了 {count} 個單字的檔案。")
    print(f"📁 儲存位置: {os.path.abspath(args.output)}")
    if conflicts > 0:
        print(f"⚠️ 提醒：其中有 {conflicts} 個單字發生同名檔案覆寫更新。")

if __name__ == '__main__':
    main()
