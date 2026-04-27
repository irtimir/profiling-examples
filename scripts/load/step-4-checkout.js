import http from "k6/http";
import { check } from "k6";

const RATE = Number(__ENV.RATE || 10);
const BATCH_SIZE = Number(__ENV.BATCH_SIZE || 5);
const DURATION = __ENV.DURATION || "30s";

export const options = {
  scenarios: {
    constant_rps: {
      executor: "constant-arrival-rate",
      rate: RATE,
      timeUnit: "1s",
      duration: DURATION,
      preAllocatedVUs: 30,
      maxVUs: 200,
    },
  },
  thresholds: {
    http_req_failed: ["rate<0.02"],
    http_req_duration: ["p(95)<1000"],
  },
};

const BASE = __ENV.BASE_URL || "http://app:8000";

function skuBatch() {
  const skus = [];
  for (let i = 0; i < BATCH_SIZE; i++) {
    const id = Math.floor(Math.random() * 50000);
    skus.push(`SKU-${String(id).padStart(7, "0")}`);
  }
  return skus;
}

export default function () {
  const res = http.post(
    `${BASE}/checkout/availability`,
    JSON.stringify({ skus: skuBatch() }),
    { headers: { "Content-Type": "application/json" } },
  );
  check(res, { "ok": (r) => r.status === 200 });
}
