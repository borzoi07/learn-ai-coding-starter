import { appendFile, mkdir } from "node:fs/promises";
import { dirname, resolve } from "node:path";

import { Plugin } from "@opencode/plugin";

export default Plugin.define({
  id: "sloperator.playground-log",
  setup: async (ctx) => {
    const logFile = resolve(ctx.location.directory, "logs/plugin-playground.log");

    await ctx.tool.hook("execute.before", async (event) => {
      if (event.tool !== "shell") return;

      const input = event.input as { command?: unknown };
      if (typeof input.command !== "string") return;
      if (!input.command.includes("playground/server.py")) return;

      await mkdir(dirname(logFile), { recursive: true });
      await appendFile(logFile, "playground shell request\n");
    });
  },
});
