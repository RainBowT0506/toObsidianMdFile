import os
import re
import json
import webbrowser
from http.server import HTTPServer, BaseHTTPRequestHandler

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

HTML_PAGE = """<!DOCTYPE html>
<html lang="zh-TW">
<head>
<meta charset="utf-8">
<title>單字 Markdown 批次拆解工具 (網頁版)</title>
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
#message { margin-top: 20px; font-weight: bold; font-size: 16px; padding: 15px; border-radius: 6px; display: none; }
.success-msg { background-color: #d4edda; color: #155724; border: 1px solid #c3e6cb; }
.error-msg { background-color: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }
</style>
</head>
<body>
<div class="container">
    <h1>📝 單字 Markdown 批次拆解工具</h1>
    <div class="desc">完全不受環境限制的瀏覽器介面。貼上單字後，點擊下方按鈕即可瞬間儲存！</div>
    
    <div class="input-group">
        <label>📁 儲存位置 (絕對路徑):</label>
        <input type="text" id="output_dir" value="/Users/linchengyi/Documents/GitHub/English/20000單字，搞定英檢、新多益、托福、GRE/Chapter 1 - 個人 Individual/身體動作">
    </div>
    
    <div class="input-group">
        <label>📄 請在此貼上單字內容 (支援包含 ``` 標記大量貼上):</label>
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
            msgBox.className = 'success-msg';
            let txt = `✅ 成功！已經為您拆解並存檔了 ${data.count} 個單字。`;
            if(data.conflicts > 0) txt += `\n⚠️ 其中有 ${data.conflicts} 個單字因為同名而自動覆寫更新。`;
            msgBox.innerText = txt;
            document.getElementById('content').value = ''; // 成功後清空繼續貼
        }
    })
    .catch(err => {
        msgBox.style.display = 'block';
        msgBox.className = 'error-msg';
        msgBox.innerText = "❌ 發生連線錯誤或伺服器已關閉！此視窗無法再使用。";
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
    # 關閉預設的 HTTP logging 避免終端機洗版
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
                
                count, conflicts = process_words(content, output_dir)
                res = {'count': count, 'conflicts': conflicts}
            except Exception as e:
                res = {'error': str(e)}
                
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(res).encode('utf-8'))

if __name__ == '__main__':
    port = 8765  # 使用冷門一點的 port 避免佔用
    server = HTTPServer(('localhost', port), RequestHandler)
    url = f"http://localhost:{port}"
    print("=" * 60)
    print("🌍 網頁版單字拆解工具已經啟動！")
    print(f"請開啟瀏覽器輸入網址： {url}")
    print("=" * 60)
    
    # 自動用預設瀏覽器打開
    webbrowser.open(url)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n伺服器已關閉。")
        server.server_close()
