import http from "k6/http";
import { sleep, check } from "k6";

export const options = {
  scenarios: {
    constant_rps: {
      executor: "constant-arrival-rate",
      rate: 50,
      timeUnit: "1s",
      duration: "30s",
      preAllocatedVUs: 50,
      maxVUs: 200,
    },
  },
  thresholds: {
    http_req_duration: ["p(95)<800"],
  },
};

const BASE = __ENV.BASE_URL || "http://app:8000";

export default function () {
  const cat = `cat-${String(Math.floor(Math.random() * 200)).padStart(4, "0")}`;
  const res = http.get(`${BASE}/products?category=${cat}&sort=price&limit=50&min_price=10`);
  check(res, { "200": (r) => r.status === 200 });
  sleep(0.05);
}
