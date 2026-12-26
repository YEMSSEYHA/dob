import colorsys
from functools import lru_cache
import math
import random
import threading
import time
import tkinter as tk
import winsound


# ---------------------------------------------------------------------------
# Color & Math Helpers (Cached & Quantized for Fast Tk Rendering)
# ---------------------------------------------------------------------------
def clamp(value: float, low: float, high: float) -> float:
    return low if value < low else (high if value > high else value)


@lru_cache(maxsize=64)
def hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    hex_color = hex_color.lstrip("#")
    return (
        int(hex_color[0:2], 16),
        int(hex_color[2:4], 16),
        int(hex_color[4:6], 16),
    )


@lru_cache(maxsize=4096)
def _blend_quantized(fg_hex: str, bg_hex: str, step: int) -> str:
    alpha = step / 24.0
    fr, fg, fb = hex_to_rgb(fg_hex)
    br, bg, bb = hex_to_rgb(bg_hex)
    r = int(br + (fr - br) * alpha)
    g = int(bg + (fg - bg) * alpha)
    b = int(bb + (fb - bb) * alpha)
    return f"#{r:02x}{g:02x}{b:02x}"


def blend_color(fg_hex: str, bg_hex: str, alpha: float) -> str:
    step = int(clamp(alpha, 0.0, 1.0) * 24 + 0.5)
    return _blend_quantized(fg_hex, bg_hex, step)


@lru_cache(maxsize=4096)
def _hsv_quantized(h_step: int, s_step: int, v_step: int) -> str:
    r, g, b = colorsys.hsv_to_rgb(
        (h_step % 48) / 48.0,
        s_step / 16.0,
        v_step / 20.0,
    )
    return f"#{int(r * 255):02x}{int(g * 255):02x}{int(b * 255):02x}"


def hsv_to_hex(h: float, s: float, v: float) -> str:
    h_step = int((h % 1.0) * 48) % 48
    s_step = int(clamp(s, 0.0, 1.0) * 16 + 0.5)
    v_step = int(clamp(v, 0.0, 1.0) * 20 + 0.5)
    return _hsv_quantized(h_step, s_step, v_step)


# ---------------------------------------------------------------------------
# Holiday Music Thread (Pure stdlib winsound)
# ---------------------------------------------------------------------------
NOTE_FREQ = {
    "R": 0,
    "C4": 262,
    "D4": 294,
    "E4": 330,
    "F4": 349,
    "G4": 392,
    "A4": 440,
    "B4": 494,
    "C5": 523,
    "D5": 587,
    "E5": 659,
    "F5": 698,
    "G5": 784,
    "A5": 880,
}

MELODY = [
    # Jingle Bells chorus
    ("E5", 1), ("E5", 1), ("E5", 2),
    ("E5", 1), ("E5", 1), ("E5", 2),
    ("E5", 1), ("G5", 1), ("C5", 1.5), ("D5", 0.5),
    ("E5", 4),
    ("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", 0.5),
    ("F5", 1), ("E5", 1), ("E5", 1), ("E5", 0.5), ("E5", 0.5),
    ("E5", 1), ("D5", 1), ("D5", 1), ("E5", 1),
    ("D5", 2), ("G5", 2),
    ("E5", 1), ("E5", 1), ("E5", 2),
    ("E5", 1), ("E5", 1), ("E5", 2),
    ("E5", 1), ("G5", 1), ("C5", 1.5), ("D5", 0.5),
    ("E5", 4),
    ("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", 0.5),
    ("F5", 1), ("E5", 1), ("E5", 1), ("E5", 0.5), ("E5", 0.5),
    ("G5", 1), ("G5", 1), ("F5", 1), ("D5", 1),
    ("C5", 4),
    ("R", 2),
    # We Wish You a Merry Christmas
    ("D5", 1), ("G5", 1), ("G5", 0.5), ("A5", 0.5), ("G5", 0.5), ("F5", 0.5),
    ("E5", 1), ("E5", 1), ("E5", 1),
    ("A5", 1), ("A5", 0.5), ("B4", 0.5), ("A5", 0.5), ("G5", 0.5),
    ("F5", 1), ("D5", 1), ("D5", 1),
    ("B4", 1), ("B4", 0.5), ("C5", 0.5), ("B4", 0.5), ("A5", 0.5),
    ("G5", 1), ("E5", 1), ("D5", 0.5), ("D5", 0.5),
    ("E5", 1), ("A5", 1), ("F5", 1),
    ("G5", 3),
    ("R", 3),
]


class HolidayMusicPlayer:
    """Plays looping holiday chimes in a background daemon thread."""

    def __init__(self) -> None:
        self.enabled = True
        self._stop_event = threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def toggle(self) -> bool:
        self.enabled = not self.enabled
        return self.enabled

    def stop(self) -> None:
        self._stop_event.set()

    def _run(self) -> None:
        beat_ms = 210
        idx = 0
        while not self._stop_event.is_set():
            if not self.enabled:
                self._stop_event.wait(0.1)
                continue

            note, beats = MELODY[idx]
            idx = (idx + 1) % len(MELODY)
            freq = NOTE_FREQ.get(note, 0)
            total_ms = int(beats * beat_ms)

            if freq > 0:
                play_ms = max(40, total_ms - 28)
                try:
                    winsound.Beep(freq, play_ms)
                except Exception:
                    # Audio beep may be unavailable in silent/virtual environments.
                    pass
                self._stop_event.wait(0.028)
            else:
                self._stop_event.wait(total_ms / 1000.0)


# ---------------------------------------------------------------------------
# Color Themes
# ---------------------------------------------------------------------------
THEMES = [
    {
        "name": "Classic Holiday",
        "sky": "#061124",
        "sky_glow": "#0f274a",
        "ground": "#cfe4fc",
        "ground_back": "#244770",
        "foliage": ["#0d4f32", "#146c43", "#1b8a57", "#23a86b", "#2dc682"],
        "ornaments": ["#ff3355", "#ffd166", "#38bdf8", "#f472b6", "#fb923c", "#ffffff"],
        "garland_a": "#ffd166",
        "garland_b": "#38bdf8",
        "star": "#ffe066",
        "title": "#ffd166",
    },
    {
        "name": "Aurora Crystal",
        "sky": "#041322",
        "sky_glow": "#0c2d48",
        "ground": "#d2f0fc",
        "ground_back": "#1d516e",
        "foliage": ["#0b4f5c", "#0e6f7a", "#14919b", "#22b8cf", "#5eead4"],
        "ornaments": ["#67e8f9", "#a78bfa", "#f472b6", "#fde047", "#34d399", "#ffffff"],
        "garland_a": "#67e8f9",
        "garland_b": "#c084fc",
        "star": "#a5f3fc",
        "title": "#7dd3fc",
    },
    {
        "name": "Royal Gold",
        "sky": "#100720",
        "sky_glow": "#261242",
        "ground": "#ede0fc",
        "ground_back": "#482b6e",
        "foliage": ["#114b34", "#186b49", "#1f875c", "#34a874", "#4ec78d"],
        "ornaments": ["#ffd700", "#ff4d6d", "#fff3b0", "#ff9f1c", "#e0aaff", "#ffffff"],
        "garland_a": "#ffea70",
        "garland_b": "#ff6b9d",
        "star": "#fff099",
        "title": "#ffdf70",
    },
]


# ---------------------------------------------------------------------------
# 3D Christmas Scene App
# ---------------------------------------------------------------------------
class Christmas3DApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.width = 960
        self.height = 720
        self.theme_idx = 0

        self.root.title("Merry Christmas 3D - Interactive Celebration")
        self.root.geometry(f"{self.width}x{self.height}")
        self.root.minsize(680, 540)
        self.root.configure(bg=THEMES[self.theme_idx]["sky"])

        self.canvas = tk.Canvas(
            self.root,
            width=self.width,
            height=self.height,
            bg=THEMES[self.theme_idx]["sky"],
            highlightthickness=0,
        )
        self.canvas.pack(fill="both", expand=True)

        # Camera & interaction state
        self.yaw = 0.0
        self.pitch = 0.17
        self.cam_dist = 620.0
        self.fov = 560.0
        self.auto_spin = True

        self._drag_start: tuple[int, int] | None = None
        self._drag_moved = False

        # Scene objects
        self.foliage_points: list[dict] = []
        self.garland_points: list[dict] = []
        self.ornaments: list[dict] = []
        self.trunk_points: list[dict] = []
        self.gift_boxes: list[dict] = []
        self.snow_ground_points: list[dict] = []

        self.bg_stars: list[dict] = []
        self.snowflakes: list[dict] = []
        self.shooting_stars: list[dict] = []
        self.rockets: list[dict] = []
        self.sparks: list[dict] = []

        self._next_auto_firework = 1.4
        self._next_shooting_star = 3.2

        self._build_scene_geometry()
        self._build_atmosphere()
        self._draw_static_backdrop()

        self.music = HolidayMusicPlayer()

        # Bind controls
        self.canvas.bind("<Configure>", self._on_resize)
        self.canvas.bind("<ButtonPress-1>", self._on_mouse_down)
        self.canvas.bind("<B1-Motion>", self._on_mouse_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_mouse_up)
        self.canvas.bind("<MouseWheel>", self._on_mouse_wheel)

        self.root.bind("<space>", lambda _e: self.launch_salvo(4))
        self.root.bind("<Key-m>", self._toggle_music)
        self.root.bind("<Key-M>", self._toggle_music)
        self.root.bind("<Key-t>", self._cycle_theme)
        self.root.bind("<Key-T>", self._cycle_theme)
        self.root.bind("<Key-r>", self._toggle_spin)
        self.root.bind("<Key-R>", self._toggle_spin)
        self.root.bind("<Escape>", lambda _e: self.shutdown())
        self.root.protocol("WM_DELETE_WINDOW", self.shutdown)

        self._running = True
        self._start_time = time.perf_counter()
        self._last_time = self._start_time
        self._after_id: str | None = None
        self._animate()

    # ------------------------------------------------------------------
    # Scene Construction
    # ------------------------------------------------------------------
    def _build_scene_geometry(self) -> None:
        rng = random.Random(2026)

        # 1. Trunk cylinder points (y from -205 to -142)
        for _ in range(26):
            angle = rng.uniform(0, math.tau)
            rad = rng.uniform(12, 22)
            y = rng.uniform(-205, -142)
            self.trunk_points.append(
                {
                    "x": rad * math.cos(angle),
                    "y": y,
                    "z": rad * math.sin(angle),
                    "size": rng.uniform(5.0, 7.5),
                    "color": rng.choice(["#5c3a21", "#6f4528", "#825230", "#4a2e1a"]),
                }
            )

        # 2. Layered scalloped 3D tree foliage (y from -150 to +174)
        bough_count = 8
        foliage_total = 215
        for i in range(foliage_total):
            u = (i + rng.uniform(0.0, 0.85)) / foliage_total
            y = -150.0 + u * 324.0
            base_r = 154.0 * ((1.0 - u) ** 0.85) + 4.0

            tier_pos = (u * bough_count) % 1.0
            tier_factor = 0.62 + 0.44 * (1.0 - tier_pos)
            angle = rng.uniform(0, math.tau)
            lobe_wave = 0.86 + 0.16 * math.cos(6.0 * angle + u * 7.0)
            radial_fill = rng.uniform(0.45, 1.0) ** 0.65
            r = base_r * tier_factor * lobe_wave * radial_fill

            self.foliage_points.append(
                {
                    "x": r * math.cos(angle),
                    "y": y,
                    "z": r * math.sin(angle),
                    "size": 4.2 + (1.0 - u) * 4.4 + rng.uniform(-0.5, 0.8),
                    "shade_idx": rng.randint(0, 4),
                    "frosted": (radial_fill > 0.88 and rng.random() < 0.28),
                }
            )

        # 3. Dual helical light garlands
        for spiral_id in (0, 1):
            phase_offset = spiral_id * math.pi
            steps = 46
            for i in range(steps):
                u = i / (steps - 1)
                y = -142.0 + u * 312.0
                r = 159.0 * ((1.0 - u) ** 0.84) + 6.0
                theta = u * 4.4 * math.tau + phase_offset
                self.garland_points.append(
                    {
                        "x": r * math.cos(theta),
                        "y": y,
                        "z": r * math.sin(theta),
                        "u": u,
                        "spiral": spiral_id,
                    }
                )

        # 4. Twinkling ornaments
        for _ in range(52):
            u = rng.uniform(0.05, 0.92)
            y = -145.0 + u * 315.0
            r = (152.0 * ((1.0 - u) ** 0.85) + 5.0) * rng.uniform(0.85, 1.03)
            theta = rng.uniform(0, math.tau)
            self.ornaments.append(
                {
                    "x": r * math.cos(theta),
                    "y": y,
                    "z": r * math.sin(theta),
                    "color_idx": rng.randint(0, 5),
                    "radius": rng.uniform(5.0, 8.0),
                    "speed": rng.uniform(2.0, 4.6),
                    "phase": rng.uniform(0, math.tau),
                }
            )

        # 5. Snowy ground ring under the tree
        for _ in range(28):
            theta = rng.uniform(0, math.tau)
            r = rng.uniform(30, 180)
            self.snow_ground_points.append(
                {
                    "x": r * math.cos(theta),
                    "y": -208.0 + rng.uniform(-3.0, 3.0),
                    "z": r * math.sin(theta),
                    "size": rng.uniform(4.2, 7.2),
                    "alpha": rng.uniform(0.4, 0.85),
                }
            )

        # 6. 3D Gift boxes sitting around the base of the tree
        self.gift_boxes = [
            {
                "cx": -72.0, "cy": -190.0, "cz": 68.0,
                "w": 38.0, "h": 30.0, "d": 38.0, "yaw": 0.35,
                "body": "#d62828", "top": "#f77f00", "side": "#9e1c1c", "ribbon": "#ffd166",
            },
            {
                "cx": 82.0, "cy": -186.0, "cz": 45.0,
                "w": 44.0, "h": 36.0, "d": 40.0, "yaw": -0.45,
                "body": "#1d4ed8", "top": "#3b82f6", "side": "#1e3a8a", "ribbon": "#e2e8f0",
            },
            {
                "cx": 15.0, "cy": -192.0, "cz": -92.0,
                "w": 34.0, "h": 26.0, "d": 34.0, "yaw": 0.72,
                "body": "#be185d", "top": "#ec4899", "side": "#831843", "ribbon": "#fde047",
            },
            {
                "cx": -95.0, "cy": -192.0, "cz": -54.0,
                "w": 32.0, "h": 26.0, "d": 32.0, "yaw": -0.25,
                "body": "#0f766e", "top": "#14b8a6", "side": "#115e59", "ribbon": "#ffd166",
            },
        ]

    def _build_atmosphere(self) -> None:
        rng = random.Random(99)
        for _ in range(58):
            self.bg_stars.append(
                {
                    "nx": rng.uniform(0.02, 0.98),
                    "ny": rng.uniform(0.02, 0.68),
                    "size": rng.uniform(1.4, 2.8),
                    "speed": rng.uniform(1.2, 3.6),
                    "phase": rng.uniform(0, math.tau),
                    "tint": rng.choice(["#ffffff", "#cfe8ff", "#fff1c9"]),
                }
            )

        for _ in range(72):
            depth = rng.uniform(0.25, 1.0)
            self.snowflakes.append(
                {
                    "x": rng.uniform(0, self.width),
                    "y": rng.uniform(0, self.height),
                    "depth": depth,
                    "vy": 26.0 + depth * 64.0,
                    "sway_amp": rng.uniform(10.0, 28.0) * depth,
                    "sway_freq": rng.uniform(0.8, 2.0),
                    "phase": rng.uniform(0, math.tau),
                }
            )

    # ------------------------------------------------------------------
    # Static Sky Accents & Snowy Horizon (No Full-Screen Overdraw)
    # ------------------------------------------------------------------
    def _draw_static_backdrop(self) -> None:
        self.canvas.delete("static_bg")
        w, h = self.width, self.height
        theme = THEMES[self.theme_idx]
        self.canvas.configure(bg=theme["sky"])
        self.root.configure(bg=theme["sky"])

        # Crescent/glowing moon in top-right sky (compact bounding box)
        mx, my = w * 0.85, h * 0.16
        for r, alpha in ((58, 0.12), (38, 0.24), (26, 0.42)):
            glow_col = blend_color("#dbeafe", theme["sky"], alpha)
            self.canvas.create_oval(
                mx - r, my - r, mx + r, my + r,
                fill=glow_col, outline="", tags=("static_bg",)
            )
        self.canvas.create_oval(
            mx - 19, my - 19, mx + 19, my + 19,
            fill="#f8fafc", outline="", tags=("static_bg",)
        )

        # Distant & foreground snowy hills at the bottom only
        self.canvas.create_polygon(
            0, h,
            0, h * 0.80,
            w * 0.24, h * 0.74,
            w * 0.56, h * 0.79,
            w * 0.84, h * 0.73,
            w, h * 0.78,
            w, h,
            fill=theme["ground_back"], outline="", tags=("static_bg",)
        )

        hill_front = blend_color(theme["ground"], theme["sky"], 0.76)
        self.canvas.create_polygon(
            0, h,
            0, h * 0.86,
            w * 0.30, h * 0.81,
            w * 0.65, h * 0.85,
            w, h * 0.80,
            w, h,
            fill=hill_front, outline="", tags=("static_bg",)
        )
        self.canvas.tag_lower("static_bg")

    # ------------------------------------------------------------------
    # Input Handlers
    # ------------------------------------------------------------------
    def _on_resize(self, event: tk.Event) -> None:
        if event.width != self.width or event.height != self.height:
            self.width = max(320, event.width)
            self.height = max(240, event.height)
            self._draw_static_backdrop()

    def _on_mouse_down(self, event: tk.Event) -> None:
        self._drag_start = (event.x, event.y)
        self._drag_moved = False

    def _on_mouse_drag(self, event: tk.Event) -> None:
        if self._drag_start is None:
            return
        dx = event.x - self._drag_start[0]
        dy = event.y - self._drag_start[1]
        if abs(dx) > 3 or abs(dy) > 3:
            self._drag_moved = True
        self.yaw += dx * 0.009
        self.pitch = clamp(self.pitch + dy * 0.006, 0.0, 0.72)
        self._drag_start = (event.x, event.y)

    def _on_mouse_up(self, event: tk.Event) -> None:
        if not self._drag_moved:
            self.launch_firework(target_x=event.x, target_y=event.y)
        self._drag_start = None

    def _on_mouse_wheel(self, event: tk.Event) -> None:
        step = -35.0 if event.delta > 0 else 35.0
        self.cam_dist = clamp(self.cam_dist + step, 380.0, 920.0)

    def _toggle_music(self, _event: tk.Event | None = None) -> None:
        self.music.toggle()

    def _cycle_theme(self, _event: tk.Event | None = None) -> None:
        self.theme_idx = (self.theme_idx + 1) % len(THEMES)
        self._draw_static_backdrop()

    def _toggle_spin(self, _event: tk.Event | None = None) -> None:
        self.auto_spin = not self.auto_spin

    # ------------------------------------------------------------------
    # Fireworks & Shooting Stars
    # ------------------------------------------------------------------
    def launch_firework(
        self, target_x: float | None = None, target_y: float | None = None
    ) -> None:
        w, h = self.width, self.height
        tx = target_x if target_x is not None else random.uniform(w * 0.14, w * 0.86)
        ty = target_y if target_y is not None else random.uniform(h * 0.10, h * 0.44)
        sx = tx + random.uniform(-65, 65)
        sy = h - 15.0
        flight_time = random.uniform(0.45, 0.72)
        hue = random.random()

        self.rockets.append(
            {
                "x": sx,
                "y": sy,
                "vx": (tx - sx) / flight_time,
                "vy": (ty - sy) / flight_time,
                "life": flight_time,
                "hue": hue,
                "trail": [],
            }
        )

    def launch_salvo(self, count: int = 4) -> None:
        for i in range(count):
            tx = self.width * (0.16 + 0.68 * (i / max(1, count - 1))) + random.uniform(-30, 30)
            ty = random.uniform(self.height * 0.12, self.height * 0.38)
            self.launch_firework(tx, ty)

    def _explode_firework(self, x: float, y: float, base_hue: float) -> None:
        style = random.choice(["sphere", "ring", "double"])
        count = 28 if style != "double" else 34
        for i in range(count):
            if style == "ring":
                ang = (i / count) * math.tau + random.uniform(-0.08, 0.08)
                speed = random.uniform(135, 175)
            else:
                ang = random.uniform(0, math.tau)
                speed = random.uniform(55, 210)
            hue = base_hue if style != "double" else (base_hue + (0.14 if i % 2 else 0.0))
            self.sparks.append(
                {
                    "x": x,
                    "y": y,
                    "vx": speed * math.cos(ang),
                    "vy": speed * math.sin(ang),
                    "life": random.uniform(0.75, 1.3),
                    "max_life": 1.3,
                    "hue": (hue + random.uniform(-0.04, 0.04)) % 1.0,
                    "size": random.uniform(2.4, 4.4),
                }
            )

    def _spawn_shooting_star(self) -> None:
        from_left = random.random() < 0.5
        x = random.uniform(0.08, 0.45) * self.width if from_left else random.uniform(0.55, 0.92) * self.width
        y = random.uniform(0.05, 0.25) * self.height
        vx = random.uniform(360, 520) * (1 if from_left else -1)
        vy = random.uniform(120, 220)
        self.shooting_stars.append(
            {"x": x, "y": y, "vx": vx, "vy": vy, "life": 0.65, "max_life": 0.65}
        )

    # ------------------------------------------------------------------
    # Frame Update & Render Loop
    # ------------------------------------------------------------------
    def _update_physics(self, dt: float, elapsed: float) -> None:
        if self.auto_spin and self._drag_start is None:
            self.yaw += dt * 0.54

        self._next_auto_firework -= dt
        if self._next_auto_firework <= 0:
            self.launch_firework()
            self._next_auto_firework = random.uniform(2.0, 3.6)

        self._next_shooting_star -= dt
        if self._next_shooting_star <= 0:
            self._spawn_shooting_star()
            self._next_shooting_star = random.uniform(4.0, 7.2)

        remaining_rockets = []
        for r in self.rockets:
            r["trail"].append((r["x"], r["y"]))
            if len(r["trail"]) > 6:
                r["trail"].pop(0)
            r["x"] += r["vx"] * dt
            r["y"] += r["vy"] * dt
            r["life"] -= dt
            if r["life"] <= 0:
                self._explode_firework(r["x"], r["y"], r["hue"])
            else:
                remaining_rockets.append(r)
        self.rockets = remaining_rockets

        drag = 0.975 ** (dt * 60.0)
        remaining_sparks = []
        for sp in self.sparks:
            sp["vx"] *= drag
            sp["vy"] = sp["vy"] * drag + 165.0 * dt
            sp["x"] += sp["vx"] * dt
            sp["y"] += sp["vy"] * dt
            sp["life"] -= dt
            if sp["life"] > 0:
                remaining_sparks.append(sp)
        self.sparks = remaining_sparks

        remaining_shooting = []
        for st in self.shooting_stars:
            st["x"] += st["vx"] * dt
            st["y"] += st["vy"] * dt
            st["life"] -= dt
            if st["life"] > 0:
                remaining_shooting.append(st)
        self.shooting_stars = remaining_shooting

        for sf in self.snowflakes:
            sf["y"] += sf["vy"] * dt
            sf["x"] += math.cos(elapsed * sf["sway_freq"] + sf["phase"]) * sf["sway_amp"] * dt
            if sf["y"] > self.height + 10:
                sf["y"] = -10.0
                sf["x"] = random.uniform(0, self.width)
            if sf["x"] < -15:
                sf["x"] = self.width + 15
            elif sf["x"] > self.width + 15:
                sf["x"] = -15

    def _draw_dynamic_scene(self, elapsed: float) -> None:
        canvas = self.canvas
        canvas.delete("dyn")
        theme = THEMES[self.theme_idx]
        w, h = self.width, self.height
        sky = theme["sky"]

        cos_y, sin_y = math.cos(self.yaw), math.sin(self.yaw)
        cos_p, sin_p = math.cos(self.pitch), math.sin(self.pitch)
        cam_dist = self.cam_dist
        fov = self.fov
        cx_screen = w * 0.5
        cy_screen = h * 0.53

        def project(x: float, y: float, z: float):
            rx = x * cos_y - z * sin_y
            rz = x * sin_y + z * cos_y
            ry = y * cos_p - rz * sin_p
            rz2 = y * sin_p + rz * cos_p
            depth = rz2 + cam_dist
            if depth < 40.0:
                return None
            scale = fov / depth
            return cx_screen + rx * scale, cy_screen - ry * scale, depth, scale

        # 1. Background twinkling stars
        for st in self.bg_stars:
            tw = 0.45 + 0.55 * math.sin(elapsed * st["speed"] + st["phase"])
            col = blend_color(st["tint"], sky, tw)
            sx, sy = st["nx"] * w, st["ny"] * h
            r = st["size"] * (0.7 + 0.4 * tw)
            canvas.create_oval(
                sx - r, sy - r, sx + r, sy + r, fill=col, outline="", tags=("dyn",)
            )

        # 2. Shooting stars
        for sh in self.shooting_stars:
            alpha = clamp(sh["life"] / sh["max_life"], 0.0, 1.0)
            col = blend_color("#ffffff", sky, alpha)
            tx = sh["x"] - sh["vx"] * 0.09
            ty = sh["y"] - sh["vy"] * 0.09
            canvas.create_line(
                tx, ty, sh["x"], sh["y"], fill=col, width=2.4, capstyle="round", tags=("dyn",)
            )

        # 3. Fireworks
        for r in self.rockets:
            r_col = hsv_to_hex(r["hue"], 0.55, 1.0)
            if len(r["trail"]) >= 2:
                pts = [coord for p in r["trail"] for coord in p] + [r["x"], r["y"]]
                canvas.create_line(
                    *pts, fill=r_col, width=2.2, capstyle="round", tags=("dyn",)
                )
            canvas.create_oval(
                r["x"] - 3, r["y"] - 3, r["x"] + 3, r["y"] + 3,
                fill="#ffffff", outline="", tags=("dyn",)
            )

        for sp in self.sparks:
            life_ratio = clamp(sp["life"] / sp["max_life"], 0.0, 1.0)
            flicker = 1.0 if life_ratio > 0.35 or int(elapsed * 24 + sp["x"]) % 2 == 0 else 0.35
            col = hsv_to_hex(sp["hue"], 0.82, life_ratio * flicker)
            sr = sp["size"] * (0.45 + 0.65 * life_ratio)
            canvas.create_oval(
                sp["x"] - sr, sp["y"] - sr, sp["x"] + sr, sp["y"] + sr,
                fill=col, outline="", tags=("dyn",)
            )

        # 4. Collect depth-sorted 3D items using lightweight tuples (no closures!)
        # Kinds: 0=oval(x,y,rx,ry,col), 1=glow_dot(x,y,gr,cr,gc,cc),
        #        2=poly(pts,fill,outline,width), 3=line(x0,y0,x1,y1,col,width)
        queue: list[tuple] = []

        for sg in self.snow_ground_points:
            p = project(sg["x"], sg["y"], sg["z"])
            if p:
                sx, sy, depth, scale = p
                r = sg["size"] * scale
                col = blend_color(theme["ground"], sky, sg["alpha"])
                queue.append((depth, 0, sx, sy, r, r * 0.45, col))

        for tr in self.trunk_points:
            p = project(tr["x"], tr["y"], tr["z"])
            if p:
                sx, sy, depth, scale = p
                r = tr["size"] * scale
                queue.append((depth, 0, sx, sy, r, r, tr["color"]))

        for box in self.gift_boxes:
            self._queue_gift_box(box, project, queue)

        foliage_cols = theme["foliage"]
        for fp in self.foliage_points:
            p = project(fp["x"], fp["y"], fp["z"])
            if p:
                sx, sy, depth, scale = p
                r = fp["size"] * scale
                depth_factor = clamp(1.18 - (depth - 420.0) / 480.0, 0.42, 1.0)
                base_col = "#e6f7ff" if fp["frosted"] else foliage_cols[fp["shade_idx"]]
                col = blend_color(base_col, sky, depth_factor)
                queue.append((depth, 0, sx, sy, r, r, col))

        garland_a = theme["garland_a"]
        garland_b = theme["garland_b"]
        for gp in self.garland_points:
            p = project(gp["x"], gp["y"], gp["z"])
            if p:
                sx, sy, depth, scale = p
                pulse = 0.55 + 0.45 * math.sin(elapsed * 4.5 - gp["u"] * 12.0 + gp["spiral"] * 2.0)
                base_hex = garland_a if gp["spiral"] == 0 else garland_b
                glow_hex = blend_color(base_hex, sky, 0.44 * pulse)
                core_hex = blend_color("#ffffff", base_hex, 0.5 + 0.5 * pulse)
                glow_r = (5.4 + 2.4 * pulse) * scale
                core_r = (2.4 + 0.9 * pulse) * scale
                queue.append((depth - 0.5, 1, sx, sy, glow_r, core_r, glow_hex, core_hex))

        orn_cols = theme["ornaments"]
        for orn in self.ornaments:
            p = project(orn["x"], orn["y"], orn["z"])
            if p:
                sx, sy, depth, scale = p
                twinkle = 0.65 + 0.35 * math.sin(elapsed * orn["speed"] + orn["phase"])
                base_col = orn_cols[orn["color_idx"]]
                glow_col = blend_color(base_col, sky, 0.38 * twinkle)
                body_col = blend_color("#ffffff", base_col, 0.25 * twinkle)
                r = orn["radius"] * scale
                queue.append((depth - 1.0, 1, sx, sy, r * 1.65, r, glow_col, body_col))

        self._queue_top_star(elapsed, theme, project, queue)

        # Draw 3D objects back-to-front
        queue.sort(key=lambda item: item[0], reverse=True)
        for item in queue:
            kind = item[1]
            if kind == 0:
                _, _, x, y, rx, ry, col = item
                canvas.create_oval(
                    x - rx, y - ry, x + rx, y + ry, fill=col, outline="", tags=("dyn",)
                )
            elif kind == 1:
                _, _, x, y, gr, cr, gc, cc = item
                canvas.create_oval(
                    x - gr, y - gr, x + gr, y + gr, fill=gc, outline="", tags=("dyn",)
                )
                canvas.create_oval(
                    x - cr, y - cr, x + cr, y + cr, fill=cc, outline="", tags=("dyn",)
                )
            elif kind == 2:
                _, _, pts, fill_c, out_c, width = item
                canvas.create_polygon(
                    *pts, fill=fill_c, outline=out_c, width=width, tags=("dyn",)
                )
            elif kind == 3:
                _, _, x0, y0, x1, y1, col, width = item
                canvas.create_line(x0, y0, x1, y1, fill=col, width=width, tags=("dyn",))

        # 5. Falling snowflakes
        for sf in self.snowflakes:
            r = 1.4 + sf["depth"] * 2.5
            col = blend_color("#ffffff", sky, 0.45 + 0.55 * sf["depth"])
            canvas.create_oval(
                sf["x"] - r, sf["y"] - r, sf["x"] + r, sf["y"] + r,
                fill=col, outline="", tags=("dyn",)
            )

        # 6. Title & bottom HUD
        self._draw_hud(elapsed, theme)

    def _queue_gift_box(self, box: dict, project, queue: list) -> None:
        hw, hh, hd = box["w"] * 0.5, box["h"] * 0.5, box["d"] * 0.5
        cos_b, sin_b = math.cos(box["yaw"]), math.sin(box["yaw"])

        local_verts = (
            (-hw, -hh, -hd), (hw, -hh, -hd), (hw, hh, -hd), (-hw, hh, -hd),
            (-hw, -hh, hd), (hw, -hh, hd), (hw, hh, hd), (-hw, hh, hd),
        )
        proj_verts = []
        depths = []
        for lx, ly, lz in local_verts:
            wx = box["cx"] + lx * cos_b - lz * sin_b
            wy = box["cy"] + ly
            wz = box["cz"] + lx * sin_b + lz * cos_b
            p = project(wx, wy, wz)
            if not p:
                return
            proj_verts.append((p[0], p[1]))
            depths.append(p[2])

        faces = (
            ((0, 1, 2, 3), box["side"]),
            ((4, 5, 6, 7), box["body"]),
            ((0, 4, 7, 3), box["side"]),
            ((1, 5, 6, 2), box["body"]),
            ((3, 2, 6, 7), box["top"]),
        )
        for idxs, col in faces:
            avg_depth = (depths[idxs[0]] + depths[idxs[1]] + depths[idxs[2]] + depths[idxs[3]]) * 0.25
            pts = (
                proj_verts[idxs[0]][0], proj_verts[idxs[0]][1],
                proj_verts[idxs[1]][0], proj_verts[idxs[1]][1],
                proj_verts[idxs[2]][0], proj_verts[idxs[2]][1],
                proj_verts[idxs[3]][0], proj_verts[idxs[3]][1],
            )
            queue.append((avg_depth, 2, pts, col, box["ribbon"], 1.5))

        top_depth = (depths[3] + depths[2] + depths[6] + depths[7]) * 0.25 - 0.3
        p3, p2, p6, p7 = proj_verts[3], proj_verts[2], proj_verts[6], proj_verts[7]
        queue.append((
            top_depth, 3,
            (p3[0] + p2[0]) * 0.5, (p3[1] + p2[1]) * 0.5,
            (p7[0] + p6[0]) * 0.5, (p7[1] + p6[1]) * 0.5,
            box["ribbon"], 2.8,
        ))
        queue.append((
            top_depth, 3,
            (p3[0] + p7[0]) * 0.5, (p3[1] + p7[1]) * 0.5,
            (p2[0] + p6[0]) * 0.5, (p2[1] + p6[1]) * 0.5,
            box["ribbon"], 2.8,
        ))

    def _queue_top_star(self, elapsed: float, theme: dict, project, queue: list) -> None:
        star_y = 196.0
        center_proj = project(0.0, star_y, 0.0)
        if not center_proj:
            return
        cx, cy, c_depth, scale = center_proj
        pulse = 0.78 + 0.22 * math.sin(elapsed * 4.2)
        sky = theme["sky"]

        for mult, alpha in ((50, 0.14), (34, 0.28), (22, 0.52)):
            rad = mult * scale * pulse
            gcol = blend_color(theme["star"], sky, alpha)
            queue.append((c_depth - 1.5, 0, cx, cy, rad, rad, gcol))

        spin = elapsed * 1.4
        cos_s, sin_s = math.cos(spin), math.sin(spin)
        star_pts = []
        for i in range(10):
            ang = math.pi * 0.5 + i * math.pi * 0.2
            rad = 25.0 if i % 2 == 0 else 10.5
            ca, sa = math.cos(ang), math.sin(ang)
            lx = rad * ca * cos_s
            ly = rad * sa
            lz = rad * ca * sin_s
            p = project(lx, star_y + ly, lz)
            if not p:
                return
            star_pts.extend((p[0], p[1]))

        queue.append((c_depth - 2.0, 2, tuple(star_pts), theme["star"], "#ffffff", 1.6))

    def _draw_hud(self, elapsed: float, theme: dict) -> None:
        w, h = self.width, self.height
        sky = theme["sky"]
        shimmer = 0.65 + 0.35 * math.sin(elapsed * 2.5)
        title_col = blend_color("#ffffff", theme["title"], 0.35 * shimmer)
        shadow_col = blend_color(theme["title"], sky, 0.35)

        title_y = max(36, int(h * 0.075))
        self.canvas.create_text(
            w * 0.5 + 2, title_y + 2,
            text="MERRY CHRISTMAS",
            fill=shadow_col,
            font=("Segoe UI", 28, "bold"),
            tags=("dyn",),
        )
        self.canvas.create_text(
            w * 0.5, title_y,
            text="MERRY CHRISTMAS",
            fill=title_col,
            font=("Segoe UI", 28, "bold"),
            tags=("dyn",),
        )
        self.canvas.create_text(
            w * 0.5, title_y + 30,
            text=f"Theme: {theme['name']}  |  Music: {'ON' if self.music.enabled else 'OFF'}",
            fill="#cbd5e1",
            font=("Segoe UI", 10, "bold"),
            tags=("dyn",),
        )

        controls = (
            "Drag: Rotate 3D   |   Scroll: Zoom   |   Click: Fireworks   |   "
            "Space: Big Burst   |   T: Theme   |   M: Music   |   R: Auto-Spin   |   Esc: Exit"
        )
        bar_bg = blend_color("#020617", sky, 0.72)
        self.canvas.create_rectangle(
            0, h - 30, w, h, fill=bar_bg, outline="", tags=("dyn",)
        )
        self.canvas.create_text(
            w * 0.5, h - 15,
            text=controls,
            fill="#e2e8f0",
            font=("Segoe UI", 9),
            tags=("dyn",),
        )

    def _animate(self) -> None:
        if not self._running:
            return
        now = time.perf_counter()
        dt = min(0.05, now - self._last_time)
        self._last_time = now
        elapsed = now - self._start_time

        self._update_physics(dt, elapsed)
        self._draw_dynamic_scene(elapsed)
        self._after_id = self.root.after(16, self._animate)

    def shutdown(self) -> None:
        self._running = False
        if self._after_id is not None:
            try:
                self.root.after_cancel(self._after_id)
            except Exception:
                pass
        self.music.stop()
        try:
            self.root.destroy()
        except Exception:
            pass


def main() -> None:
    root = tk.Tk()
    Christmas3DApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
