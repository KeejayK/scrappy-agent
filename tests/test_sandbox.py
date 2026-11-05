from scrappy_agent.sandbox import Sandbox
import pytest
import subprocess
import json


@pytest.fixture
def sandbox() -> Sandbox:
    return Sandbox("agent-dev")


def test_execute(sandbox):
    result = sandbox.execute(["echo", "hello"])

    assert result.exit_code == 0, result.stderr
    assert result.stdout.strip() == "hello"


def test_nonzero_exit_code(sandbox):
    result = sandbox.execute(["bash", "-c", "exit 42"])

    assert result.exit_code == 42


def test_stderr(sandbox):
    result = sandbox.execute(["bash", "-c", "echo error >&2"])
    assert result.stderr.strip() == "error"
    assert result.stdout.strip() == ""
    assert result.exit_code == 0


def test_timeout(sandbox):
    with pytest.raises(subprocess.TimeoutExpired):
        sandbox.execute(["sleep", "10"], timeout=1)


def test_multiline_output(sandbox):
    result = sandbox.execute(["printf", "a\\nb\\nc\\n"])

    assert result.stdout.splitlines() == ["a", "b", "c"]
    assert result.exit_code == 0


def test_unicode_output(sandbox):
    result = sandbox.execute(["echo", "café"])

    assert result.stdout.strip() == "café"
    assert result.exit_code == 0


def test_empty_output(sandbox):
    result = sandbox.execute(["true"])

    assert result.stdout == ""
    assert result.exit_code == 0

def test_stdin(sandbox):
    result = sandbox.execute(
        ["cat"],
        stdin="hello",
    )

    assert result.exit_code == 0
    assert result.stdout == "hello"


def test_empty_stdin(sandbox):
    result = sandbox.execute(
        ["cat"],
        stdin="",
    )

    assert result.exit_code == 0
    assert result.stdout == ""


def test_multiline_stdin(sandbox):
    content = 'def greet():\n    print("hello")\n'

    result = sandbox.execute(
        ["cat"],
        stdin=content,
    )

    assert result.exit_code == 0
    assert result.stdout == content


def test_unicode_stdin(sandbox):
    content = "Hello café 世界"

    result = sandbox.execute(
        ["cat"],
        stdin=content,
    )

    assert result.exit_code == 0
    assert result.stdout == content


def test_json_stdin(sandbox):
    payload = {
        "path": "main.py",
        "old": 'print("hello")',
        "new": 'print("goodbye")',
    }

    result = sandbox.execute(
        [
            "python3",
            "-c",
            "import json, sys; "
            "print(json.dumps(json.load(sys.stdin)))",
        ],
        stdin=json.dumps(payload),
    )

    assert result.exit_code == 0
    assert json.loads(result.stdout) == payload

def test_cwd(sandbox):
    result = sandbox.execute(
        ["pwd"],
        cwd="/tmp",
    )

    assert result.exit_code == 0
    assert result.stdout.strip() == "/tmp"


def test_invalid_cwd(sandbox):
    result = sandbox.execute(
        ["pwd"],
        cwd="/nonexistent-directory-12345",
    )

    assert result.exit_code != 0


def test_cwd_with_stdin(sandbox):
    result = sandbox.execute(
        ["cat"],
        cwd="/tmp",
        stdin="hello",
    )

    assert result.exit_code == 0
    assert result.stdout == "hello"

def test_shell(sandbox):
    result = sandbox.shell("echo hello")

    assert result.exit_code == 0
    assert result.stdout.strip() == "hello"


def test_shell_pipeline(sandbox):
    result = sandbox.shell(
        "echo hello | tr a-z A-Z"
    )

    assert result.exit_code == 0
    assert result.stdout.strip() == "HELLO"


def test_shell_exit_code(sandbox):
    result = sandbox.shell("exit 42")

    assert result.exit_code == 42


def test_shell_cwd(sandbox):
    result = sandbox.shell(
        "pwd",
        cwd="/tmp",
    )

    assert result.exit_code == 0
    assert result.stdout.strip() == "/tmp"


def test_shell_stdin(sandbox):
    result = sandbox.shell(
        "cat",
        stdin="hello",
    )

    assert result.exit_code == 0
    assert result.stdout == "hello"


def test_arguments_with_spaces(sandbox):
    result = sandbox.execute(
        ["echo", "hello world"]
    )

    assert result.exit_code == 0
    assert result.stdout.strip() == "hello world"


def test_no_shell_interpretation(sandbox):
    result = sandbox.execute(
        ["echo", "$(whoami)"]
    )

    assert result.exit_code == 0
    assert result.stdout.strip() == "$(whoami)"