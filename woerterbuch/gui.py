from __future__ import annotations

import sys

try:
    import tkinter as tk
    from tkinter import font as tkfont
    from tkinter import messagebox, ttk
except ImportError as error:
    raise SystemExit(f"Grafische Oberfläche nicht verfügbar: {error}") from error

from .cli import format_entry, hsk_label
from .dictionary import DEFAULT_DATA_PATH, Dictionary, Entry


LATIN_FONT = "Garamond"
PINYIN_FONT = "Times New Roman"
CHINESE_FONT = "KaiTi"
TEXT_FAMILIES = {
    "latin": LATIN_FONT,
    "pinyin": PINYIN_FONT,
    "chinese": CHINESE_FONT,
}
TEXT_STYLE_SPECS = {
    "body": (11, "normal", "roman"),
    "title": (18, "bold", "roman"),
    "subtitle": (11, "normal", "roman"),
    "section": (12, "bold", "roman"),
    "note": (10, "normal", "italic"),
    "error": (12, "normal", "roman"),
    "table_header": (11, "bold", "roman"),
    "related_bold": (11, "bold", "roman"),
}


def _is_chinese_character(char: str) -> bool:
    code = ord(char)
    return (
        code == 0x3007
        or 0x3400 <= code <= 0x4DBF
        or 0x4E00 <= code <= 0x9FFF
        or 0xF900 <= code <= 0xFAFF
        or 0x20000 <= code <= 0x2FA1F
    )


class DictionaryApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Chinesisch-deutsches Wörterbuch")
        self.root.geometry("920x720")
        self.root.minsize(720, 520)
        self.root.configure(bg="#f4f6fb")
        self.dictionary = Dictionary.from_file(DEFAULT_DATA_PATH)
        self._zoom_step = 0
        self._zoom_fonts: list[tuple[tkfont.Font, int]] = []
        self._zoom_tabs = (160, 320, 500)
        self._build_ui()

    def _font(
        self,
        size: int,
        weight: str = "normal",
        slant: str = "roman",
        family: str = LATIN_FONT,
    ) -> tkfont.Font:
        font = tkfont.Font(family=family, size=size, weight=weight, slant=slant)
        self._zoom_fonts.append((font, size))
        return font

    def _configure_text_fonts(self, widget: tk.Text) -> None:
        for tag, font in self._text_font_tags.values():
            widget.tag_configure(tag, font=font)

    def _insert_styled_text(
        self,
        widget: tk.Text,
        text: str,
        tags: tuple[str, ...],
        style: str,
        *,
        pinyin: bool = False,
        pinyin_text: str | None = None,
    ) -> None:
        lines = text.split("\n")
        for line_index, line in enumerate(lines):
            if line:
                pinyin_positions = set()
                if pinyin_text:
                    start = 0
                    while True:
                        position = line.find(pinyin_text, start)
                        if position < 0:
                            break
                        pinyin_positions.update(range(position, position + len(pinyin_text)))
                        start = position + len(pinyin_text)
                runs: list[tuple[str, str]] = []
                for index, char in enumerate(line):
                    if _is_chinese_character(char):
                        family = "chinese"
                    elif pinyin or index in pinyin_positions:
                        family = "pinyin"
                    else:
                        family = "latin"
                    if runs and runs[-1][0] == family:
                        runs[-1] = (family, runs[-1][1] + char)
                    else:
                        runs.append((family, char))
                for family, value in runs:
                    font_tag = self._text_font_tags[(style, family)][0]
                    widget.insert("end", value, tags + (font_tag,))
            if line_index < len(lines) - 1:
                font_tag = self._text_font_tags[(style, "latin")][0]
                widget.insert("end", "\n", tags + (font_tag,))

    def _change_zoom(self, direction: int) -> None:
        self._zoom_step = max(-5, min(8, self._zoom_step + direction))
        factor = 1.1 ** self._zoom_step
        for font, base_size in self._zoom_fonts:
            font.configure(size=max(1, round(base_size * factor)))
        tabs = tuple(round(tab * factor) for tab in self._zoom_tabs)
        for widget in (getattr(self, "result", None), getattr(self, "related_list", None)):
            if widget is not None:
                widget.configure(tabs=tabs)

    def _zoom_in(self, _event) -> str:
        self._change_zoom(1)
        return "break"

    def _zoom_out(self, _event) -> str:
        self._change_zoom(-1)
        return "break"

    def _build_ui(self) -> None:
        self._text_font_tags = {}
        for style_name, (size, weight, slant) in TEXT_STYLE_SPECS.items():
            for family_name, family in TEXT_FAMILIES.items():
                tag = f"font_{style_name}_{family_name}"
                font = self._font(size, weight, slant, family=family)
                self._text_font_tags[(style_name, family_name)] = (tag, font)
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("TButton", font=self._font(11), padding=8)
        style.configure("TEntry", font=self._font(13), padding=8)
        style.configure(
            "Chinese.TButton", font=self._font(11, family=CHINESE_FONT), padding=8
        )

        container = tk.Frame(self.root, bg="#f4f6fb", padx=24, pady=24)
        container.pack(fill="both", expand=True)

        header = tk.Frame(container, bg="#f4f6fb")
        header.pack(fill="x")
        tk.Label(
            header,
            text="Chinesisch-deutsches Wörterbuch",
            font=self._font(22, "bold"),
            fg="#1d4ed8",
            bg="#f4f6fb",
        ).pack(anchor="w")
        tk.Label(
            header,
            text="HSK 3.0 · 10.898 Einträge · Wortart, Pinyin und Zerlegung",
            font=self._font(11),
            fg="#64748b",
            bg="#f4f6fb",
        ).pack(anchor="w", pady=(4, 0))

        search_frame = ttk.Frame(container)
        search_frame.pack(fill="x", pady=(20, 12))
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        self.search_entry.pack(side="left", fill="x", expand=True)
        self.search_entry.bind("<Return>", lambda _: self.search())
        ttk.Button(search_frame, text="Suchen", command=self.search).pack(
            side="left", padx=(10, 0)
        )

        examples = ttk.Frame(container)
        examples.pack(fill="x", pady=(0, 16))
        tk.Label(
            examples,
            text="Beispiele:",
            font=self._font(10),
            fg="#64748b",
            bg="#f4f6fb",
        ).pack(side="left")
        for word in ("奇妙", "糟糕", "悲惨", "柏林"):
            ttk.Button(
                examples,
                text=word,
                style="Chinese.TButton",
                command=lambda value=word: self.search_word(value),
            ).pack(side="left", padx=(8, 0))

        self.result = tk.Text(
            container,
            wrap="word",
            relief="flat",
            bg="white",
            fg="#1f2937",
            padx=18,
            pady=18,
            font=self._font(11),
        )
        self.result.pack(fill="both", expand=True)
        self.result.configure(tabs=self._zoom_tabs)
        self.result.bind("<Button-1>", self._open_text_related)
        self.result.bind("<Motion>", self._set_related_cursor)
        self.result.tag_configure(
            "title",
            foreground="#1d4ed8",
            spacing3=8,
        )
        self.result.tag_configure(
            "subtitle",
            foreground="#64748b",
            spacing3=12,
        )
        self.result.tag_configure(
            "section",
            foreground="#0f172a",
            spacing1=12,
            spacing3=4,
        )
        self.result.tag_configure(
            "body",
            foreground="#1f2937",
            spacing3=4,
        )
        self.result.tag_configure(
            "note",
            foreground="#92400e",
            spacing1=12,
        )
        self.result.tag_configure(
            "error",
            foreground="#b91c1c",
            spacing1=20,
        )

        self.result.tag_configure(
            "table_header",
            foreground="#0f172a",
            spacing1=8,
            spacing3=4,
        )
        self._configure_text_fonts(self.result)

        self.related_label = tk.Label(
            container,
            text="Wörter mit gleichen Zeichen (zum Öffnen anklicken):",
            font=self._font(10),
            fg="#64748b",
            bg="#f4f6fb",
        )
        self.related_label.pack(fill="x", pady=(12, 4))
        related_frame = tk.Frame(container, bg="#f4f6fb")
        related_frame.pack(fill="x")
        self.related_list = tk.Text(
            related_frame,
            height=6,
            wrap="none",
            font=self._font(11),
            relief="flat",
            bg="white",
            fg="#1f2937",
            padx=4,
            pady=4,
        )
        self.related_list.pack(side="left", fill="both", expand=True)
        related_scrollbar = tk.Scrollbar(
            related_frame,
            orient="vertical",
            command=self.related_list.yview,
        )
        related_scrollbar.pack(side="right", fill="y")
        self.related_list.configure(yscrollcommand=related_scrollbar.set)
        self.related_list.configure(tabs=self._zoom_tabs)
        self._configure_text_fonts(self.related_list)
        self.related_list.bind("<Button-1>", self._open_related)
        self.related_list.bind("<Motion>", self._set_related_list_cursor)
        self.related_list.bind("<Return>", self._open_related_key)

        self.status = tk.Label(
            container,
            text=f"{len(self.dictionary)} Einträge · HSK 3.0",
            font=self._font(9),
            fg="#64748b",
            bg="#f4f6fb",
        )
        self.status.pack(fill="x", pady=(12, 0))
        for widget in (self.root, self.search_entry, self.result, self.related_list):
            for sequence in ("<Control-plus>", "<Control-KP_Add>", "<Control-equal>"):
                widget.bind(sequence, self._zoom_in)
            for sequence in ("<Control-minus>", "<Control-KP_Subtract>"):
                widget.bind(sequence, self._zoom_out)
        self.related_list_tags = {}
        self.related_tags = {}
        self.search_entry.focus_set()
        self._show_welcome()

    def _replace_result(self, text: str, tag: str) -> None:
        self.result.configure(state="normal")
        self.result.delete("1.0", "end")
        self._insert_styled_text(self.result, text, (tag,), tag)
        self.related_list.configure(state="normal")
        self.related_list.delete("1.0", "end")
        self.related_list_tags = {}
        self.related_list.configure(state="disabled")
        self.related_tags = {}
        self.result.configure(state="disabled")

    def _show_welcome(self) -> None:
        self._replace_result(
            "Gib ein chinesisches Wort oder Pinyin ein.\n\n"
            "Beispiele: 奇妙, 糟糕, 悲惨, 柏林.\n\n"
            "Die Datenbank enthält HSK-3.0-Wörter der Stufen 1–6 und 7–9.",
            "body",
        )

    def _show_error(self, message: str) -> None:
        self._replace_result(message, "error")

    def _show_entry(self, entry: Entry) -> None:
        self.result.configure(state="normal")
        self.result.delete("1.0", "end")
        self.related_tags = {}
        for index, line in enumerate(format_entry(entry).splitlines()):
            if index == 0:
                tag = "title"
            elif index == 1:
                tag = "subtitle"
            elif line.endswith(":"):
                tag = "section"
            else:
                tag = "body"
            self._insert_styled_text(
                self.result,
                line + "\n",
                (tag,),
                tag,
                pinyin_text=entry.pinyin if index == 0 else None,
            )
        self._append_related_table(entry)
        self.result.configure(state="disabled")
        self.related_list.configure(state="normal")
        self.related_list.delete("1.0", "end")
        self.related_list_tags = {}
        for char, related_index, group in self.dictionary.related_groups(entry):
            for other in group:
                translation = other.translations[0] if other.translations else ""
                tag = f"list_related_{len(self.related_list_tags)}"
                self.related_list_tags[tag] = other
                self._insert_related_row(
                    (hsk_label(other.hsk_level), other.simplified, other.pinyin, translation),
                    tag,
                    char,
                    related_index,
                    widget=self.related_list,
                )
        self.related_list.configure(state="disabled")

    def _append_related_table(self, entry: Entry) -> None:
        groups = self.dictionary.related_groups(entry)
        self._insert_styled_text(
            self.result, "\nWörter mit gleichen Zeichen:\n", ("section",), "section"
        )
        if not groups:
            self._insert_styled_text(
                self.result,
                "- Keine weiteren Wörter mit gleichen Zeichen.\n",
                ("body",),
                "body",
            )
            return
        self._insert_related_row(("HSK", "Wort", "Pinyin", "Übersetzung"), "table_header")
        for char, related_index, group in groups:
            for other in group:
                tag = f"related_{len(self.related_tags)}"
                self.related_tags[tag] = other
                translation = other.translations[0] if other.translations else ""
                self._insert_related_row(
                    (hsk_label(other.hsk_level), other.simplified, other.pinyin, translation),
                    tag,
                    char,
                    related_index,
                )

    def _insert_related_row(
        self,
        values: tuple[str, str, str, str],
        tag: str,
        related_char: str | None = None,
        related_index: int | None = None,
        widget: tk.Text | None = None,
    ) -> None:
        target = self.result if widget is None else widget
        level, word, pinyin, translation = values
        is_header = tag == "table_header"
        row_style = "table_header" if is_header else "body"
        row_tags = ("table_header",) if is_header else (tag,)
        self._insert_styled_text(target, level, row_tags, row_style)
        self._insert_styled_text(target, "\t", row_tags, row_style)
        for index, char in enumerate(word):
            is_related = related_char is not None and char == related_char and (
                related_index is None or index == related_index
            )
            if is_related and not is_header:
                self._insert_styled_text(
                    target, char, row_tags + ("related_bold",), "related_bold"
                )
            else:
                self._insert_styled_text(target, char, row_tags, row_style)
        self._insert_styled_text(target, "\t", row_tags, row_style)
        self._insert_styled_text(
            target, pinyin, row_tags, row_style, pinyin=not is_header
        )
        self._insert_styled_text(target, "\t", row_tags, row_style)
        self._insert_styled_text(target, translation, row_tags, row_style)
        self._insert_styled_text(target, "\n", row_tags, row_style)

    def _open_text_related(self, event) -> None:
        index = self.result.index(f"@{event.x},{event.y}")
        for tag in self.result.tag_names(index):
            if tag in self.related_tags:
                self.search_word(self.related_tags[tag].simplified)
                return

    def _set_related_cursor(self, event) -> None:
        index = self.result.index(f"@{event.x},{event.y}")
        tags = self.result.tag_names(index)
        cursor = "hand2" if any(tag in self.related_tags for tag in tags) else "xterm"
        self.result.configure(cursor=cursor)

    def _open_related(self, event) -> None:
        index = self.related_list.index(f"@{event.x},{event.y}")
        self._open_related_at(index)

    def _set_related_list_cursor(self, event) -> None:
        index = self.related_list.index(f"@{event.x},{event.y}")
        tags = self.related_list.tag_names(index)
        cursor = "hand2" if any(tag in self.related_list_tags for tag in tags) else "xterm"
        self.related_list.configure(cursor=cursor)

    def _open_related_key(self, _event) -> None:
        line = self.related_list.index("insert").split(".")[0]
        self._open_related_at(f"{line}.0")

    def _open_related_at(self, index: str) -> None:
        for tag in self.related_list.tag_names(index):
            entry = self.related_list_tags.get(tag)
            if entry is not None:
                self.search_word(entry.simplified)
                return

    def search_word(self, word: str) -> None:
        self.search_var.set(word)
        self.search()

    def search(self) -> None:
        query = self.search_var.get().strip()
        if not query:
            self._show_error("Bitte gib ein chinesisches Wort oder Pinyin ein.")
            return
        entry = self.dictionary.lookup(query)
        if entry is None:
            self._show_error(f"Kein Eintrag für „{query}“ gefunden.")
            return
        self._show_entry(entry)


def main() -> int:
    try:
        root = tk.Tk()
    except tk.TclError as error:
        print(f"Grafische Oberfläche nicht verfügbar: {error}", file=sys.stderr)
        return 1
    try:
        DictionaryApp(root)
    except (OSError, ValueError) as error:
        messagebox.showerror("Fehler", str(error))
        root.destroy()
        return 1
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
