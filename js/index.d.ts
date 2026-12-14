type Data = Record<string, unknown>;
type Filters = Data & { page?: number; limit?: number };
type Page = { data: { items: Data[]; total: number; hasMore: boolean; currentPage: number } };
export class TwoBitError extends Error {
  status: number;
  body: unknown;
  retryAfter: string | null;
  traceId: string | null;
}
export class TwoBit {
  constructor(apiKey?: string, timeoutMs?: number);
  request(method: "GET" | "POST", path: string, options?: {
    query?: Record<string, string | number | boolean>; body?: Data;
  }): Promise<unknown>;
  checkKey(): Promise<Data>;
  profile(username: string, options?: { fresh?: boolean }): Promise<Data>;
  company(domain: string): Promise<Data>;
  searchPeople(filters: Filters): Promise<Page>;
  searchCompanies(filters: Filters): Promise<Page>;
  searchJobs(filters: Filters): Promise<Page>;
  enrichByName(people: Data[]): Promise<Data>;
  verifyEmails(emails: string[]): Promise<Data>;
}
