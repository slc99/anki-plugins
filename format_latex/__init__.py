from aqt import gui_hooks
from aqt.qt import QKeySequence, QShortcut
import re

def convert_mathjax(editor):
    for idx, field in enumerate(editor.note.fields):
        old_text = editor.note.fields[idx]
        new_text = old_text

        # First handle display math $$...$$ → \[...\]
        new_text = re.sub(r"\$\$(.+?)\$\$", r"\\[\1\\]", new_text, flags=re.DOTALL)

        # Then handle inline math $...$ → \(...\)
        # Use a negative lookahead/lookbehind to avoid touching the $$...$$ blocks
        new_text = re.sub(r"(?<!\$)\$(.+?)\$(?!\$)", r"\\(\1\\)", new_text, flags=re.DOTALL)

        if new_text != old_text:
            editor.note.fields[idx] = new_text

    # Refresh editor without losing cursor/focus
    editor.loadNoteKeepingFocus()

def setup_editor_shortcut(editor):
    shortcut = QShortcut(QKeySequence("Ctrl+Shift+M"), editor.parentWindow)
    shortcut.activated.connect(lambda: convert_mathjax(editor))

gui_hooks.editor_did_init.append(setup_editor_shortcut)