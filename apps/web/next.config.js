/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // Provide a safe default so builds do not warn if the env is missing
  env: {
    NEXT_PUBLIC_API_BASE_URL:
      process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000',
  },
};
module.exports = nextConfig;
