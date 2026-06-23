from __future__ import annotations

import customtkinter
from PIL import Image

from gesture_morse_speech.config.paths import GUI_ASSETS_DIR
from gesture_morse_speech.config.settings import APP_TITLE, PROJECT_TITLE
from gesture_morse_speech.gui.main_window import launch_main_window


def launch_loading_screen() -> None:
    customtkinter.set_appearance_mode("Dark")

    window = customtkinter.CTk()
    window.title(APP_TITLE)
    window.configure(fg_color="#07111e")

    width_of_window = 980
    height_of_window = 600
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x_coordinate = int((screen_width / 2) - (width_of_window / 2))
    y_coordinate = int((screen_height / 2) - (height_of_window / 2))
    window.geometry(f"{width_of_window}x{height_of_window}+{x_coordinate}+{y_coordinate}")
    window.resizable(False, False)

    hero_image = customtkinter.CTkImage(
        Image.open(GUI_ASSETS_DIR / "hero_dashboard.png"),
        size=(430, 242),
    )
    logo_image = customtkinter.CTkImage(
        light_image=Image.open(GUI_ASSETS_DIR / "morse_dr.png"),
        dark_image=Image.open(GUI_ASSETS_DIR / "morse_li.png"),
        size=(30, 30),
    )

    container = customtkinter.CTkFrame(
        window,
        corner_radius=24,
        fg_color="#0b1c30",
        border_width=1,
        border_color="#173754",
    )
    container.pack(fill="both", expand=True, padx=24, pady=24)
    container.grid_columnconfigure(0, weight=1)
    container.grid_columnconfigure(1, weight=1)

    left = customtkinter.CTkFrame(container, fg_color="transparent")
    left.grid(row=0, column=0, padx=(28, 14), pady=28, sticky="nsew")

    customtkinter.CTkLabel(left, text="", image=logo_image).pack(anchor="w")
    customtkinter.CTkLabel(
        left,
        text="MediaPipe Hand-Gesture to Speech Pipeline",
        font=customtkinter.CTkFont(size=14, weight="bold"),
        text_color="#6fe1ff",
    ).pack(anchor="w", pady=(18, 6))
    customtkinter.CTkLabel(
        left,
        text=PROJECT_TITLE,
        font=customtkinter.CTkFont(size=32, weight="bold"),
        justify="left",
        wraplength=380,
    ).pack(anchor="w")
    customtkinter.CTkLabel(
        left,
        text=(
            "A compact dashboard for message encoding, output preview, and live webcam gesture capture. "
            "Built as an academic computer vision prototype."
        ),
        wraplength=390,
        justify="left",
        text_color="#b6cadb",
    ).pack(anchor="w", pady=(14, 18))

    badges = customtkinter.CTkFrame(left, fg_color="transparent")
    badges.pack(anchor="w", pady=(0, 22))
    for idx, label in enumerate(["Gesture Recognition", "Morse Pipeline", "Speech Output"]):
        customtkinter.CTkLabel(
            badges,
            text=label,
            fg_color="#102741",
            corner_radius=14,
            padx=12,
            pady=6,
        ).grid(row=0, column=idx, padx=(0, 8))

    customtkinter.CTkButton(
        left,
        text="Open Dashboard",
        height=44,
        width=180,
        corner_radius=16,
        fg_color="#1c7ed6",
        hover_color="#1669b1",
        command=lambda: _open_dashboard(window),
    ).pack(anchor="w")

    customtkinter.CTkLabel(
        left,
        text=APP_TITLE,
        text_color="#7f9ab7",
        font=customtkinter.CTkFont(size=12),
    ).pack(anchor="w", pady=(14, 0))

    right = customtkinter.CTkFrame(container, fg_color="transparent")
    right.grid(row=0, column=1, padx=(14, 28), pady=28, sticky="nsew")
    customtkinter.CTkLabel(right, text="", image=hero_image).pack(anchor="center", pady=(20, 18))

    info_box = customtkinter.CTkFrame(
        right,
        corner_radius=18,
        fg_color="#0d2136",
        border_width=1,
        border_color="#173754",
    )
    info_box.pack(fill="x")
    customtkinter.CTkLabel(
        info_box,
        text="Opening flow",
        font=customtkinter.CTkFont(size=14, weight="bold"),
    ).pack(anchor="w", padx=16, pady=(14, 6))
    customtkinter.CTkLabel(
        info_box,
        text="Dashboard -> encode message -> preview outputs -> launch real-time capture.",
        wraplength=360,
        justify="left",
        text_color="#a9c1d8",
    ).pack(anchor="w", padx=16, pady=(0, 14))

    window.mainloop()


def _open_dashboard(window) -> None:
    window.destroy()
    launch_main_window()


if __name__ == "__main__":
    launch_loading_screen()
