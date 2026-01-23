import grpc from 'k6/net/grpc';
import { check } from 'k6';

const client = new grpc.Client();
client.load(['protos'], 'limiter.proto');

export const options = {
  vus: 500,
  duration: '15s',

  thresholds: {
    checks: ['rate>0.99'],
    grpc_req_duration: ['p(95)<100'], // aggressive but realistic target
  },
};

export default function () {
  // Connect ONCE per VU
  if (__ITER === 0) {
    client.connect('localhost:50051', {
      plaintext: true,
    });
  }

  const response = client.invoke('RateLimiter/Allow', {
    user_id: `user_${__VU}`,
    limit: 1000,
    window_seconds: 60,
  });

  check(response, {
    'status is OK': (r) => r && r.status === grpc.StatusOK,
  });
}

export function teardown() {
  client.close();
}
