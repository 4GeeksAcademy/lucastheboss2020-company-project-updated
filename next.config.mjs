/** @type {import('next').NextConfig} */
const apiInternalUrl = (process.env.API_INTERNAL_URL ?? "http://localhost:8000").replace(/\/+$/, "");

const nextConfig = {
  poweredByHeader: false,
  async headers() {
    return [{ source: "/:path*", headers: [
      { key: "X-Content-Type-Options", value: "nosniff" },
      { key: "X-Frame-Options", value: "DENY" },
      { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
      { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=()" },
      { key: "Content-Security-Policy", value: "object-src 'none'; base-uri 'self'; frame-ancestors 'none'" },
    ] }];
  },
  async rewrites() {
    return [
      {
        source: "/api/backend/:path*",
        destination: `${apiInternalUrl}/:path*`,
      },
      {
        source: "/api/suppliers/:path*",
        destination: `${apiInternalUrl}/suppliers/:path*`,
      },
      {
        source: "/api/incidents-service/:path*",
        destination: `${apiInternalUrl}/incidents/:path*`,
      },
      {
        source: "/api/telemetry/:path*",
        destination: `${apiInternalUrl}/telemetry/:path*`,
      },
      {
        source: "/api/reporting/:path*",
        destination: `${apiInternalUrl}/reporting/:path*`,
      },
      {
        source: "/api/tasks/:path*",
        destination: `${apiInternalUrl}/tasks/:path*`,
      },
    ];
  },
};

export default nextConfig;
