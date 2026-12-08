import http from 'k6/http';
import {check, sleep} from 'k6';

const stress = __ENV.PROFILE === 'stress';
const base = __ENV.LOADFORGE_BASE_URL || 'http://127.0.0.1:8790';
export const options = {
  scenarios: {
    api: {executor:'ramping-vus', stages: stress
      ? [{duration:'3s',target:5},{duration:'7s',target:20},{duration:'3s',target:0}]
      : [{duration:'2s',target:3},{duration:'5s',target:5},{duration:'2s',target:0}]}
  },
  thresholds: {
    http_req_failed: ['rate<0.01'],
    http_req_duration: [stress ? 'p(95)<1000' : 'p(95)<500'],
    checks: ['rate>0.99']
  }
};

export default function () {
  const list = http.get(`${base}/api/items`);
  check(list, {'GET items 200': r => r.status === 200,
               'GET payload': r => r.json('items.0') === 'alpha'});
  const echo = http.post(`${base}/api/echo`, JSON.stringify({message:'loadforge'}),
                         {headers:{'Content-Type':'application/json'}});
  check(echo, {'POST echo 200': r => r.status === 200,
               'POST payload': r => r.json('message') === 'loadforge'});
  sleep(0.1);
}
