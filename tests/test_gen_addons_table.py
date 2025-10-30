# License AGPLv3 (https://www.gnu.org/licenses/agpl-3.0-standalone.html)

import os
import subprocess
import sys


def run_and_assert_addons_table_generation(test_repo_name, addons_dir_arg=None):
    """
    Handles the setup, execution, assertion, and cleanup for generating the addons table.

    :param test_repo_name: The name of the test directory (e.g., 'test_repo_2').
    :param addons_dir_arg: The value to pass to the --addons-dir flag (e.g., 'addon_dir').
    :return: True if the test passed, False otherwise. (Though typically asserts are used).
    """
    dirname = os.path.dirname(__file__)
    cwd = os.path.join(dirname, test_repo_name)
    readme_filename = os.path.join(cwd, "README.md")

    if not os.path.exists(readme_filename):
        print(f"Error: README file not found at {readme_filename}")
        return False

    with open(readme_filename, "r") as f:
        readme_before = f.read()

    readme_expected_filename = os.path.join(cwd, "README.md.expected")
    with open(readme_expected_filename, "r") as f:
        readme_expected = f.read()

    command = [sys.executable, "-m", "tools.gen_addons_table"]
    if addons_dir_arg:
        command.extend(["--addons-dir", addons_dir_arg])

    try:
        res = subprocess.call(command, cwd=cwd)

        assert res == 0, f"Subprocess failed with return code {res}"

        with open(readme_filename, "r") as f:
            readme_after = f.read()

        assert (
            readme_after == readme_expected
        ), "README content does not match expected output."

        return True

    finally:
        with open(readme_filename, "w") as f:
            f.write(readme_before)


def test_1():
    test_repo_name = "test_repo"
    addons_subdir = "."

    assert run_and_assert_addons_table_generation(
        test_repo_name=test_repo_name,
        addons_dir_arg=addons_subdir,
    )


def test_gen_addons_table_with_unported_modules():
    """
    Tests that gen_addons_table correctly processes addons including those in
    __unported__ and updates the README.md in the test repository root.

    Target structure:
    test_repo_2
    ├── addon_dir
    │  ├── module1
    │  ├── module2
    │  └── __unported__
    ├── README.md
    └── README.md.expected
    """
    # Arrange
    test_repo_name = "test_repo_2"
    addons_subdir = "addon_dir"

    # Act & Assert (Logic abstracted to a helper)
    assert run_and_assert_addons_table_generation(
        test_repo_name=test_repo_name,
        addons_dir_arg=addons_subdir,
    )


def test_absent_readme(tmp_path):
    """gen_addons_table must not fail if README.md is absent"""
    res = subprocess.call(
        [sys.executable, "-m", "tools.gen_addons_table"], cwd=str(tmp_path)
    )
    assert res == 0
