import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
import random
import sys
import threading
from collections import Counter
from typing import Literal

class GachaHackerProApp:
    ASPECT_W = 16
    ASPECT_H = 9
    BASE_W = 1280
    BASE_H = 720
    MIN_W = 960
    MIN_H = 540

    def __init__(self, root):
        self.root = root
        self.root.title("Gacha Hacker Pro V11.0 - Radiance Fix & Smart Query Edition")
        self.root.configure(bg="#111111")
        self.is_fullscreen = False
        self._is_dragging_resize = False
        self._last_scale = None
        self._last_stage_geom = None
        self._stage_resize_job = None
        self._font_resize_job = None
        self._wndproc_ref = None
        self._orig_wndproc = None
        self._top_hwnd = None

        # Fit default 16:9 window cleanly within the user's screen
        scr_w = self.root.winfo_screenwidth()
        scr_h = self.root.winfo_screenheight()
        init_w = min(self.BASE_W, int(scr_w * 0.88))
        init_h = int(round(init_w * self.ASPECT_H / self.ASPECT_W))
        if init_h > int(scr_h * 0.85):
            init_h = int(scr_h * 0.85)
            init_w = int(round(init_h * self.ASPECT_W / self.ASPECT_H))
        init_w = max(self.MIN_W, init_w)
        init_h = int(round(init_w * self.ASPECT_H / self.ASPECT_W))
        pos_x = max(0, (scr_w - init_w) // 2)
        pos_y = max(0, (scr_h - init_h) // 2)
        self.root.geometry(f"{init_w}x{init_h}+{pos_x}+{pos_y}")
        self.root.minsize(self.MIN_W, self.MIN_H)
        if sys.platform != "win32":
            self.root.aspect(self.ASPECT_W, self.ASPECT_H, self.ASPECT_W, self.ASPECT_H)

        # Shared named fonts so scaling updates only a handful of Font objects
        self._fonts = {}
        self._ttk_font = self._get_font(9, "normal")
        self._btn_font = self._get_font(11, "bold")

        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure('Run.TButton', font=self._btn_font, background='#E74C3C', foreground='white')
        self.style.configure('TLabel', font=self._ttk_font)
        self.style.configure('TEntry', font=self._ttk_font)
        self.style.configure('TCombobox', font=self._ttk_font)

        # Fixed 16:9 stage centered inside root (stays 16:9 even in fullscreen on non-16:9 displays)
        self.stage = tk.Frame(self.root, bg="#F0F0F0")
        self.stage.place(x=0, y=0, width=init_w, height=init_h)

        self.create_input_frame()
        self.create_stats_frame()
        self.create_columns_frame()
        self.create_scenario_frame()

        self.root.bind("<Configure>", self.on_root_configure)
        self.root.bind("<F11>", self.toggle_fullscreen)
        self.root.bind("<Escape>", self.exit_fullscreen)

        self.root.update_idletasks()
        self._install_win32_resize_hook()
        self._layout_stage(self.root.winfo_width(), self.root.winfo_height(), immediate_fonts=True)

    def _get_font(self, base_size: int, weight: Literal["normal", "bold"] = "normal") -> tkfont.Font:
        key = (base_size, weight)
        if key not in self._fonts:
            self._fonts[key] = tkfont.Font(family="Helvetica", size=base_size, weight=weight)
        return self._fonts[key]

    def _register_font(self, widget, base_size: int, weight: Literal["normal", "bold"] = "normal"):
        widget.configure(font=self._get_font(base_size, weight))

    def toggle_fullscreen(self, event=None):
        self.is_fullscreen = not self.is_fullscreen
        self.root.attributes("-fullscreen", self.is_fullscreen)
        return "break"

    def exit_fullscreen(self, event=None):
        if self.is_fullscreen:
            self.is_fullscreen = False
            self.root.attributes("-fullscreen", False)
            return "break"

    def _install_win32_resize_hook(self):
        if sys.platform != "win32":
            return
        import ctypes
        from ctypes import wintypes
        try:
            user32 = ctypes.windll.user32
            user32.GetParent.argtypes = [wintypes.HWND]
            user32.GetParent.restype = wintypes.HWND
            user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
            user32.GetWindowRect.restype = wintypes.BOOL
            user32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
            user32.GetClientRect.restype = wintypes.BOOL

            hwnd = user32.GetParent(self.root.winfo_id())
            if not hwnd:
                return
            self._top_hwnd = hwnd

            GWLP_WNDPROC = -4
            WM_NCHITTEST = 0x0084
            WM_SIZING = 0x0214
            WM_ENTERSIZEMOVE = 0x0231
            WM_EXITSIZEMOVE = 0x0232
            WM_DESTROY = 0x0002

            HTLEFT, HTRIGHT, HTTOP, HTBOTTOM = 10, 11, 12, 15
            HTBORDER = 18
            WMSZ_TOPLEFT, WMSZ_TOPRIGHT = 4, 5
            WMSZ_BOTTOMLEFT, WMSZ_BOTTOMRIGHT = 7, 8

            LRESULT = ctypes.c_ssize_t
            WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)

            if ctypes.sizeof(ctypes.c_void_p) == 8:
                SetWindowLongPtr = user32.SetWindowLongPtrW
                SetWindowLongPtr.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_void_p]
                SetWindowLongPtr.restype = ctypes.c_void_p
            else:
                SetWindowLongPtr = user32.SetWindowLongW
                SetWindowLongPtr.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_long]
                SetWindowLongPtr.restype = ctypes.c_long

            CallWindowProc = user32.CallWindowProcW
            CallWindowProc.argtypes = [ctypes.c_void_p, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
            CallWindowProc.restype = LRESULT

            app = self
            nc_cache = [16, 39]

            def update_nc(h):
                wrect = wintypes.RECT()
                crect = wintypes.RECT()
                if user32.GetWindowRect(h, ctypes.byref(wrect)) and user32.GetClientRect(h, ctypes.byref(crect)):
                    nc_cache[0] = (wrect.right - wrect.left) - (crect.right - crect.left)
                    nc_cache[1] = (wrect.bottom - wrect.top) - (crect.bottom - crect.top)

            update_nc(hwnd)

            def wndproc(h, msg, wparam, lparam):
                try:
                    if msg == WM_NCHITTEST and not app.is_fullscreen:
                        res = CallWindowProc(app._orig_wndproc, h, msg, wparam, lparam)
                        if res in (HTLEFT, HTRIGHT, HTTOP, HTBOTTOM):
                            return HTBORDER
                        return res
                    elif msg == WM_ENTERSIZEMOVE:
                        app._is_dragging_resize = True
                        update_nc(h)
                    elif msg == WM_EXITSIZEMOVE:
                        app._is_dragging_resize = False
                    elif msg == WM_SIZING and not app.is_fullscreen:
                        rect = ctypes.cast(lparam, ctypes.POINTER(wintypes.RECT)).contents
                        nc_w, nc_h = nc_cache[0], nc_cache[1]

                        new_cw = max(app.MIN_W, (rect.right - rect.left) - nc_w)
                        new_ch = max(app.MIN_H, int(round(new_cw * app.ASPECT_H / app.ASPECT_W)))
                        new_cw = int(round(new_ch * app.ASPECT_W / app.ASPECT_H))

                        new_w = new_cw + nc_w
                        new_h = new_ch + nc_h

                        if wparam == WMSZ_TOPLEFT:
                            rect.left = rect.right - new_w
                            rect.top = rect.bottom - new_h
                        elif wparam == WMSZ_TOPRIGHT:
                            rect.right = rect.left + new_w
                            rect.top = rect.bottom - new_h
                        elif wparam == WMSZ_BOTTOMLEFT:
                            rect.left = rect.right - new_w
                            rect.bottom = rect.top + new_h
                        else:
                            rect.right = rect.left + new_w
                            rect.bottom = rect.top + new_h
                        return 1
                    elif msg == WM_DESTROY:
                        SetWindowLongPtr(h, GWLP_WNDPROC, app._orig_wndproc)
                except Exception:
                    pass
                return CallWindowProc(app._orig_wndproc, h, msg, wparam, lparam)

            self._wndproc_ref = WNDPROC(wndproc)
            cb_ptr = ctypes.cast(self._wndproc_ref, ctypes.c_void_p).value
            self._orig_wndproc = SetWindowLongPtr(hwnd, GWLP_WNDPROC, cb_ptr)
        except Exception:
            pass

    def on_root_configure(self, event):
        if event.widget is not self.root:
            return
        if self._is_dragging_resize:
            if self._stage_resize_job is None:
                self._stage_resize_job = self.root.after(50, self._flush_drag_layout)
            return
        self._layout_stage(event.width, event.height)

    def _flush_drag_layout(self):
        self._stage_resize_job = None
        if self._is_dragging_resize:
            self._layout_stage(self.root.winfo_width(), self.root.winfo_height(), immediate_fonts=False)
            self._stage_resize_job = self.root.after(50, self._flush_drag_layout)
        else:
            self._layout_stage(self.root.winfo_width(), self.root.winfo_height(), immediate_fonts=True)

    def _layout_stage(self, win_w, win_h, immediate_fonts=False):
        if win_w <= 1 or win_h <= 1:
            return
        target_ratio = self.ASPECT_W / self.ASPECT_H
        if win_w / win_h > target_ratio:
            stage_h = win_h
            stage_w = int(round(win_h * target_ratio))
        else:
            stage_w = win_w
            stage_h = int(round(win_w / target_ratio))
        offset_x = (win_w - stage_w) // 2
        offset_y = (win_h - stage_h) // 2

        geom = (offset_x, offset_y, stage_w, stage_h)
        if geom != self._last_stage_geom:
            self._last_stage_geom = geom
            self.stage.place(x=offset_x, y=offset_y, width=stage_w, height=stage_h)

        if self._is_dragging_resize:
            return

        scale = max(0.74, min(1.35, stage_w / self.BASE_W))
        if immediate_fonts:
            self._apply_font_scale(scale)
        else:
            if self._font_resize_job is not None:
                self.root.after_cancel(self._font_resize_job)
            self._font_resize_job = self.root.after(100, lambda: self._apply_font_scale(scale))

    def _apply_font_scale(self, scale):
        self._font_resize_job = None
        scale_key = round(scale, 2)
        if scale_key == self._last_scale:
            return
        self._last_scale = scale_key
        for (base_size, _weight), font_obj in self._fonts.items():
            new_size = max(7, int(round(base_size * scale)))
            if font_obj.cget("size") != new_size:
                font_obj.configure(size=new_size)

    def create_input_frame(self):
        top_container = tk.Frame(self.stage, pady=6, padx=8, bg="#F0F0F0")
        top_container.pack(fill=tk.X, side=tk.TOP)
        top_container.grid_columnconfigure(0, weight=5)
        top_container.grid_columnconfigure(2, weight=3)
        top_container.grid_columnconfigure(4, weight=2)

        self.inputs = {}
        
        # Block 1: Main Inputs (3 rows x 4 fields so it never overflows horizontally)
        main_frame = tk.Frame(top_container, bg="#F0F0F0")
        main_frame.grid(row=0, column=0, sticky="nsew")
        for c in range(8):
            main_frame.grid_columnconfigure(c, weight=1 if c % 2 == 1 else 0)
        
        main_rows = [
            [("5★ Pity", "0"), ("5★ Guar(Y/N)", "N"), ("CR Counter(0-3)", "0"), ("Budget(Wishes)", "0")],
            [("4★ Pity", "0"), ("4★ Guar(Y/N)", "N"), ("Current SG", "0"), ("Spend SG(Y/N)", "N")],
            [("5★ Cons(-1=None)", "0"), ("Target 4★ Cons", "0"), ("Side 4★-1 Cons", "0"), ("Side 4★-2 Cons", "0")]
        ]

        vcmd_yn = (self.root.register(self._validate_yn_key), "%P")

        for r_idx, row_fields in enumerate(main_rows):
            for idx, (label_text, default_val) in enumerate(row_fields):
                col = idx * 2
                ttk.Label(main_frame, text=label_text).grid(row=r_idx, column=col, padx=(4, 2), pady=3, sticky=tk.W)
                if "(Y/N)" in label_text:
                    entry = ttk.Entry(main_frame, width=5, validate="key", validatecommand=vcmd_yn)
                else:
                    entry = ttk.Entry(main_frame, width=5)
                entry.insert(0, default_val)
                entry.grid(row=r_idx, column=col + 1, padx=(0, 6), pady=3, sticky=tk.EW)
                self.inputs[label_text] = entry

        ttk.Separator(top_container, orient='vertical').grid(row=0, column=1, sticky="ns", padx=8)

        # Block 2: Custom Query
        query_frame = tk.Frame(top_container, bg="#F0F0F0")
        query_frame.grid(row=0, column=2, sticky="nsew")
        for c in range(4):
            query_frame.grid_columnconfigure(c, weight=1 if c % 2 == 1 else 0)
        
        combo_vals = ["Any", "C0+", "C1+", "C2+", "C3+", "C4+", "C5+", "C6+"]
        query_fields = [
            (0, 0, "Target 5★:", "q_c5"),
            (0, 2, "Target 4★:", "q_c4_1"),
            (1, 0, "Side 4★-1:", "q_c4_2"),
            (1, 2, "Side 4★-2:", "q_c4_3"),
        ]
        for r_idx, col, text, key in query_fields:
            ttk.Label(query_frame, text=text).grid(row=r_idx, column=col, padx=(4, 2), pady=5, sticky=tk.W)
            cb = ttk.Combobox(query_frame, values=combo_vals, width=7, state="readonly")
            cb.set("Any")
            cb.grid(row=r_idx, column=col + 1, padx=(0, 6), pady=5, sticky=tk.EW)
            self.inputs[key] = cb

        ttk.Separator(top_container, orient='vertical').grid(row=0, column=3, sticky="ns", padx=8)

        # Block 3: Run Controls
        run_frame = tk.Frame(top_container, bg="#F0F0F0")
        run_frame.grid(row=0, column=4, sticky="nsew")

        trials_row = tk.Frame(run_frame, bg="#F0F0F0")
        trials_row.pack(fill=tk.X, pady=(0, 4))
        ttk.Label(trials_row, text="Trials:").pack(side=tk.LEFT, padx=(0, 4))
        entry_trials = ttk.Entry(trials_row, width=10, justify=tk.CENTER)
        entry_trials.insert(0, "100000")
        entry_trials.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.inputs["Trials"] = entry_trials

        self.run_btn = ttk.Button(run_frame, text="RUN (CALCULATE)", style='Run.TButton', command=self.start_simulation)
        self.run_btn.pack(fill=tk.BOTH, expand=True, pady=(0, 2))

    def create_stats_frame(self):
        self.stats_frame = tk.Frame(self.stage, bg="#2C3E50", bd=2, relief=tk.GROOVE)
        self.stats_frame.pack(fill=tk.X, padx=8, pady=(0, 6))

        left_frame = tk.Frame(self.stats_frame, bg="#2C3E50")
        left_frame.pack(side=tk.LEFT, padx=20, pady=4)
        self.lbl_eff_wishes = tk.Label(left_frame, text="Effective Budget (Wish Count): ---", fg="white", bg="#2C3E50", font=("Helvetica", 10, "bold"))
        self.lbl_eff_wishes.pack(anchor=tk.W)
        self._register_font(self.lbl_eff_wishes, 10, "bold")
        self.lbl_stardust = tk.Label(left_frame, text="Accumulated Stardust Count: ---", fg="white", bg="#2C3E50", font=("Helvetica", 10, "bold"))
        self.lbl_stardust.pack(anchor=tk.W)
        self._register_font(self.lbl_stardust, 10, "bold")

        right_frame = tk.Frame(self.stats_frame, bg="#2C3E50")
        right_frame.pack(side=tk.RIGHT, padx=20, pady=4)
        self.lbl_cr_count = tk.Label(right_frame, text="Capturing Radiance Count: ---", fg="yellow", bg="#2C3E50", font=("Helvetica", 10, "bold"))
        self.lbl_cr_count.pack(anchor=tk.W)
        self._register_font(self.lbl_cr_count, 10, "bold")
        self.lbl_cr_rate = tk.Label(right_frame, text="Capturing Radiance Rate: ---", fg="yellow", bg="#2C3E50", font=("Helvetica", 10, "bold"))
        self.lbl_cr_rate.pack(anchor=tk.W)
        self._register_font(self.lbl_cr_rate, 10, "bold")

    def create_columns_frame(self):
        self.cols_frame = tk.Frame(self.stage, bg="#F0F0F0")
        self.cols_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=0)

        self.col_texts = []
        headers = ["Target 5-Star", "Target 4-Star", "Side 4-Star 1", "Side 4-Star 2"]

        for header in headers:
            col_frm = tk.Frame(self.cols_frame, bd=1, relief=tk.SOLID)
            col_frm.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=2)
            
            lbl_hdr = tk.Label(col_frm, text=header, bg="#2980B9", fg="white", font=("Helvetica", 10, "bold"))
            lbl_hdr.pack(fill=tk.X)
            self._register_font(lbl_hdr, 10, "bold")

            lbl_avg = tk.Label(col_frm, text="Avg Copies: ---", bg="#ECF0F1", font=("Helvetica", 9))
            lbl_avg.pack(fill=tk.X)
            self._register_font(lbl_avg, 9, "normal")
            
            lbl_stay = tk.Label(col_frm, text="Stay at Cons (Exact)", bg="#BDC3C7", font=("Helvetica", 9))
            lbl_stay.pack(fill=tk.X)
            self._register_font(lbl_stay, 9, "normal")

            txt_stay = tk.Text(col_frm, height=7, width=18, state=tk.DISABLED, bg="#F4F6F7", font=("Helvetica", 9))
            txt_stay.pack(fill=tk.BOTH, expand=True, padx=2, pady=1)
            self._register_font(txt_stay, 9, "normal")
            
            lbl_reach = tk.Label(col_frm, text="Reach Cons (At Least)", bg="#BDC3C7", font=("Helvetica", 9))
            lbl_reach.pack(fill=tk.X)
            self._register_font(lbl_reach, 9, "normal")

            txt_reach = tk.Text(col_frm, height=7, width=18, state=tk.DISABLED, bg="#F4F6F7", font=("Helvetica", 9))
            txt_reach.pack(fill=tk.BOTH, expand=True, padx=2, pady=1)
            self._register_font(txt_reach, 9, "normal")
            
            self.col_texts.append((lbl_avg, txt_stay, txt_reach))

    def create_scenario_frame(self):
        self.bottom_container = tk.Frame(self.stage, pady=6, bg="#F0F0F0")
        self.bottom_container.pack(fill=tk.BOTH, expand=True, padx=8)

        self.ml_frame = tk.Frame(self.bottom_container, bd=2, relief=tk.GROOVE, bg="#E8F8F5")
        self.ml_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=2)
        lbl_ml = tk.Label(self.ml_frame, text="🟢 MOST LIKELY SCENARIO", font=("Helvetica", 10, "bold"), bg="#1ABC9C", fg="white")
        lbl_ml.pack(fill=tk.X)
        self._register_font(lbl_ml, 10, "bold")
        self.ml_lbls = self.build_scenario_labels(self.ml_frame, "#E8F8F5")

        self.wc_frame = tk.Frame(self.bottom_container, bd=2, relief=tk.GROOVE, bg="#FDEDEC")
        self.wc_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=2)
        lbl_wc = tk.Label(self.wc_frame, text="🔴 WORST CASE SCENARIO", font=("Helvetica", 10, "bold"), bg="#E74C3C", fg="white")
        lbl_wc.pack(fill=tk.X)
        self._register_font(lbl_wc, 10, "bold")
        self.wc_lbls = self.build_scenario_labels(self.wc_frame, "#FDEDEC")

        self.query_frame = tk.Frame(self.bottom_container, bd=2, relief=tk.GROOVE, bg="#F5EEF8")
        self.query_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=2)
        lbl_q = tk.Label(self.query_frame, text="🎯 CUSTOM QUERY RESULT", font=("Helvetica", 10, "bold"), bg="#8E44AD", fg="white")
        lbl_q.pack(fill=tk.X)
        self._register_font(lbl_q, 10, "bold")
        self.query_lbls = self.build_scenario_labels(self.query_frame, "#F5EEF8", is_query=True)

    def build_scenario_labels(self, parent, bg_color, is_query=False):
        lbls = {}
        if is_query:
            keys = ['targets', 'prob', 'wishes', 'empty', 'p5', 'g5', 'p4', 'g4']
        else:
            keys = ['prob', 'order', 'events', '5050', 'cr', 'p5', 'g5', 'p4', 'g4']
            
        for k in keys:
            if k == 'empty':
                lbls[k] = tk.Label(parent, text="", bg=bg_color)
            elif k == 'targets':
                lbls[k] = tk.Label(parent, text="Targets: ---", font=("Helvetica", 9, "bold"), bg=bg_color, fg="#8E44AD", anchor=tk.W)
                self._register_font(lbls[k], 9, "bold")
            elif k == 'prob' and is_query:
                lbls[k] = tk.Label(parent, text="SUCCESS PROBABILITY: ---", font=("Helvetica", 12, "bold"), bg=bg_color, fg="#27AE60", anchor=tk.W)
                self._register_font(lbls[k], 12, "bold")
            elif k == 'wishes' and is_query:
                lbls[k] = tk.Label(parent, text="Avg Wishes Needed: ---", font=("Helvetica", 10, "bold"), bg=bg_color, fg="#D35400", anchor=tk.W)
                self._register_font(lbls[k], 10, "bold")
            else:
                w: Literal["normal", "bold"] = "bold" if "p5" in k or "g5" in k else "normal"
                lbls[k] = tk.Label(parent, text="---", font=("Helvetica", 9, w), bg=bg_color, anchor=tk.W, justify=tk.LEFT)
                self._register_font(lbls[k], 9, w)
            lbls[k].pack(fill=tk.X, padx=8, pady=1)
        return lbls

    def _validate_yn_key(self, proposed: str) -> bool:
        return proposed == "" or (len(proposed) == 1 and proposed.upper() in ("Y", "N"))

    def parse_combo(self, val):
        if val == "Any": return -1
        return int(val.replace("C", "").replace("+", ""))

    def validate_inputs(self):
        yn_fields = ["5★ Guar(Y/N)", "4★ Guar(Y/N)", "Spend SG(Y/N)"]
        yn_values = {}
        for field in yn_fields:
            val = self.inputs[field].get().strip().upper()
            if val not in ("Y", "N"):
                messagebox.showerror("Error", f"Invalid value for '{field}'. Please enter only 'Y' or 'N'.")
                return None
            yn_values[field] = (val == "Y")

        try:
            raw_trials = int(self.inputs["Trials"].get())
            data = {
                'pity_5': int(self.inputs["5★ Pity"].get()),
                'guar_5': yn_values["5★ Guar(Y/N)"],
                'cr_counter': int(self.inputs["CR Counter(0-3)"].get()),
                'pity_4': int(self.inputs["4★ Pity"].get()),
                'guar_4': yn_values["4★ Guar(Y/N)"],
                'budget': int(self.inputs["Budget(Wishes)"].get()),
                'init_c5': int(self.inputs["5★ Cons(-1=None)"].get()),
                'starglitter': int(self.inputs["Current SG"].get()),
                'use_sg': yn_values["Spend SG(Y/N)"],
                'trials': min(raw_trials, 1000000),
                'init_c4_1': int(self.inputs["Target 4★ Cons"].get()),
                'init_c4_2': int(self.inputs["Side 4★-1 Cons"].get()),
                'init_c4_3': int(self.inputs["Side 4★-2 Cons"].get()),
                'q_c5': self.parse_combo(self.inputs["q_c5"].get()),
                'q_c4_1': self.parse_combo(self.inputs["q_c4_1"].get()),
                'q_c4_2': self.parse_combo(self.inputs["q_c4_2"].get()),
                'q_c4_3': self.parse_combo(self.inputs["q_c4_3"].get()),
                'raw_q_texts': [self.inputs["q_c5"].get(), self.inputs["q_c4_1"].get(), self.inputs["q_c4_2"].get(), self.inputs["q_c4_3"].get()]
            }
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers in all numeric fields.")
            return None

        range_checks = [
            (0 <= data['pity_5'] <= 89, "5★ Pity must be between 0 and 89."),
            (0 <= data['pity_4'] <= 9, "4★ Pity must be between 0 and 9."),
            (0 <= data['cr_counter'] <= 3, "CR Counter must be between 0 and 3."),
            (data['budget'] >= 0, "Budget(Wishes) cannot be negative."),
            (data['starglitter'] >= 0, "Current SG cannot be negative."),
            (-1 <= data['init_c5'] <= 6, "5★ Cons must be between -1 and 6."),
            (-1 <= data['init_c4_1'] <= 6, "Target 4★ Cons must be between -1 and 6."),
            (-1 <= data['init_c4_2'] <= 6, "Side 4★-1 Cons must be between -1 and 6."),
            (-1 <= data['init_c4_3'] <= 6, "Side 4★-2 Cons must be between -1 and 6."),
            (raw_trials >= 1, "Trials must be at least 1."),
        ]
        for ok, err_msg in range_checks:
            if not ok:
                messagebox.showerror("Error", err_msg)
                return None

        return data

    def start_simulation(self):
        data = self.validate_inputs()
        if not data: return
        
        self.run_btn.config(text="CALCULATING...", state=tk.DISABLED)
        self.root.update()
        threading.Thread(target=self.run_logic, args=(data,), daemon=True).start()

    def run_logic(self, data):
        trials = data['trials']; use_sg = data['use_sg']
        q_c5 = data['q_c5']; q_c4_1 = data['q_c4_1']; q_c4_2 = data['q_c4_2']; q_c4_3 = data['q_c4_3']
        
        res_5 = []; res_4_1 = []; res_4_2 = []; res_4_3 = []
        raw_5 = []; raw_4_1 = []; raw_4_2 = []; raw_4_3 = []
        eff_wishes = []; stardust = []; rad_triggers = []
        
        scenario_tracker = Counter()
        scenario_end_states = {} 
        
        q_success_count = 0
        q_end_states = []
        q_wishes_needed = [] # HEDEFE ULAŞMAK İÇİN GEREKEN WISH SAYISI

        def check_query(cur_5, cur_4_1, cur_4_2, cur_4_3):
            m5 = (q_c5 == -1) or (cur_5 >= q_c5)
            m41 = (q_c4_1 == -1) or (cur_4_1 >= q_c4_1)
            m42 = (q_c4_2 == -1) or (cur_4_2 >= q_c4_2)
            m43 = (q_c4_3 == -1) or (cur_4_3 >= q_c4_3)
            return m5 and m41 and m42 and m43

        for _ in range(trials):
            w = data['budget']; sg = data['starglitter']; sd = 0
            pulls = 0; rad_count = 0
            
            p5 = data['pity_5']; g5 = data['guar_5']; cr_counter = data['cr_counter']
            p4 = data['pity_4']; g4 = data['guar_4']
            
            c5 = data['init_c5']
            c4_1 = data['init_c4_1']; c4_2 = data['init_c4_2']; c4_3 = data['init_c4_3']
            
            copies_5 = 0; copies_4_1 = 0; copies_4_2 = 0; copies_4_3 = 0
            lost_5050 = 0; seq_5 = []
            
            target_reached_at = -1
            if check_query(c5, c4_1, c4_2, c4_3):
                target_reached_at = 0
            
            while w > 0 or (use_sg and sg >= 5):
                if use_sg and sg >= 5:
                    w += sg // 5
                    sg = sg % 5
                if w <= 0: break
                
                w -= 1; pulls += 1; p5 += 1; p4 += 1
                
                prob_5 = 0.006 + (0.06 * (p5 - 73)) if p5 >= 74 else 0.006
                if p5 >= 90: prob_5 = 1.0
                prob_4 = 0.051 + 0.51 if p4 >= 9 else 0.051
                if p4 >= 10: prob_4 = 1.0
                
                roll = random.random()
                
                if roll < prob_5:
                    p5 = 0
                    if g5:
                        # Guaranteed featured 5-star: does not alter Capturing Radiance counter
                        c5 += 1; copies_5 += 1; g5 = False
                        sg += 25 if c5 > 6 else 10
                        seq_5.append(f"C{min(6, c5)}{'+' if c5>6 else ''}")
                    else:
                        # Capturing Radiance Counter (0-3) model (55.00% consolidated 50/50 win rate)
                        if cr_counter >= 3:
                            c5 += 1; copies_5 += 1; cr_counter = 1; rad_count += 1
                            sg += 25 if c5 > 6 else 10
                            seq_5.append(f"C{min(6, c5)}{'+' if c5>6 else ''}(✨CR)")
                        elif random.random() < 0.5:
                            c5 += 1; copies_5 += 1; cr_counter = max(0, cr_counter - 1)
                            sg += 25 if c5 > 6 else 10
                            seq_5.append(f"C{min(6, c5)}{'+' if c5>6 else ''}")
                        else:
                            if cr_counter == 2 and random.random() < (1 / 11):
                                c5 += 1; copies_5 += 1; cr_counter = 1; rad_count += 1
                                sg += 25 if c5 > 6 else 10
                                seq_5.append(f"C{min(6, c5)}{'+' if c5>6 else ''}(✨CR)")
                            else:
                                g5 = True; cr_counter = min(3, cr_counter + 1); lost_5050 += 1; sg += 10
                                seq_5.append("Standard")
                                
                elif roll < prob_5 + prob_4:
                    p4 = 0
                    if g4 or random.random() < 0.5:
                        g4 = False
                        c_roll = random.random()
                        if c_roll < 1/3:
                            c4_1 += 1; copies_4_1 += 1; sg += 5 if c4_1 > 6 else 2
                        elif c_roll < 2/3:
                            c4_2 += 1; copies_4_2 += 1; sg += 5 if c4_2 > 6 else 2
                        else:
                            c4_3 += 1; copies_4_3 += 1; sg += 5 if c4_3 > 6 else 2
                    else:
                        g4 = True; sg += 2
                else:
                    sd += 15

                # HEDEF KONTROLÜ (Gereken wish sayısını bulmak için)
                if target_reached_at == -1 and check_query(c5, c4_1, c4_2, c4_3):
                    target_reached_at = pulls

            capped_c5 = min(6, c5); capped_c4_1 = min(6, c4_1)
            capped_c4_2 = min(6, c4_2); capped_c4_3 = min(6, c4_3)

            res_5.append(capped_c5); res_4_1.append(capped_c4_1); res_4_2.append(capped_c4_2); res_4_3.append(capped_c4_3)
            raw_5.append(copies_5); raw_4_1.append(copies_4_1); raw_4_2.append(copies_4_2); raw_4_3.append(copies_4_3)
            eff_wishes.append(pulls); stardust.append(sd); rad_triggers.append(rad_count)
            
            scenario_key = (c5, c4_1, lost_5050, rad_count, tuple(seq_5))
            scenario_tracker[scenario_key] += 1
            
            if scenario_key not in scenario_end_states:
                scenario_end_states[scenario_key] = []
            scenario_end_states[scenario_key].append((p5, p4, g5, g4))

            if target_reached_at != -1:
                q_success_count += 1
                q_wishes_needed.append(target_reached_at)
                q_end_states.append((p5, p4, g5, g4))

        try:
            self.root.after(0, self.update_gui, data, res_5, res_4_1, res_4_2, res_4_3, raw_5, raw_4_1, raw_4_2, raw_4_3, eff_wishes, stardust, rad_triggers, scenario_tracker, scenario_end_states, q_success_count, q_end_states, q_wishes_needed)
        except (tk.TclError, RuntimeError):
            pass

    def update_gui(self, data, r5, r41, r42, r43, rw5, rw41, rw42, rw43, eff_w, sd, rad, tracker, end_states, q_success_count, q_end_states, q_wishes_needed):
        trials = data['trials']
        
        self.lbl_eff_wishes.config(text=f"Effective Budget (Wish Count): {sum(eff_w)/trials:.1f}")
        self.lbl_stardust.config(text=f"Accumulated Stardust Count: {sum(sd)/trials:.0f}")
        self.lbl_cr_count.config(text=f"Capturing Radiance Count: {sum(rad)/trials:.2f}")
        cr_rate = sum(1 for x in rad if x > 0) / trials * 100
        self.lbl_cr_rate.config(text=f"Capturing Radiance Rate: {cr_rate:.2f}%")

        def update_col(col_idx, res_list, raw_list):
            lbl_avg, txt_stay, txt_reach = self.col_texts[col_idx]
            lbl_avg.config(text=f"Avg Copies: {sum(raw_list)/trials:.2f}")
            txt_stay.config(state=tk.NORMAL); txt_stay.delete(1.0, tk.END)
            txt_reach.config(state=tk.NORMAL); txt_reach.delete(1.0, tk.END)
            
            max_c = max(res_list) 
            for target_c in range(0, min(7, max_c + 1)):
                exact = sum(1 for c in res_list if c == target_c) / trials * 100
                if exact > 0.01: 
                    label = f"C{target_c}+" if target_c == 6 else f"C{target_c}"
                    txt_stay.insert(tk.END, f"{label}: {exact:.2f}%\n")
                
                cumul = sum(1 for c in res_list if c >= target_c) / trials * 100
                if cumul > 0.01: 
                    txt_reach.insert(tk.END, f"C{target_c}+: {cumul:.2f}%\n")
                
            txt_stay.config(state=tk.DISABLED)
            txt_reach.config(state=tk.DISABLED)

        update_col(0, r5, rw5)
        update_col(1, r41, rw41)
        update_col(2, r42, rw42)
        update_col(3, r43, rw43)

        def fill_scenario_data(lbls_dict, key_data, freq):
            c5, c4, lost, rad_c, seq = key_data
            ends = end_states[key_data]
            
            avg_p5 = sum(e[0] for e in ends) / len(ends)
            avg_p4 = sum(e[1] for e in ends) / len(ends)
            g5_rate = sum(1 for e in ends if e[2]) / len(ends) * 100
            g4_rate = sum(1 for e in ends if e[3]) / len(ends) * 100
            
            lbls_dict['prob'].config(text=f"Probability: {(freq/trials)*100:.3f}% ({freq} Trials)")
            
            seq_str = ' ➔ '.join(seq)
            if len(seq_str) > 55: seq_str = seq_str[:52] + "..."
            lbls_dict['order'].config(text=f"Chronological: {seq_str if seq else 'None'}")
            
            lbls_dict['events'].config(text=f"Result: 5★ ({'C6+' if c5>=6 else 'C'+str(c5) if c5>=0 else 'None'}) | Target 4★ ({'C6+' if c4>=6 else 'C'+str(c4) if c4>=0 else 'None'})")
            lbls_dict['5050'].config(text=f"50/50 Losses: {lost} Times")
            lbls_dict['cr'].config(text=f"Radiance Triggers: {rad_c} Times")
            
            lbls_dict['p5'].config(text=f"Final 5★ Pity: ~{avg_p5:.0f}", fg="#C0392B" if "E8F8F5" in lbls_dict['p5'].cget("bg") else "#900C3F")
            lbls_dict['p4'].config(text=f"Final 4★ Pity: ~{avg_p4:.0f}")
            lbls_dict['g5'].config(text=f"Final 5★ Guarantee: {'Yes' if g5_rate > 50 else 'No'} ({g5_rate:.0f}%)")
            lbls_dict['g4'].config(text=f"Final 4★ Guarantee: {'Yes' if g4_rate > 50 else 'No'} ({g4_rate:.0f}%)")

        ml_key, ml_freq = tracker.most_common(1)[0]
        fill_scenario_data(self.ml_lbls, ml_key, ml_freq)
        
        wc_key = min(tracker.keys(), key=lambda k: (k[0], k[1], -k[2]))
        wc_freq = tracker[wc_key]
        fill_scenario_data(self.wc_lbls, wc_key, wc_freq)

        # --- QUERY RESULT ---
        t_5, t_4_1, t_4_2, t_4_3 = data['raw_q_texts']
        t_str = f"5★:{t_5.replace('Any','-')} | T4★:{t_4_1.replace('Any','-')} | S1:{t_4_2.replace('Any','-')} | S2:{t_4_3.replace('Any','-')}"
        self.query_lbls['targets'].config(text=f"Targets: {t_str}")
        
        q_prob = (q_success_count / trials) * 100
        self.query_lbls['prob'].config(text=f"SUCCESS PROBABILITY: {q_prob:.2f}%")
        
        if q_success_count > 0:
            avg_w_needed = sum(q_wishes_needed) / q_success_count
            self.query_lbls['wishes'].config(text=f"Avg Wishes Needed: ~{avg_w_needed:.0f} Wishes", fg="#D35400")
            
            avg_q_p5 = sum(e[0] for e in q_end_states) / q_success_count
            avg_q_p4 = sum(e[1] for e in q_end_states) / q_success_count
            g5_q_rate = sum(1 for e in q_end_states if e[2]) / q_success_count * 100
            g4_q_rate = sum(1 for e in q_end_states if e[3]) / q_success_count * 100
            
            self.query_lbls['p5'].config(text=f"End-of-Budget 5★ Pity: ~{avg_q_p5:.0f}", fg="#8E44AD")
            self.query_lbls['p4'].config(text=f"End-of-Budget 4★ Pity: ~{avg_q_p4:.0f}")
            self.query_lbls['g5'].config(text=f"End-of-Budget 5★ Guarantee: {'Yes' if g5_q_rate > 50 else 'No'} ({g5_q_rate:.0f}%)")
            self.query_lbls['g4'].config(text=f"End-of-Budget 4★ Guarantee: {'Yes' if g4_q_rate > 50 else 'No'} ({g4_q_rate:.0f}%)")
        else:
            self.query_lbls['wishes'].config(text="Avg Wishes Needed: Not reached", fg="red")
            self.query_lbls['p5'].config(text="Target was never reached with this budget.", fg="red")
            self.query_lbls['p4'].config(text="Increase your budget or lower your targets.")
            self.query_lbls['g5'].config(text="---")
            self.query_lbls['g4'].config(text="---")

        self.run_btn.config(text="RUN (CALCULATE)", state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = GachaHackerProApp(root)
    root.mainloop()