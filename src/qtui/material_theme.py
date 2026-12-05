# Copyright (C) 2022-2026 The MIO-KITCHEN-SOURCE Project
#
# Licensed under the GNU AFFERO GENERAL PUBLIC LICENSE, Version 3.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      https://www.gnu.org/licenses/agpl-3.0.en.html#license-text
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Material 3 Expressive theme for MIO Kitchen.

The palette follows the Material 3 colour roles used by Android 17 and the
Material 3 Expressive shape language (large, friendly radii, tonal surfaces and
vivid primary containers).  qfluentwidgets paints most of its controls itself,
so the module extends the QSS sources loaded by the library instead of trying
to fight its widget-level style sheets.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from string import Template

from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtWidgets import QApplication
from qfluentwidgets import Theme, isDarkTheme, qconfig, setTheme, setThemeColor
from qfluentwidgets.common.style_sheet import FluentStyleSheet


@dataclass(frozen=True)
class MaterialPalette:
    """Material 3 colour roles (Android 17 / Material You inspired)."""

    primary: str
    on_primary: str
    primary_container: str
    on_primary_container: str
    secondary: str
    on_secondary: str
    secondary_container: str
    on_secondary_container: str
    tertiary: str
    on_tertiary: str
    tertiary_container: str
    on_tertiary_container: str
    error: str
    on_error: str
    error_container: str
    on_error_container: str
    background: str
    on_background: str
    surface: str
    on_surface: str
    surface_variant: str
    on_surface_variant: str
    surface_container_lowest: str
    surface_container_low: str
    surface_container: str
    surface_container_high: str
    surface_container_highest: str
    outline: str
    outline_variant: str
    inverse_surface: str
    inverse_on_surface: str
    inverse_primary: str
    scrim: str


LIGHT = MaterialPalette(
    primary="#006C4C",
    on_primary="#FFFFFF",
    primary_container="#8CF8C9",
    on_primary_container="#002116",
    secondary="#4B6358",
    on_secondary="#FFFFFF",
    secondary_container="#CDE8DA",
    on_secondary_container="#082018",
    tertiary="#00658F",
    on_tertiary="#FFFFFF",
    tertiary_container="#C8E6FF",
    on_tertiary_container="#001E2D",
    error="#BA1A1A",
    on_error="#FFFFFF",
    error_container="#FFDAD6",
    on_error_container="#410002",
    background="#F6FBF7",
    on_background="#171D19",
    surface="#F6FBF7",
    on_surface="#171D19",
    surface_variant="#DBE5DE",
    on_surface_variant="#3F4945",
    surface_container_lowest="#FFFFFF",
    surface_container_low="#F0F5F1",
    surface_container="#EAF0EB",
    surface_container_high="#E4EAE5",
    surface_container_highest="#DEE4DF",
    outline="#6F7973",
    outline_variant="#BFC9C3",
    inverse_surface="#2C322E",
    inverse_on_surface="#EDF2ED",
    inverse_primary="#52DFB0",
    scrim="#000000",
)

DARK = MaterialPalette(
    primary="#52DFB0",
    on_primary="#003826",
    primary_container="#00513A",
    on_primary_container="#8CF8C9",
    secondary="#B1CCBF",
    on_secondary="#1D352C",
    secondary_container="#334C42",
    on_secondary_container="#CDE8DA",
    tertiary="#86CFFA",
    on_tertiary="#00344C",
    tertiary_container="#004C6B",
    on_tertiary_container="#C8E6FF",
    error="#FFB4AB",
    on_error="#690005",
    error_container="#93000A",
    on_error_container="#FFDAD6",
    background="#0F1512",
    on_background="#DFE4DF",
    surface="#0F1512",
    on_surface="#DFE4DF",
    surface_variant="#3F4945",
    on_surface_variant="#BFC9C3",
    surface_container_lowest="#0A0F0C",
    surface_container_low="#171D19",
    surface_container="#1B211D",
    surface_container_high="#262B27",
    surface_container_highest="#303632",
    outline="#89938D",
    outline_variant="#3F4945",
    inverse_surface="#DFE4DF",
    inverse_on_surface="#2C322E",
    inverse_primary="#006C4C",
    scrim="#000000",
)

MATERIAL_FONT_FAMILIES = [
    "Google Sans Flex",
    "Google Sans",
    "Roboto",
    "Noto Sans",
    "Segoe UI",
    "Microsoft YaHei",
    "PingFang SC",
    "DejaVu Sans",
]


def material_palette(theme: Theme | None = None) -> MaterialPalette:
    """Return the palette for *theme* (or the currently active theme)."""
    if theme is None:
        return DARK if isDarkTheme() else LIGHT
    if theme == Theme.AUTO:
        return DARK if isDarkTheme() else LIGHT
    return DARK if theme == Theme.DARK else LIGHT


def material_tokens(theme: Theme | None = None) -> dict[str, str]:
    return asdict(material_palette(theme))


def _q(template: str, palette: MaterialPalette) -> str:
    """Render a QSS template with Material colour tokens."""
    return Template(template).safe_substitute(asdict(palette))


# ---------------------------------------------------------------------------
# qfluentwidgets QSS extensions
# ---------------------------------------------------------------------------
# Each entry is appended to the QSS file the library loads for that component.
# Appending (instead of replacing) keeps the original layout metrics while the
# later rules swap colours, shapes and typography to Material 3.

_COMPONENT_QSS: dict[str, str] = {
    "label": """
FluentLabelBase { color: $on_surface; }
HyperlinkLabel { color: $primary; }
HyperlinkLabel:hover { color: $primary; }
HyperlinkLabel:pressed { color: $on_primary_container; }
""",
    "button": """
PushButton, ToolButton, ToggleButton, ToggleToolButton {
    color: $on_surface;
    background-color: $surface_container_high;
    border: 1px solid $outline_variant;
    border-radius: 18px;
    padding: 8px 20px 8px 20px;
    font: 500 14px --FontFamilies;
}
ToolButton { padding: 8px 10px 8px 10px; }
PushButton[hasIcon=true] { padding: 8px 20px 8px 40px; }
PushButton[hasIcon=false] { padding: 8px 20px 8px 20px; }
PushButton:hover, ToolButton:hover, ToggleButton:hover, ToggleToolButton:hover {
    background-color: $surface_container_highest;
}
PushButton:pressed, ToolButton:pressed, ToggleButton:pressed, ToggleToolButton:pressed {
    color: $on_secondary_container;
    background-color: $secondary_container;
    border: 1px solid $secondary;
}
PushButton:disabled, ToolButton:disabled, ToggleButton:disabled, ToggleToolButton:disabled {
    color: $on_surface;
    background-color: $surface_container_low;
    border: 1px solid transparent;
}
PrimaryPushButton, PrimaryToolButton, ToggleButton:checked, ToggleToolButton:checked {
    color: $on_primary;
    background-color: $primary;
    border: 1px solid $primary;
    border-radius: 18px;
    font: 600 14px --FontFamilies;
}
PrimaryPushButton:hover, PrimaryToolButton:hover,
ToggleButton:checked:hover, ToggleToolButton:checked:hover {
    background-color: $inverse_primary;
    border-color: $inverse_primary;
}
PrimaryPushButton:pressed, PrimaryToolButton:pressed,
ToggleButton:checked:pressed, ToggleToolButton:checked:pressed {
    color: $on_primary_container;
    background-color: $primary_container;
    border-color: $primary_container;
}
""",
    "line_edit": """
LineEdit, TextEdit, PlainTextEdit, TextBrowser {
    color: $on_surface;
    background-color: $surface_container_highest;
    border: 1px solid $outline_variant;
    border-bottom: 1px solid $outline;
    border-radius: 12px;
    padding: 8px 14px;
}
TextEdit, PlainTextEdit, TextBrowser { padding: 8px 12px; }
LineEdit:hover, TextEdit:hover, PlainTextEdit:hover, TextBrowser:hover {
    background-color: $surface_container_high;
}
LineEdit:focus, LineEdit[transparent=false]:focus,
TextEdit:focus, PlainTextEdit:focus, TextBrowser:focus {
    background-color: $surface_container_highest;
    border: 1px solid $primary;
    border-bottom: 1px solid $primary;
}
LineEdit:disabled, TextEdit:disabled, PlainTextEdit:disabled, TextBrowser:disabled {
    color: $on_surface_variant;
    background-color: $surface_container_low;
    border: 1px solid $outline_variant;
}
""",
    "combo_box": """
ComboBox, ModelComboBox {
    color: $on_surface;
    background-color: $surface_container_highest;
    border: 1px solid $outline_variant;
    border-radius: 12px;
    padding: 8px 32px 8px 14px;
}
ComboBox:hover, ModelComboBox:hover { background-color: $surface_container_high; }
ComboBox:pressed, ModelComboBox:pressed {
    color: $on_secondary_container;
    background-color: $secondary_container;
    border: 1px solid $secondary;
}
ComboBox:disabled, ModelComboBox:disabled {
    color: $on_surface_variant;
    background-color: $surface_container_low;
    border: 1px solid $outline_variant;
}
ComboBox[isPlaceholderText=true], ModelComboBox[isPlaceholderText=true] {
    color: $on_surface_variant;
}
""",
    "spin_box": """
SpinBox, DoubleSpinBox, DateEdit, DateTimeEdit, TimeEdit,
CompactSpinBox, CompactDoubleSpinBox, CompactDateEdit,
CompactDateTimeEdit, CompactTimeEdit {
    color: $on_surface;
    background-color: $surface_container_highest;
    border: 1px solid $outline_variant;
    border-bottom: 1px solid $outline;
    border-radius: 12px;
}
SpinBox:hover, DoubleSpinBox:hover, DateEdit:hover, DateTimeEdit:hover,
TimeEdit:hover, CompactSpinBox:hover, CompactDoubleSpinBox:hover,
CompactDateEdit:hover, CompactDateTimeEdit:hover, CompactTimeEdit:hover {
    background-color: $surface_container_high;
}
""",
    "check_box": """
CheckBox { color: $on_surface; }
CheckBox::indicator {
    width: 20px;
    height: 20px;
    border-radius: 7px;
    border: 2px solid $outline;
    background-color: transparent;
}
CheckBox::indicator:hover { border-color: $primary; }
CheckBox::indicator:checked {
    background-color: $primary;
    border-color: $primary;
}
CheckBox:disabled { color: $on_surface_variant; }
""",
    "switch_button": """
SwitchButton > QLabel { color: $on_surface; font: 500 14px --FontFamilies; }
SwitchButton > QLabel:disabled { color: $on_surface_variant; }
""",
    "slider": """
QSlider::groove:horizontal { height: 6px; background-color: $surface_container_highest; border-radius: 3px; }
QSlider::sub-page:horizontal { background: $primary; height: 6px; border-radius: 3px; }
QSlider::handle:horizontal {
    border: none;
    width: 22px;
    min-height: 22px;
    margin: -8px 0;
    border-radius: 11px;
    background-color: $primary;
}
QSlider::handle:horizontal:hover { background-color: $inverse_primary; }
QSlider::groove:vertical { width: 6px; background-color: $surface_container_highest; border-radius: 3px; }
QSlider::add-page:vertical { background: $primary; width: 6px; border-radius: 3px; }
QSlider::handle:vertical {
    border: none;
    height: 22px;
    min-width: 22px;
    margin: 0 -8px;
    border-radius: 11px;
    background-color: $primary;
}
""",
    "menu": """
MenuActionListWidget {
    background-color: $surface_container;
    border: 1px solid $outline_variant;
    border-radius: 18px;
    color: $on_surface;
}
MenuActionListWidget::item {
    color: $on_surface;
    border-radius: 12px;
    margin: 2px 6px;
    padding: 8px 10px;
}
MenuActionListWidget::item:hover { background-color: $surface_container_high; }
MenuActionListWidget::item:selected {
    background-color: $secondary_container;
    color: $on_secondary_container;
}
MenuActionListWidget::item:selected:active {
    background-color: $secondary_container;
    color: $on_secondary_container;
}
MenuActionListWidget::item:disabled { color: $on_surface_variant; }
""",
    "list_view": """
ListView, ListWidget {
    background: transparent;
    color: $on_surface;
    outline: none;
}
ListView::item, ListWidget::item {
    border-radius: 12px;
    padding-left: 12px;
    padding-right: 12px;
}
ListView::item:hover, ListWidget::item:hover { background-color: $surface_container_high; }
ListView::item:selected, ListWidget::item:selected {
    background-color: $secondary_container;
    color: $on_secondary_container;
}
ListView::indicator, ListWidget::indicator { border-radius: 7px; }
""",
    "tree_view": """
QTreeView {
    color: $on_surface;
    background-color: transparent;
    border-radius: 16px;
    outline: 0;
}
QTreeView::item {
    padding: 6px;
    margin: 2px 3px;
    border-radius: 10px;
}
QTreeView::item:hover { background-color: $surface_container_high; }
QTreeView::item:selected {
    background-color: $secondary_container;
    color: $on_secondary_container;
}
QHeaderView::section {
    color: $on_surface_variant;
    background-color: $surface_container;
    border: none;
    border-bottom: 1px solid $outline_variant;
    font: 500 12px --FontFamilies;
}
""",
    "table_view": """
QTableView { color: $on_surface; background: transparent; }
QTableView::item { color: $on_surface; border-bottom: 1px solid $outline_variant; }
QTableView::item:hover { background-color: $surface_container_high; }
QTableView::item:selected {
    background-color: $secondary_container;
    color: $on_secondary_container;
}
QHeaderView::section {
    color: $on_surface_variant;
    background-color: $surface_container;
    border: none;
    border-bottom: 1px solid $outline_variant;
    font: 500 12px --FontFamilies;
}
""",
    "setting_card": """
QLabel { color: $on_surface; font: 14px --FontFamilies; }
QLabel#contentLabel { color: $on_surface_variant; font: 12px --FontFamilies; }
RangeSettingCard > QLabel#valueLabel { color: $on_surface_variant; }
QLabel:disabled, QLabel#contentLabel:disabled,
RangeSettingCard>QLabel#valueLabel:disabled { color: $on_surface_variant; }
""",
    "setting_card_group": """
SettingCardGroup > QLabel { color: $on_surface; }
""",
    "expand_setting_card": """
ExpandSettingCard { border: none; border-radius: 22px; background-color: transparent; }
#view {
    background-color: $surface_container_low;
    border: 1px solid $outline_variant;
    border-bottom-left-radius: 20px;
    border-bottom-right-radius: 20px;
}
QLabel#titleLabel { color: $on_surface; font: 600 14px --FontFamilies; }
QLabel#contentLabel { color: $on_surface_variant; font: 12px --FontFamilies; }
""",
    "dialog": """
QDialog { background-color: $surface_container_low; }
#buttonGroup {
    background-color: $surface_container_low;
    border-top: 1px solid $outline_variant;
}
#centerWidget {
    border: 1px solid $outline_variant;
    border-radius: 24px;
    background-color: $surface_container_low;
}
QLabel { color: $on_surface; background-color: transparent; border: none; }
QLabel#titleLabel { font: 600 22px --FontFamilies; color: $on_surface; }
#contentLabel { color: $on_surface_variant; font: 14px --FontFamilies; }
#cancelButton {
    color: $on_surface;
    background-color: $surface_container_high;
    border: 1px solid $outline_variant;
    border-radius: 18px;
    font: 500 14px --FontFamilies;
    padding: 8px 18px;
}
#cancelButton:hover { background-color: $surface_container_highest; }
#cancelButton:pressed {
    color: $on_secondary_container;
    background-color: $secondary_container;
}
#primaryButton {
    color: $on_primary;
    background-color: $primary;
    border: 1px solid $primary;
    border-radius: 18px;
    font: 600 14px --FontFamilies;
    padding: 8px 18px;
}
#primaryButton:hover { background-color: $inverse_primary; border-color: $inverse_primary; }
#primaryButton:pressed {
    color: $on_primary_container;
    background-color: $primary_container;
    border-color: $primary_container;
}
""",
    "message_dialog": """
QWidget {
    background-color: $surface_container;
    border: 1px solid $outline_variant;
    border-radius: 24px;
}
QWidget#windowMask { background-color: rgba(0, 0, 0, 0.55); border: none; }
QLabel { background-color: transparent; color: $on_surface; border: none; }
QLabel#titleLabel { font: 600 18px --FontFamilies; }
QLabel#contentLabel { color: $on_surface_variant; font: 14px --FontFamilies; }
QPushButton {
    color: $on_surface;
    background-color: $surface_container_high;
    border: 1px solid $outline_variant;
    border-radius: 16px;
    font: 500 14px --FontFamilies;
    padding: 8px 18px;
}
QPushButton:hover { background-color: $surface_container_highest; }
QPushButton:pressed { background-color: $secondary_container; color: $on_secondary_container; }
QPushButton:disabled { color: $on_surface_variant; background-color: $surface_container_low; }
""",
    "info_bar": """
InfoBar {
    border: 1px solid $outline_variant;
    border-left: 4px solid $primary;
    border-radius: 20px;
    background-color: $surface_container_high;
}
#titleLabel { color: $on_surface; font: 600 14px --FontFamilies; }
#contentLabel { color: $on_surface_variant; font: 13px --FontFamilies; }
InfoBar[type="Info"] { background-color: $surface_container_high; border-left-color: $tertiary; }
InfoBar[type="Success"] { background-color: $primary_container; border-left-color: $primary; }
InfoBar[type="Warning"] { background-color: $surface_container_high; border-left-color: #F2B84B; }
InfoBar[type="Error"] { background-color: $error_container; border-left-color: $error; }
InfoBar[type="Success"] #titleLabel { color: $on_primary_container; }
InfoBar[type="Success"] #contentLabel { color: $on_primary_container; }
InfoBar[type="Error"] #titleLabel { color: $on_error_container; }
InfoBar[type="Error"] #contentLabel { color: $on_error_container; }
InfoBarCloseButton { background-color: transparent; border-radius: 12px; }
InfoBarCloseButton:hover { background-color: $surface_container_highest; }
""",
    "tool_tip": """
ToolTip { border-radius: 12px; }
ToolTip > #container {
    background-color: $inverse_surface;
    border: none;
    border-radius: 12px;
}
ToolTip > #container QLabel { color: $inverse_on_surface; font: 12px --FontFamilies; }
""",
    "teaching_tip": """
#titleLabel { color: $on_surface; font: 600 14px --FontFamilies; }
#contentLabel { color: $on_surface_variant; font: 13px --FontFamilies; }
""",
    "state_tool_tip": """
StateToolTip, ToastToolTip {
    background-color: $surface_container_highest;
    border: 1px solid $outline_variant;
    border-radius: 18px;
}
QLabel { color: $on_surface; }
QLabel#titleLabel { font: 600 14px --FontFamilies; }
QLabel#contentLabel { color: $on_surface_variant; font: 13px --FontFamilies; }
""",
    "pivot": """
PivotItem { color: $on_surface_variant; font: 500 14px --FontFamilies; }
PivotItem[isSelected=true] { color: $on_surface; }
SegmentedWidget, SegmentedToolWidget {
    background-color: $surface_container_high;
    border: 1px solid $outline_variant;
    border-radius: 20px;
}
SegmentedItem[isSelected=false], SegmentedToolItem[isSelected=false] {
    color: $on_surface_variant;
    border-radius: 16px;
}
SegmentedItem[isSelected=false]:hover,
SegmentedToolItem[isSelected=false]:hover { background-color: $surface_container_highest; }
SegmentedItem[isSelected=true], SegmentedToolItem[isSelected=true] {
    color: $on_secondary_container;
    background-color: $secondary_container;
    border-radius: 16px;
}
""",
    "navigation_interface": """
NavigationPanel[menu=true] {
    background-color: $surface_container_low;
    border: 1px solid $outline_variant;
    border-top-right-radius: 22px;
    border-bottom-right-radius: 22px;
}
NavigationPanel[menu=false] {
    background-color: transparent;
    border: 1px solid transparent;
    border-top-right-radius: 22px;
    border-bottom-right-radius: 22px;
}
NavigationPanel[transparent=true] { background-color: transparent; }
""",
    "fluent_window": """
FluentWindowBase { background-color: $surface; }
StackedWidget {
    background-color: $surface;
    border: none;
    border-top-left-radius: 18px;
}
StackedWidget[isTransparent=true] { background-color: transparent; border: none; }
FluentTitleBar, SplitTitleBar { background-color: transparent; }
FluentTitleBar > QLabel#titleLabel,
SplitTitleBar > QLabel#titleLabel {
    color: $on_surface;
    background: transparent;
    font: 600 13px --FontFamilies;
}
TitleBarButton {
    qproperty-normalColor: $on_surface;
    qproperty-hoverColor: $on_surface;
    qproperty-pressedColor: $on_surface;
    qproperty-normalBackgroundColor: transparent;
    qproperty-hoverBackgroundColor: $surface_container_high;
    qproperty-pressedBackgroundColor: $surface_container_highest;
}
""",
}


def _install_qfluentwidgets_theme_bridge() -> None:
    """Append Material 3 overrides to qfluentwidgets' internal QSS files."""
    if getattr(FluentStyleSheet, "_material3_bridge", False):
        return

    original_content = FluentStyleSheet.content

    def material_content(self, theme=Theme.AUTO):
        base = original_content(self, theme)
        template = _COMPONENT_QSS.get(self.value)
        if not template:
            return base
        palette = material_palette(theme)
        return f"{base}\n{_q(template, palette)}"

    FluentStyleSheet.content = material_content
    FluentStyleSheet._material3_bridge = True


def _install_widget_paint_bridge() -> None:
    """Give the few custom-painted qfluentwidgets cards M3 surfaces."""
    try:
        from PySide6.QtCore import Qt
        from PySide6.QtGui import QColor, QPainter
        from qfluentwidgets.components.settings.setting_card import SettingCard
        from qfluentwidgets.components.widgets.card_widget import CardWidget
    except ImportError:
        return

    if not getattr(SettingCard, "_material3_paint", False):
        def paint_setting_card(self, event):
            palette = material_palette()
            painter = QPainter(self)
            painter.setRenderHints(QPainter.RenderHint.Antialiasing)
            painter.setBrush(QColor(palette.surface_container_low))
            painter.setPen(QColor(palette.outline_variant))
            painter.drawRoundedRect(self.rect().adjusted(1, 1, -1, -1), 20, 20)
            painter.end()

        SettingCard.paintEvent = paint_setting_card
        SettingCard._material3_paint = True

    if not getattr(CardWidget, "_material3_paint", False):
        CardWidget._normalBackgroundColor = lambda self: QColor(material_palette().surface_container_low)
        CardWidget._hoverBackgroundColor = lambda self: QColor(material_palette().surface_container)
        CardWidget._pressedBackgroundColor = lambda self: QColor(material_palette().surface_container_high)
        CardWidget._material3_paint = True


def _app_stylesheet(palette: MaterialPalette) -> str:
    return _q("""
QMainWindow, QDialog { background-color: $surface; }
QWidget#HomePage, QWidget#ProjectsPage, QWidget#PluginPage, QWidget#ConnectPage,
QWidget#ApkManagerPage, QFrame#AboutPage, QScrollArea#SettingsPage {
    background-color: $surface;
}
QScrollArea, QAbstractScrollArea { background: transparent; border: none; }
QLabel { color: $on_surface; }
QWidget { selection-background-color: $primary; selection-color: $on_primary; }
QToolTip {
    color: $inverse_on_surface;
    background-color: $inverse_surface;
    border: none;
    border-radius: 10px;
    padding: 6px 10px;
}
QMenu {
    color: $on_surface;
    background-color: $surface_container;
    border: 1px solid $outline_variant;
    border-radius: 16px;
    padding: 6px;
}
QMenu::item { padding: 8px 22px; border-radius: 10px; }
QMenu::item:selected { background-color: $secondary_container; color: $on_secondary_container; }
QStatusBar { background-color: $surface_container_low; color: $on_surface_variant; }
""", palette)


def _apply_qt_palette(app: QApplication, palette: MaterialPalette) -> None:
    qt_palette = QPalette()
    window = QColor(palette.surface)
    text = QColor(palette.on_surface)
    base = QColor(palette.surface_container_lowest)
    alternate = QColor(palette.surface_container)
    button = QColor(palette.surface_container_high)
    highlight = QColor(palette.primary)
    highlighted_text = QColor(palette.on_primary)

    qt_palette.setColor(QPalette.ColorRole.Window, window)
    qt_palette.setColor(QPalette.ColorRole.WindowText, text)
    qt_palette.setColor(QPalette.ColorRole.Base, base)
    qt_palette.setColor(QPalette.ColorRole.AlternateBase, alternate)
    qt_palette.setColor(QPalette.ColorRole.Text, text)
    qt_palette.setColor(QPalette.ColorRole.Button, button)
    qt_palette.setColor(QPalette.ColorRole.ButtonText, text)
    qt_palette.setColor(QPalette.ColorRole.Highlight, highlight)
    qt_palette.setColor(QPalette.ColorRole.HighlightedText, highlighted_text)
    qt_palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(palette.inverse_surface))
    qt_palette.setColor(QPalette.ColorRole.ToolTipText, QColor(palette.inverse_on_surface))
    qt_palette.setColor(QPalette.ColorRole.PlaceholderText, QColor(palette.on_surface_variant))
    qt_palette.setColor(QPalette.ColorRole.Link, QColor(palette.primary))
    app.setPalette(qt_palette)


def install_material_theme() -> None:
    """Install the QSS/paint bridges.  Safe to call more than once."""
    _install_qfluentwidgets_theme_bridge()
    _install_widget_paint_bridge()


def apply_material_theme(theme: Theme | None = None) -> MaterialPalette:
    """Apply the Material 3 Expressive theme to the whole application."""
    install_material_theme()

    # Keep qfluentwidgets' own font substitution in sync with the M3 type
    # stack *before* style sheets are rebuilt.
    try:
        if qconfig.fontFamilies.value != MATERIAL_FONT_FAMILIES:
            qconfig.set(qconfig.fontFamilies, MATERIAL_FONT_FAMILIES, save=False)
    except Exception:
        pass

    if theme is None:
        theme = qconfig.get(qconfig.themeMode)

    # setTheme() updates every registered qfluentwidgets style sheet.
    setTheme(theme, save=False)
    palette = material_palette()
    setThemeColor(palette.primary, save=False)

    app = QApplication.instance()
    if app is not None:
        font = QFont()
        font.setFamilies(MATERIAL_FONT_FAMILIES)
        font.setPointSize(10)
        app.setFont(font)
        _apply_qt_palette(app, palette)
        app.setStyleSheet(_app_stylesheet(palette))

    return palette
