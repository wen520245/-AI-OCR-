import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import requests
import base64
import hashlib
import random

# ============ 【必须替换】百度翻译开放平台密钥 ============
BAIDU_TRANS_APPID = "20260416002595775"
BAIDU_TRANS_SECRET_KEY = "EaJKiNMxvDTmplyzGIUy"
# ============ 【必须替换】百度AI开放平台OCR密钥 ============
BAIDU_OCR_API_KEY = "SiPIjDTFgsXhywMgpL9LYxBh"
BAIDU_OCR_SECRET_KEY = "oWq2b0oMqtnXGmAHEVpy80rkzFHgrr3h"
# ==========================================================

# ===================== 1. 百度OCR（稳定可用） =====================
def get_ocr_access_token():
    url = f"https://aip.baidubce.com/oauth/2.0/token?client_id=SiPIjDTFgsXhywMGpL9LYxBh&client_secret=oWq2bOoMqtnXGmAHEVpy80rkzFHgrr3h&grant_type=client_credentials"
    try:
        res = requests.get(url, timeout=10)
        res.raise_for_status()
        return res.json().get("access_token")
    except Exception as e:
        messagebox.showerror("错误", f"OCR Token获取失败：{str(e)}")
        return None

ocr_token = get_ocr_access_token()

def ocr_image():
    if not ocr_token:
        messagebox.showerror("错误", "OCR Token获取失败，请检查密钥")
        return
    file_path = filedialog.askopenfilename(
        filetypes=[("图片文件","*.jpg;*.jpeg;*.png;*.bmp")]
    )
    if not file_path:
        return

    with open(file_path, "rb") as f:
        img_base64 = base64.b64encode(f.read()).decode()

    url = f"https://aip.baidubce.com/rest/2.0/ocr/v1/general_basic?access_token={ocr_token}"
    data = {"image": img_base64}
    try:
        result = requests.post(url, data=data, timeout=10).json()
        if "error_code" in result:
            ocr_text.delete("1.0", tk.END)
            ocr_text.insert(tk.END, f"识别失败：{result.get('error_msg', '未知错误')}")
            return

        words_arr = result.get("words_result", [])
        ocr_text.delete("1.0", tk.END)
        for w in words_arr:
            ocr_text.insert(tk.END, w["words"] + "\n")
    except Exception as e:
        messagebox.showerror("错误", f"OCR请求失败：{str(e)}")

# ===================== 2. 百度翻译（官方标准接口） =====================
def translate_text():
    content = input_text.get("1.0", tk.END).strip()
    if not content:
        messagebox.showwarning("提示", "请输入需要翻译的内容")
        return

    url = "https://fanyi-api.baidu.com/api/trans/vip/translate"
    salt = str(random.randint(32768, 65536))
    sign_str = BAIDU_TRANS_APPID + content + salt + BAIDU_TRANS_SECRET_KEY
    sign = hashlib.md5(sign_str.encode("utf-8")).hexdigest().lower()

    params = {
        "q": content,
        "from": "auto",
        "to": "zh",
        "appid": BAIDU_TRANS_APPID,
        "salt": salt,
        "sign": sign
    }

    try:
        result = requests.get(url, params=params, timeout=10).json()
        if "error_code" in result:
            output_text.delete("1.0", tk.END)
            output_text.insert(tk.END, f"翻译失败：{result.get('error_msg', '未知错误')}")
            return

        trans_result = result.get("trans_result", [])
        output_text.delete("1.0", tk.END)
        if trans_result:
            output_text.insert(tk.END, trans_result[0]["dst"])
        else:
            output_text.insert(tk.END, "未获取到翻译结果")
    except Exception as e:
        messagebox.showerror("错误", f"翻译请求失败：{str(e)}")

# ===================== GUI界面 =====================
root = tk.Tk()
root.title("百度AI工具集 — 翻译+OCR")
root.geometry("700x550")

note = ttk.Notebook(root)
tab1 = ttk.Frame(note)
tab2 = ttk.Frame(note)

note.add(tab1, text="文本翻译")
note.add(tab2, text="图片OCR识别")
note.pack(expand=True, fill="both", padx=10, pady=10)

# 翻译页面
tk.Label(tab1, text="输入待翻译内容", font=("微软雅黑",11)).pack(pady=5)
input_text = tk.Text(tab1, height=7)
input_text.pack(fill="x", padx=15)

tk.Button(tab1, text="一键翻译", command=translate_text, bg="#409EFF", fg="white").pack(pady=6)
tk.Label(tab1, text="翻译结果", font=("微软雅黑",11)).pack(pady=5)
output_text = tk.Text(tab1, height=8)
output_text.pack(fill="x", padx=15)

# OCR页面
tk.Label(tab2, text="选择图片自动提取文字", font=("微软雅黑",12)).pack(pady=12)
tk.Button(tab2, text="选择图片并识别", command=ocr_image, bg="#FF7D00", fg="white").pack()
tk.Label(tab2, text="识别结果", font=("微软雅黑",11)).pack(pady=8)
ocr_text = tk.Text(tab2, height=15)
ocr_text.pack(fill="both", padx=15, expand=True)

root.mainloop()