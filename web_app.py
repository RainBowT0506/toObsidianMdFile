import os
import re
import json
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler

def process_words(input_string, output_dir):
    # 統一換行符號為 \n
    input_string = input_string.replace('\r\n', '\n').replace('\r', '\n')
    
    # 增強版：詞性 (POS) 必須是要獨立且精確匹配，避免誤抓到內文字母
    pos_tags = r"(?:n|v|adj|adv|ph|prep|conj|pron|num|art|vi|vt|interj|aux|abbr)"
    pos_regex = rf"{pos_tags}(?:/{pos_tags})*"
    # 正則： 單字字串 + 空白(及可選音標) + 選定詞性 結尾
    pattern_str = rf"^([a-zA-Z\- \']+?)(?:\s+\[.+?\])?\s+({pos_regex})$"
    pattern = re.compile(pattern_str)
    
    # 備用正則：只要行開頭是 單字 + 空白 + 音標 '[' 即視為單字開頭
    fallback_pattern = re.compile(r'^([a-zA-Z\- \']+?)\s+\[')
    
    lines = input_string.split('\n')
    cleaned_lines = []
    # 支援直接貼上包含 Markdown ``` 代碼區塊的寫法，自動過濾掉雜訊
    for line in lines:
        s = line.strip()
        # 跳過任何 ``` 開頭的行
        if s.startswith('```'):
            continue
        cleaned_lines.append(line)
        
    current_word = None
    current_block = []
    count = 0
    conflict_words = []
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    def save_current_block():
        nonlocal count, conflict_words
        if not current_word or not current_block:
            return
            
        # 移除所有內部的空行，改為統整後再強制間隔
        cleaned_block = [line.strip() for line in current_block if line.strip()]
        
        if not cleaned_block:
            return
            
        # 每兩行之間強制插入且僅插入一個空行 (\n\n)
        content = '\n\n'.join(cleaned_block) + '\n'
        
        clean_word = current_word.strip().lower()
        filename = f"{clean_word}.md"
        filepath = os.path.join(output_dir, filename)
        
        if os.path.exists(filepath):
            conflict_words.append(clean_word)
        else:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            count += 1

    after_delimiter = True  # 代表一開始(檔案開頭)視同剛經過分隔線
    print(f"\n[伺服器日誌] 開始處理字串，總行數: {len(cleaned_lines)}")
    
    for idx, line in enumerate(cleaned_lines):
        stripped = line.strip()
        
        # 標記當前行是否為分隔線
        is_delim_line = bool(re.match(r'^\s*[-_*]{3,}\s*$', stripped))
        
        is_header = False
        captured_word = ""

        # 只有在非空行時才進行標題偵測
        if stripped:
            match = pattern.match(stripped)
            fallback_match = fallback_pattern.match(stripped)
            
            if match:
                is_header = True
                captured_word = match.group(1)
            elif fallback_match:
                is_header = True
                captured_word = fallback_match.group(1)
            elif re.match(r'^[a-zA-Z][a-zA-Z\- \']*$', stripped) and len(stripped) <= 40:
                # 檢查下一行有無中文
                for next_line in cleaned_lines[idx+1:]:
                    ns = next_line.strip()
                    if ns:
                        if re.search(r'[\u4e00-\u9fa5]', ns):
                            is_header = True
                            captured_word = stripped
                        break
            elif after_delimiter and not is_delim_line:
                # 結構性備用方案
                clean_hl = re.sub(r'^[\#\*\-\s]+|[\*\:\s]+$', '', stripped)
                if clean_hl not in ["字首（prefix）", "字根（root）", "字尾（suffix）", "相關詞", "同義詞", "反義詞", "同源詞"]:
                    if re.match(r'^[a-zA-Z][a-zA-Z\- \']*$', stripped):
                        is_header = True
                        captured_word = stripped
            
        if is_header:
            save_current_block()
            # 檔名清理
            clean_name = re.match(r'^([a-zA-Z\- \']+)', captured_word)
            if clean_name:
                captured_word = clean_name.group(1).strip()
            
            print(f"  -> 偵測到單字: {captured_word}")
            current_word = captured_word
            current_block = [line]
        else:
            if current_word is not None and stripped:
                # 僅將非空行且非標題的行加入 block，留待存檔時格式化
                current_block.append(line)
        
        # 更新 delimiter 狀態（僅針對非空行）
        if stripped:
            after_delimiter = is_delim_line
                
    save_current_block()
    conflict_words = list(set(conflict_words))
    print(f"[伺服器日誌] 處理完畢。共產生 {count} 檔，衝突 {len(conflict_words)} 檔。\n")
    return count, conflict_words

HTML_PAGE = """<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="utf-8">
<title>單字 Markdown 批次拆解工具 (覆寫保護版)</title>
<style>
body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; margin: 0; padding: 40px; background-color: #f4f4f9; color: #333; }
.container { background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); max-width: 900px; margin: 0 auto; }
h1 { margin-top: 0; color: #1a1a1a; font-size: 24px; }
.desc { color: #666; margin-bottom: 20px; font-size: 14px; }
.input-group { margin-bottom: 20px; }
label { font-weight: bold; display: block; margin-bottom: 8px; color: #444; }
textarea { width: 100%; height: 350px; font-family: "Menlo", "Monaco", monospace; font-size: 14px; padding: 15px; box-sizing: border-box; border: 1px solid #ccc; border-radius: 6px; background: #fafafa; transition: border-color 0.2s; }
textarea:focus { border-color: #4CAF50; outline: none; background: #fff; }
input[type=text] { width: 100%; padding: 12px; font-size: 14px; box-sizing: border-box; border: 1px solid #ccc; border-radius: 6px; }
button { background-color: #4CAF50; color: white; border: none; padding: 15px 32px; font-size: 16px; cursor: pointer; border-radius: 6px; font-weight: bold; width: 100%; transition: background-color 0.2s; }
button:hover { background-color: #45a049; }
button:disabled { background-color: #ccc; cursor: not-allowed; }
#message { margin-top: 20px; font-weight: bold; font-size: 16px; padding: 15px; border-radius: 6px; display: none; white-space: pre-wrap; word-wrap: break-word; line-height: 1.5; }
.success-msg { background-color: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
.error-msg { background-color: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
.warning-msg { background-color: #fff3cd; color: #856404; border: 1px solid #ffeeba; }
</style>
</head>
<body>
<div class="container">
    <h1>📝 單字 Markdown 批次拆解工具</h1>
    <div class="desc">安全保護機制：現在碰到同名的單字，將會<b>自動「跳過不覆寫」</b>，並明確列出衝突的單字清單給您看。</div>
    
    <div class="input-group">
        <label>📁 儲存位置 (絕對路徑):</label>
        <input type="text" id="output_dir" value="/Users/linchengyi/Documents/GitHub/English/20000單字，搞定英檢、新多益、托福、GRE/Chapter 1 - 個人 Individual/身體動作">
    </div>
    
    <div class="input-group">
        <label>📄 請在此貼上單字內容:</label>
        <textarea id="content" placeholder="thrower [ˋθroɚ] n\n\n投擲者；投手\n\nthrow-er\n\n---\n..."></textarea>
    </div>
    
    <button id="submitBtn" onclick="processWords()">🔥 開始拆解並儲存到資料夾</button>
    <div id="message"></div>
</div>

<script>
function processWords() {
    const content = document.getElementById('content').value;
    const output_dir = document.getElementById('output_dir').value;
    const msgBox = document.getElementById('message');
    const btn = document.getElementById('submitBtn');
    
    if(!content.trim()) { 
        alert('請先貼上單字內容！'); 
        return; 
    }
    
    btn.disabled = true;
    btn.innerText = '處理中...';
    msgBox.style.display = 'none';
    
    fetch('/process', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ content: content, output_dir: output_dir })
    })
    .then(r => r.json())
    .then(data => {
        msgBox.style.display = 'block';
        if(data.error) {
            msgBox.className = 'error-msg';
            msgBox.innerText = "❌ 發生錯誤: " + data.error;
        } else {
            let txt = `✅ 成功！這次共產生了 ${data.count} 個新檔案。`;
            if(data.conflict_words && data.conflict_words.length > 0) {
                msgBox.className = 'warning-msg';
                txt += `\n\n⚠️ 【安全保護：已跳過】\n有 ${data.conflict_words.length} 個單字已經存在，為了保護資料，系統已為您跳過（不覆寫）：\n👉 ` + data.conflict_words.join(', ');
            } else {
                msgBox.className = 'success-msg';
            }
            msgBox.innerText = txt;
            document.getElementById('content').value = ''; // 成功後清空繼續貼
        }
    })
    .catch(err => {
        msgBox.style.display = 'block';
        msgBox.className = 'error-msg';
        msgBox.innerText = "❌ 發生連線錯誤！(可能是伺服器重啟過，請重新整理網頁)";
        console.error(err);
    })
    .finally(() => {
        btn.disabled = false;
        btn.innerText = '🔥 開始拆解並儲存到資料夾';
    });
}
</script>
</body>
</html>
"""

class RequestHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()
            
    def do_POST(self):
        if self.path == '/process':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            
            try:
                data = json.loads(post_data.decode('utf-8'))
                content = data.get('content', '')
                output_dir = data.get('output_dir', '')
                
                count, conflict_words = process_words(content, output_dir)
                res = {'count': count, 'conflict_words': conflict_words}
            except Exception as e:
                res = {'error': str(e)}
                
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(res).encode('utf-8'))

if __name__ == '__main__':
    port = 8765
    server = HTTPServer(('localhost', port), RequestHandler)
    print("=" * 60)
    print(f"🌍 網頁版單字拆解工具已經重新啟動 (已修正精確匹配漏洞)！")
    print("=" * 60)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n伺服器已關閉。")
        server.server_close()
