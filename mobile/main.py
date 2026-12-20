"""EXIF Watermark Maker mobile application."""

from __future__ import annotations

import logging
import threading
import time
from pathlib import Path
from typing import Optional

from kivy.clock import Clock
from kivy.core.text import LabelBase
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.properties import BooleanProperty, NumericProperty
from kivy.uix.image import Image as KivyImage
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDFlatButton, MDRaisedButton
from kivymd.uix.card import MDCard
from kivymd.uix.dialog import MDDialog
from kivymd.uix.filemanager import MDFileManager
from kivymd.uix.floatlayout import MDFloatLayout
from kivymd.uix.label import MDLabel
from kivymd.uix.menu import MDDropdownMenu
from kivymd.uix.progressbar import MDProgressBar
from kivymd.uix.screen import MDScreen
from kivymd.uix.scrollview import MDScrollView
from kivymd.uix.spinner import MDSpinner
from kivymd.uix.textfield import MDTextField

import android_gallery
from exif_frame import (
    DEFAULT_SUFFIX,
    PhotoMetadata,
    build_output_name,
    is_supported_image,
    render_photo,
    render_preview,
    save_photo,
    scan_images,
    unique_output_path,
)

try:
    from kivy.utils import platform
except ImportError:
    platform = "unknown"


LOGGER = logging.getLogger(__name__)
UI_FONT_PATH = Path(__file__).resolve().parent / "assets" / "fonts" / "NotoSansTC-Variable.ttf"
UI_FONT = "NotoSansTC"
LabelBase.register(name=UI_FONT, fn_regular=str(UI_FONT_PATH))
PRIMARY = (1.0, 0.42, 0.16, 1.0)
PRIMARY_DARK = (0.89, 0.30, 0.08, 1.0)
BACKGROUND = (0.96, 0.95, 0.92, 1.0)
CARD_COLOR = (1.0, 1.0, 1.0, 1.0)
MUTED = (0.42, 0.42, 0.42, 1.0)

LANGUAGE_ORDER = ("zh_TW", "en", "zh_CN")
NEXT_LANGUAGE_LABEL = {"zh_TW": "EN", "en": "简中", "zh_CN": "繁中"}

TRANSLATIONS = {
    "zh_TW": {
        "title": "EXIF 相框製作器",
        "subtitle": "把快門、光圈、ISO 與鏡頭資訊變成照片的一部分",
        "add_photos": "加入照片",
        "photos_none": "尚未加入照片",
        "photos_count": "已選 {count} 張 · 使用第一張預覽",
        "brand_logo": "相機品牌標誌",
        "output_folder": "輸出資料夾",
        "output_gallery": "儲存到「圖片 / EXIFframe」",
        "suffix": "檔名後綴",
        "generate": "產生相框照片",
        "clear": "清除",
        "ready": "準備完成",
        "preview_empty": "加入照片後，這裡會顯示含 EXIF 資訊的相框預覽",
        "previewing": "正在產生預覽…",
        "processing": "處理中 {current}/{total}",
        "completed": "完成：成功 {success} 張，失敗 {failed} 張",
        "no_images_title": "尚未加入照片",
        "no_images_text": "請先加入至少一張 JPG 或 PNG 照片。",
        "no_logo_title": "找不到 Logo",
        "no_logo_text": "請確認應用程式資源中有可用的品牌標誌。",
        "busy_title": "正在處理",
        "busy_text": "照片仍在處理中，請稍候。",
        "error_title": "發生錯誤",
        "ok": "確定",
    },
    "en": {
        "title": "EXIF Frame Maker",
        "subtitle": "Turn shutter speed, aperture, ISO, and lens data into part of the photo",
        "add_photos": "Add photos",
        "photos_none": "No photos selected",
        "photos_count": "{count} selected · showing the first photo",
        "brand_logo": "Camera brand logo",
        "output_folder": "Output folder",
        "output_gallery": "Saved to Pictures / EXIFframe",
        "suffix": "Filename suffix",
        "generate": "Create framed photos",
        "clear": "Clear",
        "ready": "Ready",
        "preview_empty": "Add a photo to see its EXIF frame preview here",
        "previewing": "Building preview…",
        "processing": "Processing {current}/{total}",
        "completed": "Finished: {success} succeeded, {failed} failed",
        "no_images_title": "No photos",
        "no_images_text": "Add at least one JPG or PNG photo first.",
        "no_logo_title": "No logo found",
        "no_logo_text": "Make sure the bundled logo assets are available.",
        "busy_title": "Still working",
        "busy_text": "Photos are still being processed. Please wait.",
        "error_title": "Something went wrong",
        "ok": "OK",
    },
    "zh_CN": {
        "title": "EXIF 相框制作器",
        "subtitle": "把快门、光圈、ISO 与镜头信息变成照片的一部分",
        "add_photos": "添加照片",
        "photos_none": "尚未添加照片",
        "photos_count": "已选 {count} 张 · 使用第一张预览",
        "brand_logo": "相机品牌标志",
        "output_folder": "输出文件夹",
        "output_gallery": "保存到「图片 / EXIFframe」",
        "suffix": "文件名后缀",
        "generate": "生成相框照片",
        "clear": "清除",
        "ready": "准备完成",
        "preview_empty": "添加照片后，这里会显示带 EXIF 信息的相框预览",
        "previewing": "正在生成预览…",
        "processing": "处理中 {current}/{total}",
        "completed": "完成：成功 {success} 张，失败 {failed} 张",
        "no_images_title": "尚未添加照片",
        "no_images_text": "请先添加至少一张 JPG 或 PNG 照片。",
        "no_logo_title": "找不到 Logo",
        "no_logo_text": "请确认应用资源中有可用的品牌标志。",
        "busy_title": "正在处理",
        "busy_text": "照片仍在处理中，请稍候。",
        "error_title": "发生错误",
        "ok": "确定",
    },
}


class MainScreen(MDScreen):
    image_count = NumericProperty(0)
    working = BooleanProperty(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.selected_images: list[Path] = []
        self.output_dir: Optional[Path] = None
        self.output_suffix = DEFAULT_SUFFIX
        self.preview_path: Optional[Path] = None
        self.preview_generation = 0
        self.language = "zh_TW"
        self.picker_mode = "images"
        self.dialog: Optional[MDDialog] = None
        self.logo_map = self._load_logo_map()
        self.selected_logo_key = "Nikon_yellow" if "Nikon_yellow" in self.logo_map else next(iter(self.logo_map), "")
        self.selected_logo_path = self.logo_map.get(self.selected_logo_key)
        self.build_ui()
        self.apply_language()
        self._update_photo_labels()

    @property
    def preview_dir(self) -> Path:
        app = MDApp.get_running_app()
        path = Path(app.user_data_dir) / "previews"
        path.mkdir(parents=True, exist_ok=True)
        return path

    def _t(self, key: str, **values: object) -> str:
        template = TRANSLATIONS[self.language].get(key, key)
        return template.format(**values)

    def _load_logo_map(self) -> dict[str, Path]:
        logo_dir = Path(__file__).resolve().parent / "assets" / "logo"
        return {
            path.stem: path
            for path in sorted(logo_dir.glob("*.png"), key=lambda item: item.stem.casefold())
        }

    def _wrapped_label(self, **kwargs) -> MDLabel:
        kwargs.setdefault("font_name", UI_FONT)
        label = MDLabel(halign=kwargs.pop("halign", "left"), **kwargs)
        label.bind(width=lambda item, width: setattr(item, "text_size", (width, None)))
        return label

    def _button(self, text: str, callback, primary: bool = True) -> MDRaisedButton:
        button = MDRaisedButton(
            text=text,
            size_hint=(1, None),
            height=dp(50),
            font_name=UI_FONT,
            rounded_button=True,
            md_bg_color=PRIMARY if primary else (1.0, 0.91, 0.86, 1.0),
            text_color=(1, 1, 1, 1) if primary else PRIMARY_DARK,
            on_release=callback,
        )
        return button

    def build_ui(self) -> None:
        self.root_layout = MDBoxLayout(orientation="vertical", md_bg_color=BACKGROUND)
        self.add_widget(self.root_layout)

        header = MDBoxLayout(
            orientation="horizontal",
            size_hint=(1, None),
            height=dp(86),
            padding=(dp(18), dp(12), dp(12), dp(8)),
            spacing=dp(8),
        )
        title_box = MDBoxLayout(orientation="vertical", spacing=dp(1))
        self.title_label = MDLabel(
            text="",
            font_name=UI_FONT,
            font_style="H5",
            bold=True,
            size_hint_y=None,
            height=dp(36),
            theme_text_color="Custom",
            text_color=PRIMARY_DARK,
        )
        self.subtitle_label = self._wrapped_label(
            text="",
            font_style="Caption",
            size_hint_y=None,
            height=dp(30),
            theme_text_color="Custom",
            text_color=MUTED,
        )
        title_box.add_widget(self.title_label)
        title_box.add_widget(self.subtitle_label)
        header.add_widget(title_box)

        self.language_button = MDFlatButton(
            text="EN",
            font_name=UI_FONT,
            size_hint=(None, None),
            height=dp(38),
            width=dp(54),
            on_release=self.cycle_language,
        )
        header.add_widget(self.language_button)
        self.root_layout.add_widget(header)

        scroll = MDScrollView(bar_width=dp(2), scroll_type=["bars", "content"])
        content = MDBoxLayout(
            orientation="vertical",
            size_hint_y=None,
            padding=(dp(16), dp(4), dp(16), dp(24)),
            spacing=dp(14),
        )
        content.bind(minimum_height=content.setter("height"))
        scroll.add_widget(content)
        self.root_layout.add_widget(scroll)

        self.preview_card = MDCard(
            orientation="vertical",
            size_hint=(1, None),
            height=dp(310),
            padding=dp(10),
            radius=[dp(20), dp(20), dp(20), dp(20)],
            elevation=2,
            md_bg_color=CARD_COLOR,
        )
        preview_float = MDFloatLayout()
        self.preview_image = KivyImage(
            fit_mode="contain",
            opacity=0,
            size_hint=(1, 1),
            pos_hint={"x": 0, "y": 0},
        )
        self.preview_placeholder = self._wrapped_label(
            text="",
            halign="center",
            valign="middle",
            font_style="Body1",
            theme_text_color="Custom",
            text_color=(0.52, 0.52, 0.52, 1),
            size_hint=(1, 1),
            pos_hint={"x": 0, "y": 0},
        )
        preview_float.add_widget(self.preview_image)
        preview_float.add_widget(self.preview_placeholder)
        self.preview_card.add_widget(preview_float)
        content.add_widget(self.preview_card)

        self.metadata_label = self._wrapped_label(
            text="",
            halign="center",
            font_style="Caption",
            size_hint_y=None,
            height=dp(30),
            theme_text_color="Custom",
            text_color=MUTED,
        )
        content.add_widget(self.metadata_label)

        photo_card = MDCard(
            orientation="vertical",
            size_hint=(1, None),
            height=dp(132),
            padding=(dp(14), dp(12)),
            spacing=dp(8),
            radius=[dp(18), dp(18), dp(18), dp(18)],
            elevation=1,
            md_bg_color=CARD_COLOR,
        )
        self.select_button = self._button("", self.select_images)
        self.count_label = self._wrapped_label(
            text="",
            halign="center",
            font_style="Caption",
            size_hint_y=None,
            height=dp(26),
            theme_text_color="Custom",
            text_color=MUTED,
        )
        photo_card.add_widget(self.select_button)
        photo_card.add_widget(self.count_label)
        content.add_widget(photo_card)

        settings_card = MDCard(
            orientation="vertical",
            size_hint=(1, None),
            height=dp(310),
            padding=(dp(16), dp(14)),
            spacing=dp(10),
            radius=[dp(18), dp(18), dp(18), dp(18)],
            elevation=1,
            md_bg_color=CARD_COLOR,
        )
        self.logo_caption = MDLabel(
            text="",
            font_name=UI_FONT,
            font_style="Caption",
            size_hint_y=None,
            height=dp(22),
        )
        self.logo_button = self._button("", self.open_logo_menu, primary=False)
        self.suffix_field = MDTextField(
            text=DEFAULT_SUFFIX,
            font_name=UI_FONT,
            font_name_hint_text=UI_FONT,
            font_name_helper_text=UI_FONT,
            mode="rectangle",
            helper_text="",
            helper_text_mode="on_focus",
            size_hint_y=None,
            height=dp(64),
        )
        self.suffix_field.bind(text=self._on_suffix_changed)
        self.output_caption = MDLabel(text="", font_style="Caption", size_hint_y=None, height=dp(22))
        self.output_value = self._wrapped_label(
            text="",
            font_style="Caption",
            size_hint_y=None,
            height=dp(34),
            theme_text_color="Custom",
            text_color=MUTED,
        )
        self.output_button = self._button("", self.select_output_directory, primary=False)
        if platform == "android":
            self.output_button.opacity = 0
            self.output_button.disabled = True
            self.output_button.height = 0

        settings_card.add_widget(self.logo_caption)
        settings_card.add_widget(self.logo_button)
        settings_card.add_widget(self.suffix_field)
        settings_card.add_widget(self.output_caption)
        settings_card.add_widget(self.output_value)
        settings_card.add_widget(self.output_button)
        content.add_widget(settings_card)

        self.logo_menu = None
        if self.logo_map:
            menu_items = [
                {
                    "viewclass": "OneLineListItem",
                    "text": name.replace("_", " "),
                    "height": dp(48),
                    "on_release": lambda key=name: self.set_logo(key),
                }
                for name in self.logo_map
            ]
            self.logo_menu = MDDropdownMenu(
                caller=self.logo_button,
                items=menu_items,
                width_mult=5,
            )

        self.generate_button = self._button("", self.generate_watermarks)
        self.clear_button = self._button("", self.clear_all, primary=False)
        content.add_widget(self.generate_button)
        content.add_widget(self.clear_button)

        progress_box = MDBoxLayout(
            orientation="vertical",
            size_hint=(1, None),
            height=dp(84),
            spacing=dp(4),
            padding=(0, dp(4), 0, 0),
        )
        spinner_row = MDBoxLayout(size_hint=(1, None), height=dp(36), spacing=dp(8))
        self.spinner = MDSpinner(
            size_hint=(None, None),
            size=(dp(24), dp(24)),
            active=False,
            color=PRIMARY,
        )
        self.status_label = self._wrapped_label(
            text="",
            halign="center",
            font_style="Caption",
            theme_text_color="Custom",
            text_color=MUTED,
        )
        spinner_row.add_widget(self.spinner)
        spinner_row.add_widget(self.status_label)
        self.progress = MDProgressBar(value=0, max=100, color=PRIMARY)
        progress_box.add_widget(spinner_row)
        progress_box.add_widget(self.progress)
        content.add_widget(progress_box)

        self.file_manager = MDFileManager(
            exit_manager=self.exit_file_manager,
            select_path=self.select_path,
        )
        self.file_manager.ext = [".jpg", ".jpeg", ".png"]
        self.output_dir = self._default_output_dir()
        self._update_output_value()

    def _default_output_dir(self) -> Optional[Path]:
        if platform == "android":
            return None
        try:
            path = Path(MDApp.get_running_app().user_data_dir) / "EXIFframe_output"
        except Exception:
            path = Path.home() / "EXIFframe_output"
        return path

    def apply_language(self) -> None:
        self.title_label.text = self._t("title")
        self.subtitle_label.text = self._t("subtitle")
        self.select_button.text = self._t("add_photos")
        self.logo_caption.text = self._t("brand_logo")
        self.logo_button.text = self.selected_logo_key.replace("_", " ") if self.selected_logo_key else self._t("no_logo_title")
        self.suffix_field.hint_text = self._t("suffix")
        self.suffix_field.helper_text = self._t("suffix")
        self.output_caption.text = self._t("output_folder") if platform != "android" else self._t("output_gallery")
        self.output_button.text = self._t("output_folder")
        self.generate_button.text = self._t("generate")
        self.clear_button.text = self._t("clear")
        self.language_button.text = NEXT_LANGUAGE_LABEL[self.language]
        if not self.selected_images:
            self.preview_placeholder.text = self._t("preview_empty")
        if not self.working:
            self.status_label.text = self._t("ready")
        self._update_photo_labels()
        self._update_output_value()

    def cycle_language(self, *_args) -> None:
        current = LANGUAGE_ORDER.index(self.language)
        self.language = LANGUAGE_ORDER[(current + 1) % len(LANGUAGE_ORDER)]
        self.apply_language()

    def _update_photo_labels(self) -> None:
        self.image_count = len(self.selected_images)
        self.count_label.text = (
            self._t("photos_count", count=self.image_count) if self.image_count else self._t("photos_none")
        )

    def _update_output_value(self) -> None:
        if platform == "android":
            self.output_value.text = self._t("output_gallery")
        elif self.output_dir:
            self.output_value.text = str(self.output_dir)
        else:
            self.output_value.text = "—"

    def _on_suffix_changed(self, _instance, value: str) -> None:
        self.output_suffix = value

    def open_logo_menu(self, *_args) -> None:
        if self.working:
            self._show_dialog(self._t("busy_title"), self._t("busy_text"))
            return
        if self.logo_menu:
            self.logo_menu.open()

    def set_logo(self, key: str) -> None:
        if self.logo_menu:
            self.logo_menu.dismiss()
        self.selected_logo_key = key
        self.selected_logo_path = self.logo_map.get(key)
        self.logo_button.text = key.replace("_", " ")
        self.refresh_preview()

    def _start_kivy_picker(self, mode: str) -> None:
        self.picker_mode = mode
        self.file_manager.select_dir = mode == "output"
        self.file_manager.ext = [] if mode == "output" else [".jpg", ".jpeg", ".png"]
        if mode == "output" and self.output_dir:
            start_dir = str(self.output_dir)
            if not Path(start_dir).is_dir():
                start_dir = str(Path.home())
        else:
            candidate = Path.home() / "Pictures"
            start_dir = str(candidate if candidate.is_dir() else Path.home())
        self.file_manager.show(start_dir)

    def select_images(self, *_args) -> None:
        if self.working:
            self._show_dialog(self._t("busy_title"), self._t("busy_text"))
            return
        if platform in {"android", "ios"}:
            try:
                from plyer import filechooser

                selection = filechooser.open_file(
                    multiple=True,
                    filters=[("Images", "*.jpg;*.jpeg;*.png")],
                )
                if selection:
                    self.add_images(selection if isinstance(selection, (list, tuple)) else [selection])
                return
            except Exception:
                LOGGER.exception("Native file picker failed; falling back to Kivy")
        self._start_kivy_picker("images")

    def select_output_directory(self, *_args) -> None:
        if self.working:
            self._show_dialog(self._t("busy_title"), self._t("busy_text"))
            return
        self._start_kivy_picker("output")

    def select_path(self, path: str) -> None:
        selected = Path(path)
        self.file_manager.close()
        if self.picker_mode == "output":
            if selected.is_dir():
                self.output_dir = selected
                self._update_output_value()
            return

        if selected.is_file():
            self.add_images([selected])
        elif selected.is_dir():
            self.add_images(scan_images(selected, recursive=False))

    def exit_file_manager(self, *_args) -> None:
        self.file_manager.close()

    def add_images(self, paths) -> None:
        existing = {str(path.resolve()).casefold() for path in self.selected_images}
        added = 0
        for raw_path in paths:
            path = Path(raw_path)
            if not path.is_file() or not is_supported_image(path):
                continue
            key = str(path.resolve()).casefold()
            if key in existing:
                continue
            self.selected_images.append(path.resolve())
            existing.add(key)
            added += 1
            if len(self.selected_images) >= 100:
                break
        if added:
            self._update_photo_labels()
            self.refresh_preview()

    def refresh_preview(self) -> None:
        if not self.selected_images:
            self._clear_preview()
            return
        if not self.selected_logo_path:
            self._show_dialog(self._t("no_logo_title"), self._t("no_logo_text"))
            return

        self.preview_generation += 1
        generation = self.preview_generation
        source = self.selected_images[0]
        logo_path = self.selected_logo_path
        preview_path = self.preview_dir / f"preview_{time.time_ns()}.jpg"
        self.preview_placeholder.text = self._t("previewing")
        self.preview_placeholder.opacity = 1
        self.preview_image.opacity = 0
        self.status_label.text = self._t("previewing")

        def worker() -> None:
            try:
                rendered_path, metadata = render_preview(source, logo_path, preview_path, max_dimension=1400)
                Clock.schedule_once(
                    lambda _dt: self._preview_ready(generation, rendered_path, metadata),
                    0,
                )
            except Exception as exc:
                LOGGER.exception("Preview generation failed")
                Clock.schedule_once(lambda _dt: self._preview_failed(generation, str(exc)), 0)

        threading.Thread(target=worker, name="exif-preview", daemon=True).start()

    def _preview_ready(self, generation: int, path: Path, metadata: PhotoMetadata) -> None:
        if generation != self.preview_generation:
            try:
                path.unlink(missing_ok=True)
            except OSError:
                pass
            return
        if self.preview_path and self.preview_path != path:
            try:
                self.preview_path.unlink(missing_ok=True)
            except OSError:
                pass
        self.preview_path = path
        self.preview_image.source = str(path)
        self.preview_image.reload()
        self.preview_image.opacity = 1
        self.preview_placeholder.opacity = 0
        details = metadata.shot_summary
        if metadata.lens:
            details = f"{details} · {metadata.lens}"
        self.metadata_label.text = details
        self.status_label.text = self._t("ready")

    def _preview_failed(self, generation: int, message: str) -> None:
        if generation != self.preview_generation:
            return
        self.preview_placeholder.opacity = 1
        self.preview_image.opacity = 0
        self.preview_placeholder.text = self._t("preview_empty")
        self.status_label.text = self._t("ready")
        LOGGER.warning("Preview error: %s", message)

    def _clear_preview(self) -> None:
        self.preview_generation += 1
        if self.preview_path:
            try:
                self.preview_path.unlink(missing_ok=True)
            except OSError:
                pass
        self.preview_path = None
        self.preview_image.source = ""
        self.preview_image.opacity = 0
        self.preview_placeholder.text = self._t("preview_empty")
        self.preview_placeholder.opacity = 1
        self.metadata_label.text = ""

    def clear_all(self, *_args) -> None:
        if self.working:
            self._show_dialog(self._t("busy_title"), self._t("busy_text"))
            return
        self.selected_images.clear()
        self._update_photo_labels()
        self._clear_preview()
        self.progress.value = 0
        self.status_label.text = self._t("ready")

    def _set_working(self, working: bool) -> None:
        self.working = working
        self.spinner.active = working
        self.generate_button.disabled = working
        self.select_button.disabled = working
        self.clear_button.disabled = working
        self.output_button.disabled = working or platform == "android"
        self.suffix_field.disabled = working

    def generate_watermarks(self, *_args) -> None:
        if self.working:
            self._show_dialog(self._t("busy_title"), self._t("busy_text"))
            return
        if not self.selected_images:
            self._show_dialog(self._t("no_images_title"), self._t("no_images_text"))
            return
        if not self.selected_logo_path:
            self._show_dialog(self._t("no_logo_title"), self._t("no_logo_text"))
            return

        sources = list(self.selected_images)
        logo_path = self.selected_logo_path
        suffix = self.output_suffix
        output_dir = self.output_dir
        total = len(sources)
        self._set_working(True)
        self.progress.value = 0
        self.status_label.text = self._t("processing", current=0, total=total)

        def worker() -> None:
            successes = 0
            failures: list[str] = []
            destination_summary = "Photos/EXIFframe" if platform == "android" else str(output_dir)
            for index, source in enumerate(sources, start=1):
                rendered = None
                try:
                    rendered = render_photo(source, logo_path, max_dimension=4096)
                    if platform == "android":
                        display_name = build_output_name(source, suffix, ".jpg")
                        destination_summary = android_gallery.save_to_gallery(
                            rendered.image,
                            display_name,
                            rendered.exif_bytes,
                        )
                    else:
                        if output_dir is None:
                            raise ValueError("No output directory is selected")
                        destination = unique_output_path(output_dir, source, suffix)
                        save_photo(rendered, destination)
                        destination_summary = str(destination.parent)
                    successes += 1
                except Exception as exc:
                    LOGGER.exception("Failed to process %s", source)
                    failures.append(f"{source.name}: {exc}")
                finally:
                    if rendered is not None:
                        rendered.close()
                Clock.schedule_once(
                    lambda _dt, current=index: self._generation_progress(current, total),
                    0,
                )

            Clock.schedule_once(
                lambda _dt: self._generation_finished(
                    successes,
                    len(failures),
                    destination_summary,
                    failures,
                ),
                0,
            )

        threading.Thread(target=worker, name="exif-export", daemon=True).start()

    def _generation_progress(self, current: int, total: int) -> None:
        self.progress.value = 100 * current / max(1, total)
        self.status_label.text = self._t("processing", current=current, total=total)

    def _generation_finished(
        self,
        successes: int,
        failed: int,
        destination: str,
        failures: list[str],
    ) -> None:
        self._set_working(False)
        self.progress.value = 100
        self.status_label.text = self._t("completed", success=successes, failed=failed)
        message = self._t("completed", success=successes, failed=failed)
        message += f"\n\n{destination}"
        if failures:
            message += "\n\n" + "\n".join(failures[:5])
        self._show_dialog(self._t("title"), message)

    def _show_dialog(self, title: str, text: str) -> None:
        if self.dialog:
            self.dialog.dismiss()
        self.dialog = MDDialog(
            title=title,
            text=text,
            radius=[dp(18), dp(18), dp(18), dp(18)],
            buttons=[
                MDFlatButton(
                    text=self._t("ok"),
                    font_name=UI_FONT,
                    theme_text_color="Custom",
                    text_color=PRIMARY_DARK,
                    on_release=lambda *_args: self.dialog.dismiss(),
                )
            ],
        )
        self.dialog.open()


class EXIFWatermarkApp(MDApp):
    def build(self):
        logging.getLogger("PIL").setLevel(logging.INFO)
        self.title = "EXIF Frame Maker"
        self.icon = str(Path(__file__).resolve().parent / "assets" / "icon.png")
        self.theme_cls.primary_palette = "DeepOrange"
        self.theme_cls.accent_palette = "Teal"
        self.theme_cls.theme_style = "Light"
        for style_name, style in list(self.theme_cls.font_styles.items()):
            self.theme_cls.font_styles[style_name] = [UI_FONT, *style[1:]]
        Window.clearcolor = BACKGROUND
        if platform not in {"android", "ios"}:
            Window.size = (390, 760)
        return MainScreen(name="main")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    EXIFWatermarkApp().run()
