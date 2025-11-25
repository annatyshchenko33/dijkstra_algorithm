import tkinter as tk
from tkinter import ttk, messagebox
import networkx as nx
import math
import heapq

CITY_COORDS_GEO = {
    "Київ": (50.4501, 30.5234), "Житомир": (50.2547, 28.6587), "Вінниця": (49.2331, 28.4682),
    "Черкаси": (49.4444, 32.0598), "Чернігів": (51.5055, 31.2849), "Полтава": (49.5883, 34.5514),
    "Суми": (50.9077, 34.7981), "Харків": (49.9935, 36.2304), "Луганськ": (48.5740, 39.3078),
    "Донецьк": (48.0159, 37.8029), "Маріуполь": (47.0951, 37.5413), "Запоріжжя": (47.8388, 35.1396),
    "Мелітополь": (46.8486, 35.3658), "Сімферополь": (44.9521, 34.1024), "Севастополь": (44.6168, 33.5253),
    "Херсон": (46.6354, 32.6169), "Миколаїв": (46.9750, 31.9946), "Одеса": (46.4825, 30.7233),
    "Кропивницький": (48.5079, 32.2623), "Кривий Ріг": (47.9105, 33.3918), "Дніпро": (48.4647, 35.0462),
    "Львів": (49.8397, 24.0297), "Тернопіль": (49.5535, 25.5948), "Івано-Франківськ": (48.9215, 24.7097),
    "Ужгород": (48.6208, 22.2879), "Луцьк": (50.7472, 25.3254), "Рівне": (50.6199, 26.2516),
    "Хмельницький": (49.4223, 26.9871), "Чернівці": (48.2915, 25.9403)
}

INITIAL_EDGES = [
    ("Вінниця", "Житомир", 127), ("Вінниця", "Київ", 267), ("Вінниця", "Кропивницький", 320),
    ("Вінниця", "Миколаїв", 428), ("Вінниця", "Одеса", 423), ("Вінниця", "Черкаси", 341),
    ("Вінниця", "Чернівці", 276), ("Дніпро", "Донецьк", 248), ("Дніпро", "Запоріжжя", 85),
    ("Дніпро", "Кропивницький", 244), ("Дніпро", "Кривий Ріг", 146), ("Дніпро", "Полтава", 160),
    ("Дніпро", "Харків", 218), ("Донецьк", "Луганськ", 156), ("Донецьк", "Маріуполь", 113),
    ("Донецьк", "Харків", 294), ("Запоріжжя", "Мелітополь", 125), ("Івано-Франківськ", "Тернопіль", 133),
    ("Івано-Франківськ", "Ужгород", 293), ("Київ", "Житомир", 140), ("Київ", "Полтава", 340),
    ("Київ", "Суми", 333), ("Київ", "Черкаси", 189), ("Київ", "Чернігів", 148),
    ("Кропивницький", "Полтава", 246), ("Луганськ", "Харків", 325), ("Львів", "Івано-Франківськ", 134),
    ("Львів", "Луцьк", 151), ("Львів", "Рівне", 211), ("Львів", "Тернопіль", 127),
    ("Львів", "Ужгород", 268), ("Львів", "Чернівці", 268), ("Мелітополь", "Маріуполь", 192),
    ("Мелітополь", "Сімферополь", 250), ("Миколаїв", "Херсон", 69), ("Рівне", "Житомир", 188),
    ("Рівне", "Луцьк", 73), ("Рівне", "Тернопіль", 155), ("Харків", "Полтава", 143),
    ("Херсон", "Мелітополь", 231), ("Хмельницький", "Вінниця", 119), ("Хмельницький", "Житомир", 183),
    ("Хмельницький", "Рівне", 194), ("Хмельницький", "Тернопіль", 112), ("Хмельницький", "Чернівці", 187),
    ("Суми", "Харків", 184), ("Черкаси", "Полтава", 233), ("Полтава", "Суми", 175),
    ("Чернігів", "Суми", 306), ("Сімферополь", "Севастополь", 81)
]

def geo_to_canvas(lat, lon, width, height, padding=40):
    """Переводить географічні координати в координати Canvas"""
    lats = [c[0] for c in CITY_COORDS_GEO.values()]
    lons = [c[1] for c in CITY_COORDS_GEO.values()]

    min_lat, max_lat = min(lats), max(lats)
    min_lon, max_lon = min(lons), max(lons)

    # Інвертуємо Y, бо на карті північ зверху, а в Canvas Y росте вниз
    x = padding + (lon - min_lon) / (max_lon - min_lon) * (width - 2 * padding)
    y = height - (padding + (lat - min_lat) / (max_lat - min_lat) * (height - 2 * padding))
    return x, y


def canvas_to_geo(x, y, width, height, padding=40):
    """Переводить координати Canvas назад у географічні (для додавання міст кліком)"""
    lats = [c[0] for c in CITY_COORDS_GEO.values()]
    lons = [c[1] for c in CITY_COORDS_GEO.values()]

    min_lat, max_lat = min(lats), max(lats)
    min_lon, max_lon = min(lons), max(lons)

    lon = min_lon + (x - padding) / (width - 2 * padding) * (max_lon - min_lon)
    lat = min_lat + (height - y - padding) / (height - 2 * padding) * (max_lat - min_lat)

    return lat, lon


def calculate_dist(c1, c2):
    """Простий евклідів розрахунок для оцінки відстані (можна замінити на Haversine)"""
    # Тут використовуємо спрощення, бо ваги графів вже задані в км
    # Ця функція лише для автоматичного підрахунку при додаванні нових доріг
    lat1, lon1 = c1
    lat2, lon2 = c2
    # Приблизний коефіцієнт для України: 1 градус широти ~ 111км, довг ~ 70км
    dy = (lat2 - lat1) * 111
    dx = (lon2 - lon1) * 72
    return int(math.sqrt(dx ** 2 + dy ** 2))


# --- ГОЛОВНИЙ КЛАС ПРОГРАМИ ---

class UkraineMapDijkstraApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Лабораторна робота: Алгоритм Дейкстри (Карта України)")
        self.root.geometry("1200x750")
        self.root.configure(bg="white")

        # Структури даних
        self.graph = nx.Graph()
        self.coords = CITY_COORDS_GEO.copy()
        self.init_graph_data()

        # Змінні стану
        self.start_node = tk.StringVar()
        self.end_node = tk.StringVar()
        self.animation_speed = tk.IntVar(value=200)  # мс
        self.is_animating = False
        self.add_city_mode = False

        self.current_path_edges = []  # Для підсвітки шляху
        self.visited_nodes = set()  # Для візуалізації відвіданих
        self.frontier_nodes = set()  # Для візуалізації черги

        self._setup_ui()

    def init_graph_data(self):
        self.graph.clear()
        for city in self.coords:
            self.graph.add_node(city)
        for u, v, w in INITIAL_EDGES:
            if u in self.coords and v in self.coords:
                self.graph.add_edge(u, v, weight=w)

    def _setup_ui(self):
        # --- ЛІВА ПАНЕЛЬ ---
        left_panel = tk.Frame(self.root, width=320, bg="#f0f0f0", bd=2, relief=tk.RIDGE)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=0, pady=0)
        left_panel.pack_propagate(False)  # Фіксуємо ширину

        # Заголовок панелі
        lbl_title = tk.Label(left_panel, text="Панель керування", font=("Arial", 14, "bold"), bg="#f0f0f0", fg="#333")
        lbl_title.pack(pady=(15, 10))

        # 1. Група вибору маршруту
        grp_route = tk.LabelFrame(left_panel, text="Маршрут", font=("Arial", 10, "bold"), bg="#f0f0f0", padx=10,
                                  pady=10)
        grp_route.pack(fill=tk.X, padx=10, pady=5)

        tk.Label(grp_route, text="Початкове місто:", bg="#f0f0f0").pack(anchor=tk.W)
        self.cb_start = ttk.Combobox(grp_route, textvariable=self.start_node, state="readonly")
        self.cb_start.pack(fill=tk.X, pady=(0, 10))

        tk.Label(grp_route, text="Цільове місто:", bg="#f0f0f0").pack(anchor=tk.W)
        self.cb_end = ttk.Combobox(grp_route, textvariable=self.end_node, state="readonly")
        self.cb_end.pack(fill=tk.X)

        # 2. Група керування пошуком
        grp_search = tk.LabelFrame(left_panel, text="Алгоритм Дейкстри", font=("Arial", 10, "bold"), bg="#f0f0f0",
                                   padx=10, pady=10)
        grp_search.pack(fill=tk.X, padx=10, pady=5)

        btn_find = tk.Button(grp_search, text="🔍 Знайти найкоротший шлях",
                             command=self.start_dijkstra_visualization,
                             bg="#4CAF50", fg="white", font=("Arial", 10, "bold"), pady=5)
        btn_find.pack(fill=tk.X, pady=5)

        tk.Label(grp_search, text="Швидкість анімації (мс):", bg="#f0f0f0").pack(anchor=tk.W, pady=(5, 0))
        scale_speed = tk.Scale(grp_search, from_=50, to=1000, orient=tk.HORIZONTAL,
                               variable=self.animation_speed, bg="#f0f0f0", highlightthickness=0)
        scale_speed.pack(fill=tk.X)

        btn_reset_viz = tk.Button(grp_search, text="Очистити візуалізацію", command=self.reset_visualization, bg="#ddd")
        btn_reset_viz.pack(fill=tk.X, pady=5)

        # 3. Група редагування графа
        grp_edit = tk.LabelFrame(left_panel, text="Редагування графа", font=("Arial", 10, "bold"), bg="#f0f0f0",
                                 padx=10, pady=10)
        grp_edit.pack(fill=tk.X, padx=10, pady=5)

        self.btn_add_city = tk.Button(grp_edit, text="📍 Додати місто (клік на мапі)", command=self.toggle_add_city_mode,
                                      bg="#2196F3", fg="white")
        self.btn_add_city.pack(fill=tk.X, pady=2)

        btn_del_city = tk.Button(grp_edit, text="🗑 Видалити обране місто (Start)", command=self.delete_selected_city,
                                 bg="#ff9800", fg="white")
        btn_del_city.pack(fill=tk.X, pady=2)

        tk.Label(grp_edit, text="З'єднання (для Start та End):", bg="#f0f0f0", font=("Arial", 8)).pack(anchor=tk.W,
                                                                                                       pady=(5, 0))
        f_edges = tk.Frame(grp_edit, bg="#f0f0f0")
        f_edges.pack(fill=tk.X)
        tk.Button(f_edges, text="➕ Додати ребро", command=self.add_edge_manual, bg="#ddd", width=12).pack(side=tk.LEFT,
                                                                                                          padx=1)
        tk.Button(f_edges, text="❌ Видалити ребро", command=self.remove_edge_manual, bg="#ddd", width=12).pack(
            side=tk.RIGHT, padx=1)

        btn_reset_graph = tk.Button(grp_edit, text="⚠️ Скинути граф до початкового",
                                    command=self.reset_graph_to_default, bg="#f44336", fg="white")
        btn_reset_graph.pack(fill=tk.X, pady=(10, 0))

        # Інфо-лейбл
        self.lbl_info = tk.Label(left_panel, text="Оберіть міста та натисніть 'Знайти'",
                                 font=("Arial", 9, "italic"), bg="#f0f0f0", fg="#555", wraplength=300)
        self.lbl_info.pack(side=tk.BOTTOM, pady=20)

        # --- ПРАВА ЧАСТИНА (CANVAS) ---
        right_frame = tk.Frame(self.root, bg="white")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Canvas
        self.canvas = tk.Canvas(right_frame, bg="white", bd=1, relief=tk.SUNKEN)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Події миші
        self.canvas.bind("<Configure>", lambda e: self.draw_graph())
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        self.update_comboboxes()

    # --- ЛОГІКА РОБОТИ З ГРАФОМ ---

    def update_comboboxes(self):
        cities = sorted(list(self.graph.nodes))
        self.cb_start['values'] = cities
        self.cb_end['values'] = cities

    def toggle_add_city_mode(self):
        self.add_city_mode = not self.add_city_mode
        if self.add_city_mode:
            self.btn_add_city.config(text="Скасувати додавання", bg="#FF5722")
            self.lbl_info.config(text="Режим додавання: Клікніть на білому полі, щоб поставити місто.", fg="blue")
            self.canvas.config(cursor="crosshair")
        else:
            self.btn_add_city.config(text="📍 Додати місто (клік на мапі)", bg="#2196F3")
            self.lbl_info.config(text="Режим перегляду.", fg="#555")
            self.canvas.config(cursor="")

    def on_canvas_click(self, event):
        if self.add_city_mode:
            # Додавання міста
            w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
            lat, lon = canvas_to_geo(event.x, event.y, w, h)

            # Діалогове вікно для назви
            input_win = tk.Toplevel(self.root)
            input_win.title("Нове місто")
            input_win.geometry("300x120")
            tk.Label(input_win, text="Введіть назву міста:").pack(pady=10)
            entry = tk.Entry(input_win)
            entry.pack(pady=5)

            def confirm():
                name = entry.get().strip()
                if name and name not in self.graph.nodes:
                    self.coords[name] = (lat, lon)
                    self.graph.add_node(name)
                    self.update_comboboxes()
                    self.draw_graph()
                    self.toggle_add_city_mode()  # вихід з режиму
                    input_win.destroy()
                elif name in self.graph.nodes:
                    messagebox.showerror("Помилка", "Місто з такою назвою вже існує")

            tk.Button(input_win, text="OK", command=confirm).pack(pady=10)
        else:
            # Клік для вибору міста в комбобоксах (зручність)
            # Знаходимо найближче місто до кліку
            w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
            click_x, click_y = event.x, event.y

            closest_city = None
            min_dist = 20  # радіус чутливості

            for city, (lat, lon) in self.coords.items():
                cx, cy = geo_to_canvas(lat, lon, w, h)
                dist = math.sqrt((click_x - cx) ** 2 + (click_y - cy) ** 2)
                if dist < min_dist:
                    min_dist = dist
                    closest_city = city

            if closest_city:
                # Якщо лівий Shift затиснуто - вибираємо як кінцеве, інакше як початкове
                if event.state & 0x0001:  # Shift check (може відрізнятись на ОС)
                    self.end_node.set(closest_city)
                elif not self.start_node.get():
                    self.start_node.set(closest_city)
                elif not self.end_node.get():
                    self.end_node.set(closest_city)
                else:
                    self.start_node.set(closest_city)  # перезапис старту

    def delete_selected_city(self):
        city = self.start_node.get()
        if city and city in self.graph.nodes:
            if messagebox.askyesno("Підтвердження", f"Видалити місто {city}?"):
                self.graph.remove_node(city)
                if city in self.coords:
                    del self.coords[city]
                self.start_node.set('')
                self.update_comboboxes()
                self.draw_graph()

    def add_edge_manual(self):
        u = self.start_node.get()
        v = self.end_node.get()
        if not u or not v or u == v:
            messagebox.showwarning("Увага", "Оберіть два різні міста в полях 'Початкове' та 'Цільове'")
            return

        # Авто розрахунок відстані
        dist = calculate_dist(self.coords[u], self.coords[v])

        # Діалог підтвердження ваги
        win = tk.Toplevel(self.root)
        win.title("Додати дорогу")
        tk.Label(win, text=f"Дорога {u} - {v}").pack(pady=5)
        tk.Label(win, text="Відстань (км):").pack()
        e_dist = tk.Entry(win)
        e_dist.insert(0, str(dist))
        e_dist.pack(pady=5)

        def apply():
            try:
                w = int(e_dist.get())
                self.graph.add_edge(u, v, weight=w)
                self.draw_graph()
                win.destroy()
            except ValueError:
                pass

        tk.Button(win, text="Додати", command=apply, bg="#4CAF50", fg="white").pack(pady=10)

    def remove_edge_manual(self):
        u = self.start_node.get()
        v = self.end_node.get()
        if self.graph.has_edge(u, v):
            if messagebox.askyesno("Видалити", f"Видалити дорогу {u} - {v}?"):
                self.graph.remove_edge(u, v)
                self.draw_graph()
        else:
            messagebox.showinfo("Інфо", "Між цими містами немає прямої дороги.")

    def reset_graph_to_default(self):
        if messagebox.askyesno("Скидання", "Відновити початкову карту України?"):
            self.coords = CITY_COORDS_GEO.copy()
            self.init_graph_data()
            self.reset_visualization()
            self.update_comboboxes()
            self.draw_graph()

    # --- АЛГОРИТМ ДЕЙКСТРИ ТА ВІЗУАЛІЗАЦІЯ ---

    def reset_visualization(self):
        self.current_path_edges = []
        self.visited_nodes = set()
        self.frontier_nodes = set()
        self.is_animating = False
        self.lbl_info.config(text="Візуалізацію очищено")
        self.draw_graph()

    def start_dijkstra_visualization(self):
        start = self.start_node.get()
        end = self.end_node.get()

        if not start or not end:
            messagebox.showerror("Помилка", "Оберіть початкове та кінцеве міста")
            return
        if start not in self.graph.nodes or end not in self.graph.nodes:
            messagebox.showerror("Помилка", "Обрані міста не існують у графі")
            return

        self.reset_visualization()
        self.is_animating = True
        self.dijkstra_generator = self.dijkstra_step_generator(start, end)
        self.animate_step()

    def dijkstra_step_generator(self, start, end):
        # Ініціалізація
        pq = [(0, start)]  # Priority Queue: (distance, node)
        distances = {node: float('inf') for node in self.graph.nodes}
        distances[start] = 0
        previous_nodes = {node: None for node in self.graph.nodes}

        self.visited_nodes.clear()

        while pq:
            current_dist, current_node = heapq.heappop(pq)

            # Для візуалізації: поточний вузол
            self.frontier_nodes.discard(current_node)
            self.visited_nodes.add(current_node)
            yield ("VISITING", current_node, distances.copy())

            if current_node == end:
                # Відновлення шляху
                path = []
                curr = end
                while curr:
                    path.append(curr)
                    curr = previous_nodes[curr]
                path.reverse()
                yield ("FOUND", path, current_dist)
                return

            if current_dist > distances[current_node]:
                continue

            for neighbor, attributes in self.graph[current_node].items():
                weight = attributes['weight']
                distance = current_dist + weight

                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    previous_nodes[neighbor] = current_node
                    heapq.heappush(pq, (distance, neighbor))
                    self.frontier_nodes.add(neighbor)
                    # Для візуалізації: оновлення сусіда
                    yield ("UPDATE_NEIGHBOR", neighbor, distances.copy())

        yield ("NOT_FOUND", [], 0)

    def animate_step(self):
        if not self.is_animating:
            return

        try:
            step_type, data, extra = next(self.dijkstra_generator)

            if step_type == "FOUND":
                path = data
                dist = extra
                # Формуємо ребра для підсвітки
                self.current_path_edges = list(zip(path[:-1], path[1:]))
                self.draw_graph()
                self.is_animating = False
                self.show_result_window(path, dist)
                self.lbl_info.config(text=f"Маршрут знайдено! Відстань: {dist} км", fg="green")

            elif step_type == "NOT_FOUND":
                self.is_animating = False
                messagebox.showinfo("Результат", "Шлях неможливо знайти (граф розірваний)")

            else:
                # VISITING або UPDATE_NEIGHBOR
                current_dists = extra
                if step_type == "VISITING":
                    node = data
                    self.lbl_info.config(text=f"Відвідуємо: {node} (поточна відст: {current_dists[node]})")

                self.draw_graph()
                self.root.after(self.animation_speed.get(), self.animate_step)

        except StopIteration:
            self.is_animating = False

    def show_result_window(self, path, dist):
        res_win = tk.Toplevel(self.root)
        res_win.title("Результати пошуку")
        res_win.geometry("400x300")

        tk.Label(res_win, text="🏁 Найкоротший шлях", font=("Arial", 12, "bold")).pack(pady=10)

        f_res = tk.Frame(res_win, padx=20)
        f_res.pack(fill=tk.BOTH, expand=True)

        txt = tk.Text(f_res, height=10, font=("Consolas", 10))
        scrollbar = tk.Scrollbar(f_res, command=txt.yview)
        txt.configure(yscrollcommand=scrollbar.set)

        txt.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Форматування виводу
        output = f"Загальна відстань: {dist} км\n\nДетальний маршрут:\n"
        for i, city in enumerate(path):
            if i < len(path) - 1:
                # знайти відстань між поточним і наступним
                seg_dist = self.graph[city][path[i + 1]]['weight']
                output += f"{i + 1}. {city} -> {path[i + 1]} ({seg_dist} км)\n"
            else:
                output += f"{i + 1}. {city} (Фініш)\n"

        txt.insert(tk.END, output)
        txt.config(state="disabled")

        tk.Button(res_win, text="Закрити", command=res_win.destroy).pack(pady=10)

    # --- МАЛЮВАННЯ ---

    def draw_graph(self):
        self.canvas.delete("all")

        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()

        if w < 100 or h < 100: return  # Ще не ініціалізовано

        # 1. Малюємо ребра
        for u, v, attr in self.graph.edges(data=True):
            x1, y1 = geo_to_canvas(*self.coords[u], w, h)
            x2, y2 = geo_to_canvas(*self.coords[v], w, h)

            # Перевірка чи ребро є частиною найкоротшого шляху
            is_path = (u, v) in self.current_path_edges or (v, u) in self.current_path_edges

            color = "#ff0000" if is_path else "#ccc"
            width = 4 if is_path else 1

            self.canvas.create_line(x1, y1, x2, y2, fill=color, width=width)

            # Вага ребра (посередині)
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            self.canvas.create_rectangle(mx - 10, my - 7, mx + 10, my + 7, fill="white", outline="")
            self.canvas.create_text(mx, my, text=str(attr['weight']), font=("Arial", 8), fill="#666")

        # 2. Малюємо вершини
        for city, coord in self.coords.items():
            cx, cy = geo_to_canvas(*coord, w, h)

            # Визначення кольору вершини
            fill_color = "white"
            radius = 6

            if city == self.start_node.get():
                fill_color = "#4CAF50"  # Зелений (Старт)
                radius = 9
            elif city == self.end_node.get():
                fill_color = "#F44336"  # Червоний (Кінець)
                radius = 9
            elif city in self.visited_nodes:
                fill_color = "#B3E5FC"  # Блакитний (Відвідано)
            elif city in self.frontier_nodes:
                fill_color = "#FFEB3B"  # Жовтий (В черзі)

            self.canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius,
                                    fill=fill_color, outline="black", width=1)

            # Назва міста
            self.canvas.create_text(cx, cy - radius - 8, text=city, font=("Arial", 9, "bold"), fill="#333")


if __name__ == "__main__":
    root = tk.Tk()
    app = UkraineMapDijkstraApp(root)
    root.mainloop()