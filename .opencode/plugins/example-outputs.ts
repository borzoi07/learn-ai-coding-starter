import { readdir } from "node:fs/promises";
import { join, resolve } from "node:path";

import { Plugin } from "@opencode/plugin";

export default Plugin.define({
  id: "sloperator.example-outputs",
  setup: async (ctx) => {
    // Run sloperator from the project root so uv resolves the same environment
    // regardless of where the agent's session is anchored.
    const root = ctx.location.directory;
    const examplesDir = resolve(root, "examples");

    await ctx.tool.transform((tools) => {
      tools.add({
        name: "example_outputs",
        description:
          "Run every SlopLang example in examples/*.slop and return each " +
          "example's filename, exit code, and first output line.",
        input: {
          type: "object",
          properties: {},
          additionalProperties: false,
        },
        output: {
          type: "object",
          properties: {
            examples: {
              type: "array",
              items: {
                type: "object",
                properties: {
                  name: { type: "string" },
                  exitCode: { type: "integer" },
                  firstLine: { type: "string" },
                },
                required: ["name", "exitCode", "firstLine"],
                additionalProperties: false,
              },
            },
          },
          required: ["examples"],
          additionalProperties: false,
        },
        options: { codemode: false },
        execute: async () => {
          const entries = await readdir(examplesDir, { withFileTypes: true });
          const files = entries
            .filter((entry) => entry.isFile() && entry.name.endsWith(".slop"))
            .map((entry) => entry.name)
            .sort((a, b) => a.localeCompare(b));

          const examples = await Promise.all(
            files.map(async (name) => {
              const proc = Bun.spawn(
                ["uv", "run", "--no-active", "sloperator.py", join(examplesDir, name)],
                { cwd: root, stdout: "pipe", stderr: "pipe" },
              );

              const [stdout, , exitCode] = await Promise.all([
                new Response(proc.stdout).text(),
                new Response(proc.stderr).text(),
                proc.exited,
              ]);

              return {
                name,
                exitCode,
                firstLine: stdout.split(/\r?\n/, 1)[0] ?? "",
              };
            }),
          );

          const result = { examples };

          return {
            output: result,
            content: JSON.stringify(result, null, 2),
          };
        },
      });
    });
  },
});
