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
"""Security guards for plugin packages and plugin-panel commands.

Kept free of Qt/generic GUI imports so it can be unit-tested and audited without
starting the application.
"""
import ast
import os
import zipfile

# Whitelisted calls available to plugin-panel button commands.
_PLUGIN_PANEL_CALLS = {"info", "run_plugin", "clear"}


class _PluginPanelCommandValidator(ast.NodeVisitor):
    """Reject anything except self.gavs assignments and whitelisted calls."""

    def visit_Import(self, node):
        raise ValueError("import statements are not allowed in plugin commands")

    def visit_ImportFrom(self, node):
        raise ValueError("import statements are not allowed in plugin commands")

    def visit_Call(self, node):
        if isinstance(node.func, ast.Name) and node.func.id in _PLUGIN_PANEL_CALLS:
            self.generic_visit(node)
            return
        raise ValueError(f"disallowed call in plugin command: {ast.unparse(node.func)}")

    def visit_Attribute(self, node):
        if isinstance(node.value, ast.Name) and node.value.id == "self" and node.attr == "gavs":
            self.generic_visit(node)
            return
        raise ValueError("attribute access outside self.gavs is not allowed in plugin commands")


def _validate_plugin_command(command: str):
    tree = ast.parse(command, mode="exec")
    _PluginPanelCommandValidator().visit(tree)
    return tree


def safe_extract_zip_members(zip_obj: zipfile.ZipFile, dest: str):
    """Extract a plugin archive while rejecting path-traversal entries (zip-slip)."""
    dest_abs = os.path.abspath(dest)
    for member in zip_obj.infolist():
        name = member.filename.replace("\\", "/")
        target = os.path.abspath(os.path.join(dest_abs, name))
        if target != dest_abs and not target.startswith(dest_abs + os.sep):
            raise RuntimeError(f"Unsafe path in plugin package: {member.filename!r}")
        if member.is_dir():
            os.makedirs(target, exist_ok=True)
            continue
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with zip_obj.open(member) as src, open(target, "wb") as dst:
            dst.write(src.read())
