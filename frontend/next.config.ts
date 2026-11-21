import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Ẩn huy hiệu "N" của dev server: nó che mục đầu của thanh điều hướng dưới trên điện thoại.
  devIndicators: false,
  /* config options here */
  cacheComponents: true,
  partialPrefetching: true,
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
