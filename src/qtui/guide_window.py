# Copyright (C) 2022-2026 The MIO-KITCHEN-SOURCE Project
# SPDX-License-Identifier: AGPL-3.0-or-later

import os

from PySide6.QtCore import Qt, QLocale
from PySide6.QtWidgets import (
    QButtonGroup,
    QFrame,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)
from qfluentwidgets import (
    BodyLabel,
    CaptionLabel,
    CardWidget,
    CheckBox,
    ComboBox,
    FluentIcon,
    IconWidget,
    LineEdit,
    ListWidget,
    MessageBoxBase,
    PrimaryPushButton,
    PushButton,
    RadioButton,
    SearchLineEdit,
    SubtitleLabel,
    SwitchButton,
    TextBrowser,
    Theme,
    setTheme,
    qconfig,
)

from src.core.utils import prog_path
from src.qtui.settings_cfg import cfg


class GuideWindow(MessageBoxBase):
    """First-run setup guide."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("GuideWindow")
        self.widget.setMinimumSize(840, 570)
        self.widget.setMaximumSize(840, 570)
        self._page = 0

        self.hideYesButton()
        self.hideCancelButton()

        title_row = QWidget(self)
        title_layout = QHBoxLayout(title_row)
        title_layout.setContentsMargins(0, 0, 0, 0)
        self.titleLabel = SubtitleLabel(self.tr("Welcome to MIO-KITCHEN"), title_row)
        self.titleLabel.setStyleSheet("font-size: 30px; font-weight: 700;")
        title_layout.addWidget(self.titleLabel)
        title_layout.addStretch(1)
        self.viewLayout.addWidget(title_row)

        self.page_container = QFrame(self)
        self.page_layout = QVBoxLayout(self.page_container)
        self.page_layout.setContentsMargins(0, 0, 0, 0)
        self.page_layout.setSpacing(12)
        self.viewLayout.addWidget(self.page_container, 1)

        self.page_widgets = [
            self._create_language_page(),
            self._create_agreements_page(),
            self._create_theme_page(),
            self._create_others_page(),
        ]

        self.pips = QWidget(self)
        pips_layout = QHBoxLayout(self.pips)
        pips_layout.setContentsMargins(0, 0, 0, 0)
        pips_layout.setSpacing(8)
        self.pips_dots = []
        for _ in range(len(self.page_widgets)):
            dot = QLabel(self.pips)
            dot.setFixedSize(7, 7)
            pips_layout.addWidget(dot)
            self.pips_dots.append(dot)
        pips_layout.addStretch(1)
        self.buttonLayout.insertWidget(0, self.pips)

        self.previous_button = PushButton(self.tr("Previous"), self)
        self.previous_button.setFixedSize(144, 40)
        self.previous_button.clicked.connect(self._previous)
        self.buttonLayout.addWidget(self.previous_button)

        self.next_button = PrimaryPushButton(self.tr("Next"), self)
        self.next_button.setFixedSize(144, 40)
        self.next_button.clicked.connect(self._next)
        self.buttonLayout.addWidget(self.next_button)

        self._show_page(0)

    def _create_language_page(self):
        widget = QWidget(self.page_container)
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        header = QHBoxLayout()
        icon = IconWidget(FluentIcon.LANGUAGE, widget)
        icon.setFixedSize(32, 32)
        header.addWidget(icon)
        header_text = QVBoxLayout()
        header_text.setContentsMargins(0, 0, 0, 0)
        header_text.setSpacing(2)
        header_text.addWidget(SubtitleLabel(self.tr("Set Language"), widget))
        header_text.addWidget(CaptionLabel(self.tr("Choose your application language"), widget))
        header.addLayout(header_text)
        header.addStretch(1)
        layout.addLayout(header)

        card = CardWidget(widget)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 18, 20, 18)
        card_layout.setSpacing(8)
        card_layout.addWidget(BodyLabel(self.tr("Application language"), card))
        self.language_search = SearchLineEdit(card)
        self.language_search.setPlaceholderText(self.tr("Search languages"))
        card_layout.addWidget(self.language_search)

        self.language_list = ListWidget(card)
        self.language_list.setMinimumHeight(260)
        for language in cfg.allLanguagesHum:
            self.language_list.addItem(language)
        card_layout.addWidget(self.language_list)

        self.language_search.textChanged.connect(self._filter_languages)
        self.language_list.currentRowChanged.connect(self._select_language)
        self.selected_language_index = self._system_language_index()
        if self.selected_language_index >= 0:
            self.language_list.setCurrentRow(self.selected_language_index)
        layout.addWidget(card)
        layout.addStretch(1)
        return widget

    def _system_language_index(self):
        locale = QLocale.system()
        locale_code = locale.name().lower()
        for index, language_file in enumerate(cfg.allLanguages):
            language_locale = language_file[4:-3].lower()
            if language_locale == locale_code:
                return index

        for index, language_file in enumerate(cfg.allLanguages):
            language_locale = QLocale(language_file[4:-3])
            if language_locale.language() == locale.language():
                return index

        try:
            return cfg.allLanguages.index(cfg.language.value)
        except ValueError:
            return next(
                (index for index, language_file in enumerate(cfg.allLanguages)
                 if language_file.lower() == "app_en_us.qm"),
                0 if cfg.allLanguages else -1,
            )

    def _filter_languages(self, query):
        query = query.strip().casefold()
        for index in range(self.language_list.count()):
            language_file = cfg.allLanguages[index]
            searchable = f"{cfg.allLanguagesHum[index]} {language_file}".casefold()
            self.language_list.item(index).setHidden(query not in searchable)

    def _select_language(self, index):
        if index >= 0:
            self.selected_language_index = index

    def _create_agreements_page(self):
        widget = QWidget(self.page_container)
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        header = QHBoxLayout()
        icon = IconWidget(FluentIcon.INFO, widget)
        icon.setFixedSize(32, 32)
        header.addWidget(icon)
        header_text = QVBoxLayout()
        header_text.setContentsMargins(0, 0, 0, 0)
        header_text.setSpacing(2)
        header_text.addWidget(SubtitleLabel(self.tr("Read Agreements"), widget))
        header_text.addWidget(CaptionLabel(self.tr("Review and accept the licenses before continuing"), widget))
        header.addLayout(header_text)
        header.addStretch(1)
        layout.addLayout(header)

        card = CardWidget(widget)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(14, 12, 14, 12)
        card_layout.setSpacing(8)
        self.license_combo = ComboBox(widget)
        self.license_dir = os.path.join(prog_path, "bin", "licenses")
        self.license_files = sorted(
            name for name in os.listdir(self.license_dir)
            if name.lower().endswith(".txt")
        ) if os.path.isdir(self.license_dir) else []
        self.license_combo.addItems([os.path.splitext(name)[0] for name in self.license_files])
        self.license_combo.currentIndexChanged.connect(self._load_license)
        card_layout.addWidget(self.license_combo)

        self.license_browser = TextBrowser(widget)
        self.license_browser.setMinimumHeight(250)
        card_layout.addWidget(self.license_browser, 1)
        layout.addWidget(card, 1)

        self.agree_check = CheckBox(self.tr("I have read and agree to the licenses"), widget)
        self.agree_check.setChecked(False)
        self.agree_check.toggled.connect(self._update_agreement_state)
        layout.addWidget(self.agree_check)
        self._load_license(0)
        return widget

    def _create_theme_page(self):
        widget = QWidget(self.page_container)
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        header = QHBoxLayout()
        icon = IconWidget(FluentIcon.BRUSH, widget)
        icon.setFixedSize(32, 32)
        header.addWidget(icon)
        header_text = QVBoxLayout()
        header_text.setContentsMargins(0, 0, 0, 0)
        header_text.setSpacing(2)
        header_text.addWidget(SubtitleLabel(self.tr("Set Theme"), widget))
        header_text.addWidget(CaptionLabel(self.tr("Choose the appearance of MIO-KITCHEN"), widget))
        header.addLayout(header_text)
        header.addStretch(1)
        layout.addLayout(header)

        themes = [
            (self.tr("Light"), Theme.LIGHT),
            (self.tr("Dark"), Theme.DARK),
            (self.tr("Follow System Settings"), Theme.AUTO),
        ]
        current_theme = qconfig.themeMode.value
        self.theme_group = QButtonGroup(widget)
        self.theme_group.setExclusive(True)
        self.theme_radios = []
        theme_row = QHBoxLayout()
        theme_row.setSpacing(12)
        for index, (text, theme) in enumerate(themes):
            card = CardWidget(widget)
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(16, 16, 16, 16)
            card_layout.setSpacing(10)
            preview = QLabel(card)
            preview.setFixedSize(150, 72)
            preview.setAlignment(Qt.AlignCenter)
            preview.setText("A")
            preview.setStyleSheet(
                "QLabel { background: #f7f7f7; color: #202020; border-radius: 8px;"
                " font-size: 26px; font-weight: 700; }"
                if theme == Theme.LIGHT else
                "QLabel { background: #202020; color: #f7f7f7; border-radius: 8px;"
                " font-size: 26px; font-weight: 700; }"
                if theme == Theme.DARK else
                "QLabel { background: qlineargradient(x1:0,y1:0,x2:1,y2:0,"
                " stop:0 #f7f7f7, stop:0.5 #f7f7f7, stop:0.51 #202020, stop:1 #202020);"
                " color: #707070; border-radius: 8px; font-size: 26px; font-weight: 700; }"
            )
            card_layout.addWidget(preview, alignment=Qt.AlignHCenter)
            radio = RadioButton(text, card)
            self.theme_group.addButton(radio, index)
            radio.toggled.connect(
                lambda checked, selected_theme=theme: self._apply_theme(selected_theme)
                if checked else None
            )
            card_layout.addWidget(radio)
            theme_row.addWidget(card)
            self.theme_radios.append(radio)

        selected_index = next(
            (index for index, (_, theme) in enumerate(themes) if theme == current_theme),
            2,
        )
        self.theme_radios[selected_index].setChecked(True)
        layout.addLayout(theme_row)
        layout.addStretch(1)
        return widget

    @staticmethod
    def _apply_theme(theme):
        setTheme(theme, save=True)

    def _create_others_page(self):
        widget = QWidget(self.page_container)
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        header = QHBoxLayout()
        icon = IconWidget(FluentIcon.SETTING, widget)
        icon.setFixedSize(32, 32)
        header.addWidget(icon)
        header_text = QVBoxLayout()
        header_text.setContentsMargins(0, 0, 0, 0)
        header_text.setSpacing(2)
        header_text.addWidget(SubtitleLabel(self.tr("Others"), widget))
        header_text.addWidget(CaptionLabel(self.tr("Configure optional application defaults"), widget))
        header.addLayout(header_text)
        header.addStretch(1)
        layout.addLayout(header)

        working_card = CardWidget(widget)
        working_layout = QVBoxLayout(working_card)
        working_layout.setContentsMargins(16, 12, 16, 12)
        working_layout.setSpacing(8)
        working_title = QHBoxLayout()
        working_title.addWidget(BodyLabel(self.tr("Working Folder"), working_card), 1)
        self.working_button = PushButton(self.tr("Choose"), widget)
        self.working_button.clicked.connect(self._choose_working_folder)
        working_title.addWidget(self.working_button)
        working_layout.addLayout(working_title)
        self.working_edit = LineEdit(widget)
        self.working_edit.setReadOnly(True)
        self.working_edit.setText(cfg.workingFolder.value)
        working_layout.addWidget(self.working_edit)
        layout.addWidget(working_card)

        options_card = CardWidget(widget)
        options_layout = QVBoxLayout(options_card)
        options_layout.setContentsMargins(16, 12, 16, 12)
        options_layout.setSpacing(10)

        ai_row = QHBoxLayout()
        ai_row.setContentsMargins(0, 0, 0, 0)
        ai_text = QVBoxLayout()
        ai_text.setContentsMargins(0, 0, 0, 0)
        ai_text.setSpacing(2)
        ai_text.addWidget(BodyLabel(self.tr("AI Engine"), options_card))
        ai_text.addWidget(CaptionLabel(self.tr("Enable the built-in AI assistant"), options_card))
        ai_row.addLayout(ai_text, 1)
        self.ai_switch = SwitchButton(widget)
        self.ai_switch.setChecked(cfg.aiEngine.value)
        ai_row.addWidget(self.ai_switch)
        options_layout.addLayout(ai_row)

        options_layout.addWidget(BodyLabel(self.tr("Project Structure"), options_card))
        self.project_structure_group = QButtonGroup(options_card)
        self.project_structure_group.setExclusive(True)
        structure_row = QHBoxLayout()
        structure_row.setSpacing(16)
        for index, structure in enumerate(cfg.projectStructure.options):
            radio = RadioButton(structure, options_card)
            self.project_structure_group.addButton(radio, index)
            structure_row.addWidget(radio)
            if structure == cfg.projectStructure.value:
                radio.setChecked(True)
        structure_row.addStretch(1)
        options_layout.addLayout(structure_row)

        cpio_row = QHBoxLayout()
        cpio_row.addWidget(BodyLabel(self.tr("Cpio Implement"), options_card), 1)
        self.cpio_combo = ComboBox(widget)
        self.cpio_combo.addItems(cfg.cpioImpl.options)
        if cfg.cpioImpl.value in cfg.cpioImpl.options:
            self.cpio_combo.setCurrentText(cfg.cpioImpl.value)
        cpio_row.addWidget(self.cpio_combo)
        options_layout.addLayout(cpio_row)
        layout.addWidget(options_card)
        layout.addStretch(1)
        return widget

    def _load_license(self, index):
        if not 0 <= index < len(self.license_files):
            self.license_browser.clear()
            return
        path = os.path.join(self.license_dir, self.license_files[index])
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as license_file:
                self.license_browser.setPlainText(license_file.read())
        except OSError:
            self.license_browser.setPlainText(self.tr("Unable to read this license file."))

    def _choose_working_folder(self):
        folder = QFileDialog.getExistingDirectory(self, self.tr("Working Folder"), cfg.workingFolder.value)
        if folder:
            self.working_edit.setText(folder)

    def _update_agreement_state(self, checked):
        if self._page == 1:
            self.next_button.setEnabled(checked)

    def _show_page(self, index):
        if not 0 <= index < len(self.page_widgets):
            return
        self._page = index

        for widget in self.page_widgets:
            widget.hide()
            if self.page_layout.indexOf(widget) >= 0:
                self.page_layout.removeWidget(widget)

        page = self.page_widgets[index]
        self.page_layout.addWidget(page)
        page.show()

        self.previous_button.setEnabled(index > 0)
        self.next_button.setText(
            self.tr("Finish") if index == len(self.page_widgets) - 1 else self.tr("Next")
        )
        self.next_button.setEnabled(
            True if index != 1 else self.agree_check.isChecked()
        )
        for dot_index, dot in enumerate(self.pips_dots):
            dot.setStyleSheet(
                "background: #b0b0b0; border-radius: 3px;"
                if dot_index == index
                else "background: #8a8a8a; border-radius: 3px;"
            )

    def _previous(self):
        if self._page > 0:
            self._show_page(self._page - 1)

    def _next(self):
        if self._page == 1 and not self.agree_check.isChecked():
            self.agree_check.setFocus()
            return
        if self._page < len(self.page_widgets) - 1:
            self._show_page(self._page + 1)
        else:
            self._save_and_finish()

    def _save_and_finish(self):
        if 0 <= self.selected_language_index < len(cfg.allLanguages):
            cfg.set(cfg.language, cfg.allLanguages[self.selected_language_index])

        cfg.set(cfg.workingFolder, self.working_edit.text().strip())
        cfg.set(cfg.aiEngine, self.ai_switch.isChecked())
        structure_index = self.project_structure_group.checkedId()
        if 0 <= structure_index < len(cfg.projectStructure.options):
            cfg.set(cfg.projectStructure, cfg.projectStructure.options[structure_index])
        cfg.set(cfg.cpioImpl, self.cpio_combo.currentText())
        cfg.set(cfg.oobeStep, "3")
        qconfig.save()
        self.accept()
