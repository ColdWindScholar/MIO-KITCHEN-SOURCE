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
            f.write('Changelog:\n')
            f.write('```\n')
            head = self.run_command(['git', 'rev-parse', 'HEAD'], strip=True)
            f.write(self.run_command(['git', "log", "-1", "--pretty=%B", head]))
            f.write('```\n')

    def move_artifacts(self):
        with open('bin/settings.json', 'r', encoding='utf-8') as f:
            ver = json.load(f)
            ver = ver['Tool']['Version']
        for i in ['MIO-KITCHEN-win', 'MIO-KITCHEN-linux', 'MIO-KITCHEN-linux-aarch64', 'MIO-KITCHEN-macos-intel']:
            name_list = i.rsplit('-')
            name_list.insert(2, ver)
            name = '-'.join(name_list)
            archive_name = f'{i}.zip'
            source_candidates = [
                os.path.join(self.local, archive_name),
                os.path.join(self.local, i, archive_name),
            ]
            source = next((path for path in source_candidates if os.path.isfile(path)), None)
            if source is None:
                raise FileNotFoundError(f'Build artifact not found: {archive_name}')
            os.replace(source, os.path.join(self.local, f'{name}.zip'))
        # write ver to github env
        with open(os.getenv('GITHUB_ENV'), 'a', encoding='utf-8') as f:
            f.write(f'ver={ver}\n')

    def unit_test(self):
        from src.tool_tester import test_main, Test

        if Test:
            test_main(exit=False)

    def install_package(self):
        # Use the public pip CLI (not pip._internal) and honor requirements files
        # with comments, markers, extras and pinned transitive dependencies.
        subprocess.run(
            [sys.executable, '-m', 'pip', 'install',
             '-r', 'requirements.txt', '-r', 'requirements-build.txt',
             '-c', 'requirements.lock'],
            check=True,
        )
        for ext in os.listdir("src/c_extension"):
            print(f"[Ext] Installing {ext}")
            subprocess.run(
                [sys.executable, '-m', 'pip', 'install', f"src/c_extension/{ext}"],
                check=True,
            )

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
            # qframelesswindow (used by qfluentwidgets) imports win32api,
            # win32con, win32gui and win32print on Windows. PyInstaller does not
            # always pick those up, which made the frozen build crash on start
            # with "ModuleNotFoundError: No module named 'win32api'".
            pywin32_hidden_imports = []
            for module in ('win32api', 'win32con', 'win32gui', 'win32print',
                           'win32timezone', 'pywintypes'):
                pywin32_hidden_imports += ['--hidden-import', module]
            PyInstaller.__main__.run([
                'tool.py',
                '-Dw',
                '--exclude-module', 'numpy',
                '--exclude-module', 'tkinter',
                '-i',
                'icon.ico',
                '--collect-data',
                'androguard',
                *pywin32_hidden_imports,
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
        else:
            print('Usage:')
            print('To Build Binary and Pack')
            print('\tpython build.py')
            print('To Move artifacts to local folder')
            print('\tpython build.py ma')
            print('To Generate Release Body')
            print('\tpython build.py grb')
