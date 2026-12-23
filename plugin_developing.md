# MIO-KITCHEN Plugin Developing Guide

## 1. Plugin types

A plugin lives in `bin/module/<plugin_id>/` and is packaged as an `.mpk` ZIP
(`info` file + `main.zip` resource + optional `icon`). There are three forms:

| Form | Entry file | Runtime |
|---|---|---|
| Shell plugin | `main.sh` | Run with BusyBox `ash`/`bash`; panel values are exported as environment variables |
| Python plugin | `main.py` | Imported by the app process; may expose `main(values)` or `entrances = {entry: callable}` |
| Dynamic panel | `main.json` | Declarative controls; the **Run** button collects panel values (`gavs`) and passes them to the plugin |

### Permission model (read before publishing)

- A Python plugin (`main.py`) executes **with the same local permissions as
  MIO-KITCHEN itself**. Only publish code you would run yourself; the app shows
  a security warning when a package contains `main.py`.
- Shell plugins run through BusyBox with a fixed environment
  (`tool_bin`, `bin`, `moddir`, `project`, `project_output`, `version`,
  `language`). User panel values are exported as variables, never interpolated
  into the shell command line.
- Only install `.mpk` files from trusted sources. Packages are extracted with a
  path-traversal (zip-slip) guard, but the plugin still runs with user-level
  privileges.

## 2. Dynamic panel `main.json`

Controls are declared per group; `set` keys are collected into `gavs` and
exported to the plugin when it runs.

```json
{
  "main": {
    "info": {"title": "My Plugin", "assert": "False"},
    "actions": {
      "title": "Actions",
      "controls": [
        {"type": "filechose", "set": "image", "text": "Image:"},
        {"type": "input", "set": "mode", "text": "Mode:"},
        {"type": "radio", "set": "compress", "opins": "Off|on On|off"},
        {"type": "checkbutton", "set": "keep", "text": "Keep originals"},
        {"type": "button", "text": "Clear", "command": "clear"},
        {"type": "button", "text": "Report", "command": "info(\"panel ready\")"}
      ]
    }
  }
}
```

### Button `command` sandbox

Panel buttons used to evaluate free-form Python with `exec(command, globals(),
locals())`. They now run in a restricted sandbox: `__builtins__` is removed and
an AST validator accepts only:

- assignments/expressions touching `self.gavs[...]`;
- whitelisted calls:
  - `info("text")` — show an info bar;
  - `run_plugin("plugin_id")` — launch another installed plugin;
  - `clear()` — reset panel values.

Blocked (rejected with a logged error and a UI warning): `import` /
`import from`, any call outside the whitelist, attribute access outside
`self.gavs`, and builtins such as `open`, `os`, `subprocess`.

Valid `command` examples:

```
self.gavs["mode"] = "erofs"
info("done")
run_plugin("merge_super")
clear()
```

Rejected examples:

```
import os
os.system("id")
open("/etc/passwd").read()
self.gavs.update({"x": 1})
```

## 3. Shell plugin example

`main.sh` reads exported variables and uses binaries from `tool_bin`:

```sh
#!/bin/sh
# exported by MIO-KITCHEN: tool_bin, project, project_output, bin, moddir
"$tool_bin"/mkfs.erofs -zlz4hc,9 -T 0 "$project_output/system" \
  "$project_output/system.img"
```

## 4. Python plugin example

```python
def main(values: dict) -> int:
    print("plugin ran with", values)
    return 0
```

Optional registration of extra entries:

```python
def entry(values: dict): ...
entrances = {"main": entry}
```
