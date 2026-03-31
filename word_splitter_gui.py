import os
import re
import tkinter as tk
from tkinter import messagebox, filedialog

def process_words(input_string, output_dir):
    # 更強大的正則表達式，支援「沒有音標」或是只有部分格式的單字 (例如：walking stick n)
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


class WordSplitterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("單字 Markdown 批次拆解視窗工具")
        self.root.geometry("800x600")
        
        # 讓視窗顯示在最上層
        self.root.lift()
        self.root.attributes('-topmost', True)
        self.root.after(500, lambda: self.root.attributes('-topmost', False))
        
        frame_top = tk.Frame(root)
        frame_top.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(frame_top, text="儲存資料夾:", font=("Arial", 14)).pack(side=tk.LEFT)
        # 預設路徑設定為您剛剛的文件目錄
        self.dir_var = tk.StringVar(value="/Users/linchengyi/Documents/GitHub/English/20000單字，搞定英檢、新多益、托福、GRE/Chapter 1 - 個人 Individual/身體動作")
        tk.Entry(frame_top, textvariable=self.dir_var, font=("Arial", 14)).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        tk.Button(frame_top, text="瀏覽...", command=self.choose_dir, font=("Arial", 14)).pack(side=tk.LEFT)
        
        tk.Label(root, text="請在此處貼上單字內容 (可批次大量貼上，會自動忽略 ``` 標記)：", font=("Arial", 14)).pack(anchor=tk.W, padx=10, pady=(5, 0))
        
        # 文字方塊
        self.text_area = tk.Text(root, font=("Menlo", 14), bg="#fcfcfc", fg="#333", insertbackground='black')
        self.text_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        frame_bottom = tk.Frame(root)
        frame_bottom.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Button(frame_bottom, text="清除內容", command=self.clear_text, font=("Arial", 14)).pack(side=tk.LEFT)
        tk.Button(frame_bottom, text="🔥 開始拆解並儲存", command=self.process, bg="#4CAF50", fg="black", font=("Arial", 16, "bold"), height=2).pack(side=tk.RIGHT)
        
    def choose_dir(self):
        dir_name = filedialog.askdirectory(initialdir=self.dir_var.get())
        if dir_name:
            self.dir_var.set(dir_name)
            
    def clear_text(self):
        self.text_area.delete("1.0", tk.END)
        
    def process(self):
        content = self.text_area.get("1.0", tk.END)
        output_dir = self.dir_var.get()
        
        if not content.strip():
            messagebox.showwarning("警告", "尚未貼上任何單字內容！請先將單字貼到上方的空白處。")
            return
            
        try:
            count, conflicts = process_words(content, output_dir)
            msg = f"✅ 完成！成功把貼上的文字拆解出了 {count} 個單字的檔案。\n\n這些單字已經存入：\n{output_dir}"
            if conflicts > 0:
                msg += f"\n\n⚠️ 提醒：其中有 {conflicts} 個單字因為資料夾內已有同名檔案而遭到覆寫更新。"
            if count > 0:
                messagebox.showinfo("處理結果", msg)
                self.text_area.delete("1.0", tk.END)  # 處理完自動清空方便貼下一批
            else:
                messagebox.showinfo("提示", "沒有找到符合格式的單字！請確認複製的內容是否正確。")
        except Exception as e:
            messagebox.showerror("錯誤", f"轉換發生錯誤：\n{str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = WordSplitterApp(root)
    # 盡可能在 MacOS 強制喚起至最上層
    os.system('osascript -e "tell application \\"System Events\\" to set frontmost of every process whose unix id is {} to true" 2>/dev/null'.format(os.getpid()))
    root.mainloop()
