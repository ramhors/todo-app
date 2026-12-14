import random
import tkinter as tk
from tkinter import messagebox

from database import (
    adjust_contestant_score,
    create_contestants_table,
    create_event,
    delete_all_contestants,
    delete_contestant,
    get_contestants,
    insert_contestant,
    list_titled_events,
    reset_contestant_scores,
    set_event_places,
    set_event_title,
)

POINTS = 5
SECOND_TRY_POINTS = 3
WINNER_PLACES = 3
PAGE_BG = "#1a1a2e"
PANEL_BG = "#16213e"
CARD_BG = "#0f3460"
TEXT = "#eef5db"
MUTED = "#8aa0b8"
ACCENT = "#00d9ff"
CORRECT_BG = "#2e8b2e"
WRONG_BG = "#c0392b"
SECOND_BG = "#1a7f8c"
EXTRA_BG = "#e08a00"
MINUS_EXTRA_BG = "#a8431a"
SKIP_BG = "#3d6d8c"
DANGER_BG = "#8b3a3a"
TOTAL_BG = "#ffffff"
TOTAL_FG = "#ff0000"
LIGHT_SIZE = 22
ARROW_WIDTH = 46
ARROW_HEIGHT = 22
LIGHT_GREEN = "#2ee56a"
LIGHT_GREEN_EDGE = "#eaffea"
LIGHT_RED = "#ff2a2a"
LIGHT_RED_DIM = "#6a1a22"
LIGHT_RED_EDGE = "#ffc9c9"
TURN_BLINK_MS = 500


def snapshot_scoreboard(screen):
    """Copy the round in progress so it can move to another window."""
    return {
        "roster": {cid: dict(person) for cid, person in screen.roster.items()},
        "groups": [list(group) for group in screen.groups],
        "answered": dict(screen.answered),
        "round_number": screen.round_number,
        "questions_limit": screen.questions_limit,
        "group_size": screen.group_size,
        "last_action": screen.last_action,
        "group_size_choice": screen.group_size_var.get(),
        "questions_choice": screen.questions_var.get(),
        "name_draft": screen.name_entry.get(),
        "group_index": screen.group_index,
        "turn_index": dict(getattr(screen, "turn_index", {}) or {}),
        "playoff_active": bool(getattr(screen, "playoff_active", False)),
        "playoff_locked": list(getattr(screen, "playoff_locked", []) or []),
        "playoff_field": list(getattr(screen, "playoff_field", []) or []),
        "playoff_scores": dict(getattr(screen, "playoff_scores", {}) or {}),
        "playoff_tail": list(getattr(screen, "playoff_tail", []) or []),
        "winners": list(getattr(screen, "winners", []) or []),
        "winner_picker_open": bool(getattr(screen, "winner_picker_open", False)),
        "winner_checked": list(getattr(screen, "winner_checked", []) or []),
        "event_id": screen.event_id,
        "event_title": screen.event_title,
        "title_draft": screen.event_title_entry.get(),
    }


def restore_scoreboard(screen, snap):
    """Put a copied round back onto a scoreboard."""
    screen.roster = {cid: dict(person) for cid, person in snap["roster"].items()}
    screen.groups = [list(group) for group in snap["groups"]]
    screen.answered = dict(snap["answered"])
    screen.round_number = snap["round_number"]
    screen.questions_limit = snap["questions_limit"]
    screen.group_size = snap["group_size"]
    screen.last_action = snap["last_action"]
    screen.group_size_var.set(snap["group_size_choice"])
    screen.questions_var.set(snap["questions_choice"])
    screen.name_entry.delete(0, tk.END)
    if snap["name_draft"]:
        screen.name_entry.insert(0, snap["name_draft"])
    screen.group_index = snap.get("group_index", 0)
    screen.turn_index = dict(snap.get("turn_index", {}))
    screen.playoff_active = bool(snap.get("playoff_active", False))
    screen.playoff_locked = list(snap.get("playoff_locked", []))
    screen.playoff_field = list(snap.get("playoff_field", []))
    screen.playoff_scores = dict(snap.get("playoff_scores", {}))
    screen.playoff_tail = list(snap.get("playoff_tail", []))
    screen.winners = list(snap.get("winners", []))
    screen.winner_picker_open = bool(snap.get("winner_picker_open", False))
    screen.winner_checked = list(snap.get("winner_checked", []))
    screen.event_id = snap.get("event_id")
    screen.event_title = snap.get("event_title")
    screen.event_title_entry.delete(0, tk.END)
    draft = snap.get("title_draft")
    if draft:
        screen.event_title_entry.insert(0, draft)
    elif screen.event_title:
        screen.event_title_entry.insert(0, screen.event_title)
    _rebuild_event_menu(screen)
    _render_roster(screen)
    _render_groups(screen)


def create_mpifaninana_screen(parent, container, show_main_callback, window_callback=None, in_own_window=False, skip_initial_refresh=False):
    """Contestant registry and group scoring. Totals persist across rounds."""
    screen = tk.Frame(container, bg=PAGE_BG)
    screen.roster = {}
    screen.groups = []
    screen.answered = {}
    screen.round_number = 0
    screen.questions_limit = 5
    screen.group_size = 2
    screen.last_action = None
    screen.group_index = 0
    screen.turn_index = {}
    screen._light_jobs = {}
    screen.playoff_active = False
    screen.playoff_locked = []
    screen.playoff_field = []
    screen.playoff_scores = {}
    screen.playoff_tail = []
    screen.winners = []
    screen.winner_picker_open = False
    screen.winner_checked = []
    screen.winner_vars = {}
    screen.event_id = None
    screen.event_title = None

    main_frame = tk.Frame(screen, bg=PAGE_BG)
    main_frame.pack(expand=True, fill="both", padx=16, pady=12)

    title_label = tk.Label(
        main_frame,
        text="Contestants",
        font=("Segoe UI", 22, "bold"),
        bg=PAGE_BG,
        fg=ACCENT,
    )
    title_label.pack(anchor="w")

    nav_frame = tk.Frame(main_frame, bg="#1e2a38")
    nav_frame.pack(fill="x", pady=(8, 12))
    nav_inner = tk.Frame(nav_frame, bg="#1e2a38")
    nav_inner.pack(fill="x", pady=8, padx=12)

    if not in_own_window:
        home_btn = tk.Button(
            nav_inner,
            text="HOME",
            font=("Segoe UI", 10, "bold"),
            bg="#1e2a38",
            fg="white",
            activebackground="#2d3a4a",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            padx=15,
            pady=5,
            command=show_main_callback,
        )
        home_btn.pack(side="left", padx=(0, 6))

    active_btn = tk.Button(
        nav_inner,
        text="CONTESTANTS",
        font=("Segoe UI", 10, "bold"),
        bg=ACCENT,
        fg="#1e2a38",
        activebackground="#00b8d4",
        activeforeground="#1e2a38",
        relief="flat",
        padx=15,
        pady=5,
    )
    active_btn.pack(side="left")

    event_btn = tk.Menubutton(
        nav_inner,
        text="EVENT",
        font=("Segoe UI", 10, "bold"),
        bg="#1e2a38",
        fg="white",
        activebackground="#2d3a4a",
        activeforeground="white",
        relief="flat",
        cursor="hand2",
        padx=15,
        pady=5,
        highlightthickness=0,
        borderwidth=0,
        direction="below",
    )
    event_menu = tk.Menu(
        event_btn,
        tearoff=0,
        bg="#16213e",
        fg="#eef5db",
        activebackground="#0f3460",
        activeforeground="#00d9ff",
        font=("Segoe UI", 10),
    )
    event_btn.config(menu=event_menu)
    screen.event_menu = event_menu
    event_btn.pack(side="left", padx=(6, 0))

    settings_btn = tk.Button(
        nav_inner,
        text="SETTINGS",
        font=("Segoe UI", 10, "bold"),
        bg="#1e2a38",
        fg="white",
        activebackground="#2d3a4a",
        activeforeground="white",
        relief="flat",
        cursor="hand2",
        padx=15,
        pady=5,
        command=lambda: _show_settings(screen),
    )
    settings_btn.pack(side="right")

    if window_callback is not None:
        window_text = "Return to main window" if in_own_window else "Open in new window"
        window_btn = tk.Button(
            nav_inner,
            text=window_text,
            font=("Segoe UI", 10, "bold"),
            bg="#ffd166",
            fg="#1a1a2e",
            activebackground="#fcbf49",
            activeforeground="#1a1a2e",
            relief="flat",
            cursor="hand2",
            padx=15,
            pady=5,
            command=window_callback,
        )
        window_btn.pack(side="right")

    title_bar = tk.Frame(main_frame, bg=PAGE_BG)
    title_bar.pack(fill="x", pady=(0, 10))
    tk.Label(
        title_bar,
        text="Event title",
        font=("Segoe UI", 11, "bold"),
        bg=PAGE_BG,
        fg=TEXT,
    ).pack(side="left", padx=(0, 8))
    screen.event_title_entry = tk.Entry(
        title_bar,
        font=("Segoe UI", 12),
        bg="#0f1629",
        fg="#ffffff",
        insertbackground="#ffffff",
        relief="flat",
    )
    screen.event_title_entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 8))
    screen.event_title_entry.bind("<Return>", lambda _event: _save_event_title(screen))
    tk.Button(
        title_bar,
        text="Save title",
        font=("Segoe UI", 10, "bold"),
        bg=ACCENT,
        fg="#1a1a2e",
        activebackground="#00b8d4",
        activeforeground="#1a1a2e",
        relief="flat",
        cursor="hand2",
        padx=14,
        pady=6,
        command=lambda: _save_event_title(screen),
    ).pack(side="left")
    tk.Label(
        main_frame,
        text="Optional. Save a title to keep this competition in the Event list. Without a title, contestants are removed when the app closes.",
        font=("Segoe UI", 9),
        bg=PAGE_BG,
        fg=MUTED,
        wraplength=920,
        justify="left",
    ).pack(anchor="w", pady=(0, 8))

    body = tk.Frame(main_frame, bg=PAGE_BG)
    body.pack(fill="both", expand=True)
    body.grid_columnconfigure(0, minsize=300, weight=0)
    body.grid_columnconfigure(1, weight=1)
    body.grid_rowconfigure(0, weight=1)

    left = tk.Frame(body, bg=PANEL_BG)
    left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

    right = tk.Frame(body, bg=PANEL_BG)
    right.grid(row=0, column=1, sticky="nsew")

    _build_roster_panel(screen, left)
    _build_round_panel(screen, right, parent)

    def refresh():
        create_contestants_table()
        if not _ensure_event(screen):
            return
        _reload_roster(screen)
        _render_roster(screen)
        _render_groups(screen)
        _rebuild_event_menu(screen)

    screen.bind("<Destroy>", lambda _event: _stop_turn_lights(screen), add="+")
    screen.refresh = refresh
    if not skip_initial_refresh:
        screen.refresh()
    return screen


def _build_roster_panel(screen, left):
    header = tk.Frame(left, bg=PANEL_BG)
    header.pack(fill="x", padx=14, pady=(14, 6))
    tk.Label(
        header,
        text="Registered contestants",
        font=("Segoe UI", 13, "bold"),
        bg=PANEL_BG,
        fg=TEXT,
    ).pack(anchor="w")
    tk.Label(
        header,
        text="Names and totals belong to this event.",
        font=("Segoe UI", 9),
        bg=PANEL_BG,
        fg=MUTED,
        wraplength=270,
        justify="left",
    ).pack(anchor="w", pady=(2, 0))

    add_row = tk.Frame(left, bg=PANEL_BG)
    add_row.pack(fill="x", padx=14, pady=(8, 8))
    screen.name_entry = tk.Entry(
        add_row,
        font=("Segoe UI", 12),
        bg="#0f1629",
        fg="#ffffff",
        insertbackground="#ffffff",
        relief="flat",
    )
    screen.name_entry.pack(side="left", fill="x", expand=True, ipady=7, padx=(0, 8))
    screen.name_entry.bind("<Return>", lambda _event: _add_contestant(screen))

    add_btn = tk.Button(
        add_row,
        text="Add",
        font=("Segoe UI", 11, "bold"),
        bg=ACCENT,
        fg="#1a1a2e",
        activebackground="#00b8d4",
        activeforeground="#1a1a2e",
        relief="flat",
        cursor="hand2",
        padx=14,
        pady=6,
        command=lambda: _add_contestant(screen),
    )
    add_btn.pack(side="left")

    screen.roster_inner = _scroll_area(left, PANEL_BG)

    actions = tk.Frame(left, bg=PANEL_BG)
    actions.pack(fill="x", padx=14, pady=12)
    tk.Button(
        actions,
        text="Reset scores",
        font=("Segoe UI", 10, "bold"),
        bg="#6c757d",
        fg="white",
        activebackground="#5a6268",
        activeforeground="white",
        relief="flat",
        cursor="hand2",
        padx=10,
        pady=7,
        command=lambda: _reset_scores(screen),
    ).pack(side="left")
    tk.Button(
        actions,
        text="Delete all",
        font=("Segoe UI", 10, "bold"),
        bg=DANGER_BG,
        fg="white",
        activebackground="#a34848",
        activeforeground="white",
        relief="flat",
        cursor="hand2",
        padx=10,
        pady=7,
        command=lambda: _delete_all(screen),
    ).pack(side="right")


def _show_settings(screen):
    existing = getattr(screen, "settings_window", None)
    if existing is not None:
        try:
            if int(existing.winfo_exists()):
                existing.lift()
                existing.focus_force()
                return
        except tk.TclError:
            pass

    window = tk.Toplevel(screen)
    window.title("Settings")
    window.configure(bg=PANEL_BG)
    window.transient(screen.winfo_toplevel())
    window.resizable(False, False)
    screen.settings_window = window

    tk.Label(
        window,
        text="Settings",
        font=("Segoe UI", 16, "bold"),
        bg=PANEL_BG,
        fg=ACCENT,
    ).pack(anchor="w", padx=18, pady=(16, 8))

    notes = (
        "A new round shuffles everyone into new groups and starts another set of questions. The total for each person stays.",
        "PASS uses one question and scores nothing. 2ND TRY adds 3 when they miss the first attempt and get it on the second. +EXTRA adds 5 for answering a passed question. -EXTRA subtracts 5 when someone else tries that question and is also wrong. Neither extra changes the question count or whose turn it is.",
        "The green light marks whose turn it is, and only that row's buttons work. CORRECT, WRONG, 2ND TRY, and PASS move the light to the next name and turn its buttons on. +EXTRA and -EXTRA keep the same contestant.",
        "After a finished round, Pick winners ranks the top 3. If a tied score fits in the places left, those names stay in and a tie-break only decides their order. The next tied score plays for the places still open. Tie-break points stay off the main total. After that round, Name these winners, then Save winners stores the order on this event.",
    )
    for note in notes:
        tk.Label(
            window,
            text=note,
            font=("Segoe UI", 11),
            bg=PANEL_BG,
            fg=TEXT,
            wraplength=460,
            justify="left",
        ).pack(anchor="w", padx=18, pady=(0, 10))

    tk.Button(
        window,
        text="Close",
        font=("Segoe UI", 10, "bold"),
        bg=ACCENT,
        fg="#1a1a2e",
        activebackground="#00b8d4",
        activeforeground="#1a1a2e",
        relief="flat",
        cursor="hand2",
        padx=16,
        pady=6,
        command=window.destroy,
    ).pack(anchor="e", padx=18, pady=(4, 16))
    window.bind("<Escape>", lambda _event: window.destroy())
    window.update_idletasks()
    window.geometry("+%d+%d" % (
        screen.winfo_toplevel().winfo_rootx() + 80,
        screen.winfo_toplevel().winfo_rooty() + 80,
    ))
    window.focus_force()


def _build_round_panel(screen, right, parent):
    controls = tk.Frame(right, bg=PANEL_BG)
    controls.pack(fill="x", padx=14, pady=(8, 2))

    screen.round_status = tk.StringVar()
    tk.Label(
        controls,
        textvariable=screen.round_status,
        font=("Segoe UI", 12, "bold"),
        bg=PANEL_BG,
        fg=ACCENT,
        wraplength=560,
        justify="left",
    ).pack(anchor="w")

    options = tk.Frame(controls, bg=PANEL_BG)
    options.pack(fill="x", pady=(8, 0))

    screen.group_size_var = tk.IntVar(value=2)
    screen.questions_var = tk.IntVar(value=5)

    size_box = tk.Frame(options, bg=PANEL_BG)
    size_box.pack(side="left", padx=(0, 18))
    tk.Label(size_box, text="Group by", font=("Segoe UI", 10, "bold"), bg=PANEL_BG, fg=TEXT).pack(side="left", padx=(0, 6))
    for value, label in ((1, "1"), (2, "2"), (3, "3"), (4, "4")):
        tk.Radiobutton(
            size_box,
            text=label,
            variable=screen.group_size_var,
            value=value,
            font=("Segoe UI", 11),
            bg=PANEL_BG,
            fg=TEXT,
            selectcolor="#0f1629",
            activebackground=PANEL_BG,
            activeforeground=ACCENT,
        ).pack(side="left")

    question_box = tk.Frame(options, bg=PANEL_BG)
    question_box.pack(side="left")
    tk.Label(
        question_box,
        text="Questions each",
        font=("Segoe UI", 10, "bold"),
        bg=PANEL_BG,
        fg=TEXT,
    ).pack(side="left", padx=(0, 6))
    for value in (5, 6):
        tk.Radiobutton(
            question_box,
            text=str(value),
            variable=screen.questions_var,
            value=value,
            font=("Segoe UI", 11),
            bg=PANEL_BG,
            fg=TEXT,
            selectcolor="#0f1629",
            activebackground=PANEL_BG,
            activeforeground=ACCENT,
        ).pack(side="left")

    button_row = tk.Frame(controls, bg=PANEL_BG)
    button_row.pack(fill="x", pady=(10, 0))
    tk.Button(
        button_row,
        text="New round — randomize",
        font=("Segoe UI", 11, "bold"),
        bg=ACCENT,
        fg="#1a1a2e",
        activebackground="#00b8d4",
        activeforeground="#1a1a2e",
        relief="flat",
        cursor="hand2",
        padx=14,
        pady=7,
        command=lambda: _start_new_round(screen),
    ).pack(side="left")

    screen.undo_btn = tk.Button(
        button_row,
        text="Undo last mark",
        font=("Segoe UI", 10, "bold"),
        bg="#6c757d",
        fg="white",
        activebackground="#5a6268",
        activeforeground="white",
        relief="flat",
        cursor="hand2",
        padx=12,
        pady=7,
        command=lambda: _undo_last(screen),
    )
    screen.undo_btn.pack(side="left", padx=(8, 0))

    tk.Button(
        button_row,
        text="Pick winners",
        font=("Segoe UI", 11, "bold"),
        bg="#ffd166",
        fg="#1a1a2e",
        activebackground="#fcbf49",
        activeforeground="#1a1a2e",
        relief="flat",
        cursor="hand2",
        padx=14,
        pady=7,
        command=lambda: _open_winner_picker(screen),
    ).pack(side="left", padx=(8, 0))

    screen.winner_banner = tk.Frame(controls, bg=PANEL_BG)
    screen.winner_banner.pack(fill="x", pady=(8, 0))

    screen.groups_canvas = None
    screen.groups_inner = _scroll_area(right, PANEL_BG, canvas_attr="_groups_canvas_widget")
    screen.bind("<Unmap>", lambda _event: parent.unbind_all("<MouseWheel>"))


def _scroll_area(parent, bg, canvas_attr=None):
    holder = tk.Frame(parent, bg=bg)
    holder.pack(fill="both", expand=True, padx=10, pady=(4, 4))
    canvas = tk.Canvas(holder, bg=bg, highlightthickness=0)
    scrollbar = tk.Scrollbar(holder, orient="vertical", command=canvas.yview)
    inner = tk.Frame(canvas, bg=bg)
    window_id = canvas.create_window((0, 0), window=inner, anchor="nw")

    def _on_inner(_event):
        canvas.configure(scrollregion=canvas.bbox("all"))

    def _on_canvas(event):
        canvas.itemconfig(window_id, width=event.width)

    def _on_wheel(event):
        if canvas.winfo_exists():
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    inner.bind("<Configure>", _on_inner)
    canvas.bind("<Configure>", _on_canvas)
    canvas.bind("<Enter>", lambda _event: canvas.bind_all("<MouseWheel>", _on_wheel))
    canvas.bind("<Leave>", lambda _event: canvas.unbind_all("<MouseWheel>"))
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    canvas.configure(yscrollcommand=scrollbar.set)
    inner._canvas = canvas
    if canvas_attr:
        setattr(parent, canvas_attr, canvas)
    return inner


def _reload_roster(screen):
    if not screen.event_id:
        screen.roster = {}
        screen.groups = []
        _reset_winner_state(screen)
        return
    rows = get_contestants(screen.event_id)
    if rows is None:
        return
    screen.roster = {
        row[0]: {"name": row[1], "score": row[2], "place": row[3]}
        for row in rows
    }
    alive = set(screen.roster)
    screen.groups = [
        [cid for cid in group if cid in alive]
        for group in screen.groups
    ]
    screen.groups = [group for group in screen.groups if group]
    for cid in list(screen.answered):
        if cid not in alive:
            del screen.answered[cid]
    if screen.last_action and screen.last_action[0] not in alive:
        screen.last_action = None
    if not screen.roster:
        screen.groups = []
        screen.answered = {}
        screen.round_number = 0
        screen.last_action = None
        _reset_winner_state(screen)
        return
    _prune_winner_state(screen)


def _render_roster(screen):
    for child in screen.roster_inner.winfo_children():
        child.destroy()

    if not screen.roster:
        tk.Label(
            screen.roster_inner,
            text="No contestants yet.",
            font=("Segoe UI", 11),
            bg=PANEL_BG,
            fg=MUTED,
        ).pack(anchor="w", padx=6, pady=8)
        return

    places = _winner_places(screen)

    def roster_key(item):
        cid, person = item
        winner_rank = places.get(cid, 1000)
        return (winner_rank, -person["score"], person["name"].lower(), cid)

    ordered = sorted(screen.roster.items(), key=roster_key)
    for cid, person in ordered:
        row = tk.Frame(screen.roster_inner, bg="#0f1629")
        row.pack(fill="x", pady=3, padx=4)
        name = person["name"]
        if cid in places:
            name = f"{places[cid]}. {name}"
        tk.Label(
            row,
            text=name,
            font=("Segoe UI", 11),
            bg="#0f1629",
            fg=TEXT,
            anchor="w",
            wraplength=180,
            justify="left",
        ).pack(side="left", fill="x", expand=True, padx=(8, 6), pady=6)
        tk.Label(
            row,
            text=str(person["score"]),
            font=("Segoe UI", 11, "bold"),
            bg="#0f1629",
            fg=ACCENT,
            width=5,
            anchor="e",
        ).pack(side="left", padx=(0, 6))
        tk.Button(
            row,
            text="Delete",
            font=("Segoe UI", 9, "bold"),
            bg=DANGER_BG,
            fg="white",
            activebackground="#a34848",
            activeforeground="white",
            relief="flat",
            cursor="hand2",
            padx=8,
            pady=3,
            command=lambda contestant_id=cid, name=person["name"]: _delete_one(screen, contestant_id, name),
        ).pack(side="right", padx=6, pady=4)


def _render_groups(screen):
    _stop_turn_lights(screen)
    _sync_winner_line(screen)
    canvas = screen.groups_inner._canvas
    y0 = canvas.yview()[0] if screen.groups else 0
    for child in screen.groups_inner.winfo_children():
        child.destroy()

    if getattr(screen, "winner_picker_open", False):
        _set_round_status(screen)
        _render_winner_picker(screen)
    elif screen.round_number == 0 or not screen.groups:
        screen.round_status.set("No round yet")
        tk.Label(
            screen.groups_inner,
            text="Add contestants, choose a group size of 1, 2, 3, or 4, choose 5 or 6 questions, then start a round.",
            font=("Segoe UI", 11),
            bg=PANEL_BG,
            fg=MUTED,
            wraplength=520,
            justify="left",
        ).pack(anchor="w", padx=8, pady=12)
    else:
        _set_round_status(screen)
        index = _active_group_index(screen)
        _render_group_card(screen, index + 1, screen.groups[index])
        _render_group_pager(screen, index + 1, len(screen.groups))

    screen.undo_btn.config(state="normal" if screen.last_action else "disabled")
    canvas.update_idletasks()
    canvas.yview_moveto(y0)


def _score_button(parent, text, bg, active_bg, enabled, command, gap=4):
    tk.Button(
        parent,
        text=text,
        font=("Segoe UI", 9, "bold"),
        bg=bg if enabled else "#3a3a4a",
        fg="white" if enabled else "#9a9aaa",
        activebackground=active_bg,
        activeforeground="white",
        relief="flat",
        cursor="hand2" if enabled else "arrow",
        padx=6,
        pady=4,
        state="normal" if enabled else "disabled",
        command=command,
    ).pack(side="left", padx=(0, gap))


def _turn_map(screen):
    mapping = getattr(screen, "turn_index", None)
    if mapping is None:
        mapping = {}
        screen.turn_index = mapping
    return mapping


def _group_turn_pos(screen, group_pos, count):
    if count <= 0:
        return 0
    pos = _turn_map(screen).get(group_pos, 0)
    if isinstance(pos, int) and 0 <= pos < count:
        return pos
    return 0


def _active_turn_pos(screen, group_pos, visible):
    """Green light stays on the next contestant who still has questions."""
    count = len(visible)
    if count <= 0:
        return 0
    start = _group_turn_pos(screen, group_pos, count)
    for step in range(count):
        idx = (start + step) % count
        if screen.answered.get(visible[idx], 0) < screen.questions_limit:
            if idx != start:
                _turn_map(screen)[group_pos] = idx
            return idx
    return start


def _advance_turn(screen, contestant_id):
    """Move the green light to the next contestant in this group.

    Returns the group position and the turn index from before the move,
    so undo can put the light back. Contestants who already finished
    their questions are skipped.
    """
    group_pos = None
    visible = None
    for pos, group in enumerate(screen.groups):
        if contestant_id in group:
            group_pos = pos
            visible = [cid for cid in group if cid in screen.roster]
            break
    if group_pos is None or not visible:
        return None
    current = _group_turn_pos(screen, group_pos, len(visible))
    nxt = (current + 1) % len(visible)
    for step in range(1, len(visible) + 1):
        idx = (current + step) % len(visible)
        if screen.answered.get(visible[idx], 0) < screen.questions_limit:
            nxt = idx
            break
    _turn_map(screen)[group_pos] = nxt
    return (group_pos, current)


def _stop_turn_lights(screen):
    jobs = getattr(screen, "_light_jobs", None)
    screen._light_jobs = {}
    if not jobs:
        return
    for job in jobs.values():
        try:
            screen.after_cancel(job)
        except tk.TclError:
            pass


def _blink_turn_light(screen, canvas, oval, bright):
    try:
        alive = screen.winfo_exists() and canvas.winfo_exists()
    except tk.TclError:
        return
    if not alive:
        return
    fill = LIGHT_RED if bright else LIGHT_RED_DIM
    edge = LIGHT_RED_EDGE if bright else LIGHT_RED_DIM
    try:
        canvas.itemconfig(oval, fill=fill, outline=edge)
    except tk.TclError:
        return
    job = screen.after(
        TURN_BLINK_MS,
        lambda: _blink_turn_light(screen, canvas, oval, not bright),
    )
    jobs = getattr(screen, "_light_jobs", None)
    if jobs is None:
        jobs = {}
        screen._light_jobs = jobs
    jobs[id(canvas)] = job


def _make_turn_arrow(parent):
    """Green turn-signal arrow pointing right, into the contestant's name."""
    width = ARROW_WIDTH
    height = ARROW_HEIGHT
    canvas = tk.Canvas(
        parent,
        width=width,
        height=height,
        bg=CARD_BG,
        highlightthickness=0,
        bd=0,
    )
    mid = height // 2
    shaft_half = 5
    head_x = 20
    arrow = canvas.create_polygon(
        1, mid - shaft_half,
        head_x, mid - shaft_half,
        head_x, 1,
        width - 1, mid,
        head_x, height - 1,
        head_x, mid + shaft_half,
        1, mid + shaft_half,
        fill=LIGHT_GREEN,
        outline="",
    )
    return canvas, arrow


def _make_turn_light(parent, active):
    if active:
        return _make_turn_arrow(parent)
    size = LIGHT_SIZE
    canvas = tk.Canvas(
        parent,
        width=size,
        height=size,
        bg=CARD_BG,
        highlightthickness=0,
        bd=0,
    )
    inset = 2
    fill, edge = LIGHT_RED, LIGHT_RED_EDGE
    oval = canvas.create_oval(
        inset,
        inset,
        size - inset,
        size - inset,
        fill=fill,
        outline=edge,
        width=2,
    )
    return canvas, oval


def _render_group_card(screen, index, group):
    card = tk.Frame(screen.groups_inner, bg=CARD_BG)
    card.pack(fill="x", padx=6, pady=6)
    title = f"Group {index}"
    if len(group) < screen.group_size:
        title += "   ·   smaller group"
    tk.Label(
        card,
        text=title,
        font=("Segoe UI", 12, "bold"),
        bg=CARD_BG,
        fg=ACCENT,
    ).pack(anchor="w", padx=12, pady=(8, 4))

    group_pos = index - 1
    visible = [cid for cid in group if cid in screen.roster]
    turn_pos = _active_turn_pos(screen, group_pos, visible)
    light_gap = 8
    name_nudge = 10

    for pos, cid in enumerate(visible):
        person = screen.roster[cid]
        answered = screen.answered.get(cid, 0)
        done = answered >= screen.questions_limit
        is_turn = pos == turn_pos and not done
        block = tk.Frame(card, bg=CARD_BG)
        block.pack(fill="x", padx=(18, 8), pady=3)

        row = tk.Frame(block, bg=CARD_BG)
        row.pack(fill="x")

        identity = tk.Frame(row, bg=CARD_BG)
        identity.pack(side="left", padx=(0, 6))
        if is_turn:
            tk.Label(
                identity,
                text="It's your turn",
                font=("Segoe UI", 8, "bold"),
                bg=CARD_BG,
                fg="#b8ffcf",
                anchor="w",
            ).grid(row=0, column=1, sticky="w", padx=(name_nudge, 0))

        light, oval = _make_turn_light(identity, is_turn)
        light.grid(
            row=1,
            column=0,
            padx=(0, 0 if is_turn else light_gap),
            sticky="w",
        )
        if not is_turn:
            _blink_turn_light(screen, light, oval, True)

        tk.Label(
            identity,
            text=person["name"],
            font=("Segoe UI", 18, "bold"),
            bg=CARD_BG,
            fg=TEXT,
            anchor="w",
            width=9,
        ).grid(row=1, column=1, sticky="w", padx=(name_nudge, 0))

        _score_button(
            row, "CORRECT", CORRECT_BG, "#228b22", is_turn,
            lambda contestant_id=cid: _mark(screen, contestant_id, POINTS),
        )
        _score_button(
            row, "WRONG", WRONG_BG, "#a93226", is_turn,
            lambda contestant_id=cid: _mark(screen, contestant_id, -POINTS),
        )
        _score_button(
            row, "2ND TRY", SECOND_BG, "#146570", is_turn,
            lambda contestant_id=cid: _mark(screen, contestant_id, SECOND_TRY_POINTS),
        )
        _score_button(
            row, "+EXTRA", EXTRA_BG, "#c67600", is_turn,
            lambda contestant_id=cid: _mark(screen, contestant_id, POINTS, consumes=False),
        )
        _score_button(
            row, "-EXTRA", MINUS_EXTRA_BG, "#8a3514", is_turn,
            lambda contestant_id=cid: _mark(screen, contestant_id, -POINTS, consumes=False),
        )
        _score_button(
            row, "PASS", SKIP_BG, "#2f5870", is_turn,
            lambda contestant_id=cid: _mark(screen, contestant_id, 0),
            gap=6,
        )

        total_chip = tk.Frame(row, bg=TOTAL_BG)
        total_chip.pack(side="left", padx=(0, 4))
        if getattr(screen, "playoff_active", False):
            playoff_top = tk.Frame(total_chip, bg=TOTAL_BG)
            playoff_top.pack(fill="x")
            tk.Label(
                playoff_top,
                text="Tie-break",
                font=("Segoe UI", 11, "bold"),
                bg=TOTAL_BG,
                fg=TOTAL_FG,
            ).pack(side="left", padx=(8, 4), pady=(4, 0))
            tk.Label(
                playoff_top,
                text=str(screen.playoff_scores.get(cid, 0)),
                font=("Segoe UI", 26, "bold"),
                bg=TOTAL_BG,
                fg=TOTAL_FG,
            ).pack(side="left", padx=(0, 10), pady=(2, 0))
            tk.Label(
                total_chip,
                text=f"Total {person['score']}",
                font=("Segoe UI", 9, "bold"),
                bg=TOTAL_BG,
                fg="#7a1f1f",
            ).pack(anchor="w", padx=8, pady=(0, 4))
        else:
            tk.Label(
                total_chip,
                text="Total",
                font=("Segoe UI", 11, "bold"),
                bg=TOTAL_BG,
                fg=TOTAL_FG,
            ).pack(side="left", padx=(8, 4), pady=4)
            tk.Label(
                total_chip,
                text=str(person["score"]),
                font=("Segoe UI", 26, "bold"),
                bg=TOTAL_BG,
                fg=TOTAL_FG,
            ).pack(side="left", padx=(0, 10), pady=2)

        progress_color = "#7dcea0" if done else TEXT
        tk.Label(
            row,
            text=f"{answered}/{screen.questions_limit}",
            font=("Segoe UI", 11),
            bg=CARD_BG,
            fg=progress_color,
        ).pack(side="left", padx=(2, 4))

    tk.Frame(card, bg=CARD_BG, height=8).pack()


def _render_group_pager(screen, index, total):
    bar = tk.Frame(screen.groups_inner, bg=PANEL_BG)
    bar.pack(fill="x", pady=(12, 16))
    inner = tk.Frame(bar, bg=PANEL_BG)
    inner.pack()

    prev_state = "normal" if index > 1 else "disabled"
    next_state = "normal" if index < total else "disabled"

    tk.Button(
        inner,
        text="◀  Previous",
        font=("Segoe UI", 12, "bold"),
        bg=ACCENT if prev_state == "normal" else "#3a3a4a",
        fg="#1a1a2e" if prev_state == "normal" else "#9a9aaa",
        activebackground="#00b8d4",
        activeforeground="#1a1a2e",
        relief="flat",
        cursor="hand2" if prev_state == "normal" else "arrow",
        padx=16,
        pady=8,
        state=prev_state,
        command=lambda: _step_group(screen, -1),
    ).pack(side="left", padx=(0, 18))

    tk.Label(
        inner,
        text=f"{index}/{total}",
        font=("Segoe UI", 22, "bold"),
        bg=PANEL_BG,
        fg=TEXT,
        width=6,
    ).pack(side="left")

    tk.Button(
        inner,
        text="Next  ▶",
        font=("Segoe UI", 12, "bold"),
        bg=ACCENT if next_state == "normal" else "#3a3a4a",
        fg="#1a1a2e" if next_state == "normal" else "#9a9aaa",
        activebackground="#00b8d4",
        activeforeground="#1a1a2e",
        relief="flat",
        cursor="hand2" if next_state == "normal" else "arrow",
        padx=16,
        pady=8,
        state=next_state,
        command=lambda: _step_group(screen, 1),
    ).pack(side="left", padx=(18, 0))


def _active_group_index(screen):
    total = len(screen.groups)
    if total == 0:
        screen.group_index = 0
        return 0
    if screen.group_index >= total:
        screen.group_index = total - 1
    if screen.group_index < 0:
        screen.group_index = 0
    return screen.group_index


def _step_group(screen, delta):
    total = len(screen.groups)
    if total == 0:
        return
    nxt = screen.group_index + delta
    if nxt < 0 or nxt >= total:
        return
    screen.group_index = nxt
    _render_groups(screen)
    screen.groups_inner._canvas.yview_moveto(0)


def _ensure_event(screen):
    if screen.event_id:
        return True
    ok, result = create_event()
    if not ok:
        messagebox.showerror("Event", result, parent=screen.winfo_toplevel())
        return False
    screen.event_id = result
    screen.event_title = None
    _sync_title_entry(screen)
    return True


def _sync_title_entry(screen):
    screen.event_title_entry.delete(0, tk.END)
    if screen.event_title:
        screen.event_title_entry.insert(0, screen.event_title)


def _rebuild_event_menu(screen):
    menu = screen.event_menu
    last = menu.index("end")
    if last is not None:
        menu.delete(0, last)
    events = list_titled_events() or []
    for event_id, title in events:
        menu.add_command(
            label=title,
            command=lambda chosen_id=event_id, chosen_title=title: _open_event(screen, chosen_id, chosen_title),
        )
    if events:
        menu.add_separator()
    menu.add_command(label="New Event", command=lambda: _start_new_event(screen))


def _save_event_title(screen):
    if not _ensure_event(screen):
        return False
    ok, result = set_event_title(screen.event_id, screen.event_title_entry.get())
    if not ok:
        messagebox.showwarning("Event title", result, parent=screen.winfo_toplevel())
        return False
    screen.event_title = result
    _sync_title_entry(screen)
    _rebuild_event_menu(screen)
    return True


def event_is_unsaved(screen):
    """True when closing would drop a title or contestants that are not saved yet."""
    if screen is None or not hasattr(screen, "event_title_entry"):
        return False
    try:
        if not int(screen.event_title_entry.winfo_exists()):
            return False
        draft = screen.event_title_entry.get().strip()
    except tk.TclError:
        return False
    saved = (getattr(screen, "event_title", None) or "").strip()
    has_people = bool(getattr(screen, "roster", None))
    if draft != saved:
        return True
    return has_people and not saved


def confirm_close(screen, parent):
    """Ask before closing an unsaved event.

    Returns "close" when the app may quit, "stay" when the window should remain,
    and "edit" when the user still needs to finish the title.
    """
    if not event_is_unsaved(screen):
        return "close"
    answer = messagebox.askyesnocancel(
        "Save event?",
        "This event is not saved yet.\n\n"
        "Save it before closing?\n\n"
        "Yes saves the title and closes.\n"
        "No closes without saving.\n"
        "Cancel leaves the window open.",
        parent=parent,
    )
    if answer is None:
        return "stay"
    if not answer:
        return "close"
    draft = screen.event_title_entry.get().strip()
    if not draft:
        messagebox.showwarning(
            "Event title",
            "Enter a title to keep this event. The window will stay open.",
            parent=parent,
        )
        return "edit"
    if _save_event_title(screen):
        return "close"
    return "edit"


def _confirm_leave_untitled(screen):
    if screen.event_title or not screen.roster:
        return True
    return messagebox.askyesno(
        "Event has no title",
        "This event has no title.\n\n"
        "These contestants are deleted when you close the app, and this event will not appear in the Event list.\n\n"
        "Leave this event anyway?",
        parent=screen.winfo_toplevel(),
    )


def _clear_round(screen):
    screen.groups = []
    screen.answered = {}
    screen.round_number = 0
    screen.last_action = None
    screen.group_index = 0
    screen.turn_index = {}
    _reset_winner_state(screen)


def _show_event(screen):
    _sync_title_entry(screen)
    _reload_roster(screen)
    _render_roster(screen)
    _render_groups(screen)
    _rebuild_event_menu(screen)


def _start_new_event(screen):
    if not screen.event_title and not screen.roster:
        _clear_round(screen)
        _show_event(screen)
        return
    if not _confirm_leave_untitled(screen):
        return
    ok, result = create_event()
    if not ok:
        messagebox.showerror("Event", result, parent=screen.winfo_toplevel())
        return
    screen.event_id = result
    screen.event_title = None
    _clear_round(screen)
    _show_event(screen)


def _open_event(screen, event_id, title):
    if event_id == screen.event_id:
        return
    if not _confirm_leave_untitled(screen):
        return
    rows = get_contestants(event_id)
    if rows is None:
        messagebox.showerror("Event", "Could not open that event.", parent=screen.winfo_toplevel())
        return
    screen.event_id = event_id
    screen.event_title = title
    _clear_round(screen)
    _show_event(screen)


def _add_contestant(screen):
    if not _ensure_event(screen):
        return
    name = screen.name_entry.get()
    ok, result = insert_contestant(name, screen.event_id)
    if not ok:
        messagebox.showwarning("Contestant", result, parent=screen.winfo_toplevel())
        return
    screen.name_entry.delete(0, tk.END)
    _reload_roster(screen)
    _render_roster(screen)
    if screen.round_number:
        messagebox.showinfo(
            "Contestant added",
            f"{name.strip()} is saved. They join the groups on the next round.",
            parent=screen.winfo_toplevel(),
        )


def _delete_one(screen, contestant_id, name):
    if not messagebox.askyesno("Delete contestant", f"Delete {name} and their score?", parent=screen.winfo_toplevel()):
        return
    ok, message = delete_contestant(contestant_id)
    if not ok:
        messagebox.showerror("Delete contestant", message, parent=screen.winfo_toplevel())
        return
    _reload_roster(screen)
    _render_roster(screen)
    _render_groups(screen)


def _delete_all(screen):
    if not screen.roster:
        messagebox.showinfo("Delete all", "There are no contestants to delete.", parent=screen.winfo_toplevel())
        return
    if not messagebox.askyesno(
        "Delete all contestants",
        "Delete every contestant in this event and their scores?\n\nUse this to clear a trial.",
        parent=screen.winfo_toplevel(),
    ):
        return
    ok, message = delete_all_contestants(screen.event_id)
    if not ok:
        messagebox.showerror("Delete all", message, parent=screen.winfo_toplevel())
        return
    screen.groups = []
    screen.answered = {}
    screen.round_number = 0
    screen.last_action = None
    screen.turn_index = {}
    _reset_winner_state(screen)
    _reload_roster(screen)
    _render_roster(screen)
    _render_groups(screen)


def _reset_scores(screen):
    if not screen.roster:
        messagebox.showinfo("Reset scores", "There are no contestants yet.", parent=screen.winfo_toplevel())
        return
    if not messagebox.askyesno(
        "Reset scores",
        "Set every total back to 0 and clear the current groups?\n\n"
        "Names stay registered. Use this after a trial, before the real contest.",
        parent=screen.winfo_toplevel(),
    ):
        return
    ok, message = reset_contestant_scores(screen.event_id)
    if not ok:
        messagebox.showerror("Reset scores", message, parent=screen.winfo_toplevel())
        return
    screen.groups = []
    screen.answered = {}
    screen.round_number = 0
    screen.last_action = None
    screen.turn_index = {}
    _reset_winner_state(screen)
    _reload_roster(screen)
    _render_roster(screen)
    _render_groups(screen)


def _reset_winner_state(screen):
    screen.playoff_active = False
    screen.playoff_locked = []
    screen.playoff_field = []
    screen.playoff_scores = {}
    screen.playoff_tail = []
    screen.winners = []
    screen.winner_picker_open = False
    screen.winner_checked = []
    screen.winner_vars = {}


def _prune_winner_state(screen):
    alive = set(screen.roster)
    screen.playoff_locked = [cid for cid in screen.playoff_locked if cid in alive]
    screen.playoff_field = [cid for cid in screen.playoff_field if cid in alive]
    screen.playoff_scores = {
        cid: score for cid, score in screen.playoff_scores.items() if cid in alive
    }
    screen.playoff_tail = [cid for cid in getattr(screen, "playoff_tail", []) if cid in alive]
    screen.winner_checked = [cid for cid in screen.winner_checked if cid in alive]
    screen.winners = [cid for cid in screen.winners if cid in alive]
    before = list(screen.winners)
    screen.winners = [cid for cid in before if cid in alive]
    if len(screen.winners) != len(before):
        screen.winners = []
    if screen.playoff_active and not screen.playoff_field:
        screen.playoff_active = False


def _winner_places(screen):
    """Places to show: the pick from this session, or the places saved on the event."""
    winners = getattr(screen, "winners", []) or []
    if winners:
        return {cid: index + 1 for index, cid in enumerate(winners)}
    if screen.round_number or getattr(screen, "playoff_active", False):
        return {}
    stored = [
        (person["place"], cid)
        for cid, person in screen.roster.items()
        if person.get("place")
    ]
    stored.sort()
    return {cid: place for place, cid in stored}


def _sync_winner_line(screen):
    banner = getattr(screen, "winner_banner", None)
    if banner is None:
        return
    for child in banner.winfo_children():
        child.destroy()
    names = []
    for cid, place in sorted(_winner_places(screen).items(), key=lambda item: item[1]):
        person = screen.roster.get(cid)
        if person:
            names.append(f"{place}. {person['name']}")
    if not names:
        return
    row = tk.Frame(banner, bg=PANEL_BG)
    row.pack(fill="x")
    tk.Label(
        row,
        text="Winners: " + ", ".join(names),
        font=("Segoe UI", 14, "bold"),
        bg=PANEL_BG,
        fg="#ffd166",
        anchor="w",
        justify="left",
        wraplength=460,
    ).pack(side="left")
    if _winners_need_save(screen):
        tk.Button(
            row,
            text="Save winners",
            font=("Segoe UI", 10, "bold"),
            bg="#ffd166",
            fg="#1a1a2e",
            activebackground="#e6bc55",
            activeforeground="#1a1a2e",
            relief="flat",
            cursor="hand2",
            padx=12,
            pady=4,
            command=lambda: _store_winners(screen, list(screen.winners)),
        ).pack(side="left", padx=(12, 0))


def _set_round_status(screen):
    if getattr(screen, "playoff_active", False):
        screen.round_status.set(
            f"Tie-break  ·  groups of {screen.group_size}  ·  "
            f"{screen.questions_limit} questions each  ·  main totals stay the same"
        )
        return
    if screen.round_number and screen.groups:
        screen.round_status.set(
            f"Round {screen.round_number}  ·  groups of {screen.group_size}  ·  "
            f"{screen.questions_limit} questions each  ·  totals carry over"
        )


def _main_ranking(screen):
    return sorted(
        screen.roster.items(),
        key=lambda item: (-item[1]["score"], item[1]["name"].lower(), item[0]),
    )


def _score_groups(ranked_pairs):
    groups = []
    for cid, score in ranked_pairs:
        if groups and groups[-1][0] == score:
            groups[-1][1].append(cid)
        else:
            groups.append((score, [cid]))
    return groups


def _split_places(ranked_pairs, places):
    """Lock unique scores that fit. The first shared score takes the places left."""
    locked, tie, out = [], [], []
    remaining = places
    for _score, ids in _score_groups(ranked_pairs):
        if tie or remaining <= 0:
            out.extend(ids)
        elif len(ids) == 1:
            locked.extend(ids)
            remaining -= 1
        else:
            tie = list(ids)
    return locked, tie, out, remaining


def _tiebreak_key(screen, cid):
    person = screen.roster[cid]
    return (-screen.playoff_scores.get(cid, 0), person["name"].lower(), cid)


def _ranked_segment(ids, place):
    return {"kind": "ranked", "ids": list(ids), "place": place, "slots": len(ids)}


def _pending_segment(kind, ids, place, slots):
    return {"kind": kind, "ids": list(ids), "place": place, "slots": slots}


def _append_ranked(segments, ids, place):
    if not ids:
        return place
    if segments and segments[-1]["kind"] == "ranked":
        segments[-1]["ids"].extend(ids)
        segments[-1]["slots"] += len(ids)
        return place + len(ids)
    segments.append(_ranked_segment(ids, place))
    return place + len(ids)


def _extend_segments(segments, extra):
    for segment in extra:
        if segment["kind"] == "ranked":
            _append_ranked(segments, segment["ids"], segment["place"])
        else:
            segments.append(segment)


def _resolve_group(screen, ids, kind, slots, place):
    """Split one tied score into ranked places, a remaining tie, and people out."""
    id_set = set(ids)
    leaders = [cid for cid in screen.playoff_locked if cid in id_set]
    tail = [cid for cid in getattr(screen, "playoff_tail", []) if cid in id_set]
    reserved = set(leaders) | set(tail)
    rest = [cid for cid in ids if cid not in reserved]
    touched = bool(reserved) or bool(set(screen.playoff_field) & id_set) or any(
        cid in screen.playoff_scores for cid in ids
    )
    if not touched:
        return [_pending_segment(kind, ids, place, slots)], []

    segments = []
    dropped = []
    place = _append_ranked(segments, leaders, place)
    scored = [cid for cid in rest if cid in screen.playoff_scores]
    idle = [cid for cid in rest if cid not in screen.playoff_scores]
    scored.sort(key=lambda cid: _tiebreak_key(screen, cid))

    if kind == "order":
        for _score, group_ids in _score_groups([(cid, screen.playoff_scores.get(cid, 0)) for cid in scored]):
            if len(group_ids) == 1:
                place = _append_ranked(segments, group_ids, place)
            else:
                segments.append(_pending_segment("order", group_ids, place, len(group_ids)))
                place += len(group_ids)
        if len(idle) == 1:
            place = _append_ranked(segments, idle, place)
        elif len(idle) > 1:
            segments.append(_pending_segment("order", idle, place, len(idle)))
            place += len(idle)
        place = _append_ranked(segments, tail, place)
        return segments, dropped

    slots_left = max(0, slots - len(leaders))
    taken, still, below, slots_after = _split_places(
        [(cid, screen.playoff_scores.get(cid, 0)) for cid in scored],
        slots_left,
    )
    place = _append_ranked(segments, taken, place)
    if still:
        segments.append(_pending_segment("cutoff", still, place, slots_after))
    dropped.extend(below)
    dropped.extend(idle)
    if tail:
        room = slots_left - len(taken) - (slots_after if still else 0)
        if room > 0:
            _append_ranked(segments, tail[:room], place)
            dropped.extend(tail[room:])
        else:
            dropped.extend(tail)
    return segments, dropped


def _winner_breakdown(screen):
    """Clear places stay ranked. A tie that fits only sorts itself. The next tie fills what is left."""
    ranking = _main_ranking(screen)
    pairs = [(cid, person["score"]) for cid, person in ranking]
    target = min(WINNER_PLACES, len(pairs))
    segments = []
    out = []
    remaining = target
    cutoff = False
    for _score, ids in _score_groups(pairs):
        if cutoff or remaining <= 0:
            out.extend(ids)
            continue
        place = target - remaining + 1
        if len(ids) == 1:
            _append_ranked(segments, ids, place)
            remaining -= 1
            continue
        if len(ids) <= remaining:
            group_segments, _dropped = _resolve_group(screen, ids, "order", len(ids), place)
            _extend_segments(segments, group_segments)
            remaining -= len(ids)
            continue
        group_segments, dropped = _resolve_group(screen, ids, "cutoff", remaining, place)
        _extend_segments(segments, group_segments)
        out.extend(dropped)
        cutoff = True
        remaining = 0
    if out:
        segments.append({"kind": "out", "ids": out, "place": 0, "slots": 0})

    locked = []
    ties = []
    for segment in segments:
        if segment["kind"] == "ranked":
            locked.extend(segment["ids"])
        elif segment["kind"] in ("order", "cutoff"):
            ties.append(segment)
    open_slots = 0
    for segment in ties:
        if segment["kind"] == "cutoff":
            open_slots = segment["slots"]
    using = bool(screen.playoff_locked or screen.playoff_field or screen.playoff_scores or getattr(screen, "playoff_tail", []))
    return {
        "segments": segments,
        "locked": locked,
        "ties": ties,
        "tie": [cid for segment in ties for cid in segment["ids"]],
        "out": out,
        "target": target,
        "open_slots": open_slots,
        "using_playoff": using,
    }


def _place_word(place):
    if place == 1:
        return "1st"
    if place == 2:
        return "2nd"
    if place == 3:
        return "3rd"
    return f"{place}th"


def _places_heading(start, slots):
    end = start + max(slots, 1) - 1
    if start == end:
        return f"Tied for {_place_word(start)}"
    words = [_place_word(place) for place in range(start, end + 1)]
    if len(words) == 2:
        return f"Tied for {words[0]} and {words[1]}"
    return "Tied for " + ", ".join(words[:-1]) + f", and {words[-1]}"


def _checked_groups(screen, ties):
    groups = []
    for segment in ties:
        checked = _checked_tie_ids(screen, segment["ids"])
        if checked:
            groups.append((segment, checked))
    return groups


def _person_detail(screen, cid):
    person = screen.roster[cid]
    parts = [f"Total {person['score']}"]
    if cid in screen.playoff_scores or cid in screen.playoff_field:
        parts.append(f"Tie-break {screen.playoff_scores.get(cid, 0)}")
    return "   ·   ".join(parts)


def _checked_tie_ids(screen, tie):
    checked = []
    for cid in tie:
        var = screen.winner_vars.get(cid)
        if var is not None and var.get():
            checked.append(cid)
    return checked


def _names_for(screen, ids):
    return [screen.roster[cid]["name"] for cid in ids if cid in screen.roster]


def _round_ready_for_winners(screen):
    return bool(screen.round_number and screen.groups) and not _round_is_incomplete(screen)


def _open_winner_picker(screen):
    if not screen.roster:
        messagebox.showinfo("Pick winners", "Add contestants first.", parent=screen.winfo_toplevel())
        return
    if not screen.round_number or not screen.groups:
        messagebox.showinfo(
            "Pick winners",
            "Finish a round before picking winners.",
            parent=screen.winfo_toplevel(),
        )
        return
    if _round_is_incomplete(screen):
        messagebox.showinfo(
            "Pick winners",
            "Finish this round before picking winners.",
            parent=screen.winfo_toplevel(),
        )
        return
    screen.winner_picker_open = True
    _render_groups(screen)
    screen.groups_inner._canvas.yview_moveto(0)


def _close_winner_picker(screen):
    screen.winner_picker_open = False
    _render_groups(screen)


def _saved_place_map(screen):
    return {
        cid: person["place"]
        for cid, person in screen.roster.items()
        if person.get("place")
    }


def _winners_need_save(screen):
    """True when the order just chosen is not the order stored on the event."""
    winners = list(getattr(screen, "winners", []) or [])
    if not winners:
        return False
    chosen = {cid: place for place, cid in enumerate(winners, start=1)}
    return _saved_place_map(screen) != chosen


def _store_winners(screen, winners):
    """Ask, then store the chosen order on this event."""
    lines = []
    for place, cid in enumerate(winners, start=1):
        person = screen.roster.get(cid)
        if person:
            lines.append(f"{place}. {person['name']}")
    if not lines:
        return
    title = (getattr(screen, "event_title", None) or "").strip()
    if not title:
        messagebox.showinfo(
            "Save winners",
            "Enter an event title first. Without a title, this event is removed when the app closes.",
            parent=screen.winfo_toplevel(),
        )
        return
    if not messagebox.askyesno(
        "Save winners",
        f"Save this order on {title}?\n\n" + "\n".join(lines),
        parent=screen.winfo_toplevel(),
    ):
        return
    if not screen.event_id:
        messagebox.showwarning(
            "Save winners",
            "This event is not open.",
            parent=screen.winfo_toplevel(),
        )
        return
    ok, message = set_event_places(screen.event_id, winners)
    if not ok:
        messagebox.showerror("Save winners", message, parent=screen.winfo_toplevel())
        return
    for person in screen.roster.values():
        person["place"] = None
    for place, cid in enumerate(winners, start=1):
        if cid in screen.roster:
            screen.roster[cid]["place"] = place
    _render_roster(screen)
    _render_groups(screen)


def _name_winners(screen):
    breakdown = _winner_breakdown(screen)
    if not _round_ready_for_winners(screen):
        messagebox.showinfo(
            "Pick winners",
            "Finish this round before naming winners.",
            parent=screen.winfo_toplevel(),
        )
        return
    order_ties = [segment for segment in breakdown["ties"] if segment["kind"] == "order"]
    cutoffs = [segment for segment in breakdown["ties"] if segment["kind"] == "cutoff"]
    if order_ties:
        heading = _places_heading(order_ties[0]["place"], order_ties[0]["slots"])
        messagebox.showinfo(
            "Pick winners",
            f"{heading}. Those names stay in. Click New round so their tie-break score can rank them.",
            parent=screen.winfo_toplevel(),
        )
        return
    checked = []
    if cutoffs:
        checked = _checked_tie_ids(screen, cutoffs[0]["ids"])
        if len(checked) != cutoffs[0]["slots"]:
            heading = _places_heading(cutoffs[0]["place"], cutoffs[0]["slots"])
            messagebox.showinfo(
                "Pick winners",
                f"Check {cutoffs[0]['slots']} name{'s' if cutoffs[0]['slots'] != 1 else ''} for {heading.replace('Tied for ', '')}, "
                "or click New round so the checked names play it out.",
                parent=screen.winfo_toplevel(),
            )
            return
    winners = list(breakdown["locked"]) + checked
    if len(winners) != breakdown["target"] or not winners:
        return
    screen.winners = winners
    screen.winner_checked = []
    screen.winner_picker_open = False
    _render_roster(screen)
    _render_groups(screen)


def _start_selected_round(screen, selected):
    """Start a tie-break round. Points stay off the main totals."""
    selected = [cid for cid in selected if cid in screen.roster]
    if len(selected) < 2:
        messagebox.showinfo(
            "New round",
            "Check at least two tied names. New round will include only those names.",
            parent=screen.winfo_toplevel(),
        )
        return
    names = ", ".join(_names_for(screen, selected))
    if not messagebox.askyesno(
        "New round",
        f"Start a tie-break round for {names}?\n\n"
        "Everyone else sits out. Main totals stay the same. "
        "This tie-break only ranks this group, and it cannot change places that are already settled.",
        parent=screen.winfo_toplevel(),
    ):
        return
    breakdown = _winner_breakdown(screen)
    selected_set = set(selected)
    leaders = []
    tail = []
    passed = False
    for segment in breakdown["segments"]:
        if segment["kind"] == "out":
            continue
        if set(segment["ids"]) & selected_set:
            passed = True
            if segment["kind"] == "order":
                tail.extend(cid for cid in segment["ids"] if cid not in selected_set)
            continue
        if segment["kind"] != "ranked":
            continue
        if passed:
            tail.extend(segment["ids"])
        else:
            leaders.extend(segment["ids"])
    _reload_roster(screen)
    ids = [cid for cid in selected if cid in screen.roster]
    leaders = [cid for cid in leaders if cid in screen.roster and cid not in ids]
    tail = [cid for cid in tail if cid in screen.roster and cid not in ids and cid not in leaders]
    if len(ids) < 2:
        messagebox.showwarning(
            "New round",
            "Those contestants are no longer available.",
            parent=screen.winfo_toplevel(),
        )
        return
    kept = {cid: screen.playoff_scores.get(cid, 0) for cid in leaders + tail if cid in screen.playoff_scores}
    screen.playoff_active = True
    screen.playoff_locked = leaders
    screen.playoff_tail = tail
    screen.playoff_field = list(ids)
    screen.playoff_scores = kept
    for cid in ids:
        screen.playoff_scores[cid] = 0
    screen.winners = []
    screen.winner_picker_open = False
    screen.winner_checked = []
    screen.winner_vars = {}
    screen.group_size = screen.group_size_var.get()
    screen.questions_limit = screen.questions_var.get()
    random.shuffle(ids)
    size = max(1, screen.group_size)
    screen.groups = [ids[i:i + size] for i in range(0, len(ids), size)]
    screen.answered = {cid: 0 for cid in ids}
    screen.last_action = None
    screen.group_index = 0
    screen.turn_index = {}
    screen.round_number += 1
    _render_roster(screen)
    _render_groups(screen)
    screen.groups_inner._canvas.yview_moveto(0)


def _start_playoff(screen):
    breakdown = _winner_breakdown(screen)
    groups = _checked_groups(screen, breakdown["ties"])
    if len(groups) > 1:
        messagebox.showinfo(
            "New round",
            "Play one tie at a time. Uncheck the other group.",
            parent=screen.winfo_toplevel(),
        )
        return
    if len(groups) == 1:
        _start_selected_round(screen, groups[0][1])
        return
    messagebox.showinfo(
        "New round",
        "Check one tied group, at least two names. Only those names will play.",
        parent=screen.winfo_toplevel(),
    )


def _style_choice_button(button, enabled, bg, fg):
    button.config(
        state="normal" if enabled else "disabled",
        bg=bg if enabled else "#3a3a4a",
        fg=fg if enabled else "#9a9aaa",
        cursor="hand2" if enabled else "arrow",
    )


def _sync_picker_actions(screen, breakdown, hint, name_btn, playoff_btn):
    ready = _round_ready_for_winners(screen)
    groups = _checked_groups(screen, breakdown["ties"])
    screen.winner_checked = [cid for _segment, checked in groups for cid in checked]
    order_left = any(segment["kind"] == "order" for segment in breakdown["ties"])
    cutoffs = [segment for segment in breakdown["ties"] if segment["kind"] == "cutoff"]
    cutoff_checked = _checked_tie_ids(screen, cutoffs[0]["ids"]) if len(cutoffs) == 1 else []
    if order_left or len(cutoffs) != 1:
        can_name = ready and not order_left and not cutoffs and breakdown["target"] > 0 and len(breakdown["locked"]) == breakdown["target"]
    else:
        can_name = ready and len(cutoff_checked) == cutoffs[0]["slots"]
    can_playoff = ready and len(groups) == 1 and len(groups[0][1]) >= 2
    _style_choice_button(name_btn, can_name, CORRECT_BG, "white")
    _style_choice_button(playoff_btn, can_playoff, "#ffd166", "#1a1a2e")
    if not ready:
        hint.config(text="Finish this round before naming the winners or starting a tie round.")
        return
    if not breakdown["ties"]:
        if breakdown["using_playoff"]:
            hint.config(text="The tie-break decided the order. Click Name these winners, then choose Save winners to keep it on this event.")
        else:
            hint.config(text="The top 3 are clear. Click Name these winners to rank them.")
        return
    if len(groups) > 1:
        hint.config(text="Play one tie at a time. Uncheck the other group.")
        return
    notes = []
    for segment in breakdown["ties"]:
        heading = _places_heading(segment["place"], segment["slots"])
        if segment["kind"] == "order":
            notes.append(f"{heading}. Everyone in that tie stays in")
        else:
            notes.append(heading)
    if can_name and cutoffs:
        heading = _places_heading(cutoffs[0]["place"], cutoffs[0]["slots"]).replace("Tied for ", "")
        save_note = " Then choose Save winners to keep that order on this event." if breakdown["using_playoff"] else ""
        hint.config(text=f"{len(cutoff_checked)} checked for {heading}. Click Name these winners to rank them.{save_note}")
        return
    hint.config(text=". ".join(notes) + ". Check one tie and click New round. Only the checked names play.")


def _render_winner_picker(screen):
    breakdown = _winner_breakdown(screen)
    card = tk.Frame(screen.groups_inner, bg=CARD_BG)
    card.pack(fill="x", padx=6, pady=6)

    tk.Label(
        card,
        text="Pick winners",
        font=("Segoe UI", 16, "bold"),
        bg=CARD_BG,
        fg=ACCENT,
    ).pack(anchor="w", padx=12, pady=(10, 4))

    intro = (
        "The top 3 are ranked. A tie that fits in those places stays in, and a round only decides the order. "
        "The next tie plays for the places still open. Main totals stay the same."
    )
    tk.Label(
        card,
        text=intro,
        font=("Segoe UI", 10),
        bg=CARD_BG,
        fg=TEXT,
        wraplength=480,
        justify="left",
    ).pack(anchor="w", padx=12, pady=(0, 6))

    hint = tk.Label(
        card,
        text="",
        font=("Segoe UI", 10),
        bg=CARD_BG,
        fg=MUTED,
        wraplength=480,
        justify="left",
    )
    name_btn = tk.Button(
        card,
        text="Name these winners",
        font=("Segoe UI", 11, "bold"),
        relief="flat",
        padx=12,
        pady=7,
        command=lambda: _name_winners(screen),
    )
    playoff_btn = tk.Button(
        card,
        text="New round for selected",
        font=("Segoe UI", 11, "bold"),
        relief="flat",
        padx=12,
        pady=7,
        command=lambda: _start_playoff(screen),
    )
    back_btn = tk.Button(
        card,
        text="Back to round",
        font=("Segoe UI", 10, "bold"),
        bg="#6c757d",
        fg="white",
        activebackground="#5a6268",
        activeforeground="white",
        relief="flat",
        cursor="hand2",
        padx=12,
        pady=7,
        command=lambda: _close_winner_picker(screen),
    )

    screen.winner_vars = {}

    def refresh_actions():
        _sync_picker_actions(screen, breakdown, hint, name_btn, playoff_btn)

    def add_section(heading, ids, kind, start=1):
        if not ids:
            return
        tk.Label(
            card,
            text=heading,
            font=("Segoe UI", 11, "bold"),
            bg=CARD_BG,
            fg=ACCENT,
        ).pack(anchor="w", padx=12, pady=(4, 2))
        for offset, cid in enumerate(ids):
            place = start + offset
            person = screen.roster.get(cid)
            if not person:
                continue
            row = tk.Frame(card, bg=CARD_BG)
            row.pack(fill="x", padx=12, pady=2)
            detail = _person_detail(screen, cid)
            if kind == "tie":
                var = tk.IntVar(master=screen, value=1 if cid in screen.winner_checked else 0)
                screen.winner_vars[cid] = var
                tk.Checkbutton(
                    row,
                    text=f"{person['name']}      {detail}",
                    variable=var,
                    command=refresh_actions,
                    font=("Segoe UI", 14, "bold"),
                    bg=CARD_BG,
                    fg=TEXT,
                    selectcolor="#0f1629",
                    activebackground=CARD_BG,
                    activeforeground=TEXT,
                    anchor="w",
                ).pack(side="left", fill="x", expand=True)
            else:
                tag = str(place) if kind == "locked" else ""
                if tag:
                    tk.Label(
                        row,
                        text=tag,
                        font=("Segoe UI", 12, "bold"),
                        bg=CARD_BG,
                        fg=LIGHT_GREEN,
                        width=3,
                        anchor="w",
                    ).pack(side="left")
                tk.Label(
                    row,
                    text=f"{person['name']}      {detail}",
                    font=("Segoe UI", 14, "bold"),
                    bg=CARD_BG,
                    fg=TEXT if kind == "locked" else MUTED,
                    anchor="w",
                ).pack(side="left", fill="x", expand=True, padx=(2, 8))

    hint.pack(anchor="w", padx=12, pady=(4, 4))
    actions = tk.Frame(card, bg=CARD_BG)
    actions.pack(fill="x", padx=12, pady=(0, 8))
    name_btn.pack(in_=actions, side="left")
    playoff_btn.pack(in_=actions, side="left", padx=(8, 0))
    back_btn.pack(in_=actions, side="left", padx=(8, 0))

    for segment in breakdown["segments"]:
        if segment["kind"] == "ranked":
            add_section("Already in", segment["ids"], "locked", segment["place"])
        elif segment["kind"] in ("order", "cutoff"):
            add_section(_places_heading(segment["place"], segment["slots"]), segment["ids"], "tie")
        else:
            add_section("Below the cutoff", segment["ids"], "out")
    refresh_actions()


def _start_new_round(screen):
    if getattr(screen, "winner_picker_open", False):
        breakdown = _winner_breakdown(screen)
        if breakdown["ties"]:
            _start_playoff(screen)
            return

    _reload_roster(screen)
    ids = list(screen.roster)
    if len(ids) < 1:
        messagebox.showwarning("New round", "Add at least one contestant first.", parent=screen.winfo_toplevel())
        _render_roster(screen)
        _render_groups(screen)
        return

    if screen.playoff_active or screen.playoff_field or screen.winners:
        unfinished = _round_is_incomplete(screen)
        message = (
            "Start a full round for everyone?\n\n"
            "Main totals stay. The tie-break and any winner pick are dropped."
        )
        if unfinished:
            message += "\n\nThe current round is not finished."
        if not messagebox.askyesno("New round", message, parent=screen.winfo_toplevel()):
            return
    elif screen.round_number and _round_is_incomplete(screen):
        if not messagebox.askyesno(
            "New round",
            "Some contestants have not finished this round.\n\n"
            "Start a new round anyway? Totals stay. Groups will be shuffled again.",
            parent=screen.winfo_toplevel(),
        ):
            return

    _reset_winner_state(screen)
    screen.group_size = screen.group_size_var.get()
    screen.questions_limit = screen.questions_var.get()
    random.shuffle(ids)
    size = screen.group_size
    screen.groups = [ids[i:i + size] for i in range(0, len(ids), size)]
    screen.answered = {cid: 0 for cid in ids}
    screen.last_action = None
    screen.group_index = 0
    screen.turn_index = {}
    screen.round_number += 1
    _render_roster(screen)
    _render_groups(screen)
    screen.groups_inner._canvas.yview_moveto(0)


def _round_is_incomplete(screen):
    for group in screen.groups:
        for cid in group:
            if screen.answered.get(cid, 0) < screen.questions_limit:
                return True
    return False


def _split_action(action):
    """Return contestant id, score change, and whether a question was used."""
    contestant_id, delta = action[0], action[1]
    consumes = action[2] if len(action) > 2 else True
    return contestant_id, delta, consumes


def _mark(screen, contestant_id, delta, consumes=True):
    if contestant_id not in screen.roster:
        return
    answered = screen.answered.get(contestant_id, 0)
    if answered >= screen.questions_limit:
        return
    if delta:
        if getattr(screen, "playoff_active", False):
            screen.playoff_scores[contestant_id] = screen.playoff_scores.get(contestant_id, 0) + delta
        else:
            ok, result = adjust_contestant_score(contestant_id, delta)
            if not ok:
                messagebox.showerror("Score", result, parent=screen.winfo_toplevel())
                _reload_roster(screen)
                _render_roster(screen)
                _render_groups(screen)
                return
            screen.roster[contestant_id]["score"] = result
    previous_turn = None
    if consumes:
        screen.answered[contestant_id] = answered + 1
        previous_turn = _advance_turn(screen, contestant_id)
    screen.winners = []
    screen.last_action = (contestant_id, delta, consumes, previous_turn)
    _render_roster(screen)
    _render_groups(screen)


def _undo_last(screen):
    if not screen.last_action:
        return
    contestant_id, delta, consumes = _split_action(screen.last_action)
    previous_turn = screen.last_action[3] if len(screen.last_action) > 3 else None
    if contestant_id not in screen.roster:
        screen.last_action = None
        _render_groups(screen)
        return
    if consumes and screen.answered.get(contestant_id, 0) <= 0:
        screen.last_action = None
        _render_groups(screen)
        return
    if delta:
        if getattr(screen, "playoff_active", False):
            screen.playoff_scores[contestant_id] = screen.playoff_scores.get(contestant_id, 0) - delta
        else:
            ok, result = adjust_contestant_score(contestant_id, -delta)
            if not ok:
                messagebox.showerror("Undo", result, parent=screen.winfo_toplevel())
                return
            screen.roster[contestant_id]["score"] = result
    if consumes:
        screen.answered[contestant_id] -= 1
    if previous_turn is not None:
        group_pos, turn_pos = previous_turn
        _turn_map(screen)[group_pos] = turn_pos
    screen.winners = []
    screen.last_action = None
    _render_roster(screen)
    _render_groups(screen)
