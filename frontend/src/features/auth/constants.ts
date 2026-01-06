export const SSO_PROVIDERS = {
  google: "google",
  // microsoft: "microsoft",
} as const;

export type SSOProvider = keyof typeof SSO_PROVIDERS;
