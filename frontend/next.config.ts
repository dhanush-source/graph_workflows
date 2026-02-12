import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  typescript: {
    // @ag-ui/client version mismatch between @copilotkit sub-packages
    ignoreBuildErrors: true,
  },
};

export default nextConfig;
