from aqt import gui_hooks, mw
from aqt.editor import EditorWebView
from aqt.utils import showInfo
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QAction
from PyQt6.QtCore import QBuffer, QIODevice
import base64, requests
import os
import json

def on_image_action(web_instance):
    # Step 2: Extract image from clipboard
    clipboard = QApplication.clipboard()
    if not clipboard :
        showInfo("No clipboard found.")
        return
    image = clipboard.image()
    if image.isNull():
        showInfo("No image found on clipboard")
        return
    # Convert QImage to bytes (PNG) using QBuffer
    buffer = QBuffer()
    buffer.open(QIODevice.OpenModeFlag.ReadWrite)
    image.save(buffer, "PNG")
    img_bytes = buffer.data().data()
    img_b64 = base64.b64encode(img_bytes).decode()
    # Step 3: Send to ChatGPT API
    api_url = "https://api.openai.com/v1/chat/completions"
    api_key = os.environ.get("OPENAI_API_KEY")
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }

    data = {
        "model": "gpt-4o-mini",
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": "Convert this image to LaTeX in the format \\( ... \\). Include nothing but the latex transformation."},
                    {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_b64}"}}
                ]
            }
        ],
        "max_tokens": 300
    }
    try:
        response = requests.post(api_url, headers=headers, json=data)
        response.raise_for_status()
        latex = response.json()["choices"][0]["message"]["content"]
        cmd = f"""
            var sel = window.getSelection();
            if (sel.rangeCount > 0) {{
                var range = sel.getRangeAt(0);
                var node = range.startContainer;
                if (node.nodeType === 1 && node.tagName === "IMG") {{
                    node.replaceWith('{json.dumps(latex)[1:-1]}');
                }} else if (node.parentElement && node.parentElement.tagName === "IMG") {{
                    node.parentElement.replaceWith('{json.dumps(latex)[1:-1]}');
                }} else {{
                    document.execCommand('insertText', false, '{json.dumps(latex)[1:-1]}');
                }}
            }}
        """
        # cmd = f"document.execCommand('insertText', false, '{json.dumps(latex)[1:-1]}');"
        web_instance.eval(cmd)
        # Step 4: Clear the clipboard image
        clipboard.clear()
    except Exception as e:
        showInfo(f"Error: {e}")


def build_context_menu(menu, web_instance):
    # Only show action if right click on image (Copy image is a bad workaround)
    is_image = any(action.text() == "Copy image" for action in menu.actions())
    if is_image:
        action = QAction("Convert to Latex", menu)
        action.triggered.connect(lambda _, w=web_instance: on_image_action(w))
        menu.addAction(action)


def on_editor_context_menu(webview: EditorWebView, menu):
    web_instance = webview.editor.web
    build_context_menu(menu, web_instance)

def on_reviewer_context_menu(webview, menu):
    web_instance = webview.editor.web
    build_context_menu(menu, web_instance)

gui_hooks.editor_will_show_context_menu.append(on_editor_context_menu)
gui_hooks.reviewer_will_show_context_menu.append(on_reviewer_context_menu)
