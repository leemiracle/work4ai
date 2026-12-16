# x64dbg-tenet

A plugin for x64dbg that records every step during a trace in [Tenet](https://github.com/gaasedelen/tenet/) format. It's primarily written in ChatGPT and polished by hand. It has three commands:

- `tenet.start C:\log\1.txt` Starts logging to the specified path.
- `tenet.stop` Stops logging.
- `tenet.trace 100` Starts tracing for 100 steps or until the current module is exited.

A normal trace is also logged.