// Context file (outside the diff): src/webhooks/routes.ts (unchanged by this MR)
import express, { Router } from "express";

import { config } from "../config";
import { handleFulfilmentEvent } from "./fulfilment";
import { verifySignature } from "./verifySignature";

export const webhookRouter = Router();

// Raw body is required: the signature covers the exact bytes the partner sent.
webhookRouter.post(
  "/webhooks/fulfilment",
  express.raw({ type: "application/json", limit: "256kb" }),
  async (req, res) => {
    if (!verifySignature(req.body, req.get("X-Shop-Signature"), config.fulfilmentWebhookSecret)) {
      res.status(401).json({ error: "invalid signature" });
      return;
    }
    await handleFulfilmentEvent(JSON.parse(req.body.toString("utf8")));
    res.status(204).end();
  },
);
