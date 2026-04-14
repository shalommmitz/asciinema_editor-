# asciinema_editor

`asciinema_editor` is a terminal user interface for editing asciinema cast recordings. It focuses on two common cleanup tasks: shortening slow typing in a recording and deleting complete command/response pairs.

The current executable is:

```bash
./asciinema_editor
```

## Credits

Architecture: Shalom Mitz.

Implementation: ChatGPT 5.4 / Codex.

## Requirements

- Python 3
- A Unix-like terminal with `curses` support
- An asciinema v2 cast file

No third-party Python packages are required.

## Usage

Run the editor with a cast file path:

```bash
./asciinema_editor test1.cast
```

You can also run it through Python:

```bash
python3 asciinema_editor test1.cast
```

The main menu offers:

- `Shorten typing time`
- `Delete commands`
- `Done`

Use the arrow keys, `j`/`k`, `Enter`, or the numbered shortcuts shown in the TUI.

## File Output

When you choose `Done`, the editor writes the edited recording to the original file path and moves the original recording to:

```text
orig_<file_name>
```

For example:

```text
test1.cast      -> edited output
orig_test1.cast -> original input
```

The editor refuses to overwrite an existing `orig_<file_name>` backup.

## Shorten Typing Time

`Shorten typing time` detects typed command text and rewrites the timing so typing happens at a constant rate of 8 characters per second.

It also:

- shifts later events forward to compensate for the shorter typing time
- caps any delay longer than 1 second between the prompt and the first typed character to exactly 1 second

## Delete Commands

`Delete commands` detects prompt, user command, and computer response sequences. It displays the command/response pairs in a TUI list.

Inside the delete screen:

- Up/Down or `j`/`k`: move through the list
- `d`: mark the current command/response pair for deletion
- `q`: quit only if nothing has changed
- `q!`: discard pending deletions and return to the main menu
- `wq`: keep pending deletions and return to the main menu

Deleted pairs are removed from the in-memory recording, and later events are shifted forward to compensate for the removed time. The file is not written until you choose `Done` from the main menu.

## Testing

Run the test suite:

```bash
python3 -m unittest -v
```

Run a syntax check:

```bash
python3 -m py_compile asciinema_editor test_asciinema_utile.py
```

The included `test1.cast` file is used by the tests.

## License

MIT License

Copyright (c) 2026 asciinema-utile contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
