from __future__ import annotations

import sys
import time
import webbrowser
from pathlib import Path
from urllib.parse import quote

try:
    import tkinter as tk
    from tkinter import font as tkfont
    from tkinter import messagebox, ttk
except ImportError as error:
    raise SystemExit(f"Grafische Oberfläche nicht verfügbar: {error}") from error

from .cli import format_entry, hsk_label, tocfl_label
from .dictionary import DEFAULT_DATA_PATH, Dictionary, Entry, SentenceToken
from .favorites import FavoriteStore


LATIN_FONT = "Garamond"
TITLE_FONT = "Special Elite"
TITLE_FONT_PATH = Path(__file__).resolve().parent.parent / "assets" / "SpecialElite-Regular.ttf"
PINYIN_FONT = "Times New Roman"
CHINESE_FONT = "Microsoft YaHei"
CHINESE_SIZE_BONUS = 3
HSK_LEVELS = ("1", "2", "3", "4", "5", "6", "7-9")
TOCFL_LEVELS = ("1", "2", "3", "4", "5", "6", "7")
HSK_ROW_HEIGHT = 30
VOCABULARY_PAGE_SIZE = 100
TRACKPAD_NAVIGATION_DEBOUNCE = 0.35

BACKGROUND = "#f4f6f8"
SURFACE = "#ffffff"
SOFT_SURFACE = "#f8fafc"
TEXT_COLOR = "#172033"
MUTED_COLOR = "#667085"
ACCENT = "#175d6b"
ACCENT_DARK = "#103f4b"
ACCENT_SOFT = "#e8f2f4"
FAVORITE_BACKGROUND = "#fce7f3"
ACCENT_HOVER = "#dcecef"
BORDER = "#dfe5ea"
SUGGESTION_BG = "#e8f1f8"
RELATED_EVEN = "#f0f6fa"
ERROR = "#b42318"

TEXT_FAMILIES = {
    "latin": LATIN_FONT,
    "pinyin": PINYIN_FONT,
    "chinese": CHINESE_FONT,
}
TEXT_STYLE_SPECS = {
    "body": (11, "normal", "roman"),
    "suggestion": (10, "normal", "roman"),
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


def _register_font(path: Path) -> bool:
    if sys.platform != "win32" or not path.is_file():
        return False
    import ctypes

    try:
        gdi32 = ctypes.WinDLL("gdi32", use_last_error=True)
        add_font = gdi32.AddFontResourceExW
        add_font.argtypes = [ctypes.c_wchar_p, ctypes.c_ulong, ctypes.c_void_p]
        add_font.restype = ctypes.c_int
        return bool(add_font(str(path), 0x10, None))
    except (OSError, AttributeError):
        return False


class DictionaryApp:
    def __init__(self, root: tk.Tk, favorites_path: Path | None = None) -> None:
        self.root = root
        self.root.title("Chinesisch-deutsches Wörterbuch")
        self.root.geometry("1160x740")
        self.root.minsize(860, 540)
        self.root.configure(bg=BACKGROUND)
        self.title_font_family = TITLE_FONT
        if sys.platform == "win32" and not _register_font(TITLE_FONT_PATH):
            self.title_font_family = LATIN_FONT
        self.dictionary = Dictionary.from_file(DEFAULT_DATA_PATH)
        self.favorites = FavoriteStore(self.dictionary, favorites_path)
        self.traditional_mode = False
        self.current_entry: Entry | None = None
        self._view_history: list[tuple[str, object]] = []
        self._history_index = -1
        self._sentence_view_visible = False
        self._sentence_source = ""
        self._sentence_word_tags: dict[str, SentenceToken] = {}
        self._last_trackpad_navigation = float("-inf")
        self._examples_visible = True
        self._zoom_step = 0
        self._fonts: list[tkfont.Font] = []
        self._zoom_fonts: list[tuple[tkfont.Font, int]] = []
        self._zoom_tabs = (70, 150, 250)
        self._hsk_list_window = None
        self._hsk_list_tree = None
        self._hsk_list_entries = []
        self._hsk_list_level_var = None
        self._hsk_part_of_speech_var = None
        self._hsk_part_of_speech_selector = None
        self._hsk_list_count_var = None
        self._hsk_list_level = "1"
        self._hsk_zoom_step = 0
        self._hsk_zoom_fonts = []
        self._vocabulary_kind = "hsk"
        self._hsk_list_page = 0
        self._hsk_list_visible_entries = []
        self._hsk_list_page_var = None
        self._hsk_list_prev_button = None
        self._hsk_list_next_button = None
        self._hsk_list_open_button = None
        self._favorites_window = None
        self._favorites_tree = None
        self._favorites_count_var = None
        self._favorites_open_button = None
        self._favorites_remove_button = None
        self._build_ui()

    def _font(
        self,
        size: int,
        weight: str = "normal",
        slant: str = "roman",
        family: str = LATIN_FONT,
        zoomable: bool = False,
    ) -> tkfont.Font:
        font = tkfont.Font(family=family, size=size, weight=weight, slant=slant)
        self._fonts.append(font)
        if zoomable:
            self._zoom_fonts.append((font, size))
        return font

    def _configure_text_fonts(
        self,
        widget: tk.Text,
        *,
        text_size: int | None = None,
        heading_size: int | None = None,
    ) -> None:
        for (style_name, family_name), (tag, font) in self._text_font_tags.items():
            if text_size is None and heading_size is None:
                widget.tag_configure(tag, font=font)
                continue
            size, weight, slant = TEXT_STYLE_SPECS[style_name]
            if style_name == "title" and heading_size is not None:
                font_size = heading_size
            elif style_name != "title" and text_size is not None:
                font_size = text_size
            else:
                font_size = size
                if family_name == "chinese":
                    font_size += CHINESE_SIZE_BONUS
            font = self._font(
                font_size,
                weight,
                slant,
                family=TEXT_FAMILIES[family_name],
                zoomable=True,
            )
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
        self.root.after_idle(self._update_result_scrollbar)
        self.root.after_idle(self._position_suggestions)

    def _update_result_scrollbar(self) -> None:
        if not hasattr(self, "result_scrollbar"):
            return
        self.result.update_idletasks()
        first, last = self.result.yview()
        needed = first > 0.0 or last < 1.0
        if needed == self._result_scrollbar_visible:
            return
        if needed:
            self.result_scrollbar.grid(row=0, column=2, sticky="ns", padx=(4, 0))
        else:
            self.result_scrollbar.grid_remove()
        self._result_scrollbar_visible = needed

    def _zoom_in(self, _event) -> str:
        self._change_zoom(1)
        return "break"

    def _zoom_out(self, _event) -> str:
        self._change_zoom(-1)
        return "break"

    def _bind_zoom_controls(self, widget, *, hsk: bool = False) -> None:
        zoom_in = self._zoom_in_hsk if hsk else self._zoom_in
        zoom_out = self._zoom_out_hsk if hsk else self._zoom_out
        for sequence in ("<Control-plus>", "<Control-KP_Add>", "<Control-equal>"):
            widget.bind(sequence, zoom_in)
        for sequence in ("<Control-minus>", "<Control-KP_Subtract>"):
            widget.bind(sequence, zoom_out)
        for sequence in (
            "<Control-MouseWheel>",
            "<Control-Button-4>",
            "<Control-Button-5>",
        ):
            widget.bind(
                sequence,
                lambda event, hsk=hsk: self._on_zoom_gesture(event, hsk),
            )
        self._bind_trackpad_navigation(widget)

    def _on_zoom_gesture(self, event, hsk: bool = False) -> str:
        delta = getattr(event, "delta", 0)
        number = getattr(event, "num", None)
        if delta:
            direction = 1 if delta > 0 else -1
        elif number == 4:
            direction = 1
        elif number == 5:
            direction = -1
        else:
            return "break"
        if hsk:
            self._change_hsk_zoom(direction)
        else:
            self._change_zoom(direction)
        return "break"

    def _bind_trackpad_navigation(self, widget) -> None:
        for sequence in (
            "<Shift-MouseWheel>",
            "<Shift-Option-MouseWheel>",
        ):
            try:
                widget.bind(sequence, self._on_trackpad_navigation)
            except tk.TclError:
                pass
        try:
            widget.bind(
                "<TouchpadScroll>",
                lambda event: self._on_trackpad_navigation(event, touchpad=True),
            )
        except tk.TclError:
            pass
        for sequence, direction in (
            ("<Button-6>", -1),
            ("<Button-7>", 1),
            ("<Shift-Button-4>", -1),
            ("<Shift-Button-5>", 1),
        ):
            try:
                widget.bind(
                    sequence,
                    lambda event, direction=direction: self._on_trackpad_navigation(
                        event, direction
                    ),
                )
            except tk.TclError:
                pass

    @staticmethod
    def _touchpad_x_delta(delta: int) -> int:
        packed = delta & 0xFFFFFFFF
        value = (packed >> 16) & 0xFFFF
        return value - 0x10000 if value & 0x8000 else value

    def _on_trackpad_navigation(
        self,
        event,
        direction: int | None = None,
        touchpad: bool = False,
    ):
        if direction is None:
            delta = getattr(event, "delta", 0)
            if not isinstance(delta, int):
                return None
            if touchpad:
                delta = self._touchpad_x_delta(delta)
            if delta > 0:
                direction = -1
            elif delta < 0:
                direction = 1
            else:
                return None
        now = time.monotonic()
        if now - self._last_trackpad_navigation < TRACKPAD_NAVIGATION_DEBOUNCE:
            return "break"
        self._last_trackpad_navigation = now
        if direction > 0:
            self.go_back()
        else:
            self.go_forward()
        return "break"

    def _change_hsk_zoom(self, direction: int) -> None:
        self._hsk_zoom_step = max(-5, min(8, self._hsk_zoom_step + direction))
        factor = 1.1 ** self._hsk_zoom_step
        for font, base_size in self._hsk_zoom_fonts:
            font.configure(size=max(1, round(base_size * factor)))
        if self._hsk_list_window is not None:
            ttk.Style(self._hsk_list_window).configure(
                "HskList.Treeview",
                rowheight=max(HSK_ROW_HEIGHT, round(HSK_ROW_HEIGHT * factor)),
            )

    def _zoom_in_hsk(self, _event) -> str:
        self._change_hsk_zoom(1)
        return "break"

    def _zoom_out_hsk(self, _event) -> str:
        self._change_hsk_zoom(-1)
        return "break"

    def _hsk_font(self, size: int, weight: str = "normal", family: str = LATIN_FONT):
        font = tkfont.Font(family=family, size=size, weight=weight)
        self._hsk_zoom_fonts.append((font, size))
        factor = 1.1 ** self._hsk_zoom_step
        font.configure(size=max(1, round(size * factor)))
        return font

    def _entry_word(self, entry: Entry) -> str:
        return entry.traditional if self.traditional_mode else entry.simplified

    def _build_ui(self) -> None:
        entry_count = f"{len(self.dictionary):,}".replace(",", ".")
        self._text_font_tags = {}
        for style_name, (size, weight, slant) in TEXT_STYLE_SPECS.items():
            for family_name, family in TEXT_FAMILIES.items():
                tag = f"font_{style_name}_{family_name}"
                font_size = size + CHINESE_SIZE_BONUS if family_name == "chinese" else size
                font = self._font(font_size, weight, slant, family=family, zoomable=True)
                self._text_font_tags[(style_name, family_name)] = (tag, font)
        style = ttk.Style(self.root)
        if "clam" in style.theme_names():
            style.theme_use("clam")
        style.configure(
            "TButton",
            font=self._font(11),
            padding=(12, 8),
            background=SURFACE,
            foreground=TEXT_COLOR,
            bordercolor=BORDER,
            lightcolor=BORDER,
            darkcolor=BORDER,
        )
        style.map(
            "TButton",
            background=[("active", ACCENT_SOFT), ("pressed", ACCENT_SOFT)],
            foreground=[("disabled", MUTED_COLOR)],
        )
        style.configure(
            "Accent.TButton",
            font=self._font(11, "bold"),
            padding=(18, 10),
            background=ACCENT,
            foreground=SURFACE,
            bordercolor=ACCENT,
            lightcolor=ACCENT,
            darkcolor=ACCENT,
        )
        style.map(
            "Accent.TButton",
            background=[("active", ACCENT_DARK), ("pressed", ACCENT_DARK)],
            foreground=[("active", SURFACE), ("pressed", SURFACE)],
        )
        style.configure(
            "Chinese.TButton",
            font=self._font(12, family=CHINESE_FONT, zoomable=True),
            padding=(14, 8),
            background=ACCENT_SOFT,
            foreground=ACCENT_DARK,
            bordercolor=BORDER,
            lightcolor=BORDER,
            darkcolor=BORDER,
        )
        style.map(
            "Chinese.TButton",
            background=[("active", ACCENT_HOVER), ("pressed", ACCENT_HOVER)],
        )
        style.configure(
            "Script.TButton",
            font=self._font(14, family=CHINESE_FONT),
            padding=(12, 8),
            background=ACCENT_SOFT,
            foreground=ACCENT_DARK,
            bordercolor=BORDER,
            lightcolor=BORDER,
            darkcolor=BORDER,
        )
        style.map(
            "Script.TButton",
            background=[("active", ACCENT_HOVER), ("pressed", ACCENT_HOVER)],
        )

        container = tk.Frame(self.root, bg=BACKGROUND, padx=28, pady=26)
        container.pack(fill="both", expand=True)
        header = tk.Frame(container, bg=BACKGROUND)
        header.pack(fill="x")
        header.columnconfigure(0, weight=1)
        header.columnconfigure(1, weight=0)

        self.orca_image = None
        self._orca_source_image = None
        icon_path = Path(__file__).resolve().parent.parent / "assets" / "orca.png"
        if icon_path.exists():
            try:
                self._orca_source_image = tk.PhotoImage(file=str(icon_path))
                self.orca_image = self._orca_source_image.subsample(8, 8)
            except (OSError, tk.TclError):
                self.orca_image = None

        header_left = tk.Frame(header, bg=BACKGROUND)
        header_left.grid(row=0, column=0, sticky="w")
        self.back_button = ttk.Button(
            header_left,
            text="←",
            width=3,
            command=self.go_back,
        )
        self.back_button.pack(side="left", padx=(0, 4))
        tk.Label(
            header_left,
            text="CHINESISCH  ·  DEUTSCH",
            font=self._font(9, "bold"),
            fg=ACCENT,
            bg=BACKGROUND,
        ).pack(side="left")
        title_row = tk.Frame(header, bg=BACKGROUND)
        title_row.grid(row=1, column=0, sticky="w", pady=(5, 0))
        if self.orca_image is not None:
            icon_tile = tk.Frame(title_row, bg=ACCENT_SOFT, padx=8, pady=6)
            icon_tile.pack(side="left", padx=(0, 12))
            tk.Label(
                icon_tile,
                image=self.orca_image,
                bg=ACCENT_SOFT,
                bd=0,
                highlightthickness=0,
            ).pack()
        tk.Label(
            title_row,
            text="Chinesisch-deutsches Wörterbuch",
            font=self._font(24, "bold", family=self.title_font_family),
            fg=ACCENT_DARK,
            bg=BACKGROUND,
        ).pack(side="left")
        tk.Label(
            header,
            text=f"{entry_count} Einträge",
            font=self._font(11),
            fg=MUTED_COLOR,
            bg=BACKGROUND,
        ).grid(row=2, column=0, sticky="w", pady=(6, 0))

        mode_frame = tk.Frame(header, bg=BACKGROUND)
        mode_frame.grid(row=0, column=1, rowspan=3, sticky="e")
        self.hsk_list_button = ttk.Button(
            mode_frame,
            text="HSK-Listen",
            command=self._show_hsk_lists,
        )
        self.hsk_list_button.pack(side="left", padx=(0, 8))
        self.tocfl_list_button = ttk.Button(
            mode_frame,
            text="TOCFL-Listen",
            command=lambda: self._show_hsk_lists("tocfl"),
        )
        self.tocfl_list_button.pack(side="left", padx=(0, 8))
        self.favorites_button = ttk.Button(
            mode_frame,
            text=f"Gespeichert ({len(self.favorites)})",
            command=self._show_favorites,
        )
        self.favorites_button.pack(side="left", padx=(0, 8))
        self.script_button = ttk.Button(
            mode_frame,
            text="简",
            style="Script.TButton",
            command=self._toggle_script_mode,
        )
        self.script_button.pack(side="left")

        tk.Frame(container, bg=BORDER, height=1).pack(fill="x", pady=(18, 0))
        search_frame = tk.Frame(
            container,
            bg=SURFACE,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=12,
            pady=12,
        )
        search_frame.pack(fill="x", pady=(16, 12))
        self.search_frame = search_frame
        search_row = tk.Frame(search_frame, bg=SURFACE)
        search_row.pack(fill="x")
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(
            search_row,
            textvariable=self.search_var,
            font=(LATIN_FONT, 24),
            relief="flat",
            bg=SURFACE,
            fg=TEXT_COLOR,
            insertbackground=ACCENT,
            selectbackground=ACCENT_SOFT,
            selectforeground=TEXT_COLOR,
            highlightthickness=0,
        )
        self.search_entry.pack(side="left", fill="x", expand=True)
        self.search_entry.bind("<Return>", lambda _: self.search())
        self.search_entry.bind("<KeyRelease>", self._on_search_key_release)
        self.search_icon = tk.Canvas(
            search_row,
            width=28,
            height=28,
            highlightthickness=0,
            bg=SURFACE,
            cursor="hand2",
            takefocus=1,
        )
        self.search_icon.create_oval(4, 3, 19, 18, outline=MUTED_COLOR, width=2)
        self.search_icon.create_line(
            17, 16, 25, 24, fill=MUTED_COLOR, width=2, capstyle="round"
        )
        self.search_icon.pack(side="left", padx=(10, 0))
        self.search_icon.bind("<Button-1>", lambda _: self.search())
        self.search_icon.bind("<Return>", lambda _: self.search())

        self.suggestions = tk.Text(
            container,
            height=1,
            wrap="none",
            relief="flat",
            bg=SUGGESTION_BG,
            fg=TEXT_COLOR,
            padx=10,
            pady=6,
            highlightthickness=1,
            highlightbackground=BORDER,
            selectbackground=ACCENT_SOFT,
            selectforeground=TEXT_COLOR,
            cursor="hand2",
            font=self._font(
                TEXT_STYLE_SPECS["suggestion"][0] + CHINESE_SIZE_BONUS,
                zoomable=True,
            ),
        )
        self.suggestions.configure(state="disabled")
        self._configure_text_fonts(self.suggestions)
        self.suggestions.bind("<Button-1>", self._open_suggestion)
        self.suggestions.bind("<Return>", self._open_suggestion_key)
        self._suggestions_visible = False
        self.suggestion_tags = {}

        self.online_links = tk.Text(
            container,
            height=2,
            wrap="word",
            relief="flat",
            bg=BACKGROUND,
            fg=TEXT_COLOR,
            padx=0,
            pady=0,
            font=self._font(11, zoomable=True),
        )
        self.online_links.configure(state="disabled")
        self._configure_text_fonts(self.online_links)
        self.online_links.bind("<Button-1>", self._open_online_link)
        self.online_links.bind("<Motion>", self._set_online_link_cursor)
        self.online_link_urls = {}
        self._rebuild_online_links()
        self.online_links.pack(fill="x", pady=(0, 10))

        self.examples_frame = tk.Frame(
            container,
            bg=SOFT_SURFACE,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=12,
            pady=10,
        )
        examples = self.examples_frame
        examples.pack(fill="x", pady=(0, 16))
        tk.Label(
            examples,
            text="Beispiele",
            font=self._font(10, "bold", zoomable=True),
            fg=MUTED_COLOR,
            bg=SOFT_SURFACE,
        ).pack(side="left", padx=(0, 4))
        self.example_entries = []
        self.example_buttons = []
        for word in ("奇妙", "糟糕", "海", "虎鲸"):
            entry = self.dictionary.lookup(word)
            if entry is None:
                continue
            self.example_entries.append(entry)
            button = ttk.Button(
                examples,
                text=self._entry_word(entry),
                style="Chinese.TButton",
                command=lambda entry=entry: self.search_word(self._entry_word(entry)),
            )
            button.pack(side="left", padx=(8, 0))
            self.example_buttons.append((button, entry))

        content = tk.Frame(container, bg=BACKGROUND)
        self.content_frame = content
        content.pack(fill="both", expand=True)
        content.columnconfigure(0, weight=1)
        content.columnconfigure(1, weight=0)
        content.rowconfigure(0, weight=1)
        left_frame = tk.Frame(
            content,
            bg=SURFACE,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=12,
            pady=12,
        )
        left_frame.grid(row=0, column=0, sticky="nsew")
        left_frame.rowconfigure(0, weight=1)
        left_frame.columnconfigure(0, weight=1)
        left_frame.columnconfigure(1, weight=0)
        left_frame.columnconfigure(2, weight=0)
        right_frame = tk.Frame(
            content,
            bg=SURFACE,
            width=600,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=12,
            pady=12,
        )
        self.right_frame = right_frame
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(16, 0))
        right_frame.grid_propagate(False)

        self.level_box = tk.Frame(
            left_frame,
            bg=ACCENT_SOFT,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=10,
            pady=6,
        )
        self.level_label = tk.Label(
            self.level_box,
            font=self._font(11, "bold", zoomable=True),
            fg=ACCENT_DARK,
            bg=ACCENT_SOFT,
            justify="right",
            anchor="e",
        )
        self.level_label.pack()

        self.result = tk.Text(
            left_frame,
            wrap="word",
            relief="flat",
            bg=SURFACE,
            fg=TEXT_COLOR,
            padx=8,
            pady=8,
            insertbackground=ACCENT,
            selectbackground=ACCENT_SOFT,
            selectforeground=TEXT_COLOR,
            highlightthickness=0,
            font=self._font(14, zoomable=True),
        )
        self.result.grid(row=0, column=0, sticky="nsew")
        self.result_scrollbar = tk.Scrollbar(
            left_frame,
            orient="vertical",
            command=self.result.yview,
            bg=SOFT_SURFACE,
            activebackground=ACCENT_SOFT,
            troughcolor=BACKGROUND,
            borderwidth=0,
            highlightthickness=0,
            width=10,
        )
        self.result.configure(yscrollcommand=self.result_scrollbar.set)
        self._result_scrollbar_visible = False
        self.result.bind(
            "<Configure>",
            lambda _event: self.root.after_idle(self._update_result_scrollbar),
        )
        self.result.configure(tabs=self._zoom_tabs)
        self.result.bind("<Button-1>", self._open_sentence_word)
        self.result.bind("<Motion>", self._set_result_cursor)
        self.result.bind("<Return>", self._open_sentence_word_key)
        self.result.tag_configure(
            "title", foreground=ACCENT_DARK, spacing3=10
        )
        self.result.tag_configure(
            "subtitle", foreground=MUTED_COLOR, spacing3=14
        )
        self.result.tag_configure(
            "section",
            foreground=ACCENT,
            spacing1=18,
            spacing3=6,
        )
        self.result.tag_configure(
            "body", foreground=TEXT_COLOR, spacing3=5
        )
        self.result.tag_configure(
            "note", foreground=MUTED_COLOR, spacing1=14
        )
        self.result.tag_configure(
            "error", foreground=ERROR, spacing1=20
        )
        self._configure_text_fonts(
            self.result,
            text_size=14,
            heading_size=23,
        )

        self.related_label = tk.Label(
            right_frame,
            text="Wörter mit gleichen Zeichen (zum Öffnen anklicken):",
            font=self._font(10, zoomable=True),
            fg=MUTED_COLOR,
            bg=SURFACE,
        )
        self.related_label.pack(fill="x", pady=(0, 8))
        related_frame = tk.Frame(right_frame, bg=SURFACE)
        related_frame.pack(fill="both", expand=True)
        self.related_list = tk.Text(
            related_frame,
            height=6,
            wrap="none",
            font=self._font(11, zoomable=True),
            relief="flat",
            bg=SURFACE,
            fg=TEXT_COLOR,
            padx=6,
            pady=6,
            insertbackground=ACCENT,
            selectbackground=ACCENT_SOFT,
            selectforeground=TEXT_COLOR,
            highlightthickness=0,
        )
        self.related_list.pack(side="left", fill="both", expand=True)
        related_scrollbar = tk.Scrollbar(
            related_frame,
            orient="vertical",
            command=self.related_list.yview,
            bg=SOFT_SURFACE,
            activebackground=ACCENT_SOFT,
            troughcolor=BACKGROUND,
            borderwidth=0,
            highlightthickness=0,
            width=10,
        )
        related_scrollbar.pack(side="right", fill="y")
        self.related_list.configure(yscrollcommand=related_scrollbar.set)
        self.related_list.configure(tabs=self._zoom_tabs)
        self._configure_text_fonts(self.related_list)
        self.related_list.tag_configure(
            "table_header",
            foreground=ACCENT_DARK,
            background=ACCENT_SOFT,
            spacing1=10,
            spacing3=6,
        )
        self.related_list.tag_configure("related_even", background=RELATED_EVEN)
        self.related_list.bind("<Button-1>", self._open_related)
        self.related_list.bind("<Motion>", self._set_related_list_cursor)
        self.related_list.bind("<Return>", self._open_related_key)

        for widget in (
            self.root,
            self.search_entry,
            self.script_button,
            self.suggestions,
            self.online_links,
            self.result,
            self.related_list,
        ):
            self._bind_zoom_controls(widget)
        self.related_list_tags = {}
        for frame in (container, self.content_frame):
            frame.bind(
                "<Configure>",
                lambda _event: self.root.after_idle(self._position_suggestions),
            )
        self.root.bind_all("<Control-z>", self.go_back)
        self.root.bind_all("<Key-v>", self._go_back_from_v)
        self.root.bind("<Alt-Left>", self.go_back)
        self.root.bind("<Alt-Right>", self.go_forward)
        self.search_entry.focus_set()
        self._show_welcome()
        self._update_navigation_buttons()

    def _set_examples_visible(self, visible: bool) -> None:
        self._examples_visible = visible
        if visible:
            self.examples_frame.pack(fill="x", pady=(0, 16), before=self.content_frame)
        else:
            self.examples_frame.pack_forget()

    def _set_related_visible(self, visible: bool) -> None:
        if visible:
            self.right_frame.grid(row=0, column=1, sticky="nsew", padx=(16, 0))
        else:
            self.right_frame.grid_forget()

    def _hide_suggestions(self) -> None:
        self.suggestion_tags = {}
        if self._suggestions_visible:
            self.suggestions.place_forget()
            self._suggestions_visible = False

    def _update_navigation_buttons(self) -> None:
        if not hasattr(self, "back_button"):
            return
        self.back_button.configure(
            state="normal" if self._history_index > 0 else "disabled"
        )

    def _record_view(self, kind: str, value: object) -> None:
        view = (kind, value)
        current = (
            self._view_history[self._history_index]
            if self._history_index >= 0
            else None
        )
        if current == view:
            return
        del self._view_history[self._history_index + 1 :]
        self._view_history.append(view)
        self._history_index = len(self._view_history) - 1
        self._update_navigation_buttons()

    def _navigate_history(self, direction: int) -> None:
        target = self._history_index + direction
        if target < 0 or target >= len(self._view_history):
            return
        self._history_index = target
        kind, value = self._view_history[target]
        if kind == "entry":
            self.search_var.set(self._entry_word(value))
            self._show_entry(value, record_history=False)
        else:
            self.search_var.set(value)
            self._show_sentence(value, record_history=False)
        self._update_navigation_buttons()

    def go_back(self, _event=None) -> str:
        self._navigate_history(-1)
        return "break"

    def _go_back_from_v(self, event=None):
        focused = self.root.focus_get()
        if isinstance(focused, tk.Text):
            if focused.cget("state") == "normal":
                return None
        elif (
            isinstance(focused, (tk.Entry, ttk.Entry))
            and focused.cget("state") != "readonly"
        ):
            return None
        return self.go_back(event)

    def go_forward(self, _event=None) -> str:
        self._navigate_history(1)
        return "break"

    def _replace_result(self, text: str, tag: str) -> None:
        self.current_entry = None
        self.level_box.grid_remove()
        self._sentence_view_visible = False
        self._sentence_source = ""
        self._sentence_word_tags = {}
        self.result.configure(state="normal")
        self.result.delete("1.0", "end")
        self._insert_styled_text(self.result, text, (tag,), tag)
        self.related_list.configure(state="normal")
        self.related_list.delete("1.0", "end")
        self.related_list_tags = {}
        self.related_list.configure(state="disabled")
        self.result.configure(state="disabled")
        self._hide_suggestions()
        self._set_related_visible(False)
        self._set_examples_visible(False)
        self._rebuild_online_links()
        self.root.after_idle(self._update_result_scrollbar)

    def _show_welcome(self) -> None:
        examples = ", ".join(self._entry_word(entry) for entry in self.example_entries)
        self._replace_result(
            "Gib ein Wort, Pinyin oder einen chinesischen Satz ein.\n\n"
            f"Beispiele: {examples}.\n\n"
            "Sätze werden automatisch mit ihren Wortübersetzungen angezeigt.\n"
            "Die Datenbank enthält HSK-3.0-Wörter der Stufen 1–6 und 7–9.",
            "body",
        )
        self._set_examples_visible(True)

    def _show_error(self, message: str) -> None:
        self._replace_result(message, "error")

    def translate_sentence(self) -> None:
        self.search()

    def _sentence_display_text(self, token: SentenceToken) -> str:
        if token.entry is not None:
            return self._entry_word(token.entry)
        return token.text

    def _insert_sentence_table_row(self, token: SentenceToken, index: int) -> None:
        word_tag = f"sentence_row_{index}_word"
        self._sentence_word_tags[word_tag] = token
        if token.entry is None:
            self.result.tag_configure(word_tag, foreground=MUTED_COLOR)
        else:
            self.result.tag_configure(word_tag, foreground=ACCENT, underline=True)
        row_tags = ("sentence_even",) if index % 2 else ()
        pinyin = token.entry.pinyin if token.entry is not None else "—"
        translation = (
            "; ".join(token.entry.translations)
            if token.entry is not None and token.entry.translations
            else "Nicht im Wörterbuch"
        )
        values = (self._sentence_display_text(token), pinyin, translation)
        for column, value in enumerate(values):
            tags = row_tags + ((word_tag,) if column == 0 else ())
            self._insert_styled_text(
                self.result,
                value,
                tags,
                "body",
                pinyin=column == 1,
            )
            if column < len(values) - 1:
                self.result.insert("end", "\t", tags)
        self.result.insert("end", "\n", row_tags)

    def _show_sentence(self, sentence: str, *, record_history: bool = True) -> None:
        if record_history:
            self._record_view("sentence", sentence)
        tokens = self.dictionary.segment_sentence(sentence)
        candidates = self.dictionary.sentence_word_candidates(sentence)
        self._replace_result("", "body")
        self._sentence_view_visible = True
        self._sentence_source = sentence
        self.result.configure(state="normal")
        self.result.tag_configure("sentence_even", background=SOFT_SURFACE)
        self._insert_styled_text(self.result, "Satzübersetzung", ("title",), "title")
        self.result.insert("end", "\n", ("font_body_latin",))
        for index, token in enumerate(tokens):
            if token.is_word:
                tag = f"sentence_token_{index}"
                self._sentence_word_tags[tag] = token
                if token.entry is None:
                    self.result.tag_configure(tag, foreground=MUTED_COLOR)
                else:
                    self.result.tag_configure(tag, foreground=ACCENT, underline=True)
                tags = (tag,)
            else:
                tags = ("body",)
            self._insert_styled_text(
                self.result, self._sentence_display_text(token), tags, "body"
            )
        self.result.insert("end", "\n\n", ("font_body_latin",))
        self._insert_styled_text(
            self.result,
            "Klicke auf ein Wort, um seinen Wörterbucheintrag zu öffnen.",
            ("note",),
            "note",
        )
        self.result.insert("end", "\n\n", ("font_body_latin",))
        self._insert_styled_text(
            self.result,
            "Mögliche Worte\tPinyin\tDeutsche Übersetzung\n",
            ("table_header",),
            "table_header",
        )
        for index, token in enumerate(candidates or tokens):
            if token.is_word:
                self._insert_sentence_table_row(token, index)
        self.result.configure(state="disabled")
        self._rebuild_online_links()
        self.root.after_idle(self._update_result_scrollbar)
        self._update_navigation_buttons()

    def _open_sentence_word(self, event):
        if not self._sentence_view_visible:
            return None
        index = self.result.index(f"@{event.x},{event.y}")
        self._open_sentence_word_at(index)
        return "break"

    def _open_sentence_word_key(self, _event):
        if not self._sentence_view_visible:
            return None
        line = self.result.index("insert").split(".")[0]
        self._open_sentence_word_at(f"{line}.0")
        return "break"

    def _open_sentence_word_at(self, index: str) -> None:
        for tag in self.result.tag_names(index):
            token = self._sentence_word_tags.get(tag)
            if token is None:
                continue
            if token.entry is None:
                self._show_error(f"Kein Wörterbucheintrag für „{token.text}“ gefunden.")
            else:
                self.search_word(self._entry_word(token.entry))
            return

    def _set_result_cursor(self, event):
        if not self._sentence_view_visible:
            return None
        index = self.result.index(f"@{event.x},{event.y}")
        cursor = (
            "hand2"
            if any(tag in self._sentence_word_tags for tag in self.result.tag_names(index))
            else "xterm"
        )
        self.result.configure(cursor=cursor)
        return None

    def _update_level_box(self, entry: Entry) -> None:
        labels = [
            label
            for label in (hsk_label(entry.hsk_level), tocfl_label(entry.tocfl_level))
            if label
        ]
        if not labels:
            self.level_box.grid_remove()
            return
        self.level_label.configure(text="\n".join(labels))
        self.level_box.grid(row=0, column=1, sticky="ne", padx=(8, 0))

    def _show_entry(self, entry: Entry, *, record_history: bool = True) -> None:
        if record_history:
            self._record_view("entry", entry)
        self.current_entry = entry
        self._update_level_box(entry)
        self._sentence_view_visible = False
        self._sentence_word_tags = {}
        self._set_examples_visible(False)
        self._hide_suggestions()
        self.result.configure(state="normal")
        self.result.delete("1.0", "end")
        for index, line in enumerate(
            format_entry(
                entry,
                traditional_mode=self.traditional_mode,
                show_levels=False,
            ).splitlines()
        ):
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
        self.result.configure(state="disabled")

        self.related_list.configure(state="normal")
        self.related_list.delete("1.0", "end")
        self.related_list_tags = {}
        self._insert_related_row(
            ("HSK", "Wort", "Pinyin", "Übersetzung"), "table_header"
        )
        row_index = 0
        groups = self.dictionary.related_groups(
            entry, traditional=self.traditional_mode, hsk_only=True
        )
        for char, related_index, group in groups:
            for other in group:
                tag = f"list_related_{len(self.related_list_tags)}"
                self.related_list_tags[tag] = other
                translation = other.translations[0] if other.translations else ""
                self._insert_related_row(
                    (
                        hsk_label(other.hsk_level),
                        self._entry_word(other),
                        other.pinyin,
                        translation,
                    ),
                    tag,
                    char,
                    related_index,
                    row_index=row_index,
                )
                row_index += 1
        self.related_list.configure(state="disabled")
        self._set_related_visible(bool(groups))
        self._rebuild_online_links()
        self.root.after_idle(self._update_result_scrollbar)
        self._update_navigation_buttons()

    def _insert_related_row(
        self,
        values: tuple[str, str, str, str],
        tag: str,
        related_char: str | None = None,
        related_index: int | None = None,
        row_index: int | None = None,
    ) -> None:
        level, word, pinyin, translation = values
        is_header = tag == "table_header"
        row_style = "table_header" if is_header else "body"
        row_tags = ("table_header",) if is_header else (tag,)
        if row_index is not None and row_index % 2 == 1:
            row_tags += ("related_even",)
        self._insert_styled_text(self.related_list, level, row_tags, row_style)
        self._insert_styled_text(self.related_list, "\t", row_tags, row_style)
        for index, char in enumerate(word):
            is_related = related_char is not None and char == related_char and (
                related_index is None or index == related_index
            )
            if is_related and not is_header:
                self._insert_styled_text(
                    self.related_list,
                    char,
                    row_tags + ("related_bold",),
                    "related_bold",
                )
            else:
                self._insert_styled_text(self.related_list, char, row_tags, row_style)
        self._insert_styled_text(self.related_list, "\t", row_tags, row_style)
        self._insert_styled_text(
            self.related_list, pinyin, row_tags, row_style, pinyin=not is_header
        )
        self._insert_styled_text(self.related_list, "\t", row_tags, row_style)
        self._insert_styled_text(self.related_list, translation, row_tags, row_style)
        self._insert_styled_text(self.related_list, "\n", row_tags, row_style)

    def _on_search_key_release(self, event) -> None:
        self._rebuild_online_links()
        if getattr(event, "keysym", "") in {"Return", "Escape"}:
            return
        self._update_suggestions()

    def _update_suggestions(self) -> None:
        query = self.search_var.get().strip()
        if self.dictionary.is_sentence(query):
            self._hide_suggestions()
            return
        if len(query) < 2 and not any(_is_chinese_character(char) for char in query):
            self._hide_suggestions()
            return
        entries = self.dictionary.search(query, limit=10)
        if not entries:
            self._hide_suggestions()
            return
        self.suggestions.configure(height=len(entries), state="normal")
        self.suggestions.delete("1.0", "end")
        self.suggestion_tags = {}
        for index, entry in enumerate(entries):
            tag = f"suggestion_{index}"
            self.suggestion_tags[tag] = entry
            translation = entry.translations[0] if entry.translations else ""
            text = f"{self._entry_word(entry)}  {entry.pinyin}  {translation}\n"
            self._insert_styled_text(
                self.suggestions, text, (tag,), "suggestion", pinyin_text=entry.pinyin
            )
        self.suggestions.configure(state="disabled")
        self._suggestions_visible = True
        self._position_suggestions()
        self.suggestions.after_idle(self._position_suggestions)

    def _position_suggestions(self) -> None:
        if not self._suggestions_visible:
            return
        self.suggestions.update_idletasks()
        x = self.search_frame.winfo_x()
        y = self.search_frame.winfo_y() + self.search_frame.winfo_height()
        width = self.search_frame.winfo_width()
        line_height = max(
            font.metrics("linespace")
            for (style, _family), (_, font) in self._text_font_tags.items()
            if style == "suggestion"
        )
        padding = int(self.suggestions.cget("pady")) * 2 + 4
        height = max(
            self.suggestions.winfo_reqheight(),
            len(self.suggestion_tags) * line_height + padding,
        )
        self.suggestions.place(
            x=x,
            y=y,
            width=width,
            height=height,
            anchor="nw",
        )
        self.suggestions.lift()

    def _open_suggestion(self, event) -> None:
        index = self.suggestions.index(f"@{event.x},{event.y}")
        self._open_suggestion_at(index)

    def _open_suggestion_key(self, _event) -> None:
        line = self.suggestions.index("insert").split(".")[0]
        self._open_suggestion_at(f"{line}.0")

    def _open_suggestion_at(self, index: str) -> None:
        for tag in self.suggestions.tag_names(index):
            entry = self.suggestion_tags.get(tag)
            if entry is not None:
                self.search_word(self._entry_word(entry))
                return

    def _rebuild_online_links(self) -> None:
        self.online_links.configure(state="normal")
        self.online_links.delete("1.0", "end")
        self.online_link_urls = {}
        self._insert_styled_text(
            self.online_links, "Online-Wörterbücher: ", ("body",), "body"
        )
        query = self.search_var.get().strip()
        encoded_query = quote(query, safe="") if query else ""
        leo_url = "https://dict.leo.org/chinesisch-deutsch"
        pons_url = "https://de.pons.com/%C3%BCbersetzung/chinesisch-deutsch"
        if encoded_query:
            leo_url += "/" + encoded_query
            pons_url += "/" + encoded_query
        naver_url = "https://english.dict.naver.com/english-chinese-dictionary/#/main"
        zdic_url = "https://zdic.net"
        if self.current_entry is not None:
            entry_query = quote(self._entry_word(self.current_entry), safe="")
            naver_url = (
                "https://english.dict.naver.com/english-chinese-dictionary/#/search?query="
                + entry_query
            )
            zdic_root = (
                "https://zdic.net/hant/"
                if self.traditional_mode
                else "https://zdic.net/hans/"
            )
            zdic_url = zdic_root + entry_query
        links = (
            ("leo", "LEO", leo_url),
            ("pons", "PONS", pons_url),
            ("naver", "NAVER", naver_url),
            ("zdic", "ZDIC", zdic_url),
        )
        for index, (key, label, url) in enumerate(links):
            if index:
                self.online_links.insert("end", "  |  ", ("font_body_latin",))
            tag = f"online_{key}"
            self.online_link_urls[tag] = url
            self.online_links.tag_configure(tag, foreground=ACCENT, underline=True)
            self.online_links.insert("end", label, (tag, "font_body_latin"))
        self.online_links.configure(state="disabled")

    def _open_online_link(self, event) -> None:
        index = self.online_links.index(f"@{event.x},{event.y}")
        for tag in self.online_links.tag_names(index):
            url = self.online_link_urls.get(tag)
            if url:
                webbrowser.open(url)
                return

    def _set_online_link_cursor(self, event) -> None:
        index = self.online_links.index(f"@{event.x},{event.y}")
        tags = self.online_links.tag_names(index)
        cursor = "hand2" if any(tag in self.online_link_urls for tag in tags) else "xterm"
        self.online_links.configure(cursor=cursor)

    def _show_hsk_lists(self, kind: str = "hsk") -> None:
        if self._hsk_list_window is not None:
            if self._vocabulary_kind == kind:
                self._hsk_list_window.lift()
                return
            self._close_hsk_lists()
        self._vocabulary_kind = kind
        self._hsk_list_page = 0
        levels = HSK_LEVELS if kind == "hsk" else TOCFL_LEVELS
        if self._hsk_list_level not in levels:
            self._hsk_list_level = levels[0]
        window = tk.Toplevel(self.root)
        self._hsk_list_window = window
        window.title(f"{kind.upper()}-Vokabellisten")
        window.geometry("1100x680")
        window.minsize(760, 480)
        window.configure(bg=BACKGROUND)
        window.protocol("WM_DELETE_WINDOW", self._close_hsk_lists)
        container = tk.Frame(window, bg=BACKGROUND, padx=20, pady=18)
        container.pack(fill="both", expand=True)
        style = ttk.Style(window)
        style.configure("HskList.TCombobox", font=self._hsk_font(11))
        style.configure(
            "HskList.TButton",
            font=self._hsk_font(10, "bold"),
            padding=(8, 5),
            background=SURFACE,
            foreground=ACCENT_DARK,
            bordercolor=BORDER,
        )
        heading = tk.Frame(container, bg=BACKGROUND)
        heading.pack(fill="x", pady=(0, 14))
        tk.Label(
            heading,
            text=f"{kind.upper()}-Vokabellisten",
            font=self._hsk_font(18, "bold"),
            fg=ACCENT_DARK,
            bg=BACKGROUND,
        ).pack(side="left")
        tk.Label(
            heading,
            text="Klick + s: Gespeichert · Doppelklick/Return: Öffnen",
            font=self._hsk_font(10),
            fg=MUTED_COLOR,
            bg=BACKGROUND,
        ).pack(side="right")

        filters = tk.Frame(
            container,
            bg=SURFACE,
            highlightbackground=BORDER,
            highlightthickness=1,
            padx=12,
            pady=12,
        )
        filters.pack(fill="x", pady=(0, 12))
        filters.columnconfigure(1, weight=1)
        filters.columnconfigure(3, weight=1)
        tk.Label(
            filters,
            text=f"{kind.upper()}-Stufe:",
            font=self._hsk_font(10, "bold"),
            fg=TEXT_COLOR,
            bg=SURFACE,
        ).grid(row=0, column=0, sticky="w")
        level_var = tk.StringVar()
        level_var.set(self._hsk_list_level)
        self._hsk_list_level_var = level_var
        level_selector = ttk.Combobox(
            filters,
            textvariable=level_var,
            values=levels,
            state="readonly",
            width=10,
            style="HskList.TCombobox",
        )
        level_selector.grid(row=0, column=1, sticky="ew", padx=(4, 16))
        level_selector.bind("<<ComboboxSelected>>", lambda _: self._change_hsk_level())
        tk.Label(
            filters,
            text="Wortart:",
            font=self._hsk_font(10, "bold"),
            fg=TEXT_COLOR,
            bg=SURFACE,
        ).grid(row=0, column=2, sticky="w")
        part_var = tk.StringVar()
        part_var.set("Alle")
        self._hsk_part_of_speech_var = part_var
        self._hsk_part_of_speech_selector = ttk.Combobox(
            filters,
            textvariable=part_var,
            state="readonly",
            width=18,
            style="HskList.TCombobox",
        )
        self._hsk_part_of_speech_selector.grid(row=0, column=3, sticky="ew", padx=(4, 0))
        self._hsk_part_of_speech_selector.bind(
            "<<ComboboxSelected>>", lambda _: self._change_hsk_part_of_speech()
        )
        navigation = tk.Frame(container, bg=BACKGROUND)
        navigation.pack(side="bottom", fill="x", pady=(10, 0))
        self._hsk_list_count_var = tk.StringVar()
        tk.Label(
            navigation,
            textvariable=self._hsk_list_count_var,
            font=self._hsk_font(10),
            fg=MUTED_COLOR,
            bg=BACKGROUND,
        ).pack(side="left")
        self._hsk_list_page_var = tk.StringVar()
        tk.Label(
            navigation,
            textvariable=self._hsk_list_page_var,
            font=self._hsk_font(10, "bold"),
            fg=ACCENT_DARK,
            bg=BACKGROUND,
        ).pack(side="left", padx=12)
        self._hsk_list_next_button = ttk.Button(
            navigation,
            text="→",
            width=4,
            style="HskList.TButton",
            command=lambda: self._change_hsk_page(1),
        )
        self._hsk_list_next_button.pack(side="right", padx=(4, 0))
        self._hsk_list_prev_button = ttk.Button(
            navigation,
            text="←",
            width=4,
            style="HskList.TButton",
            command=lambda: self._change_hsk_page(-1),
        )
        self._hsk_list_prev_button.pack(side="right", padx=(4, 0))
        self._hsk_list_open_button = ttk.Button(
            navigation,
            text="Öffnen",
            style="HskList.TButton",
            command=self._open_hsk_list_entry,
        )
        self._hsk_list_open_button.pack(side="right", padx=(12, 0))
        list_frame = tk.Frame(container, bg=BACKGROUND)
        list_frame.pack(fill="both", expand=True)
        list_frame.rowconfigure(0, weight=1)
        list_frame.columnconfigure(0, weight=1)
        style.configure(
            "HskList.Treeview",
            font=self._hsk_font(12, family=CHINESE_FONT),
            rowheight=HSK_ROW_HEIGHT,
            background=SURFACE,
            fieldbackground=SURFACE,
            foreground=TEXT_COLOR,
            selectbackground=ACCENT_SOFT,
            selectforeground=ACCENT_DARK,
            borderwidth=0,
        )
        style.configure(
            "HskList.Treeview.Heading",
            font=self._hsk_font(11, "bold"),
            background=ACCENT_SOFT,
            foreground=ACCENT_DARK,
        )
        tree = ttk.Treeview(
            list_frame,
            columns=("word", "pinyin", "part_of_speech", "translation"),
            show="headings",
            selectmode="browse",
            style="HskList.Treeview",
        )
        self._hsk_list_tree = tree
        for column, heading, width in (
            ("word", "Wort", 170),
            ("pinyin", "Pinyin", 180),
            ("part_of_speech", "Wortart", 130),
            ("translation", "Übersetzung", 440),
        ):
            tree.heading(column, text=heading)
            tree.column(column, width=width, anchor="w", stretch=True)
        tree.tag_configure("favorite", foreground=ACCENT_DARK)
        if kind == "hsk":
            tree.tag_configure("favorite", background=FAVORITE_BACKGROUND)
        tree.tag_configure("evenrow", background=SOFT_SURFACE)
        tree.tag_configure("oddrow", background=SURFACE)
        vertical = ttk.Scrollbar(list_frame, orient="vertical", command=tree.yview)
        horizontal = ttk.Scrollbar(list_frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        tree.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        tree.bind("<Double-1>", self._open_hsk_list_entry)
        tree.bind("<Return>", self._open_hsk_list_entry)
        tree.bind("<Button-1>", lambda _event: tree.focus_set())
        tree.bind("<Key-s>", self._toggle_hsk_list_favorite)
        tree.bind("<Key-S>", self._toggle_hsk_list_favorite)
        tree.bind("<Home>", lambda _: self._select_hsk_list_row(0))
        tree.bind(
            "<End>",
            lambda _: self._select_hsk_list_row(len(self._hsk_list_visible_entries) - 1),
        )
        tree.bind(
            "<Prior>",
            lambda _: self._move_hsk_list_selection(-VOCABULARY_PAGE_SIZE),
        )
        tree.bind(
            "<Next>",
            lambda _: self._move_hsk_list_selection(VOCABULARY_PAGE_SIZE),
        )
        self._update_hsk_part_of_speech_choices()
        self._update_hsk_list()
        for widget in (
            window,
            container,
            filters,
            level_selector,
            self._hsk_part_of_speech_selector,
            navigation,
            self._hsk_list_prev_button,
            self._hsk_list_next_button,
            self._hsk_list_open_button,
            tree,
            vertical,
            horizontal,
        ):
            self._bind_zoom_controls(widget, hsk=True)
        self._change_hsk_zoom(0)

    def _close_hsk_lists(self) -> None:
        if self._hsk_list_window is not None:
            self._hsk_list_window.destroy()
        self._hsk_list_window = None
        self._hsk_list_tree = None
        self._hsk_list_entries = []
        self._hsk_list_visible_entries = []
        self._hsk_list_level_var = None
        self._hsk_part_of_speech_var = None
        self._hsk_part_of_speech_selector = None
        self._hsk_list_count_var = None
        self._hsk_list_page_var = None
        self._hsk_list_prev_button = None
        self._hsk_list_next_button = None
        self._hsk_list_open_button = None
        self._hsk_zoom_fonts.clear()

    def _change_hsk_level(self) -> None:
        if self._hsk_list_level_var is None or self._hsk_part_of_speech_var is None:
            return
        self._hsk_list_level = self._hsk_list_level_var.get()
        self._hsk_list_page = 0
        self._hsk_part_of_speech_var.set("Alle")
        self._update_hsk_part_of_speech_choices()
        self._update_hsk_list()

    def _change_hsk_part_of_speech(self) -> None:
        self._hsk_list_page = 0
        self._update_hsk_list()

    def _vocabulary_entries(self, level: str, part_of_speech: str | None = None):
        if self._vocabulary_kind == "tocfl":
            return self.dictionary.tocfl_entries(level, part_of_speech)
        return self.dictionary.hsk_entries(level, part_of_speech)

    def _update_hsk_part_of_speech_choices(self) -> None:
        if (
            self._hsk_part_of_speech_selector is None
            or self._hsk_list_level_var is None
            or self._hsk_part_of_speech_var is None
        ):
            return
        entries = self._vocabulary_entries(self._hsk_list_level_var.get())
        parts = sorted({part for entry in entries for part in entry.part_of_speech})
        values = ["Alle"]
        if any(not entry.part_of_speech for entry in entries):
            values.append("Ohne Angabe")
        values.extend(parts)
        self._hsk_part_of_speech_selector.configure(values=values)
        if self._hsk_part_of_speech_var.get() not in values:
            self._hsk_part_of_speech_var.set("Alle")

    def _change_hsk_page(self, direction: int) -> None:
        if self._hsk_list_tree is None:
            return
        page_count = max(
            1,
            (len(self._hsk_list_entries) + VOCABULARY_PAGE_SIZE - 1)
            // VOCABULARY_PAGE_SIZE,
        )
        self._hsk_list_page = max(
            0, min(page_count - 1, self._hsk_list_page + direction)
        )
        self._update_hsk_list()

    def _select_hsk_list_row(self, index: int) -> str:
        if self._hsk_list_tree is None:
            return "break"
        children = self._hsk_list_tree.get_children()
        if not children:
            return "break"
        index = max(0, min(index, len(children) - 1))
        item = children[index]
        self._hsk_list_tree.selection_set(item)
        self._hsk_list_tree.focus(item)
        self._hsk_list_tree.see(item)
        return "break"

    def _move_hsk_list_selection(self, direction: int) -> str:
        if self._hsk_list_tree is None:
            return "break"
        children = self._hsk_list_tree.get_children()
        if not children:
            return "break"
        selection = self._hsk_list_tree.selection()
        if not selection:
            return self._select_hsk_list_row(
                0 if direction > 0 else len(children) - 1
            )
        current = self._hsk_list_tree.index(selection[0])
        return self._select_hsk_list_row(current + direction)

    def _update_hsk_list(self) -> None:
        if (
            self._hsk_list_tree is None
            or self._hsk_list_level_var is None
            or self._hsk_part_of_speech_var is None
        ):
            return
        level = self._hsk_list_level_var.get()
        part_filter = self._hsk_part_of_speech_var.get()
        self._hsk_list_level = level
        entries = self._vocabulary_entries(level, part_filter)
        self._hsk_list_entries = entries
        page_count = max(
            1,
            (len(entries) + VOCABULARY_PAGE_SIZE - 1) // VOCABULARY_PAGE_SIZE,
        )
        self._hsk_list_page = max(0, min(self._hsk_list_page, page_count - 1))
        start = self._hsk_list_page * VOCABULARY_PAGE_SIZE
        visible_entries = entries[start : start + VOCABULARY_PAGE_SIZE]
        self._hsk_list_visible_entries = visible_entries
        children = self._hsk_list_tree.get_children()
        if children:
            self._hsk_list_tree.delete(*children)
        for index, entry in enumerate(visible_entries):
            values = (
                self._entry_word(entry),
                entry.pinyin,
                ", ".join(entry.part_of_speech) or "—",
                entry.translations[0] if entry.translations else "",
            )
            tags = ["evenrow" if index % 2 else "oddrow"]
            if self.favorites.contains(entry):
                tags.append("favorite")
            self._hsk_list_tree.insert(
                "",
                "end",
                values=values,
                tags=tuple(tags),
            )
        if self._hsk_list_count_var is not None:
            count = f"{len(entries):,}".replace(",", ".")
            self._hsk_list_count_var.set(f"{count} Einträge")
        if self._hsk_list_page_var is not None:
            self._hsk_list_page_var.set(
                f"Seite {self._hsk_list_page + 1} / {page_count}"
                if entries
                else "Keine Einträge"
            )
        if self._hsk_list_prev_button is not None:
            self._hsk_list_prev_button.configure(
                state="normal" if self._hsk_list_page > 0 else "disabled"
            )
        if self._hsk_list_next_button is not None:
            self._hsk_list_next_button.configure(
                state="normal"
                if self._hsk_list_page + 1 < page_count
                else "disabled"
            )
        if self._hsk_list_open_button is not None:
            self._hsk_list_open_button.configure(
                state="normal" if visible_entries else "disabled"
            )
        if visible_entries:
            self._select_hsk_list_row(0)

    def _selected_hsk_list_entry(self) -> Entry | None:
        if self._hsk_list_tree is None:
            return None
        selection = self._hsk_list_tree.selection()
        if not selection:
            return None
        index = self._hsk_list_tree.index(selection[0])
        if not 0 <= index < len(self._hsk_list_visible_entries):
            return None
        return self._hsk_list_visible_entries[index]

    def _refresh_hsk_list_favorite_tags(self) -> None:
        if self._hsk_list_tree is None:
            return
        for item, entry in zip(
            self._hsk_list_tree.get_children(), self._hsk_list_visible_entries
        ):
            current_tags = self._hsk_list_tree.item(item, "tags")
            if isinstance(current_tags, str):
                current_tags = (current_tags,)
            tags = tuple(tag for tag in current_tags if tag != "favorite")
            if self.favorites.contains(entry):
                tags += ("favorite",)
            self._hsk_list_tree.item(item, tags=tags)

    def _toggle_hsk_list_favorite(self, _event=None) -> str:
        entry = self._selected_hsk_list_entry()
        if entry is not None:
            self._toggle_favorite(entry)
        return "break"

    def _open_hsk_list_entry(self, _event=None) -> None:
        entry = self._selected_hsk_list_entry()
        if entry is None:
            return
        self._close_hsk_lists()
        self.search_word(entry.simplified)

    def _update_favorites_button(self) -> None:
        if hasattr(self, "favorites_button"):
            self.favorites_button.configure(
                text=f"Gespeichert ({len(self.favorites)})"
            )

    def _toggle_favorite(self, entry: Entry) -> None:
        try:
            self.favorites.toggle(entry)
        except OSError as error:
            messagebox.showerror(
                "Gespeichert",
                f"Die Auswahl konnte nicht gespeichert werden: {error}",
            )
            return
        self._update_favorites_button()
        self._refresh_hsk_list_favorite_tags()
        self._refresh_favorites_window()

    def _show_favorites(self) -> None:
        if self._favorites_window is not None:
            self._favorites_window.lift()
            return
        window = tk.Toplevel(self.root)
        self._favorites_window = window
        window.title("Gespeichert")
        window.geometry("900x500")
        window.minsize(600, 350)
        window.configure(bg=BACKGROUND)
        window.protocol("WM_DELETE_WINDOW", self._close_favorites)
        container = tk.Frame(window, bg=BACKGROUND, padx=20, pady=18)
        container.pack(fill="both", expand=True)
        heading = tk.Frame(container, bg=BACKGROUND)
        heading.pack(fill="x", pady=(0, 14))
        tk.Label(
            heading,
            text="Gespeichert",
            font=self._font(18, "bold"),
            fg=ACCENT_DARK,
            bg=BACKGROUND,
        ).pack(side="left")
        tk.Label(
            heading,
            text="Klick + s entfernt · Doppelklick/Return: Öffnen",
            font=self._font(10),
            fg=MUTED_COLOR,
            bg=BACKGROUND,
        ).pack(side="right")
        self._favorites_count_var = tk.StringVar()
        tk.Label(
            container,
            textvariable=self._favorites_count_var,
            font=self._font(10),
            fg=MUTED_COLOR,
            bg=BACKGROUND,
        ).pack(fill="x", pady=(0, 8))
        list_frame = tk.Frame(container, bg=BACKGROUND)
        list_frame.pack(fill="both", expand=True)
        list_frame.rowconfigure(0, weight=1)
        list_frame.columnconfigure(0, weight=1)
        style = ttk.Style(window)
        style.configure(
            "Saved.Treeview",
            font=self._font(12, family=CHINESE_FONT, zoomable=True),
            rowheight=HSK_ROW_HEIGHT,
            background=SURFACE,
            fieldbackground=SURFACE,
            foreground=TEXT_COLOR,
            selectbackground=ACCENT_SOFT,
            selectforeground=ACCENT_DARK,
            borderwidth=0,
        )
        style.configure(
            "Saved.Treeview.Heading",
            font=self._font(11, "bold"),
            background=ACCENT_SOFT,
            foreground=ACCENT_DARK,
        )
        tree = ttk.Treeview(
            list_frame,
            columns=("word", "pinyin", "part_of_speech", "translation"),
            show="headings",
            selectmode="browse",
            style="Saved.Treeview",
        )
        self._favorites_tree = tree
        for column, heading_text, width in (
            ("word", "Wort", 150),
            ("pinyin", "Pinyin", 170),
            ("part_of_speech", "Wortart", 130),
            ("translation", "Übersetzung", 360),
        ):
            tree.heading(column, text=heading_text)
            tree.column(column, width=width, anchor="w", stretch=True)
        tree.tag_configure("evenrow", background=SOFT_SURFACE)
        tree.tag_configure("oddrow", background=SURFACE)
        vertical = ttk.Scrollbar(list_frame, orient="vertical", command=tree.yview)
        horizontal = ttk.Scrollbar(list_frame, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
        tree.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")
        tree.bind("<Double-1>", self._open_favorite_entry)
        tree.bind("<Return>", self._open_favorite_entry)
        tree.bind("<Button-1>", lambda _event: tree.focus_set())
        tree.bind("<Key-s>", self._toggle_favorite_entry)
        tree.bind("<Key-S>", self._toggle_favorite_entry)
        navigation = tk.Frame(container, bg=BACKGROUND)
        navigation.pack(fill="x", pady=(10, 0))
        self._favorites_open_button = ttk.Button(
            navigation, text="Öffnen", command=self._open_favorite_entry
        )
        self._favorites_open_button.pack(side="right", padx=(4, 0))
        self._favorites_remove_button = ttk.Button(
            navigation, text="Entfernen", command=self._toggle_favorite_entry
        )
        self._favorites_remove_button.pack(side="right", padx=(4, 0))
        self._refresh_favorites_window()
        tree.focus_set()

    def _refresh_favorites_window(self) -> None:
        if self._favorites_tree is None:
            return
        selection = self._favorites_tree.selection()
        selected_index = (
            self._favorites_tree.index(selection[0]) if selection else 0
        )
        children = self._favorites_tree.get_children()
        if children:
            self._favorites_tree.delete(*children)
        entries = self.favorites.entries
        for index, entry in enumerate(entries):
            values = (
                self._entry_word(entry),
                entry.pinyin,
                ", ".join(entry.part_of_speech) or "—",
                entry.translations[0] if entry.translations else "",
            )
            self._favorites_tree.insert(
                "",
                "end",
                values=values,
                tags=("evenrow",) if index % 2 else ("oddrow",),
            )
        if self._favorites_count_var is not None:
            count = len(entries)
            label = "Vokabel" if count == 1 else "Vokabeln"
            self._favorites_count_var.set(f"{count} {label} gespeichert")
        if entries:
            index = max(0, min(selected_index, len(entries) - 1))
            item = self._favorites_tree.get_children()[index]
            self._favorites_tree.selection_set(item)
            self._favorites_tree.focus(item)
            self._favorites_tree.see(item)
        for button in (self._favorites_open_button, self._favorites_remove_button):
            if button is not None:
                button.configure(state="normal" if entries else "disabled")

    def _selected_favorite_entry(self) -> Entry | None:
        if self._favorites_tree is None:
            return None
        selection = self._favorites_tree.selection()
        if not selection:
            return None
        index = self._favorites_tree.index(selection[0])
        entries = self.favorites.entries
        if not 0 <= index < len(entries):
            return None
        return entries[index]

    def _open_favorite_entry(self, _event=None) -> None:
        entry = self._selected_favorite_entry()
        if entry is None:
            return
        self._close_favorites()
        if self._hsk_list_window is not None:
            self._close_hsk_lists()
        self.search_word(entry.simplified)

    def _toggle_favorite_entry(self, _event=None) -> str:
        entry = self._selected_favorite_entry()
        if entry is not None:
            self._toggle_favorite(entry)
        return "break"

    def _close_favorites(self) -> None:
        if self._favorites_window is not None:
            self._favorites_window.destroy()
        self._favorites_window = None
        self._favorites_tree = None
        self._favorites_count_var = None
        self._favorites_open_button = None
        self._favorites_remove_button = None

    def _toggle_script_mode(self) -> None:
        self.traditional_mode = not self.traditional_mode
        self.script_button.configure(text="繁" if self.traditional_mode else "简")
        for button, entry in self.example_buttons:
            button.configure(text=self._entry_word(entry))
        if self._hsk_list_window is not None:
            self._update_hsk_list()
        if self._sentence_view_visible and self._sentence_source:
            self._show_sentence(self._sentence_source, record_history=False)
        elif self.current_entry is not None:
            self.search_var.set(self._entry_word(self.current_entry))
            self._show_entry(self.current_entry, record_history=False)
        else:
            self._show_welcome()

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
            self._show_error("Bitte gib ein Wort, Pinyin oder einen chinesischen Satz ein.")
            return
        if self.dictionary.is_sentence(query):
            self._show_sentence(query)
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
    try:
        root.attributes("-fullscreen", True)
    except tk.TclError:
        pass
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
