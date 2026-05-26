import { test } from "node:test";
import assert from "node:assert";
import { createHmac } from "node:crypto";

import { verifyWebhook } from "../dist/webhook.js";

test("verifyWebhook accepts a correctly signed payload", () => {
  const secret = "topsecret";
  const body = Buffer.from(JSON.stringify({ event: "post.published" }));
  const sig = "sha256=" + createHmac("sha256", secret).update(body).digest("hex");
  assert.strictEqual(verifyWebhook(body, sig, secret), true);
});

test("verifyWebhook rejects tampered payloads", () => {
  const secret = "topsecret";
  const body = Buffer.from('{"event":"post.published"}');
  const sig = "sha256=" + createHmac("sha256", secret).update(body).digest("hex");
  const tampered = Buffer.from('{"event":"post.failed"}');
  assert.strictEqual(verifyWebhook(tampered, sig, secret), false);
});

test("verifyWebhook rejects missing signature", () => {
  assert.strictEqual(verifyWebhook("body", null, "secret"), false);
  assert.strictEqual(verifyWebhook("body", "", "secret"), false);
});

test("verifyWebhook accepts signature without prefix", () => {
  const secret = "abc";
  const body = Buffer.from("hello");
  const sig = createHmac("sha256", secret).update(body).digest("hex");
  assert.strictEqual(verifyWebhook(body, sig, secret), true);
});
