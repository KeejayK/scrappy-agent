import subprocess
from dataclasses import dataclass


@dataclass
class ExecutionResult:
    stdout: str
    stderr: str
    exit_code: int


class Sandbox:
    def __init__(self, name: str):
        self.name = name

    def _run(
        self,
        argv: list[str],
        *,
        stdin: str | None = None,
        timeout: float = 30,
    ) -> ExecutionResult:

        result = subprocess.run(
            ["sbx", *argv],
            input=stdin,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )

        return ExecutionResult(
            stdout=result.stdout,
            stderr=result.stderr,
            exit_code=result.returncode,
        )

    def create(self) -> ExecutionResult:
        return self._run(
            ["create", "--name", self.name, "shell"],
            timeout=300,
        )

    def stop(self) -> ExecutionResult:
        return self._run(
            ["stop", self.name],
            timeout=60,
        )

    def remove(self) -> ExecutionResult:
        return self._run(
            ["rm", "--force", self.name],
            timeout=60,
        )

    def execute(
        self,
        argv: list[str],
        *,
        stdin: str | None = None,
        cwd: str | None = None,
        timeout: float = 30,
    ) -> ExecutionResult:

        arguments = ["exec"]

        if stdin is not None:
            arguments.append("-i")

        if cwd is not None:
            arguments.extend(["-w", cwd])

        arguments.extend([self.name, *argv])

        return self._run(
            arguments,
            stdin=stdin,
            timeout=timeout,
        )

    def shell(
        self,
        command: str,
        *,
        stdin: str | None = None,
        cwd: str | None = None,
        timeout: float = 30,
    ) -> ExecutionResult:

        return self.execute(
            ["bash", "-c", command],
            stdin=stdin,
            cwd=cwd,
            timeout=timeout,
        )