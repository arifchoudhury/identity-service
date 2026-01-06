export type User = {
  id: string;
  email: string;
  name?: string;
  role?: string;
  permission?: string[];
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  [key: string]: any; // Allow for additional backend fields
}
