import tkinter as tk
from tkinter import filedialog, messagebox
from keywhisper.crypto_utils import encrypt_text, decrypt_text, encrypt_file, decrypt_file, CryptoError


def build_gui():
    root = tk.Tk()
    root.title('KeyWhisper')
    root.geometry('560x420')

    mode_var = tk.StringVar(value='text')
    action_var = tk.StringVar(value='encrypt')

    # Frames
    top_frame = tk.Frame(root)
    top_frame.pack(fill='x', pady=4)
    tk.Label(top_frame, text='操作:').pack(side='left')
    tk.Radiobutton(top_frame, text='加密', variable=action_var, value='encrypt').pack(side='left')
    tk.Radiobutton(top_frame, text='解密', variable=action_var, value='decrypt').pack(side='left')

    tk.Label(top_frame, text='  类型:').pack(side='left')
    tk.Radiobutton(top_frame, text='文本', variable=mode_var, value='text').pack(side='left')
    tk.Radiobutton(top_frame, text='文件', variable=mode_var, value='file').pack(side='left')

    text_input = tk.Text(root, height=8)
    text_input.pack(fill='both', expand=False, padx=6, pady=4)

    file_frame = tk.Frame(root)
    file_frame.pack(fill='x', padx=6)
    file_path_var = tk.StringVar()
    tk.Entry(file_frame, textvariable=file_path_var).pack(side='left', fill='x', expand=True)

    def browse_file():
        if action_var.get() == 'encrypt':
            path = filedialog.askopenfilename(title='选择要加密的文件')
        else:
            path = filedialog.askopenfilename(title='选择要解密的文件')
        if path:
            file_path_var.set(path)
    tk.Button(file_frame, text='选择文件', command=browse_file).pack(side='left', padx=4)

    password_var = tk.StringVar()
    tk.Label(root, text='口令:').pack(anchor='w', padx=6)
    tk.Entry(root, textvariable=password_var, show='*').pack(fill='x', padx=6)

    output_text = tk.Text(root, height=8)
    output_text.pack(fill='both', expand=True, padx=6, pady=4)

    def run_action():
        pwd = password_var.get()
        if not pwd:
            messagebox.showerror('错误', '口令不能为空')
            return
        try:
            if mode_var.get() == 'text':
                src = text_input.get('1.0', 'end').rstrip('\n')
                if not src:
                    messagebox.showerror('错误', '请输入文本')
                    return
                if action_var.get() == 'encrypt':
                    cipher = encrypt_text(src, pwd)
                    output_text.delete('1.0', 'end')
                    output_text.insert('1.0', cipher)
                else:
                    plain = decrypt_text(src, pwd)
                    output_text.delete('1.0', 'end')
                    output_text.insert('1.0', plain)
            else:  # file mode
                path = file_path_var.get()
                if not path:
                    messagebox.showerror('错误', '请选择文件')
                    return
                # Choose output file
                if action_var.get() == 'encrypt':
                    out_path = filedialog.asksaveasfilename(title='保存密文为', defaultextension='.kw')
                    if not out_path:
                        return
                    encrypt_file(path, out_path, pwd)
                    messagebox.showinfo('成功', f'已保存密文: {out_path}')
                else:
                    out_path = filedialog.asksaveasfilename(title='保存解密结果为')
                    if not out_path:
                        return
                    decrypt_file(path, out_path, pwd)
                    messagebox.showinfo('成功', f'已保存明文: {out_path}')
        except CryptoError as e:
            messagebox.showerror('错误', str(e))

    tk.Button(root, text='执行', command=run_action).pack(pady=6)

    return root


if __name__ == '__main__':
    app = build_gui()
    app.mainloop()
