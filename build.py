Aqui está o arquivo `build.py` completo e corrigido. A função `move_artifacts` foi atualizada para ignorar arquivos que não existem (como o `MIO-KITCHEN-macos-intel.zip`) em vez de interromper o processo com um erro.

```python
#!/usr/bin/env python3
# pylint: disable=line-too-long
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
import json
import os
import platform
import shutil
import subprocess
import sys
import zipfile
from platform import system
import importlib.util
from pip._internal.cli.main import main as _main

class Builder:
    def __init__(self):
        ostype = system()
        if ostype == 'Linux':
            if platform.machine() == 'aarch64':
                name = 'MIO-KITCHEN-linux-aarch64.zip'
            else:
                name = 'MIO-KITCHEN-linux.zip'
        elif ostype == 'Darwin':
            if platform.machine() == 'x86_64':
                name = 'MIO-KITCHEN-macos-intel.zip'
            else:
                name = 'MIO-KITCHEN-macos.zip'
        else:
            name = 'MIO-KITCHEN-win.zip'
        self.name = name
        self.local = os.getcwd()
        self.ostype = ostype

    def build(self, run_tests: bool = True):
        print('Building...')
        self.install_package()
        if run_tests:
            self.unit_test()
        self.patch_libs()
        self.pyinstaller_build()
        self.config_folder()
        self.pack_zip(f'{self.local}/dist', self.name)

    def patch_libs(self):
        print("Patching libs")
        spec = importlib.util.find_spec('qfluentwidgets')
        target_file = os.path.join(os.path.dirname(spec.origin), "common", "config.py")
        with open(target_file, "r", encoding="utf-8", newline="\n") as f:
            data = f.readlines()
            data_index = 14
            data[data_index] = "ALERT = None"
        with open(target_file, "w", encoding="utf-8", newline="\n") as f:
            f.writelines(data)

    def run_command(self, command: list[str], strip: bool = False):
        try:
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            return result.stdout.strip() if strip else result.stdout
        except subprocess.CalledProcessError:
            return None

    def generate_release_body(self):
        print('Generating Release Body...')
        # load config
        with open('bin/settings.json', 'r', encoding='utf-8') as f:
            ver = json.load(f)
            ver = ver['Tool']['Version']
        with open('body.md', 'w', encoding='utf-8', newline='\n') as f:
            f.write(f"Build times: {os.getenv('GITHUB_RUN_NUMBER')}\n")
            f.write(f"Actor: {os.getenv('GITHUB_TRIGGERING_ACTOR')}\n")
            f.write(f"Repository: {os.getenv('GITHUB_REPOSITORY')}\n")
            f.write(f'Version: {ver}\n')
            f.write(f'Changelog:\n')
            f.write(f'```\n')
            head = self.run_command(['git', 'rev-parse', 'HEAD'], strip=True)
            f.write(self.run_command(['git', "log", "-1", "--pretty=%B", head]))
            f.write(f'```\n')

    def move_artifacts(self):
        with open('bin/settings.json', 'r', encoding='utf-8') as f:
            ver = json.load(f)
            ver = ver['Tool']['Version']
        
        # Lista de possíveis artefatos
        artifacts = [
            'MIO-KITCHEN-win', 
            'MIO-KITCHEN-linux', 
            'MIO-KITCHEN-linux-aarch64', 
            'MIO-KITCHEN-macos', 
            'MIO-KITCHEN-macos-intel'
        ]

        for i in artifacts:
            name_list = i.rsplit('-')
            name_list.insert(2, ver)
            name = '-'.join(name_list)
            archive_name = f'{i}.zip'
            
            source_candidates = [
                os.path.join(self.local, archive_name),
                os.path.join(self.local, i, archive_name),
            ]
            
            source = next((path for path in source_candidates if os.path.isfile(path)), None)
            
            # Se o arquivo não existir, apenas avisa e pula para o próximo
            if source is None:
                print(f"Warning: Build artifact not found, skipping: {archive_name}")
                continue
            
            os.replace(source, os.path.join(self.local, f'{name}.zip'))

        # write ver to github env
        with open(os.getenv('GITHUB_ENV'), 'a', encoding='utf-8') as f:
            f.write(f'ver={ver}\n')

    def _deb_version(self, display: bool = False) -> str:
        with open('bin/settings.json', 'r', encoding='utf-8') as f:
            ver = json.load(f)['Tool']['Version']
        if display:
            return ver
        # Debian version: lowercase, no spaces ("V5.0.3 R1" -> "5.0.3-r1").
        return ver.strip().lower().lstrip('v').replace(' ', '-')

    def _deb_arch(self) -> str:
        machine = platform.machine().lower()
        return {'x86_64': 'amd64', 'amd64': 'amd64', 'aarch64': 'arm64', 'arm64': 'arm64'}.get(machine, machine)

    def build_deb(self):
        if self.ostype != 'Linux':
            raise SystemExit('O pacote .deb so pode ser gerado no Linux.')
        dist = os.environ.get('MIO_DIST_DIR') or os.path.join(self.local, 'dist')
        if not os.path.isfile(os.path.join(dist, 'tool')):
            raise SystemExit('Build nao encontrada em dist/. Execute "python build.py" primeiro.')

        deb_ver = self._deb_version()
        disp_ver = self._deb_version(display=True)
        arch = self._deb_arch()

        stage_root = os.environ.get('MIO_DEB_STAGE') or os.path.join(self.local, 'build')
        pkgroot = os.path.join(stage_root, f'deb-{arch}')
        app_dir = os.path.join(pkgroot, 'opt', 'mio-kitchen')
        debian_dir = os.path.join(pkgroot, 'DEBIAN')
        shutil.rmtree(pkgroot, ignore_errors=True)
        os.makedirs(app_dir, exist_ok=True)
        os.makedirs(debian_dir, exist_ok=True)
        print('Staging application files...')
        shutil.copytree(dist, app_dir, dirs_exist_ok=True)

        def write(path: str, content: str, mode: int = 0o644):
            target = os.path.join(pkgroot, path)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, 'w', encoding='utf-8', newline='\n') as f:
                f.write(content)
            os.chmod(target, mode)

        # CLI launcher
        write('usr/bin/mio-kitchen',
              '#!/bin/sh\n'
              'APP_DIR=/opt/mio-kitchen\n'
              'cd "$APP_DIR" || exit 1\n'
              'exec "$APP_DIR/tool" "$@"\n',
              mode=0o755)

        # Desktop entry
        write('usr/share/applications/mio-kitchen.desktop',
              '[Desktop Entry]\n'
              'Type=Application\n'
              'Name=MIO-KITCHEN\n'
              'Comment=Android ROM kitchen\n'
              'Exec=mio-kitchen\n'
              'Icon=mio-kitchen\n'
              'Terminal=false\n'
              'Categories=Development;Utility;\n'
              'StartupWMClass=MIO-KITCHEN\n')

        # Icon (converted from the bundled icon.ico)
        try:
            from PIL import Image
            icon_src = os.path.join(self.local, 'icon.ico')
            icon_dst = os.path.join(pkgroot, 'usr/share/icons/hicolor/256x256/apps/mio-kitchen.png')
            os.makedirs(os.path.dirname(icon_dst), exist_ok=True)
            image = Image.open(icon_src).convert('RGBA')
            image.thumbnail((256, 256))
            image.save(icon_dst)
        except Exception as error:  # noqa: BLE001
            print(f'Aviso: nao foi possivel gerar o icone: {error}')

        # Runtime dependencies (self-contained bundle, so only system libs).
        deps = ', '.join([
            'libc6 (>= 2.35)', 'liblzo2-2', 'zlib1g', 'libgl1', 'libegl1', 'libgbm1',
            'libxkbcommon0', 'libxkbcommon-x11-0', 'libdbus-1-3', 'libfontconfig1', 'libfreetype6',
            'libx11-6', 'libx11-xcb1', 'libxi6', 'libxext6', 'libxrender1',
            'libgtk-3-0 | libgtk-3-0t64', 'libwayland-client0', 'libwayland-cursor0',
            'libwayland-egl1', 'libxcb1', 'libxcb-cursor0', 'libxcb-icccm4', 'libxcb-image0',
            'libxcb-keysyms1', 'libxcb-randr0', 'libxcb-render0', 'libxcb-render-util0',
            'libxcb-shape0', 'libxcb-shm0', 'libxcb-sync1', 'libxcb-util1', 'libxcb-xfixes0',
            'libxcb-xkb1', 'libxcb-glx0', 'liblzma5', 'libzstd1', 'liblz4-1', 'libbz2-1.0',
            'libpng16-16', 'libexpat1', 'libsqlite3-0', 'libssl3 | libssl3t64',
        ])
        installed_size = 0
        for root, _, files in os.walk(app_dir):
            for name in files:
                installed_size += os.path.getsize(os.path.join(root, name))
        installed_size = max(1, installed_size // 1024)

        write('DEBIAN/control',
              f'Package: mio-kitchen\n'
              f'Version: {deb_ver}\n'
              f'Architecture: {arch}\n'
              f'Maintainer: SaneHyuke <assanelupin2027@gmail.com>\n'
              f'Installed-Size: {installed_size}\n'
              f'Depends: {deps}\n'
              f'Section: utils\n'
              f'Priority: optional\n'
              f'Homepage: https://github.com/ColdWindScholar/MIO-KITCHEN-SOURCE\n'
              f'Description: MIO-KITCHEN - Android ROM kitchen\n'
              f' A multi-functional Android ROM unpacking and repacking toolbox.\n')

        write('DEBIAN/postinst',
              '#!/bin/sh\n'
              'set -e\n'
              '# Let any user write runtime config/temp inside the installation.\n'
              'chmod -R a+rwX /opt/mio-kitchen/bin 2>/dev/null || true\n'
              'if command -v update-desktop-database >/dev/null 2>&1; then\n'
              '    update-desktop-database -q /usr/share/applications || true\n'
              'fi\n'
              'if command -v gtk-update-icon-cache >/dev/null 2>&1; then\n'
              '    gtk-update-icon-cache -q -t -f /usr/share/icons/hicolor || true\n'
              'fi\n'
              'exit 0\n',
              mode=0o755)

        write('DEBIAN/postrm',
              '#!/bin/sh\n'
              'set -e\n'
              'if [ "$1" = "remove" ] || [ "$1" = "purge" ]; then\n'
              '    rm -rf /opt/mio-kitchen 2>/dev/null || true\n'
              'fi\n'
              'if command -v update-desktop-database >/dev/null 2>&1; then\n'
              '    update-desktop-database -q /usr/share/applications || true\n'
              'fi\n'
              'exit 0\n',
              mode=0o755)

        output = os.path.join(self.local, f'MIO-KITCHEN-{disp_ver.replace(" ", ".")}-linux-{arch}.deb')
        print(f'Building {output} ...')
        self.run_command(['dpkg-deb', '--root-owner-group', '--build', pkgroot, output])
        if not os.path.isfile(output):
            raise SystemExit('Falha ao gerar o pacote .deb (dpkg-deb).')
        print(f'Deb package ready: {output}')
        return output

    def unit_test(self):
        from src.tool_tester import test_main, Test

        if Test:
            test_main(exit=False)

    def install_package(self):
        with open('requirements.txt', 'r', encoding='utf-8') as l:
            for i in l.read().split("\n"):
                print(f"Installing {i}")
                _main(['install', i])
        for ext in os.listdir("src/c_extension"):
            print(f"[Ext] Installing {ext}")
            _main(['install', f"src/c_extension/{ext}"])

    def pyinstaller_build(self):
        import PyInstaller.__main__
        if self.ostype == 'Darwin':
            PyInstaller.__main__.run([
                'tool.py',
                '-Dw',
                '--exclude-module', 'tkinter',
                '--exclude-module',
                'numpy',
                '-i',
                'icon.ico',
                '--collect-data',
                'androguard',
                '--hidden-import',
                'PIL',
            ])
        elif os.name == 'posix':

            PyInstaller.__main__.run([
                'tool.py',
                '-Dw',
                '--exclude-module', 'tkinter',
                '--exclude-module',
                'numpy',
                '-i',
                'icon.ico',
                '--collect-data',
                'androguard',
                '--hidden-import',
                'PIL',
                '--splash',
                'splash_loongarch.png' if platform.machine() == 'loongarch64' else 'splash.png'
            ])
        elif os.name == 'nt':
            PyInstaller.__main__.run([
                'tool.py',
                '-Dw',
                '--exclude-module', 'numpy',
                '--exclude-module', 'tkinter',
                '-i',
                'icon.ico',
                '--collect-data',
                'androguard',
                '--splash',
                'splash.png'
            ])

    def config_folder(self):
        if not os.path.exists('dist/bin'):
            os.makedirs('dist/bin', exist_ok=True)
        while_list = ['images', 'languages', 'licenses', 'module', 'temp', 'extra_flash', 'settings.json', self.ostype,
                      'kemiaojiang.png', 'License_kemiaojiang.txt', 'help_document.json', "exec.sh", 'update.json']
        for i in os.listdir(self.local + "/bin"):
            if i in while_list:
                if os.path.isdir(f"{self.local}/bin/{i}"):
                    shutil.copytree(f"{self.local}/bin/{i}", f"{self.local}/dist/bin/{i}", dirs_exist_ok=True)
                else:
                    shutil.copy(f"{self.local}/bin/{i}", f"{self.local}/dist/bin/{i}")
        if not os.path.exists('dist/LICENSE'):
            shutil.copy(f'{self.local}/LICENSE', f"{self.local}/dist/LICENSE")

        if os.name == 'posix':
            if platform.machine() == 'x86_64' and os.path.exists(f'{self.local}/dist/bin/Linux/aarch64'):
                try:
                    shutil.rmtree(f'{self.local}/dist/bin/Linux/aarch64')
                except Exception as e:
                    print(e)
            if platform.machine() == 'aarch64' and os.path.exists(f'{self.local}/dist/bin/Linux/x86_64'):
                try:
                    shutil.rmtree(f'{self.local}/dist/bin/Linux/x86_64')
                except Exception as e:
                    print(e)
        os.rename(f'{self.local}/dist/tool', f'{self.local}/dist/tool_built')
        shutil.copytree(f'{self.local}/dist/tool_built', f'{self.local}/dist', dirs_exist_ok=True)
        shutil.rmtree(f'{self.local}/dist/tool_built')

        # Keep personal paths and transient logs out of portable builds.
        settings_path = os.path.join(self.local, 'dist', 'bin', 'settings.json')
        if os.path.isfile(settings_path):
            with open(settings_path, 'r', encoding='utf-8') as settings_file:
                settings = json.load(settings_file)
            settings.setdefault('Tool', {})['WorkingFolder'] = '.'
            settings['Tool']['currentProjectName'] = ''
            with open(settings_path, 'w', encoding='utf-8') as settings_file:
                json.dump(settings, settings_file, ensure_ascii=False, indent=4)

        temp_path = os.path.join(self.local, 'dist', 'bin', 'temp')
        if os.path.isdir(temp_path):
            shutil.rmtree(temp_path)
        os.makedirs(temp_path, exist_ok=True)

        # Make the self-contained Linux distribution directly runnable.
        if self.ostype == 'Linux':
            launcher = os.path.join(self.local, 'run-linux-binary.sh')
            if os.path.isfile(launcher):
                shutil.copy2(launcher, os.path.join(self.local, 'dist', 'run-linux.sh'))
            readme = os.path.join(self.local, 'LEIA-ME-LINUX.txt')
            if os.path.isfile(readme):
                shutil.copy2(readme, os.path.join(self.local, 'dist', 'LEIA-ME.txt'))

    def pack_zip(self, source, name):
        abs_folder_path = os.path.abspath(source)
        zip_file_path = os.path.join(self.local, name)
        with zipfile.ZipFile(zip_file_path, "w", zipfile.ZIP_DEFLATED) as archive:
            for root, _, files in os.walk(abs_folder_path):
                for file in files:
                    if file == name:
                        continue
                    file_path = os.path.join(root, file)
                    if ".git" in file_path:
                        continue
                    print(f"Adding: {file_path}")
                    archive.write(file_path, os.path.relpath(file_path, abs_folder_path))
        print("Pack Zip Done!")


if __name__ == '__main__':
    if len(sys.argv) == 1:
        builder = Builder()
        builder.build()
    else:
        # Generate Release Body
        if sys.argv[1] == 'grb':
            builder = Builder()
            builder.generate_release_body()
        elif sys.argv[1] == 'ma':
            builder = Builder()
            builder.move_artifacts()
        elif sys.argv[1] == 'deb':
            builder = Builder()
            builder.build_deb()
        else:
            print('Usage:')
            print('To Build Binary and Pack')
            print('\tpython build.py')
            print('To Move artifacts to local folder')
            print('\tpython build.py ma')
            print('To Generate Release Body')
            print('\tpython build.py grb')
            print('To Build a Debian package (.deb) from dist/')
            print('\tpython build.py deb')
```
