import http from "k6/http";
import { check, sleep } from "k6";

const RATE = Number(__ENV.RATE || 4);
const ALL_RATIO = Number(__ENV.ALL_RATIO || 0.05);
const TOTAL_CATS = Number(__ENV.TOTAL_CATS || 200);
const DURATION = __ENV.DURATION || "60s";

export const options = {
  scenarios: {
    leak: {
      executor: "constant-arrival-rate",
      rate: RATE,
      timeUnit: "1s",
      duration: DURATION,
      preAllocatedVUs: 20,
      maxVUs: 100,
    },
  },
  thresholds: {
    http_req_failed: ["rate<0.02"],
    http_req_duration: ["p(95)<6000"],
  },
};

const BASE = __ENV.BASE_URL || "http://app:8000";

export default function () {
  let url;
  if (Math.random() < ALL_RATIO) {
    url = `${BASE}/products/export.csv`;
  } else {
    const cat = `cat-${String(Math.floor(Math.random() * TOTAL_CATS)).padStart(4, "0")}`;
    url = `${BASE}/products/export.csv?category=${cat}`;
  }
  const res = http.get(url);
  check(res, { "200": (r) => r.status === 200 });
  sleep(0.1);
}
