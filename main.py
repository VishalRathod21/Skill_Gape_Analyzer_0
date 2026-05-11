import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
from datetime import datetime

# Import MVC components
from controller import SkillGapController
from config import config

# Legacy imports for backward compatibility
from database import fetch_all_roles
from logic import (
    parse_student_skills,
    find_best_match,
    analyse_all_roles,
    get_roadmap,
    is_job_ready,
)

# ─────────────────────────────────────────────────────────────────────────────
# COLOUR PALETTE  (from config)
# ─────────────────────────────────────────────────────────────────────────────
C = config.get_color_palette("dark")


# ─────────────────────────────────────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def _lerp_color(c1: str, c2: str, t: float) -> str:
    """Linear interpolate between two hex colours."""
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    r = int(r1 + (r2 - r1) * t)
    g = int(g1 + (g2 - g1) * t)
    b = int(b1 + (b2 - b1) * t)
    return f"#{r:02x}{g:02x}{b:02x}"


def _score_color(pct: int) -> str:
    """Return a colour that goes red → amber → green based on score %."""
    if pct < 40:
        return C["danger"]
    elif pct < 70:
        t = (pct - 40) / 30
        return _lerp_color(C["danger"], C["warning"], t)
    else:
        t = (pct - 70) / 30
        return _lerp_color(C["warning"], C["success"], min(t, 1.0))


# ─────────────────────────────────────────────────────────────────────────────
# CHIP WIDGET — coloured pill labels for skills
# ─────────────────────────────────────────────────────────────────────────────

def add_skill_chips(parent_frame: tk.Frame, skills: list[str], bg_color: str, fg_color: str):
    """
    Render skill chips in a wrapping flow layout inside parent_frame.
    Chips auto-wrap based on the frame width.
    """
    # Clear previous chips
    for w in parent_frame.winfo_children():
        w.destroy()

    row_frame = tk.Frame(parent_frame, bg=C["card"])
    row_frame.pack(fill="x", pady=2)

    chip_width  = 0
    max_width   = 560   # approximate wrapping threshold (pixels)

    for skill in skills:
        chip = tk.Label(
            row_frame,
            text=f"  {skill.title()}  ",
            bg=bg_color,
            fg=fg_color,
            font=("Consolas", 9, "bold"),
            relief="flat",
            padx=6,
            pady=3,
            cursor="arrow",
        )
        chip.pack(side="left", padx=4, pady=3)
        row_frame.update_idletasks()
        chip_width += chip.winfo_reqwidth() + 8

        if chip_width > max_width:
            row_frame = tk.Frame(parent_frame, bg=C["card"])
            row_frame.pack(fill="x")
            chip_width = 0


# ─────────────────────────────────────────────────────────────────────────────
# CANVAS RING — animated circular progress indicator
# ─────────────────────────────────────────────────────────────────────────────

class RingCanvas(tk.Canvas):
    """Animated arc that fills up to a percentage value."""

    RING_SIZE = 130
    THICKNESS = 18
    ANIM_STEPS = 40

    def __init__(self, parent, **kwargs):
        super().__init__(
            parent,
            width=self.RING_SIZE,
            height=self.RING_SIZE,
            bg=C["card"],
            highlightthickness=0,
            **kwargs
        )
        self._target_pct = 0
        self._current_pct = 0
        self._color = C["accent"]
        self._draw(0)

    def _draw(self, pct: float):
        self.delete("all")
        pad = self.THICKNESS + 6
        size = self.RING_SIZE

        # Track (background ring)
        self.create_arc(
            pad, pad, size - pad, size - pad,
            start=0, extent=359.9,
            outline=C["border"], width=self.THICKNESS, style="arc"
        )

        # Progress arc
        extent = pct / 100 * 359.9
        if extent > 0:
            self.create_arc(
                pad, pad, size - pad, size - pad,
                start=90, extent=-extent,
                outline=self._color, width=self.THICKNESS, style="arc"
            )

        # Centre text
        self.create_text(
            size // 2, size // 2 - 8,
            text=f"{int(pct)}%",
            fill=self._color,
            font=("Arial", 20, "bold"),
        )
        self.create_text(
            size // 2, size // 2 + 14,
            text="match",
            fill=C["muted"],
            font=("Arial", 9),
        )

    def animate_to(self, target_pct: int):
        self._target_pct = target_pct
        self._color = _score_color(target_pct)
        step = (target_pct - self._current_pct) / self.ANIM_STEPS
        self._animate_step(self._current_pct, step, self.ANIM_STEPS)

    def _animate_step(self, pct: float, step: float, remaining: int):
        if remaining <= 0:
            self._current_pct = self._target_pct
            self._draw(self._target_pct)
            return
        pct += step
        self._draw(max(0, min(100, pct)))
        self.after(16, lambda: self._animate_step(pct, step, remaining - 1))


# ─────────────────────────────────────────────────────────────────────────────
# MAIN APPLICATION
# ─────────────────────────────────────────────────────────────────────────────

class SkillGapApp(tk.Tk):

    def __init__(self):
        super().__init__()

        # Initialize controller
        self.controller = SkillGapController()

        # ── Window setup ──────────────────────────────────────────────────────
        self.title(f"🎯 {config.app.app_name} — Student Edition")
        window_config = config.get_window_config()
        self.geometry(f"{window_config['width']}x{window_config['height']}")
        self.minsize(window_config['min_width'], window_config['min_height'])
        self.configure(bg=C["bg"])
        self.resizable(True, True)

        # Centre on screen
        self.update_idletasks()
        x = (self.winfo_screenwidth()  - window_config['width']) // 2
        y = (self.winfo_screenheight() - window_config['height']) // 2
        self.geometry(f"{window_config['width']}x{window_config['height']}+{x}+{y}")

        # ── ttk style overrides ───────────────────────────────────────────────
        self._apply_styles()

        # ── State ──────────────────────────────────────────────────────────────
        self._all_roles      = []
        self._last_results   = []

        # ── Load data ────────────────────────────────────────────────────────────
        self._load_roles_data()

        # ── Build UI ───────────────────────────────────────────────────────────
        self._build_header()
        self._build_input_section()
        self._build_output_section()
        self._build_footer()

    def _load_roles_data(self):
        """Load roles data from controller"""
        try:
            self._all_roles = self.controller.get_available_roles()
        except Exception as exc:
            messagebox.showerror("Data Error", str(exc))

    # ─────────────────────────────────────────────────────────────────────────
    # STYLE
    # ─────────────────────────────────────────────────────────────────────────

    def _apply_styles(self):
        style = ttk.Style(self)
        style.theme_use("default")

        # Notebook (tabs)
        style.configure("Custom.TNotebook",
                         background=C["bg"],
                         borderwidth=0,
                         tabmargins=0)
        style.configure("Custom.TNotebook.Tab",
                         background=C["card"],
                         foreground=C["muted"],
                         padding=[14, 8],
                         font=("Arial", 10, "bold"),
                         borderwidth=0)
        style.map("Custom.TNotebook.Tab",
                  background=[("selected", C["panel"])],
                  foreground=[("selected", C["accent"])])

        # Combobox
        style.configure("Custom.TCombobox",
                         fieldbackground=C["card"],
                         background=C["card"],
                         foreground=C["text"],
                         selectbackground=C["accent"],
                         borderwidth=1,
                         relief="flat")
        self.option_add("*TCombobox*Listbox.background", C["card"])
        self.option_add("*TCombobox*Listbox.foreground", C["text"])
        self.option_add("*TCombobox*Listbox.selectBackground", C["accent"])

    # ─────────────────────────────────────────────────────────────────────────
    # HEADER
    # ─────────────────────────────────────────────────────────────────────────

    def _build_header(self):
        hdr = tk.Frame(self, bg=C["panel"], height=68)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        # Left: logo + title
        left = tk.Frame(hdr, bg=C["panel"])
        left.pack(side="left", padx=20)

        tk.Label(left, text="⚡ SKILL GAP ANALYZER",
                 bg=C["panel"], fg=C["white"],
                 font=("Arial", 15, "bold")).pack(anchor="w", pady=(14, 0))
        tk.Label(left, text="Find your path. Close the gap. Land the role.",
                 bg=C["panel"], fg=C["muted"],
                 font=("Arial", 9)).pack(anchor="w")

        # Right: badge
        badge = tk.Label(hdr, text=" Student Edition ",
                         bg=C["accent2"], fg=C["white"],
                         font=("Arial", 9, "bold"),
                         padx=8, pady=4)
        badge.pack(side="right", padx=20, pady=20)

    # ─────────────────────────────────────────────────────────────────────────
    # INPUT SECTION
    # ─────────────────────────────────────────────────────────────────────────

    def _build_input_section(self):
        outer = tk.Frame(self, bg=C["bg"], padx=20, pady=14)
        outer.pack(fill="x")

        card = tk.Frame(outer, bg=C["card"], padx=20, pady=16,
                        highlightbackground=C["border"], highlightthickness=1)
        card.pack(fill="x")

        # Row 1 — Name
        row1 = tk.Frame(card, bg=C["card"])
        row1.pack(fill="x", pady=10)

        tk.Label(row1, text="👤  Student Name",
                 bg=C["card"], fg=C["muted"],
                 font=("Arial", 9, "bold")).pack(anchor="w")

        self._name_var = tk.StringVar()
        name_entry = tk.Entry(row1, textvariable=self._name_var,
                              bg=C["panel"], fg=C["text"],
                              insertbackground=C["text"],
                              relief="flat", font=("Arial", 12),
                              highlightbackground=C["border"],
                              highlightthickness=1)
        name_entry.pack(fill="x", pady=4, ipady=7)

        # Row 2 — Skills
        row2 = tk.Frame(card, bg=C["card"])
        row2.pack(fill="x", pady=10)

        tk.Label(row2, text="🛠️  Your Skills  (comma-separated)",
                 bg=C["card"], fg=C["muted"],
                 font=("Arial", 9, "bold")).pack(anchor="w")

        self._skills_var = tk.StringVar()
        skills_entry = tk.Entry(row2, textvariable=self._skills_var,
                                bg=C["panel"], fg=C["text"],
                                insertbackground=C["text"],
                                relief="flat", font=("Consolas", 11),
                                highlightbackground=C["border"],
                                highlightthickness=1)
        skills_entry.pack(fill="x", pady=4, ipady=7)

        hint = tk.Label(row2,
                        text="e.g.  Python, SQL, Pandas, Machine Learning, Git",
                        bg=C["card"], fg=C["border"],
                        font=("Arial", 8, "italic"))
        hint.pack(anchor="w", pady=3)

        # Row 3 — Analyse button (simplified)
        row3 = tk.Frame(card, bg=C["card"])
        row3.pack(fill="x", pady=4)

        tk.Label(row3, text="🎯  Auto-detecting best role match...",
                 bg=C["card"], fg=C["muted"],
                 font=("Arial", 9, "bold")).pack(side="left")

        btn = tk.Button(row3,
                        text="  ⚡  Analyse Skills  ",
                        bg=C["accent"], fg=C["white"],
                        activebackground="#3A7AE8",
                        activeforeground=C["white"],
                        font=("Arial", 11, "bold"),
                        relief="flat", cursor="hand2",
                        padx=14, pady=6,
                        command=self._on_analyse)
        btn.pack(side="right")

        btn_clear = tk.Button(row3,
                              text="Clear",
                              bg=C["card"], fg=C["muted"],
                              activebackground=C["border"],
                              activeforeground=C["text"],
                              font=("Arial", 10),
                              relief="flat", cursor="hand2",
                              padx=10, pady=6,
                              command=self._on_clear)
        btn_clear.pack(side="right", padx=(0, 8))

        # Bind Enter key
        self.bind("<Return>", lambda e: self._on_analyse())

    # ─────────────────────────────────────────────────────────────────────────
    # OUTPUT SECTION
    # ─────────────────────────────────────────────────────────────────────────

    def _build_output_section(self):
        outer = tk.Frame(self, bg=C["bg"], padx=20, pady=0)
        outer.pack(fill="both", expand=True)

        self._notebook = ttk.Notebook(outer, style="Custom.TNotebook")
        self._notebook.pack(fill="both", expand=True)

        # Tab 1 — Overview
        self._tab_overview  = self._make_scrollable_tab("📊  Overview")
        # Tab 2 — Roadmap
        self._tab_roadmap   = self._make_scrollable_tab("📘  Learning Roadmap")
        # Tab 3 — All Roles
        self._tab_all_roles = self._make_scrollable_tab("🗂️  All Roles")

        self._build_placeholder(self._tab_overview["inner"],
                                "Enter your skills above and click  ⚡ Analyse Skills")

    def _make_scrollable_tab(self, title: str) -> dict:
        """
        Create a notebook tab with an inner scrollable canvas.
        Returns dict with keys: frame, canvas, inner (the scrollable content frame).
        """
        frame = tk.Frame(self._notebook, bg=C["panel"])
        self._notebook.add(frame, text=title)

        canvas = tk.Canvas(frame, bg=C["panel"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        inner = tk.Frame(canvas, bg=C["panel"])

        inner_id = canvas.create_window((0, 0), window=inner, anchor="nw")

        def _on_resize(event):
            canvas.itemconfig(inner_id, width=event.width)

        def _on_frame_configure(event):
            canvas.configure(scrollregion=canvas.bbox("all"))

        canvas.bind("<Configure>", _on_resize)
        inner.bind("<Configure>", _on_frame_configure)

        # Mouse wheel scrolling
        def _on_mouse_wheel(event):
            canvas.yview_scroll(-1 * (event.delta // 120), "units")

        canvas.bind_all("<MouseWheel>", _on_mouse_wheel)

        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        return {"frame": frame, "canvas": canvas, "inner": inner}

    @staticmethod
    def _build_placeholder(parent: tk.Frame, msg: str):
        tk.Label(parent, text="\n\n\n🎯", bg=C["panel"],
                 fg=C["border"], font=("Arial", 40)).pack()
        tk.Label(parent, text=msg, bg=C["panel"],
                 fg=C["muted"], font=("Arial", 11),
                 wraplength=500, justify="center").pack(pady=6)

    # ─────────────────────────────────────────────────────────────────────────
    # FOOTER
    # ─────────────────────────────────────────────────────────────────────────

    def _build_footer(self):
        footer = tk.Frame(self, bg=C["panel"], height=30)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)
        tk.Label(footer,
                 text="Skill Gap Analyzer — Built with Python + SQLite3 + Tkinter  |  SDG-aligned tool",
                 bg=C["panel"], fg=C["border"],
                 font=("Arial", 8)).pack(pady=6)

    # ─────────────────────────────────────────────────────────────────────────
    # ACTIONS
    # ─────────────────────────────────────────────────────────────────────────

    def _on_clear(self):
        self._name_var.set("")
        self._skills_var.set("")
        for tab_key in (self._tab_overview, self._tab_roadmap, self._tab_all_roles):
            for w in tab_key["inner"].winfo_children():
                w.destroy()
        self._build_placeholder(self._tab_overview["inner"],
                                "Enter your skills above and click  ⚡ Analyse Skills")

    def _on_analyse(self):
        name   = self._name_var.get().strip()
        raw    = self._skills_var.get().strip()

        # Validate
        if not name:
            messagebox.showwarning("Missing Name", "Please enter the student's name.")
            return
        if not raw:
            messagebox.showwarning("Missing Skills", "Please enter at least one skill.")
            return

        # Use controller for analysis (always auto-detect)
        success = self.controller.analyze_skills(name, raw, "Auto-detect Best Match")
        if not success:
            return

        # Get results from controller
        primary_result = self.controller.get_last_analysis()
        all_results = self.controller.get_all_analysis_results()

        if not primary_result:
            messagebox.showerror("Analysis Error", "Analysis failed. Please try again.")
            return

        # Render all three tabs
        self._render_overview(name, primary_result)
        self._render_roadmap(primary_result)
        self._render_all_roles(all_results)

        # Switch to Overview
        self._notebook.select(0)

    # ─────────────────────────────────────────────────────────────────────────
    # TAB 1 — OVERVIEW
    # ─────────────────────────────────────────────────────────────────────────

    def _render_overview(self, name: str, result):
        inner = self._tab_overview["inner"]
        for w in inner.winfo_children():
            w.destroy()

        pad = {"padx": 20, "pady": 8}

        # ── Hero row: ring + summary stats ────────────────────────────────────
        hero = tk.Frame(inner, bg=C["card"],
                        highlightbackground=C["border"], highlightthickness=1)
        hero.pack(fill="x", **pad)

        left_hero = tk.Frame(hero, bg=C["card"])
        left_hero.pack(side="left", padx=20, pady=16)

        # Ring
        ring = RingCanvas(left_hero)
        ring.pack()
        self.after(100, lambda: ring.animate_to(result.match_percent))

        # Stats right of ring
        right_hero = tk.Frame(hero, bg=C["card"])
        right_hero.pack(side="left", padx=20, pady=16, fill="both", expand=True)

        # Greeting
        greeting_color = _score_color(result.match_percent)
        tk.Label(right_hero,
                 text=f"Hi, {name}! 👋",
                 bg=C["card"], fg=C["text"],
                 font=("Arial", 16, "bold")).pack(anchor="w")

        job_ready = len(result.missing) == 0
        if job_ready:
            status_text = f"🏆  You're READY for  {result.role_name}!"
            status_color = C["success"]
        else:
            status_text = f"🎯  Best match:  {result.role_name}"
            status_color = C["accent"]

        tk.Label(right_hero, text=status_text,
                 bg=C["card"], fg=status_color,
                 font=("Arial", 13, "bold"),
                 wraplength=450, justify="left").pack(anchor="w", pady=(4, 12))

        # Stat chips row
        stats_row = tk.Frame(right_hero, bg=C["card"])
        stats_row.pack(anchor="w")

        def stat_chip(parent, label, val, color):
            f = tk.Frame(parent, bg=color, padx=10, pady=6)
            f.pack(side="left", padx=(0, 10))
            tk.Label(f, text=str(val), bg=color, fg=C["white"],
                     font=("Arial", 17, "bold")).pack()
            tk.Label(f, text=label, bg=color, fg=C["white"],
                     font=("Arial", 8)).pack()

        # Enhanced stats with new metrics
        stat_chip(stats_row, "Your Skills",    len(result.matching) + len(result.missing),                C["accent2"])
        stat_chip(stats_row, "Required",       len(result.required_skills), C["accent"])
        stat_chip(stats_row, "Matched ✓",      len(result.matching),    C["success"])
        stat_chip(stats_row, "Gap ✗",          len(result.missing),     C["danger"])
        
        # Add new advanced analytics if available
        if hasattr(result, 'total_learning_time_hours') and result.total_learning_time_hours > 0:
            time_days = result.total_learning_time_hours // 8
            stat_chip(stats_row, "Learning Time", f"{time_days}d", C["warning"])

        # ── Matched skills ────────────────────────────────────────────────────
        if result.matching:
            self._section_card(inner, "✅  Matched Skills",
                               result.matching,
                               C["tag_match"], C["success"])

        # ── Missing skills ────────────────────────────────────────────────────
        if result.missing:
            self._section_card(inner, "❌  Skill Gaps  (Missing)",
                               result.missing,
                               C["tag_miss"], C["danger"])
        elif len(result.missing) == 0:
            tk.Label(inner,
                     text="🎉  No skill gaps!  You have all required skills.",
                     bg=C["panel"], fg=C["success"],
                     font=("Arial", 12, "bold")).pack(pady=10)

    def _section_card(self, parent, title, skills, chip_bg, chip_fg):
        pad = {"padx": 20, "pady": 6}
        card = tk.Frame(parent, bg=C["card"],
                        highlightbackground=C["border"], highlightthickness=1)
        card.pack(fill="x", **pad)

        tk.Label(card, text=title,
                 bg=C["card"], fg=C["text"],
                 font=("Arial", 11, "bold"),
                 padx=14, pady=10).pack(anchor="w")

        chip_area = tk.Frame(card, bg=C["card"], padx=14)
        chip_area.pack(fill="x", pady=12)
        add_skill_chips(chip_area, skills, chip_bg, chip_fg)

    # ─────────────────────────────────────────────────────────────────────────
    # TAB 2 — ROADMAP
    # ─────────────────────────────────────────────────────────────────────────

    def _render_roadmap(self, result):
        inner = self._tab_roadmap["inner"]
        for w in inner.winfo_children():
            w.destroy()

        pad = {"padx": 20, "pady": 8}

        if not result.missing:
            tk.Label(inner, text="\n\n🏆\n\nNo roadmap needed — you're job-ready!",
                     bg=C["panel"], fg=C["success"],
                     font=("Arial", 14, "bold"),
                     justify="center").pack(pady=30)
            return

        # Header
        hdr = tk.Frame(inner, bg=C["card"],
                       highlightbackground=C["border"], highlightthickness=1)
        hdr.pack(fill="x", **pad)
        tk.Label(hdr,
                 text=f"📘  Learning Roadmap for  {result.role_name}",
                 bg=C["card"], fg=C["accent"],
                 font=("Arial", 13, "bold"),
                 padx=16, pady=12).pack(anchor="w")
        tk.Label(hdr,
                 text=f"  You need to learn {len(result.missing)} skill(s). Here's your step-by-step plan:",
                 bg=C["card"], fg=C["muted"],
                 font=("Arial", 9),
                 padx=16).pack(anchor="w", pady=10)

        # Enhanced roadmap with metadata
        if hasattr(result, 'personalized_roadmap') and result.personalized_roadmap:
            roadmap_data = result.personalized_roadmap
        else:
            # Fallback to legacy roadmap
            from logic import get_roadmap
            roadmap_data = get_roadmap(result.missing)

        for idx, (skill, steps) in enumerate(roadmap_data.items(), start=1):
            card = tk.Frame(inner, bg=C["card"],
                            highlightbackground=C["border"], highlightthickness=1)
            card.pack(fill="x", padx=20, pady=6)

            # Skill header with enhanced info
            skill_hdr = tk.Frame(card, bg=C["tag_miss"])
            skill_hdr.pack(fill="x")
            
            # Skill name with difficulty indicator
            difficulty_text = ""
            if isinstance(steps, dict) and "difficulty" in steps:
                difficulty = steps["difficulty"]
                if difficulty <= 3:
                    difficulty_text = " 🟢 Easy"
                elif difficulty <= 6:
                    difficulty_text = " 🟡 Medium"
                else:
                    difficulty_text = " 🔴 Hard"
            
            tk.Label(skill_hdr,
                     text=f"  {idx}.  {skill.title()}{difficulty_text}",
                     bg=C["tag_miss"], fg=C["danger"],
                     font=("Arial", 11, "bold"),
                     padx=14, pady=8).pack(side="left")

            # Steps text or enhanced metadata
            if isinstance(steps, dict):
                # Enhanced roadmap with metadata
                steps_text = f"📊 Difficulty: {steps.get('difficulty', 'N/A')}/10\n"
                steps_text += f"⏱️  Time: {steps.get('time_hours', 'N/A')} hours\n"
                steps_text += f"🏷️  Category: {steps.get('category', 'N/A')}\n"
                steps_text += f"💰 Salary boost: {steps.get('salary_boost', 'N/A')}%\n"
                steps_text += f"📈 Demand: {steps.get('industry_demand', 'N/A')}/10\n\n"
                steps_text += f"📝 Description: {steps.get('description', 'No description available')}\n\n"
                if steps.get('prerequisites'):
                    steps_text += f"🔗 Prerequisites: {', '.join(steps['prerequisites'])}\n\n"
                steps_text += "📚 Learning Resources:\n"
                steps_text += "• Official documentation\n"
                steps_text += "• Online courses (Coursera, Udemy)\n"
                steps_text += "• Practice projects and exercises\n"
                steps_text += "• Community forums and mentorship"
            else:
                # Legacy roadmap format
                steps_text = steps

            steps_display = tk.Text(card, height=steps_text.count("\n") + 2,
                                 bg=C["card"], fg=C["text"],
                                 font=("Consolas", 9),
                                 relief="flat",
                                 wrap="word",
                                 padx=16, pady=10,
                                 state="normal",
                                 cursor="arrow",
                                 highlightthickness=0)
            steps_display.insert("1.0", steps_text)
            steps_display.config(state="disabled")
            steps_display.pack(fill="x")

    # ─────────────────────────────────────────────────────────────────────────
    # TAB 3 — ALL ROLES
    # ─────────────────────────────────────────────────────────────────────────

    def _render_all_roles(self, all_results):
        inner = self._tab_all_roles["inner"]
        for w in inner.winfo_children():
            w.destroy()

        tk.Label(inner,
                 text="  🗂️   Compatibility with All Roles",
                 bg=C["panel"], fg=C["text"],
                 font=("Arial", 12, "bold"),
                 pady=12).pack(anchor="w", padx=20)

        for rank, result in enumerate(all_results, start=1):
            pct   = result.match_percent
            color = _score_color(pct)

            card = tk.Frame(inner, bg=C["card"],
                            highlightbackground=C["border"], highlightthickness=1)
            card.pack(fill="x", padx=20, pady=5)

            top_row = tk.Frame(card, bg=C["card"])
            top_row.pack(fill="x", padx=14, pady=6)

            # Rank badge
            rank_bg = C["accent"] if rank == 1 else C["card"]
            rank_fg = C["white"]  if rank == 1 else C["muted"]
            tk.Label(top_row, text=f" #{rank} ",
                     bg=rank_bg, fg=rank_fg,
                     font=("Arial", 9, "bold"),
                     padx=4).pack(side="left")

            tk.Label(top_row, text=f"  {result.role_name}",
                     bg=C["card"], fg=C["text"],
                     font=("Arial", 11, "bold")).pack(side="left")

            # Score bar + label (right)
            right_row = tk.Frame(top_row, bg=C["card"])
            right_row.pack(side="right")

            tk.Label(right_row, text=f"{pct}%",
                     bg=C["card"], fg=color,
                     font=("Arial", 12, "bold")).pack(side="right", padx=(6, 0))

            # Progress bar
            bar_frame = tk.Frame(card, bg=C["border"], height=6)
            bar_frame.pack(fill="x", padx=14, pady=4)
            fill_width = max(int(pct / 100 * 700), 4)
            bar_fill = tk.Frame(bar_frame, bg=color, height=6, width=fill_width)
            bar_fill.place(x=0, y=0, relwidth=pct / 100)

            # Matched / missing counts
            counts_row = tk.Frame(card, bg=C["card"])
            counts_row.pack(fill="x", padx=14, pady=5)
            tk.Label(counts_row,
                     text=f"✅ {len(result.matching)} matched   ❌ {len(result.missing)} missing",
                     bg=C["card"], fg=C["muted"],
                     font=("Arial", 9)).pack(side="left")

            if len(result.missing) == 0:
                tk.Label(counts_row, text=" 🏆 JOB READY ",
                         bg=C["success"], fg=C["bg"],
                         font=("Arial", 8, "bold"), padx=6).pack(side="right")


# ─────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = SkillGapApp()
    app.mainloop()