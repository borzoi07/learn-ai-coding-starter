import { appendFile, mkdir } from "node:fs/promises";
import { dirname, resolve } from "node:path";

import { Plugin } from "@opencode/plugin";

const loggedTools = new Set(["edit", "write", "patch"]);

export default Plugin.define({
  id: "sloperator.edit-log",
  setup: async (ctx) => {
    const logFile = resolve(ctx.location.directory, "logs/plugin-tools.log");

    await ctx.tool.hook("execute.after", async (event) => {
      if (event.status !== "completed") return;
      if (!loggedTools.has(event.tool)) return;

      const entry = JSON.stringify({
        tool: event.tool,
        status: event.status,
      });

      await mkdir(dirname(logFile), { recursive: true });
      await appendFile(logFile, `${entry}\n`);
    });
  },
});
