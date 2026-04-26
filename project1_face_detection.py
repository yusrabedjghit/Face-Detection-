"""
╔══════════════════════════════════════════════════════════════╗
║           PROJECT 1: Face Detection App (OpenCV)             ║
║──────────────────────────────────────────────────────────────║
║  INSTALLATION:                                               ║
║    pip install opencv-python pillow                          ║
║                                                              ║
║  RUN:                                                        ║
║    python project1_face_detection.py                        ║
╚══════════════════════════════════════════════════════════════╝
"""

import tkinter as tk
from tkinter import ttk, font
import cv2
from PIL import Image, ImageTk
import threading

class FaceDetectionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🎯 Face Detection — Real-Time")
        self.root.configure(bg="#0d1117")
        self.root.resizable(False, False)

        self.cap = None
        self.running = False
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )

        self._build_ui()

    def _build_ui(self):
        # ── Header ──────────────────────────────────────────────
        header = tk.Frame(self.root, bg="#0d1117")
        header.pack(fill="x", padx=20, pady=(16, 0))

        tk.Label(header, text="FACE DETECTION", font=("Courier New", 18, "bold"),
                 fg="#58a6ff", bg="#0d1117").pack(side="left")
        tk.Label(header, text="powered by OpenCV", font=("Courier New", 9),
                 fg="#484f58", bg="#0d1117").pack(side="left", padx=8, pady=4)

        # ── Video Frame ─────────────────────────────────────────
        cam_frame = tk.Frame(self.root, bg="#161b22", bd=0,
                             highlightthickness=2, highlightbackground="#30363d")
        cam_frame.pack(padx=20, pady=12)

        self.video_label = tk.Label(cam_frame, bg="#0d1117",
                                    width=640, height=480)
        self.video_label.pack()

        self._show_placeholder()

        # ── Stats Bar ───────────────────────────────────────────
        stats = tk.Frame(self.root, bg="#161b22", height=48,
                         highlightthickness=1, highlightbackground="#30363d")
        stats.pack(fill="x", padx=20, pady=(0, 8))

        tk.Label(stats, text="FACES DETECTED:", font=("Courier New", 10),
                 fg="#8b949e", bg="#161b22").pack(side="left", padx=16, pady=12)

        self.face_count_var = tk.StringVar(value="—")
        self.count_lbl = tk.Label(stats, textvariable=self.face_count_var,
                                  font=("Courier New", 22, "bold"),
                                  fg="#3fb950", bg="#161b22", width=3)
        self.count_lbl.pack(side="left")

        self.status_dot = tk.Label(stats, text="⬤", font=("Arial", 10),
                                   fg="#484f58", bg="#161b22")
        self.status_dot.pack(side="right", padx=16)
        tk.Label(stats, text="LIVE", font=("Courier New", 9),
                 fg="#484f58", bg="#161b22").pack(side="right")

        # ── Buttons ─────────────────────────────────────────────
        btn_row = tk.Frame(self.root, bg="#0d1117")
        btn_row.pack(pady=(4, 20))

        self.start_btn = tk.Button(
            btn_row, text="▶  START CAMERA", font=("Courier New", 11, "bold"),
            bg="#238636", fg="white", activebackground="#2ea043",
            activeforeground="white", bd=0, padx=24, pady=10, cursor="hand2",
            command=self.start_camera
        )
        self.start_btn.pack(side="left", padx=6)

        self.stop_btn = tk.Button(
            btn_row, text="■  STOP", font=("Courier New", 11, "bold"),
            bg="#21262d", fg="#f85149", activebackground="#30363d",
            activeforeground="#f85149", bd=0, padx=24, pady=10, cursor="hand2",
            command=self.stop_camera, state="disabled"
        )
        self.stop_btn.pack(side="left", padx=6)

    def _show_placeholder(self):
        img = Image.new("RGB", (640, 480), color="#0d1117")
        try:
            from PIL import ImageDraw
            draw = ImageDraw.Draw(img)
            draw.rectangle([160, 120, 480, 360], outline="#30363d", width=2)
            draw.text((265, 225), "NO FEED", fill="#484f58")
        except Exception:
            pass
        self._imgtk = ImageTk.PhotoImage(img)
        self.video_label.configure(image=self._imgtk)

    def start_camera(self):
        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            self.face_count_var.set("ERR")
            return
        self.running = True
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.status_dot.configure(fg="#3fb950")
        threading.Thread(target=self._video_loop, daemon=True).start()

    def stop_camera(self):
        self.running = False
        if self.cap:
            self.cap.release()
        self.face_count_var.set("—")
        self.status_dot.configure(fg="#484f58")
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self._show_placeholder()

    def _video_loop(self):
        while self.running:
            ret, frame = self.cap.read()
            if not ret:
                break

            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60)
            )

            for (x, y, w, h) in faces:
                cv2.rectangle(frame, (x, y), (x+w, y+h), (88, 166, 255), 2)
                cv2.rectangle(frame, (x, y-28), (x+w, y), (88, 166, 255), -1)
                cv2.putText(frame, "FACE", (x+6, y-8),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)

            count = len(faces)
            self.root.after(0, self.face_count_var.set, str(count) if count else "0")

            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(rgb)
            imgtk = ImageTk.PhotoImage(img)
            self.root.after(0, self._update_frame, imgtk)

    def _update_frame(self, imgtk):
        self._imgtk = imgtk
        self.video_label.configure(image=imgtk)

    def on_close(self):
        self.stop_camera()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = FaceDetectionApp(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()
