import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from pathlib import Path

try:
    import mss
    import cv2
    import numpy as np
    from PIL import Image, ImageTk
except ImportError:
    raise SystemExit("Install dependencies first: py -m pip install -r requirements.txt")

APP_TITLE = "FISCH SCREEN HELPER"
CAPTURE_INTERVAL_MS = 250

class FischHelper:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_TITLE)
        self.root.geometry("980x700")
        self.root.minsize(760, 540)
        self.root.configure(bg="#101014")
        self.running = True
        self.after_id = None
        self.photo = None
        self.caught = 0
        self.sct = mss.mss()
        self.detect_enabled = tk.BooleanVar(value=True)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", padding=8)
        style.configure("TLabel", background="#101014", foreground="#eeeeF2")
        style.configure("TCheckbutton", background="#101014", foreground="#eeeeF2")
        style.configure("TCombobox", fieldbackground="#202028", foreground="#eeeeF2")

        header = tk.Frame(root, bg="#181820", padx=18, pady=14)
        header.pack(fill="x")
        tk.Label(header, text=APP_TITLE, bg="#181820", fg="white",
                 font=("Segoe UI", 17, "bold")).pack(side="left")
        tk.Label(header, text="VISUAL ASSISTANT", bg="#181820", fg="#9b9baa",
                 font=("Segoe UI", 9, "bold")).pack(side="right")

        controls = tk.Frame(root, bg="#101014", padx=14, pady=10)
        controls.pack(fill="x")
        tk.Label(controls, text="Monitor:", bg="#101014", fg="#eeeeF2").pack(side="left")
        self.monitor_var = tk.StringVar(value="1")
        self.monitor_box = ttk.Combobox(controls, textvariable=self.monitor_var,
                                        values=[str(i) for i in range(1, len(self.sct.monitors))],
                                        width=5, state="readonly")
        self.monitor_box.pack(side="left", padx=8)
        ttk.Button(controls, text="Pause preview", command=self.toggle).pack(side="left", padx=5)
        ttk.Button(controls, text="Screenshot", command=self.save_screenshot).pack(side="left", padx=5)
        ttk.Button(controls, text="+ Fish caught", command=self.add_fish).pack(side="left", padx=5)
        ttk.Checkbutton(controls, text="Highlight bright UI shapes",
                        variable=self.detect_enabled).pack(side="left", padx=12)

        self.preview = tk.Label(root, bg="#08080b", fg="#9999a5",
                                text="Starting screen preview…", font=("Segoe UI", 12))
        self.preview.pack(fill="both", expand=True, padx=14, pady=8)

        footer = tk.Frame(root, bg="#181820", padx=14, pady=10)
        footer.pack(fill="x")
        self.status = tk.Label(footer, text="Preview active", bg="#181820", fg="#a7e3b1")
        self.status.pack(side="left")
        self.counter = tk.Label(footer, text="Fish caught: 0", bg="#181820", fg="white")
        self.counter.pack(side="right")

        note = tk.Label(root,
            text="Visual aid only: highlights bright shapes on screen; it does not press keys, click, or play for you.",
            bg="#101014", fg="#888895", font=("Segoe UI", 9))
        note.pack(pady=(0, 8))
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.update_preview()

    def selected_monitor(self):
        try:
            return self.sct.monitors[int(self.monitor_var.get())]
        except (ValueError, IndexError):
            return self.sct.monitors[1]

    @staticmethod
    def highlight_bright_shapes(frame):
        """Mark large, bright, low-saturation UI shapes for visual reference only."""
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        mask = cv2.inRange(hsv, np.array([0, 0, 215]), np.array([180, 65, 255]))
        kernel = np.ones((3, 3), np.uint8)
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel, iterations=2)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        found = 0
        min_area = max(45, int(frame.shape[0] * frame.shape[1] * 0.000025))
        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            area = cv2.contourArea(contour)
            if area >= min_area and w >= 8 and h >= 3 and w < frame.shape[1] * 0.7:
                cv2.rectangle(frame, (x, y), (x + w, y + h), (80, 220, 150), 2)
                found += 1
        return frame, found

    def update_preview(self):
        if not self.running:
            return
        try:
            shot = self.sct.grab(self.selected_monitor())
            frame = np.array(shot)[:, :, :3].copy()  # BGRA -> BGR
            detected = 0
            if self.detect_enabled.get():
                frame, detected = self.highlight_bright_shapes(frame)
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            image = Image.fromarray(rgb)
            max_w = max(320, self.preview.winfo_width() - 20)
            max_h = max(220, self.preview.winfo_height() - 20)
            image.thumbnail((max_w, max_h))
            self.photo = ImageTk.PhotoImage(image)
            self.preview.configure(image=self.photo, text="")
            self.status.configure(
                text=f"Preview active | bright shapes highlighted: {detected}",
                fg="#a7e3b1")
        except Exception as exc:
            self.status.configure(text=f"Capture error: {exc}", fg="#ff9999")
        self.after_id = self.root.after(CAPTURE_INTERVAL_MS, self.update_preview)

    def toggle(self):
        self.running = not self.running
        if self.running:
            self.status.configure(text="Preview active", fg="#a7e3b1")
            self.update_preview()
        else:
            if self.after_id:
                self.root.after_cancel(self.after_id)
                self.after_id = None
            self.status.configure(text="Preview paused", fg="#f0c674")

    def save_screenshot(self):
        try:
            shot = self.sct.grab(self.selected_monitor())
            frame = np.array(shot)[:, :, :3]
            folder = Path.home() / "Pictures" / "FischScreenHelper"
            folder.mkdir(parents=True, exist_ok=True)
            path = folder / f"fisch-{datetime.now():%Y%m%d-%H%M%S}.png"
            cv2.imwrite(str(path), frame)
            messagebox.showinfo("Screenshot saved", f"Saved to:\n{path}")
        except Exception as exc:
            messagebox.showerror("Screenshot failed", str(exc))

    def add_fish(self):
        self.caught += 1
        self.counter.configure(text=f"Fish caught: {self.caught}")

    def close(self):
        if self.after_id:
            self.root.after_cancel(self.after_id)
        self.sct.close()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = FischHelper(root)
    root.mainloop()
