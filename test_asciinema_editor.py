import importlib.util
from importlib.machinery import SourceFileLoader
import sys
import tempfile
import unittest
from pathlib import Path


MODULE_PATH = Path(__file__).with_name("asciinema_editor")
loader = SourceFileLoader("asciinema_editor", str(MODULE_PATH))
spec = importlib.util.spec_from_loader("asciinema_editor", loader)
if spec is None or spec.loader is None:
    raise RuntimeError(f"could not load {MODULE_PATH}")
asciinema_editor = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = asciinema_editor
spec.loader.exec_module(asciinema_editor)

delete_command_segments = asciinema_editor.delete_command_segments
find_commands = asciinema_editor.find_commands
load_cast = asciinema_editor.load_cast
shorten_typing_time = asciinema_editor.shorten_typing_time
write_output_with_backup = asciinema_editor.write_output_with_backup


FIXTURE = Path(__file__).with_name("test1.cast")


class CastEditingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cast = load_cast(FIXTURE)

    def test_finds_prompt_command_response_pairs(self) -> None:
        commands = find_commands(self.cast.events)

        self.assertEqual(
            [command.command for command in commands],
            [
                "1111111111",
                "ls | head",
                "22222222222222",
                "3333333333333",
            ],
        )
        self.assertIn("command not found", commands[0].response)
        self.assertIn("action_3_full_sync.png", commands[1].response)

    def test_shorten_typing_time_uses_eight_chars_per_second(self) -> None:
        shortened, run_count, adjustment = shorten_typing_time(self.cast)

        self.assertEqual(run_count, 4)
        self.assertGreater(adjustment, 0.0)
        self.assertLess(shortened.events[-1].time, self.cast.events[-1].time)
        self.assertEqual(
            [command.command for command in find_commands(shortened.events)],
            [
                "1111111111",
                "ls | head",
                "22222222222222",
                "3333333333333",
            ],
        )

        first_command = find_commands(shortened.events)[0]
        typed_events = shortened.events[first_command.prompt_idx + 1 : first_command.enter_idx]
        deltas = [
            round(typed_events[idx + 1].time - typed_events[idx].time, 3)
            for idx in range(len(typed_events) - 1)
        ]
        self.assertTrue(deltas)
        self.assertTrue(all(delta == 0.125 for delta in deltas))

    def test_shorten_typing_time_caps_wait_after_prompt_at_one_second(self) -> None:
        shortened, _, _ = shorten_typing_time(self.cast)
        shortened_commands = find_commands(shortened.events)

        for command in shortened_commands:
            wait_after_prompt = (
                shortened.events[command.prompt_idx + 1].time
                - shortened.events[command.prompt_idx].time
            )
            self.assertLessEqual(round(wait_after_prompt, 6), 1.0)

        self.assertEqual(
            round(
                shortened.events[shortened_commands[0].prompt_idx + 1].time
                - shortened.events[shortened_commands[0].prompt_idx].time,
                6,
            ),
            1.0,
        )

    def test_delete_command_segments_removes_selected_pair(self) -> None:
        commands = find_commands(self.cast.events)
        edited, deleted_count, adjustment = delete_command_segments(self.cast, [commands[1]])

        self.assertEqual(deleted_count, 1)
        self.assertGreater(adjustment, 0.0)
        self.assertEqual(
            [command.command for command in find_commands(edited.events)],
            [
                "1111111111",
                "22222222222222",
                "3333333333333",
            ],
        )
        response_text = "".join(event.data for event in edited.events)
        self.assertNotIn("action_3_full_sync.png", response_text)

    def test_write_output_with_backup_renames_original(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            path = Path(tmp_dir) / "sample.cast"
            path.write_text(FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")

            cast = load_cast(path)
            backup_path = write_output_with_backup(path, cast)

            self.assertEqual(backup_path.name, "orig_sample.cast")
            self.assertTrue(path.exists())
            self.assertTrue(backup_path.exists())
            self.assertEqual(load_cast(path).header, cast.header)

            with self.assertRaises(FileExistsError):
                write_output_with_backup(path, cast)


if __name__ == "__main__":
    unittest.main()
