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
import logging
import os
import pathlib
import platform
import subprocess
import sys
import threading

from PySide6.QtCore import QEvent, Qt, QSize, QTranslator, QObject
from PySide6.QtGui import QIcon, QGuiApplication
from PySide6.QtWidgets import QApplication, QWidget
from qfluentwidgets import (NavigationItemPosition, SplashScreen, FluentIcon as FIF, FluentWindow)

from src.core.utils import prog_path, tool_self
from src.core.utils import tool_log
from src.qtui.about import AboutPage
from src.qtui.apk_manager import ApkManagerPage
from src.qtui.connect import ConnectPage
from src.qtui.home import HomePage
from src.qtui.material_theme import apply_material_theme
from src.qtui.plugins import PluginPage
from src.qtui.projects import ProjectsPage
from src.qtui.settings import SettingsPage
from src.qtui.settings_cfg import cfg
is_pro = False
try:
    from src.pro.sn import v as verify

    is_pro = True
except ImportError:
    verify = None
    is_pro = False
if is_pro:
    from src.pro.active_ui import Active
pyi_splash_available = False
if platform.system() != 'Darwin':
    try:
        import pyi_splash

        pyi_splash.update_text('Loading ...')
        pyi_splash_available = True
    except ModuleNotFoundError:
        ...
class MainWindow(FluentWindow):
    def __init__(self):
        super().__init__()
        self.setWindowIcon(QIcon('icon.ico'))

        # Create splash screen with error handling
        try:
            self.splashScreen = SplashScreen(self.windowIcon(), self)
            self.splashScreen.setIconSize(QSize(140, 140))
        except Exception as e:
            # If splash screen fails due to opacity, just continue
            print(f"Warning: SplashScreen creation skipped ({e})")
            self.splashScreen = None
        
        self.show()
        # 设置窗口大小
        self.resize(1000, 730)

        # 窗口居中显示
        self.center()

        # Install event filter on title bar for dragging
        self.translator = QTranslator()
        # 创建页面
        self.home_page = HomePage()
        self.project_page = ProjectsPage()
        self.plugin_page = PluginPage()
        self.connect_page = ConnectPage(projectPage=self.project_page)
        self.apk_manager = ApkManagerPage()
        self.about_page = AboutPage()
        self.settings_page = SettingsPage()


        # 初始化导航
        self.initNavigation()
        cfg.language.valueChanged.connect(self.load_language)
        panel = self.project_page.build_project_section(self.titleBar)
        self.titleBar.layout().insertWidget(1, panel, alignment=Qt.AlignmentFlag.AlignCenter)
        self.project_page.refresh_projects()

        # Finish splash screen if it was created
        if self.splashScreen:
            self.splashScreen.finish()
        if is_pro:
            if cfg.activeCode.value:
                verify.verify(cfg.activeCode.value)
            if not verify.state:
                Active(verify, self).gui()

    def eventFilter(self, watched, event):
        if (
            not sys.platform.startswith("linux")
            or QGuiApplication.platformName() != "wayland"
            or event.type()
            not in (QEvent.Type.MouseMove, QEvent.Type.MouseButtonPress)
        ):
            return super().eventFilter(watched, event)

        if (
            not self._isResizeEnabled
            or not isinstance(watched, QWidget)
            or watched.window() is not self
        ):
            return False

        # Wayland does not expose a reliable global window position; use widget-local
        # coordinates so resize hit testing works consistently across platforms.
        pos = watched.mapTo(self, event.position().toPoint())
        edges = Qt.Edge(0)
        border = self.BORDER_WIDTH
        if pos.x() < border:
            edges |= Qt.Edge.LeftEdge
        if pos.x() >= self.width() - border:
            edges |= Qt.Edge.RightEdge
        if pos.y() < border:
            edges |= Qt.Edge.TopEdge
        if pos.y() >= self.height() - border:
            edges |= Qt.Edge.BottomEdge

        if event.type() == QEvent.Type.MouseMove:
            if self.windowState() != Qt.WindowState.WindowNoState:
                self.setCursor(Qt.CursorShape.ArrowCursor)
            elif edges in (
                Qt.Edge.LeftEdge | Qt.Edge.TopEdge,
                Qt.Edge.RightEdge | Qt.Edge.BottomEdge,
            ):
                self.setCursor(Qt.CursorShape.SizeFDiagCursor)
            elif edges in (
                Qt.Edge.RightEdge | Qt.Edge.TopEdge,
                Qt.Edge.LeftEdge | Qt.Edge.BottomEdge,
            ):
                self.setCursor(Qt.CursorShape.SizeBDiagCursor)
            elif edges & (Qt.Edge.TopEdge | Qt.Edge.BottomEdge):
                self.setCursor(Qt.CursorShape.SizeVerCursor)
            elif edges & (Qt.Edge.LeftEdge | Qt.Edge.RightEdge):
                self.setCursor(Qt.CursorShape.SizeHorCursor)
            else:
                self.setCursor(Qt.CursorShape.ArrowCursor)
        elif (
            edges
            and event.button() == Qt.MouseButton.LeftButton
            and self.windowState() == Qt.WindowState.WindowNoState
        ):
            handle = self.windowHandle()
            if handle and handle.startSystemResize(edges):
                return True

        return False

    def load_language(self):
        app = QApplication.instance()
        if self.translator.load(cfg.language.value, os.path.join(prog_path, 'bin', 'languages')):
            if not app:
                return
            app.installTranslator(self.translator)


    def center(self):
        desktop = QGuiApplication.primaryScreen().availableGeometry()
        screen_width = desktop.width()
        screen_height = desktop.height()
        x = (screen_width - self.width()) // 2
        y = (screen_height - self.height()) // 2
        self.move(x, y)

    def initNavigation(self):
        # 添加导航项
        self.addSubInterface(self.home_page, FIF.HOME, self.tr('Home'))
        self.addSubInterface(self.project_page, FIF.DOCUMENT, self.tr('Project'))
        self.addSubInterface(self.plugin_page, FIF.APPLICATION, self.tr('Plugins'))
        self.addSubInterface(self.connect_page, FIF.CONNECT, self.tr('Connect'))
        self.addSubInterface(self.apk_manager, FIF.DEVELOPER_TOOLS, self.tr('ApkManager'))
        self.addSubInterface(self.about_page, FIF.INFO, self.tr('About'), NavigationItemPosition.BOTTOM)
        self.addSubInterface(self.settings_page, FIF.SETTING, self.tr("Settings"), NavigationItemPosition.BOTTOM)

        # 默认显示主页
        self.switchTo(self.home_page)

    def restart(self):
        if not self.connect_page.stop_server():
            return
        if not self.connect_page.stop_mcp_server():
            return

        def _inner():
            argv = [sys.executable]
            if not pathlib.Path(tool_self).samefile(pathlib.Path(argv[0])):
                # only needed when running within a Python intepreter
                argv.append(tool_self)
            argv.extend(sys.argv[1:])
            p = subprocess.Popen(argv)
            p.wait()
            sys.exit(p.returncode)

        er = QApplication.instance()
        try:
            for i in er.findChildren(QObject):
                try:
                    i.deleteLater()
                except (ValueError, AttributeError):
                    logging.exception('Restart')
            er.deleteLater()
        except (Exception, BaseException):
            logging.exception('Restart')

        threading.Thread(target=_inner).start()

    def closeEvent(self, event):
        self.connect_page.stop_server()
        self.connect_page.stop_mcp_server()
        super().closeEvent(event)


def __init__qt(args):
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling)
    QApplication.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps)

    app = QApplication(args)
    translator = QTranslator()
    if translator.load(cfg.language.value, os.path.join(prog_path, 'bin', 'languages')):
        app.installTranslator(translator)

    # Material 3 Expressive (Android 17) is the default visual language and
    # stays in sync whenever the user switches between light and dark mode.
    apply_material_theme()
    cfg.themeChanged.connect(apply_material_theme)

    os.makedirs(os.path.dirname(tool_log), exist_ok=True)
    logging.basicConfig(level=logging.DEBUG, format='%(levelname)s:%(asctime)s:%(filename)s:%(name)s:%(message)s',
                        filename=tool_log, filemode='w')
    window = MainWindow()
    window.load_language()
    cfg.language.valueChanged.connect(window.restart)
    window.show()
    if pyi_splash_available:
        pyi_splash.close()
    sys.exit(app.exec())


init = __init__qt
if __name__ == '__main__':
    init(sys.argv)
