from __future__ import annotations

import ctypes

import customtkinter
from PIL import Image

from gesture_morse_speech.audio.speech_output import speak_text
from gesture_morse_speech.config.paths import GUI_ASSETS_DIR
from gesture_morse_speech.config.settings import (
    APP_TITLE,
    GUI_SPEECH_RATE,
    PROJECT_TITLE,
    TESTED_PLATFORM,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from gesture_morse_speech.encoding.gesture_code_mapper import get_finger_number_code
from gesture_morse_speech.encoding.text_to_morse import encryptor as encode_text_to_morse


PIPELINE_STAGES = [
    "Camera",
    "MediaPipe Hands",
    "Finger Counting",
    "Morse Encoding",
    "Speech Output",
]


def set_windows_dpi_awareness() -> None:
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


class App(customtkinter.CTk):
    def __init__(self):
        super().__init__()

        set_windows_dpi_awareness()
        customtkinter.set_appearance_mode("Dark")

        self.title(APP_TITLE)
        self.configure(fg_color="#07111e")

        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x_coordinate = int((screen_width / 2) - (WINDOW_WIDTH / 2))
        y_coordinate = int((screen_height / 2) - (WINDOW_HEIGHT / 2))
        self.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{x_coordinate}+{y_coordinate}")
        self.minsize(1180, 760)

        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.logo_image = customtkinter.CTkImage(
            light_image=Image.open(GUI_ASSETS_DIR / "morse_dr.png"),
            dark_image=Image.open(GUI_ASSETS_DIR / "morse_li.png"),
            size=(30, 30),
        )
        self.home_image = customtkinter.CTkImage(
            light_image=Image.open(GUI_ASSETS_DIR / "home_dark.png"),
            dark_image=Image.open(GUI_ASSETS_DIR / "home_light.png"),
            size=(20, 20),
        )
        self.runtime_image = customtkinter.CTkImage(
            light_image=Image.open(GUI_ASSETS_DIR / "morse_dr.png"),
            dark_image=Image.open(GUI_ASSETS_DIR / "morse_li.png"),
            size=(20, 20),
        )
        self.preview_image = customtkinter.CTkImage(
            light_image=Image.open(GUI_ASSETS_DIR / "valider_dr.png"),
            dark_image=Image.open(GUI_ASSETS_DIR / "valider_li.png"),
            size=(16, 16),
        )
        self.hero_image = customtkinter.CTkImage(
            Image.open(GUI_ASSETS_DIR / "hero_dashboard.png"),
            size=(540, 304),
        )

        self._build_navigation()
        self._build_home_frame()
        self._build_runtime_frame()
        self._build_preview_frame()

        self.select_frame_by_name("home")

    def _build_navigation(self) -> None:
        self.navigation_frame = customtkinter.CTkFrame(
            self,
            width=220,
            corner_radius=0,
            fg_color="#091726",
        )
        self.navigation_frame.grid(row=0, column=0, sticky="nsew")
        self.navigation_frame.grid_rowconfigure(5, weight=1)

        brand_frame = customtkinter.CTkFrame(self.navigation_frame, fg_color="transparent")
        brand_frame.grid(row=0, column=0, padx=18, pady=(18, 14), sticky="ew")
        brand_frame.grid_columnconfigure(1, weight=1)

        customtkinter.CTkLabel(brand_frame, text="", image=self.logo_image).grid(
            row=0, column=0, padx=(0, 10), sticky="w"
        )
        customtkinter.CTkLabel(
            brand_frame,
            text="Gesture Morse Speech",
            font=customtkinter.CTkFont(size=18, weight="bold"),
            anchor="w",
        ).grid(row=0, column=1, sticky="w")
        customtkinter.CTkLabel(
            brand_frame,
            text="Academic prototype",
            text_color="#85a6c5",
            font=customtkinter.CTkFont(size=12),
            anchor="w",
        ).grid(row=1, column=1, sticky="w", pady=(2, 0))

        self.home_button = self._make_nav_button("Home", self.home_image, self.home_button_event)
        self.home_button.grid(row=1, column=0, sticky="ew", padx=12, pady=(8, 4))

        self.runtime_button = self._make_nav_button(
            "Real Time", self.runtime_image, self.frame_2_button_event
        )
        self.runtime_button.grid(row=2, column=0, sticky="ew", padx=12, pady=4)

        self.preview_button = self._make_nav_button(
            "Preview", self.preview_image, self.frame_3_button_event
        )
        self.preview_button.grid(row=3, column=0, sticky="ew", padx=12, pady=4)

        info_panel = customtkinter.CTkFrame(
            self.navigation_frame,
            corner_radius=16,
            fg_color="#0d2136",
            border_width=1,
            border_color="#173754",
        )
        info_panel.grid(row=4, column=0, padx=14, pady=14, sticky="ew")
        customtkinter.CTkLabel(
            info_panel,
            text="Pipeline",
            font=customtkinter.CTkFont(size=13, weight="bold"),
            anchor="w",
        ).pack(anchor="w", padx=14, pady=(12, 6))
        customtkinter.CTkLabel(
            info_panel,
            text="Hand gesture recognition, Morse encoding, text decoding, and speech output.",
            justify="left",
            wraplength=165,
            text_color="#a9c1d8",
        ).pack(anchor="w", padx=14, pady=(0, 12))

        self.appearance_mode_menu = customtkinter.CTkOptionMenu(
            self.navigation_frame,
            values=["Dark", "Light"],
            command=self.change_appearance_mode_event,
            fg_color="#102741",
            button_color="#16395b",
            button_hover_color="#204a73",
        )
        self.appearance_mode_menu.grid(row=6, column=0, padx=18, pady=18, sticky="ew")
        self.appearance_mode_menu.set("Dark")

    def _make_nav_button(self, text: str, image, command):
        return customtkinter.CTkButton(
            self.navigation_frame,
            height=44,
            corner_radius=14,
            border_spacing=10,
            text=text,
            image=image,
            anchor="w",
            fg_color="transparent",
            hover_color="#17314d",
            text_color=("gray95", "gray95"),
            command=command,
        )

    def _build_home_frame(self) -> None:
        self.home_frame = customtkinter.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.home_frame.grid_columnconfigure(0, weight=1)
        self.home_frame.grid_rowconfigure(2, weight=1)

        hero_frame = customtkinter.CTkFrame(
            self.home_frame,
            corner_radius=24,
            fg_color="#0b1c30",
            border_width=1,
            border_color="#173754",
        )
        hero_frame.grid(row=0, column=0, padx=26, pady=(24, 14), sticky="ew")
        hero_frame.grid_columnconfigure(0, weight=1)
        hero_frame.grid_columnconfigure(1, weight=0)

        hero_text = customtkinter.CTkFrame(hero_frame, fg_color="transparent")
        hero_text.grid(row=0, column=0, padx=(24, 12), pady=24, sticky="nsew")

        customtkinter.CTkLabel(
            hero_text,
            text="MediaPipe Hand-Gesture to Speech Pipeline",
            font=customtkinter.CTkFont(size=13, weight="bold"),
            text_color="#6fe1ff",
            anchor="w",
        ).pack(anchor="w")
        customtkinter.CTkLabel(
            hero_text,
            text=PROJECT_TITLE,
            font=customtkinter.CTkFont(size=29, weight="bold"),
            justify="left",
            anchor="w",
        ).pack(anchor="w", pady=(10, 10))
        customtkinter.CTkLabel(
            hero_text,
            text=(
                "A real-time academic prototype for hand-gesture recognition, finger counting, "
                "Morse encoding, text reconstruction, and speech playback."
            ),
            wraplength=430,
            justify="left",
            text_color="#b6cadb",
            font=customtkinter.CTkFont(size=14),
        ).pack(anchor="w")

        chips_frame = customtkinter.CTkFrame(hero_text, fg_color="transparent")
        chips_frame.pack(anchor="w", pady=(16, 0))
        for index, stage in enumerate(PIPELINE_STAGES):
            chip = customtkinter.CTkLabel(
                chips_frame,
                text=stage,
                fg_color="#102741",
                corner_radius=14,
                padx=12,
                pady=6,
                text_color="#dcecff",
            )
            chip.grid(row=0, column=index, padx=(0, 8), pady=4)

        customtkinter.CTkLabel(
            hero_text,
            text=f"Tested on {TESTED_PLATFORM}. Use the dashboard to encode messages or launch the live demo.",
            text_color="#7f9ab7",
            font=customtkinter.CTkFont(size=12),
            justify="left",
        ).pack(anchor="w", pady=(18, 0))

        customtkinter.CTkLabel(hero_frame, text="", image=self.hero_image).grid(
            row=0, column=1, padx=(6, 24), pady=24, sticky="e"
        )

        workspace_frame = customtkinter.CTkFrame(self.home_frame, fg_color="transparent")
        workspace_frame.grid(row=1, column=0, padx=26, pady=(0, 24), sticky="nsew")
        workspace_frame.grid_columnconfigure(0, weight=1)
        workspace_frame.grid_columnconfigure(1, weight=1)

        input_card = customtkinter.CTkFrame(
            workspace_frame,
            corner_radius=20,
            fg_color="#0b1a2c",
            border_width=1,
            border_color="#173754",
        )
        input_card.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        input_card.grid_columnconfigure(0, weight=1)

        customtkinter.CTkLabel(
            input_card,
            text="Message Input",
            font=customtkinter.CTkFont(size=18, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, padx=22, pady=(20, 8), sticky="w")
        customtkinter.CTkLabel(
            input_card,
            text="Write a short message and convert it into the finger-code representation used by the project.",
            wraplength=420,
            justify="left",
            text_color="#a9c1d8",
            anchor="w",
        ).grid(row=1, column=0, padx=22, sticky="w")

        self.input_textbox = customtkinter.CTkTextbox(
            input_card,
            height=170,
            corner_radius=16,
            border_width=1,
            border_color="#1a4064",
            fg_color="#071524",
            activate_scrollbars=True,
            wrap="word",
        )
        self.input_textbox.grid(row=2, column=0, padx=22, pady=(16, 16), sticky="ew")
        self.input_textbox.insert("1.0", "HELLO")

        home_actions = customtkinter.CTkFrame(input_card, fg_color="transparent")
        home_actions.grid(row=3, column=0, padx=22, pady=(0, 20), sticky="w")

        self.encode_button = customtkinter.CTkButton(
            home_actions,
            text="Encode Message",
            height=40,
            corner_radius=14,
            fg_color="#1c7ed6",
            hover_color="#1669b1",
            command=self.get_code_finger,
        )
        self.encode_button.grid(row=0, column=0, padx=(0, 10))

        self.listen_button = customtkinter.CTkButton(
            home_actions,
            text="Speak Output",
            height=40,
            corner_radius=14,
            fg_color="#16395b",
            hover_color="#204a73",
            command=self.get_message_heard,
        )
        self.listen_button.grid(row=0, column=1, padx=(0, 10))

        self.clear_button = customtkinter.CTkButton(
            home_actions,
            text="Clear",
            height=40,
            width=90,
            corner_radius=14,
            fg_color="transparent",
            border_width=1,
            border_color="#2b4d70",
            hover_color="#102741",
            command=self.clear_all_fields,
        )
        self.clear_button.grid(row=0, column=2)

        output_card = customtkinter.CTkFrame(
            workspace_frame,
            corner_radius=20,
            fg_color="#0b1a2c",
            border_width=1,
            border_color="#173754",
        )
        output_card.grid(row=0, column=1, padx=(10, 0), sticky="nsew")
        output_card.grid_columnconfigure(0, weight=1)

        customtkinter.CTkLabel(
            output_card,
            text="Generated Outputs",
            font=customtkinter.CTkFont(size=18, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, padx=22, pady=(20, 8), sticky="w")
        customtkinter.CTkLabel(
            output_card,
            text="The preview stays synchronized with the Home and Preview sections.",
            justify="left",
            text_color="#a9c1d8",
            anchor="w",
        ).grid(row=1, column=0, padx=22, sticky="w")

        self.finger_output = self._make_output_box(
            output_card,
            row=2,
            title="Finger Code Preview",
        )
        self.morse_output = self._make_output_box(
            output_card,
            row=3,
            title="Morse Code Preview",
        )

        note_frame = customtkinter.CTkFrame(
            output_card,
            corner_radius=16,
            fg_color="#081523",
            border_width=1,
            border_color="#123350",
        )
        note_frame.grid(row=4, column=0, padx=22, pady=(0, 20), sticky="ew")
        customtkinter.CTkLabel(
            note_frame,
            text="Quick note",
            font=customtkinter.CTkFont(size=13, weight="bold"),
            text_color="#6fe1ff",
        ).pack(anchor="w", padx=14, pady=(12, 4))
        customtkinter.CTkLabel(
            note_frame,
            text="This prototype is gesture-based and does not aim to translate full sign language.",
            wraplength=400,
            justify="left",
            text_color="#9eb8d0",
        ).pack(anchor="w", padx=14, pady=(0, 12))

    def _make_output_box(self, parent, row: int, title: str):
        box_frame = customtkinter.CTkFrame(parent, fg_color="transparent")
        box_frame.grid(row=row, column=0, padx=22, pady=(16 if row == 2 else 8, 0), sticky="ew")
        box_frame.grid_columnconfigure(0, weight=1)

        customtkinter.CTkLabel(
            box_frame,
            text=title,
            font=customtkinter.CTkFont(size=14, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))

        textbox = customtkinter.CTkTextbox(
            box_frame,
            height=110,
            corner_radius=16,
            border_width=1,
            border_color="#1a4064",
            fg_color="#071524",
            activate_scrollbars=True,
            wrap="word",
        )
        textbox.grid(row=1, column=0, sticky="ew")
        textbox.configure(state="disabled")
        return textbox

    def _build_runtime_frame(self) -> None:
        self.second_frame = customtkinter.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.second_frame.grid_columnconfigure(0, weight=1)

        runtime_card = customtkinter.CTkFrame(
            self.second_frame,
            corner_radius=24,
            fg_color="#0b1c30",
            border_width=1,
            border_color="#173754",
        )
        runtime_card.grid(row=0, column=0, padx=26, pady=26, sticky="nsew")
        runtime_card.grid_columnconfigure(0, weight=1)

        customtkinter.CTkLabel(
            runtime_card,
            text="Real-Time Capture",
            font=customtkinter.CTkFont(size=28, weight="bold"),
        ).grid(row=0, column=0, padx=26, pady=(24, 8), sticky="w")
        customtkinter.CTkLabel(
            runtime_card,
            text=(
                "Launch the webcam runtime to track the hand, count fingers, build gesture codes, "
                "decode Morse, and play the result through speech output."
            ),
            wraplength=760,
            justify="left",
            text_color="#b6cadb",
        ).grid(row=1, column=0, padx=26, sticky="w")

        steps_frame = customtkinter.CTkFrame(runtime_card, fg_color="transparent")
        steps_frame.grid(row=2, column=0, padx=26, pady=(20, 18), sticky="ew")
        steps_frame.grid_columnconfigure((0, 1, 2), weight=1)

        steps = [
            ("1", "Prepare", "Ensure the hand is visible and the webcam is free."),
            ("2", "Run", "Start the real-time pipeline and perform the configured gestures."),
            ("3", "Return", "Close the runtime window to come back to the dashboard."),
        ]
        for col, (num, title, body) in enumerate(steps):
            step_card = customtkinter.CTkFrame(
                steps_frame,
                corner_radius=18,
                fg_color="#0d2136",
                border_width=1,
                border_color="#173754",
            )
            step_card.grid(row=0, column=col, padx=(0 if col == 0 else 8, 0 if col == 2 else 8), sticky="nsew")
            customtkinter.CTkLabel(
                step_card,
                text=num,
                width=34,
                height=34,
                corner_radius=17,
                fg_color="#1c7ed6",
                font=customtkinter.CTkFont(size=15, weight="bold"),
            ).pack(anchor="w", padx=16, pady=(16, 10))
            customtkinter.CTkLabel(
                step_card,
                text=title,
                font=customtkinter.CTkFont(size=16, weight="bold"),
                anchor="w",
            ).pack(anchor="w", padx=16)
            customtkinter.CTkLabel(
                step_card,
                text=body,
                wraplength=230,
                justify="left",
                text_color="#a9c1d8",
            ).pack(anchor="w", padx=16, pady=(8, 16))

        self.launch_button = customtkinter.CTkButton(
            runtime_card,
            text="Launch Real-Time Capture",
            height=48,
            width=260,
            corner_radius=16,
            fg_color="#1c7ed6",
            hover_color="#1669b1",
            command=self.get_launch_real_time,
        )
        self.launch_button.grid(row=3, column=0, padx=26, pady=(0, 10), sticky="w")

        customtkinter.CTkLabel(
            runtime_card,
            text="Tip: this runtime is currently optimized for Windows and a single visible hand.",
            text_color="#7f9ab7",
            font=customtkinter.CTkFont(size=12),
        ).grid(row=4, column=0, padx=26, pady=(0, 24), sticky="w")

    def _build_preview_frame(self) -> None:
        self.third_frame = customtkinter.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.third_frame.grid_columnconfigure((0, 1), weight=1)

        header = customtkinter.CTkFrame(
            self.third_frame,
            corner_radius=24,
            fg_color="#0b1c30",
            border_width=1,
            border_color="#173754",
        )
        header.grid(row=0, column=0, columnspan=2, padx=26, pady=(26, 14), sticky="ew")
        customtkinter.CTkLabel(
            header,
            text="Output Preview",
            font=customtkinter.CTkFont(size=26, weight="bold"),
        ).pack(anchor="w", padx=22, pady=(20, 8))
        customtkinter.CTkLabel(
            header,
            text="Review the generated finger-code and Morse representation side by side.",
            text_color="#b6cadb",
        ).pack(anchor="w", padx=22, pady=(0, 20))

        preview_left = customtkinter.CTkFrame(
            self.third_frame,
            corner_radius=20,
            fg_color="#0b1a2c",
            border_width=1,
            border_color="#173754",
        )
        preview_left.grid(row=1, column=0, padx=(26, 10), pady=(0, 26), sticky="nsew")

        preview_right = customtkinter.CTkFrame(
            self.third_frame,
            corner_radius=20,
            fg_color="#0b1a2c",
            border_width=1,
            border_color="#173754",
        )
        preview_right.grid(row=1, column=1, padx=(10, 26), pady=(0, 26), sticky="nsew")

        self.preview_finger_output = self._make_preview_box(
            preview_left,
            "Finger Code Preview",
            "The gesture-code representation produced from the input message.",
        )
        self.preview_morse_output = self._make_preview_box(
            preview_right,
            "Morse Code Preview",
            "The Morse text encoding generated from the same message.",
        )

    def _make_preview_box(self, parent, title: str, subtitle: str):
        parent.grid_columnconfigure(0, weight=1)
        customtkinter.CTkLabel(
            parent,
            text=title,
            font=customtkinter.CTkFont(size=18, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, padx=22, pady=(20, 8), sticky="w")
        customtkinter.CTkLabel(
            parent,
            text=subtitle,
            wraplength=410,
            justify="left",
            text_color="#a9c1d8",
            anchor="w",
        ).grid(row=1, column=0, padx=22, sticky="w")

        textbox = customtkinter.CTkTextbox(
            parent,
            height=340,
            corner_radius=16,
            border_width=1,
            border_color="#1a4064",
            fg_color="#071524",
            activate_scrollbars=True,
            wrap="word",
        )
        textbox.grid(row=2, column=0, padx=22, pady=(16, 22), sticky="nsew")
        textbox.configure(state="disabled")
        return textbox

    def select_frame_by_name(self, name):
        self.home_button.configure(fg_color="#17314d" if name == "home" else "transparent")
        self.runtime_button.configure(fg_color="#17314d" if name == "Real Time" else "transparent")
        self.preview_button.configure(fg_color="#17314d" if name == "preview" else "transparent")

        if name == "home":
            self.home_frame.grid(row=0, column=1, sticky="nsew")
        else:
            self.home_frame.grid_forget()

        if name == "Real Time":
            self.second_frame.grid(row=0, column=1, sticky="nsew")
        else:
            self.second_frame.grid_forget()

        if name == "preview":
            self.third_frame.grid(row=0, column=1, sticky="nsew")
        else:
            self.third_frame.grid_forget()

    def home_button_event(self):
        self.select_frame_by_name("home")

    def frame_2_button_event(self):
        self.select_frame_by_name("Real Time")

    def frame_3_button_event(self):
        self.select_frame_by_name("preview")

    def _get_input_message(self) -> str:
        return self.input_textbox.get("1.0", "end-1c").strip()

    def _set_textbox_value(self, textbox, value: str) -> None:
        textbox.configure(state="normal")
        textbox.delete("1.0", "end")
        if value:
            textbox.insert("1.0", value)
        textbox.configure(state="disabled")

    def _sync_output_views(self, finger_code: str, morse_code: str) -> None:
        for textbox in (self.finger_output, self.preview_finger_output):
            self._set_textbox_value(textbox, finger_code)
        for textbox in (self.morse_output, self.preview_morse_output):
            self._set_textbox_value(textbox, morse_code)

    def get_code_finger(self):
        message = self._get_input_message()
        if not message:
            self.clear_output_fields()
            return

        try:
            finger_code = get_finger_number_code(message)
            morse_code = encode_text_to_morse(message.upper())
        except ValueError as exc:
            self.clear_output_fields()
            self._set_textbox_value(self.preview_morse_output, str(exc))
            return

        self._sync_output_views(finger_code, morse_code)
        self.select_frame_by_name("preview")

    def get_launch_real_time(self):
        self.destroy()
        from gesture_morse_speech.vision.gesture_runtime import run_gesture_runtime

        action = "reload"
        while action == "reload":
            action = run_gesture_runtime()

        if action == "home":
            launch_main_window()

    def get_message_heard(self):
        message = self.preview_morse_output.get("1.0", "end-1c").strip() or self._get_input_message()
        if message:
            speak_text(message, prefix="Your message is ", rate=GUI_SPEECH_RATE)

    def clear_output_fields(self) -> None:
        self._sync_output_views("", "")

    def clear_all_fields(self) -> None:
        self.input_textbox.delete("1.0", "end")
        self.clear_output_fields()
        self.select_frame_by_name("home")

    def change_appearance_mode_event(self, new_appearance_mode):
        customtkinter.set_appearance_mode(new_appearance_mode)


def launch_main_window() -> None:
    app = App()
    app.mainloop()


if __name__ == "__main__":
    launch_main_window()
