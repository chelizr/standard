import tkinter as tk
from tkinter import scrolledtext, filedialog, ttk
import re
from uppercase_hql import capitalize_sql_keywords
from standardize_ddl import standardize_ddl_statement

class SQLProcessorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SQL 工具")
        self.root.geometry("1200x800")

        self.placeholder_text = {
            "uppercase": "在这里粘贴或打开您的 Hive SQL 脚本...",
            "standardize": "在这里粘贴或打开您的非标准 DDL 脚本...",
        }
        self.current_mode = "uppercase"

        self.create_widgets()
        self.create_menu()
        self.update_placeholder()

    def create_widgets(self):
        self.main_frame = tk.Frame(self.root)
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.frame_left = tk.Frame(self.main_frame)
        self.frame_left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        self.label_input = tk.Label(self.frame_left, text="输入", font=("Arial", 12, "bold"))
        self.label_input.pack(side=tk.TOP, pady=5)

        self.input_text = scrolledtext.ScrolledText(self.frame_left, wrap=tk.WORD, font=("Consolas", 12))
        self.input_text.pack(fill=tk.BOTH, expand=True)

        self.frame_right = tk.Frame(self.main_frame)
        self.frame_right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))

        self.label_output = tk.Label(self.frame_right, text="输出", font=("Arial", 12, "bold"))
        self.label_output.pack(side=tk.TOP, pady=5)

        self.output_text = scrolledtext.ScrolledText(self.frame_right, wrap=tk.WORD, font=("Consolas", 12))
        self.output_text.pack(fill=tk.BOTH, expand=True)

        self.input_text.bind("<KeyRelease>", self.on_text_change)
        self.input_text.bind("<<Paste>>", self.on_text_change)

    def create_menu(self):
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)

        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="打开", command=self.open_file)
        file_menu.add_command(label="保存", command=self.save_file)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit)

        mode_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="功能", menu=mode_menu)
        mode_menu.add_command(label="HQL 关键字转大写", command=self.set_mode_uppercase)
        mode_menu.add_command(label="标准DDL转换", command=self.set_mode_standardize)

    def set_mode_uppercase(self):
        self.current_mode = "uppercase"
        self.update_placeholder()
        self.on_text_change()

    def set_mode_standardize(self):
        self.current_mode = "standardize"
        self.update_placeholder()
        self.on_text_change()

    def update_placeholder(self):
        self.input_text.delete("1.0", tk.END)
        self.input_text.insert(tk.END, self.placeholder_text[self.current_mode])
        self.output_text.delete("1.0", tk.END)

    def on_text_change(self, event=None):
        content = self.input_text.get("1.0", "end-1c").strip()
        if content == self.placeholder_text[self.current_mode].strip():
            self.output_text.delete("1.0", tk.END)
            return

        if self.current_mode == "uppercase":
            output = capitalize_sql_keywords(content)
        elif self.current_mode == "standardize":
            try:
                # 调用标准化函数，如果文件不存在会报错
                output = standardize_ddl_statement(content)
            except Exception as e:
                output = f"错误: 无法执行标准化。请检查您是否已提供 standardize_ddl.py 脚本。"
        
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, output)

    def open_file(self):
        file_path = filedialog.askopenfilename(defaultextension=".sql", filetypes=[("SQL Files", "*.sql"), ("Text Files", "*.txt"), ("All Files", "*.*")])
        if file_path:
            with open(file_path, "r", encoding="utf-8") as file:
                content = file.read()
                self.input_text.delete("1.0", tk.END)
                self.input_text.insert(tk.END, content)
                self.on_text_change()

    def save_file(self):
        content = self.output_text.get("1.0", tk.END).strip()
        if content:
            file_path = filedialog.asksaveasfilename(defaultextension=".sql", filetypes=[("SQL Files", "*.sql"), ("Text Files", "*.txt"), ("All Files", "*.*")])
            if file_path:
                with open(file_path, "w", encoding="utf-8") as file:
                    file.write(content)

if __name__ == "__main__":
    root = tk.Tk()
    app = SQLProcessorApp(root)
    root.mainloop()