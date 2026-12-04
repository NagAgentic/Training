import { test as base, expect } from "@playwright/test";

function requestPath(url) {
  try {
    return new URL(url).pathname;
  } catch {
    return "<invalid-url>";
  }
}

export const test = base.extend({
  browserEvidence: [
    async ({ page }, use, testInfo) => {
      const events = [];
      const record = (event) => {
        events.push(event);
        if (events.length > 100) events.shift();
      };

      page.on("console", (message) => {
        record({
          type: `console:${message.type()}`,
          text: message.text().slice(0, 1000),
        });
      });
      page.on("pageerror", (error) => {
        record({ type: "pageerror", text: error.message.slice(0, 1000) });
      });
      page.on("requestfailed", (request) => {
        record({
          type: "requestfailed",
          method: request.method(),
          path: requestPath(request.url()),
          error: request.failure()?.errorText,
        });
      });
      page.on("response", (response) => {
        if (response.status() >= 400) {
          record({
            type: "http-error",
            method: response.request().method(),
            path: requestPath(response.url()),
            status: response.status(),
          });
        }
      });

      await use();

      if (testInfo.status !== testInfo.expectedStatus) {
        await testInfo.attach("browser-console-network-evidence.json", {
          body: Buffer.from(JSON.stringify(events, null, 2)),
          contentType: "application/json",
        });
      }
    },
    { auto: true },
  ],
});

export { expect };
