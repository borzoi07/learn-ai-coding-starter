---
description: Start the SlopLang playground server on the given port (default 8080)
---

Start the SlopLang playground server.

The port to use is:

$ARGUMENTS

If the port above is empty, use `8080`. If it is not a plain number between 1 and 65535, stop and ask for a valid port instead of running anything.

Listening TCP sockets right now:

!`lsof -nP -iTCP -sTCP:LISTEN`

Steps:

1. Look at the listening sockets above and check whether a SlopLang playground server is already running. A playground server is an `uv`/`python` process running `playground/server.py`, usually bound to `127.0.0.1:<port>`.
2. If one is already running for the requested port, do not start another. Report its URL (`http://localhost:<port>`) and PID, and stop.
3. Otherwise, start the server in the background from the repository root with the requested port kept out of the shell-injection block, passing it as a separate argument:

   `uv run playground/server.py <port>`

4. Confirm it is listening (re-check the port), then report the URL and how to stop it (kill the background process).
