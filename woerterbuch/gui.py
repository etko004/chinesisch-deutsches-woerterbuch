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

    def _font(self, size: int, weight: str = "normal", slant: str = "roman") -> tkfont.Font:
        font = tkfont.Font(family="Segoe UI", size=size, weight=weight, slant=slant)
        self._zoom_fonts.append((font, size))
        return font

    def _change_zoom(self, direction: int) -> None:
        self._zoom_step = max(-5, min(8, self._zoom_step + direction))
        factor = 1.1 ** self._zoom_step
        for font, base_size in self._zoom_fonts:
            font.configure(size=max(1, round(base_size * factor)))
        result = getattr(self, "result", None)
        if result is not None:
            result.configure(tabs=tuple(round(tab * factor) for tab in self._zoom_tabs))

    def _zoom_in(self, _event) -> str:
        self._change_zoom(1)
        return "break"

    def _zoom_out(self, _event) -> str:
        self._change_zoom(-1)
        return "break"

    def _build_ui(self) -> None:
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure("TButton", font=self._font(11), padding=8)
        style.configure("TEntry", font=self._font(13), padding=8)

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
            font=self._font(18, "bold"),
            foreground="#1d4ed8",
            spacing3=8,
        )
        self.result.tag_configure(
            "subtitle",
            font=self._font(11),
            foreground="#64748b",
            spacing3=12,
        )
        self.result.tag_configure(
            "section",
            font=self._font(12, "bold"),
            foreground="#0f172a",
            spacing1=12,
            spacing3=4,
        )
        self.result.tag_configure(
            "body",
            font=self._font(11),
            foreground="#1f2937",
            spacing3=4,
        )
        self.result.tag_configure(
            "note",
            font=self._font(10, slant="italic"),
            foreground="#92400e",
            spacing1=12,
        )
        self.result.tag_configure(
            "error",
            font=self._font(12),
            foreground="#b91c1c",
            spacing1=20,
        )

        self.result.tag_configure(
            "table_header",
            font=self._font(11, "bold"),
            foreground="#0f172a",
            spacing1=8,
            spacing3=4,
        )
        self.result.tag_configure(
            "related_bold",
            font=self._font(11, "bold"),
        )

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
        self.related_list = tk.Listbox(
            related_frame,
            height=6,
            font=self._font(11),
            activestyle="none",
            relief="flat",
        )
        self.related_list.pack(side="left", fill="both", expand=True)
        related_scrollbar = tk.Scrollbar(
            related_frame,
            orient="vertical",
            command=self.related_list.yview,
        )
        related_scrollbar.pack(side="right", fill="y")
        self.related_list.configure(yscrollcommand=related_scrollbar.set)
        self.related_list.bind("<Button-1>", self._open_related)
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
            for sequence in ("<Control-Plus>", "<Control-KP_Add>", "<Control-equal>"):
                widget.bind(sequence, self._zoom_in)
            for sequence in ("<Control-Minus>", "<Control-KP_Subtract>"):
                widget.bind(sequence, self._zoom_out)
        self.related_entries = []
        self.related_tags = {}
        self.search_entry.focus_set()
        self._show_welcome()

    def _replace_result(self, text: str, tag: str) -> None:
        self.result.configure(state="normal")
        self.result.delete("1.0", "end")
        self.result.insert("end", text, tag)
        self.related_list.delete(0, "end")
        self.related_entries = []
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
            self.result.insert("end", line + "\n", tag)
        self._append_related_table(entry)
        self.result.configure(state="disabled")
        self.related_list.delete(0, "end")
        self.related_entries = []
        for _, _, group in self.dictionary.related_groups(entry):
            for other in group:
                translation = other.translations[0] if other.translations else ""
                self.related_list.insert(
                    "end",
                    f"{hsk_label(other.hsk_level)}  {other.simplified}  {other.pinyin}  {translation}",
                )
                self.related_entries.append(other)

    def _append_related_table(self, entry: Entry) -> None:
        groups = self.dictionary.related_groups(entry)
        self.result.insert("end", "\nWörter mit gleichen Zeichen:\n", "section")
        if not groups:
            self.result.insert("end", "- Keine weiteren Wörter mit gleichen Zeichen.\n", "body")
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
    ) -> None:
        level, word, pinyin, translation = values
        row_tags = ("table_header",) if tag == "table_header" else (tag,)
        self.result.insert("end", level, row_tags)
        self.result.insert("end", "\t", row_tags)
        for index, char in enumerate(word):
            is_related = related_char is not None and char == related_char and (
                related_index is None or index == related_index
            )
            tags = (tag, "related_bold") if is_related and tag != "table_header" else row_tags
            self.result.insert("end", char, tags)
        for value in (pinyin, translation):
            self.result.insert("end", "\t" + value, row_tags)
        self.result.insert("end", "\n", row_tags)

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
        index = self.related_list.nearest(event.y)
        if 0 <= index < len(self.related_entries):
            entry = self.related_entries[index]
            if entry is not None:
                self.search_word(entry.simplified)

    def _open_related_key(self, _event) -> None:
        selection = self.related_list.curselection()
        if selection:
            index = selection[0]
            if 0 <= index < len(self.related_entries):
                entry = self.related_entries[index]
                if entry is not None:
                    self.search_word(entry.simplified)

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
