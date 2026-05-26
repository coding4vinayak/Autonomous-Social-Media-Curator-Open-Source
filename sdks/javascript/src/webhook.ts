/**
 * Helper for verifying inbound webhook deliveries.
 *
 * Use in your endpoint handler:
 *
 * @example
 *   import { verifyWebhook } from "@social-scheduler/sdk/webhook";
 *
 *   app.post("/social-hook", express.raw({ type: "*"+"/*" }), (req, res) => {
 *     const sig = req.header("X-Webhook-Signature");
 *     if (!verifyWebhook(req.body, sig, process.env.WEBHOOK_SECRET!)) {
 *       return res.status(401).end();
 *     }
 *     const event = JSON.parse(req.body.toString());
 *     // ... handle event ...
 *     res.json({ received: true });
 *   });
 */
import { createHmac, timingSafeEqual } from "node:crypto";

export function verifyWebhook(
  rawBody: Buffer | string,
  signature: string | null | undefined,
  secret: string,
): boolean {
  if (!signature || !secret) return false;
  const provided = signature.startsWith("sha256=") ? signature.slice(7) : signature;
  const buf = typeof rawBody === "string" ? Buffer.from(rawBody) : rawBody;
  const expected = createHmac("sha256", secret).update(buf).digest("hex");
  if (provided.length !== expected.length) return false;
  return timingSafeEqual(Buffer.from(provided), Buffer.from(expected));
}
