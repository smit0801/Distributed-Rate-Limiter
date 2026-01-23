// import grpc from 'k6/net/grpc';
// import { check } from 'k6';

// const client = new grpc.Client();
// client.load(['protos'], 'limiter.proto');

// export const options = {
//   // 500 users running in parallel
//   vus: 500,
//   duration: '15s',
// };

// export default () => {
//   // Connect cleanly every time
//   // Since we are on Host Mode, this is now almost instant (microseconds)
//   client.connect('localhost:50051', {
//     plaintext: true
//   });

//   const data = {
//     user_id: 'user_' + __VU,
//     limit: 1000,
//     window_seconds: 60
//   };

//   const response = client.invoke('RateLimiter/Allow', data);

//   check(response, {
//     'status is OK': (r) => r && r.status === grpc.StatusOK,
//   });

//   client.close();
// };























import grpc from 'k6/net/grpc';
import { check } from 'k6';

const client = new grpc.Client();
client.load(['protos'], 'limiter.proto');

export const options = {
  // Increase concurrent users to 200 to saturate the CPU
  vus: 500,
  duration: '15s',
};

export default () => {
  // TRICK: Only connect on the very first iteration of this User
  if (__ITER == 0) {
    client.connect('localhost:50051', {
      plaintext: true
    });
  }

  const data = {
    user_id: 'user_' + __VU, 
    limit: 1000,
    window_seconds: 60
  };

  const response = client.invoke('RateLimiter/Allow', data);

  check(response, {
    'status is OK': (r) => r && r.status === grpc.StatusOK,
  });
  
  // CRITICAL: Do NOT close the connection here! 
  // We keep it open for the next loop.
};





























